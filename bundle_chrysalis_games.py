#!/usr/bin/env python
"""
Regenerate all games with storygen, smoke-test the generated files, bundle each game (per language) as a ZIP
with its media files, and check that these ZIPs are valid.

    python bundle_chrysalis_games.py                          # Everything, for all games and languages
    python bundle_chrysalis_games.py --game rpg_descent --lang fr
    python bundle_chrysalis_games.py --skip-build             # Reuse the current "_output/" folders (freshness is not checked)
    python bundle_chrysalis_games.py --skip-tests --skip-bundle
    python bundle_chrysalis_games.py --check-only             # Only re-check the ZIPs of the latest bundling date (or --date)

ZIPs are written to "___releases/" (git-ignored) as "<YYYY-MM-DD>_<name>_<lang>.zip", and have a single
top-level folder "<name>_<lang>" (without the date, to keep extracted paths short on Windows), which contains the
generated documents ("_output/<lang>/" of the game, subfolders included, but not the "emails/" drafts) and the
media files of the game (see BUNDLES below).

Safeguards: the output folders are cleaned before building (no stale files), and mystery parties are only
processed if their "local.yaml" (real names and emails of participants) and the trombinoscope hold no private data.

Exit status is non-zero if any step failed. Any build or test error aborts the process before bundling, unless
--keep-going is used.

Python code released under the MIT license.
"""
import argparse
import datetime
import os
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
PROJECT_FOLDER_NAME = "scenario_fixtures"
LANGUAGES = ("fr", "en")
RELEASES_DIR = REPO_ROOT / "___releases"
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_")
LOCAL_SETTINGS_FILE = REPO_ROOT / "mysteryparty_common" / PROJECT_FOLDER_NAME / "local.yaml"
TROMBINOSCOPE_DIR = REPO_ROOT / "common_assets" / "trombinoscope"
PRIVATE_DATA_GAMES = {"mysteryparty_archives", "mysteryparty_mindstorm"}  # Games using local.yaml

# Per game: the ZIP base name (language and date are added), the minimum number of PDFs expected per language
# (the current counts, so that documents silently no longer generated are detected; raise it when adding documents),
# and the media files/folders (relative to the game folder)
# to include next to the generated documents. Missing media entries are reported as errors.
# Media files named "*_<other language>.*" (e.g. vocal enigmas) are left out of the bundle of a language.
# Optional "excluded_media": files of the media folders (relative to the game folder) which are NOT bundled.
# Optional "project_files": files of the "scenario_fixtures" folder ("{lang}" is replaced by the language), which
# are included at the same relative path as the generated documents.
BUNDLES = {
    "rpg_descent": dict(
        name="jdr_chrysalis_descent",
        min_pdfs=5,
        media=["audio", "video", "MAP_OF_FULL_GAME.png", "Slideshow.odp", "Slideshow_export.ppt"]),
    "rpg_sentience": dict(
        name="jdr_chrysalis_sentience",
        min_pdfs=1,
        media=["chrysalis_sentience_poster_by_Myrtille_Stcherbanioff_dark.jpg",
               "chrysalis_sentience_poster_by_Myrtille_Stcherbanioff_highlighted.jpg"]),
    "rpg_skeletons": dict(
        name="jdr_chrysalis_skeletons",
        min_pdfs=2,
        media=[]),  # The map is generated (PDF), the ODP sources are not distributed
    "mysteryparty_archives": dict(
        name="mystery_party_chrysalis_archives_maupertuis",
        min_pdfs=73,
        media=["audio", "images", "teasers"],
        # Printable ODT files (of the language of the bundle), next to the generated documents of the same folder
        project_files=["miscellaneous/gamemaster_assets_boxes_labels_{lang}.odt"],
        # Specific to a French association (Clivra), not to be distributed
        excluded_media=["teasers/Teaser_mystery_party_Maupertuis_generic.mp4"]),
    "mysteryparty_cromlech": dict(
        name="mystery_party_chrysalis_cromlech",
        min_pdfs=19,
        media=[]),
    "mysteryparty_mindstorm": dict(
        name="mystery_party_chrysalis_mindstorm_standalone",
        min_pdfs=99,
        media=["audio", "images", "lg_manor_map_english.png", "Chalkboard-dark.jpg", "Chalkboard-light.jpg"]),
    "alternate_reality_game_auction": dict(
        name="alternate_reality_game_chrysalis_auction",
        min_pdfs=2,
        media=["audio", "images", "video", "encrypted", "personal_files", "AI"]),
}

# Already-compressed formats are stored as-is in ZIPs (faster, and no size gain from deflating)
STORED_EXTENSIONS = {".mp3", ".mp4", ".flv", ".avi", ".ogg", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".zip",
                     ".odp", ".odt", ".ods", ".pdf"}
IGNORED_FILE_NAMES = {"Thumbs.db", "desktop.ini", ".DS_Store"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
# Top-level folders of the generated documents which are not bundled: per-recipient email drafts, which contain
# heavy copies of other documents, and are meant to be sent by hand with the private participants' addresses
EXCLUDED_OUTPUT_FOLDERS = {"emails"}


class Report:
    """Collects errors and warnings, printing them as they come."""

    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, message):
        print("  ERROR: %s" % message, flush=True)
        self.errors.append(message)

    def warning(self, message):
        print("  warning: %s" % message, flush=True)
        self.warnings.append(message)


def section(title):
    print("\n" + "=" * 78 + "\n%s\n" % title + "=" * 78, flush=True)


def human_size(size):
    for unit in ("B", "KB", "MB"):
        if size < 1024:
            return "%.0f %s" % (size, unit)
        size /= 1024
    return "%.1f GB" % size


def output_dir(game, lang):
    return REPO_ROOT / game / PROJECT_FOLDER_NAME / "_output" / lang


# --------------------------------------------------------------------------------------------------- build

def is_placeholder(value):
    """Tell whether a value of "local.yaml" is empty or an XXX/YYY placeholder, as in "local.yaml.example"."""
    return value is None or not str(value).strip() or re.fullmatch(r"[XY]+", str(value).strip()) is not None


def check_private_data(games, report):
    """Make sure that no real participant data (names, emails, photos...) can end up in the bundled documents."""
    section("0. Checking that no private data is used by mystery parties")
    if not PRIVATE_DATA_GAMES.intersection(games):
        print("No concerned game")
        return
    errors_before = len(report.errors)
    if LOCAL_SETTINGS_FILE.is_file():
        import yaml  # Provided by the requirements of the repository

        try:
            settings = yaml.safe_load(LOCAL_SETTINGS_FILE.read_text(encoding="utf8")) or {}
        except Exception as exc:
            report.error("%s is unreadable (%s)" % (LOCAL_SETTINGS_FILE.name, exc))
            settings = {}
        for key, value in settings.items():
            if key == "_CHARACTER_OVERRIDES_":
                for character, overrides in (value or {}).items():
                    for field, field_value in (overrides or {}).items():
                        if not is_placeholder(field_value):
                            report.error("%s: private value for %s.%s (move the file away to bundle)"
                                         % (LOCAL_SETTINGS_FILE.name, character, field))
            elif not is_placeholder(value):
                report.error("%s: non-placeholder value for '%s' (move the file away to bundle)"
                             % (LOCAL_SETTINGS_FILE.name, key))
    private_photos = [p.name for p in TROMBINOSCOPE_DIR.glob("*") if p.is_file() and p.name != ".gitignore"] \
        if TROMBINOSCOPE_DIR.is_dir() else []
    if private_photos:
        report.error("%s contains files (%d, e.g. %s), which would end up in documents"
                     % (TROMBINOSCOPE_DIR.relative_to(REPO_ROOT).as_posix(), len(private_photos), private_photos[0]))
    if len(report.errors) == errors_before:
        print("OK")


def build(games, languages, keep_going):
    section("1. Regenerating the games with storygen (make.py)")
    ok = True
    for game in games:
        lang_args = [arg for lang in languages for arg in ("--lang", lang)]
        make_command = [sys.executable, str(REPO_ROOT / "make.py")]
        # Cleaning first prevents files of renamed or removed documents from being bundled
        if subprocess.call(make_command + ["clean", game] + lang_args, cwd=REPO_ROOT) != 0 \
                or subprocess.call(make_command + ["build", game] + lang_args, cwd=REPO_ROOT) != 0:
            ok = False
            print("BUILD FAILED for %s" % game, flush=True)
            if not keep_going:
                break
    return ok


# --------------------------------------------------------------------------------------------------- smoke tests

def check_pdf(path):
    """Return an error message if the PDF looks broken, else None."""
    try:
        from pypdf import PdfReader  # Provided by the storygen dependencies

        with open(path, "rb") as f:
            if f.read(5) != b"%PDF-":
                return "not a PDF file (bad header)"
        reader = PdfReader(str(path))
        page_count = len(reader.pages)
        if page_count < 1:
            return "no pages"
        reader.pages[0].extract_text()  # Fails on corrupted content streams
        reader.pages[-1].extract_text()
    except Exception as exc:  # pypdf raises many kinds of exceptions on corrupted files
        return "unreadable PDF (%s: %s)" % (type(exc).__name__, exc)
    return None


def smoke_test(games, languages, build_start, report):
    section("2. Smoke-testing the generated documents")
    for game in games:
        pdf_counts = {}
        for lang in languages:
            folder = output_dir(game, lang)
            label = "%s [%s]" % (game, lang)
            if not folder.is_dir():
                report.error("%s: output folder %s is missing" % (label, folder))
                continue
            files = sorted(p for p in iter_files(folder)
                           if p.relative_to(folder).parts[0] not in EXCLUDED_OUTPUT_FOLDERS)
            pdfs = [p for p in files if p.suffix.lower() == ".pdf"]
            pdf_counts[lang] = len(pdfs)
            errors_before = len(report.errors)
            if len(pdfs) < BUNDLES[game]["min_pdfs"]:
                report.error("%s: only %d PDF(s) generated, at least %d expected (min_pdfs in BUNDLES)"
                             % (label, len(pdfs), BUNDLES[game]["min_pdfs"]))
                if not pdfs:
                    continue
            for path in files:
                relative = path.relative_to(folder).as_posix()
                if path.stat().st_size == 0:
                    report.error("%s: %s is empty" % (label, relative))
                    continue
                if build_start is not None and path.stat().st_mtime < build_start - 2:
                    report.error("%s: %s was not regenerated by the build (stale file)" % (label, relative))
                if path.suffix.lower() == ".pdf":
                    problem = check_pdf(path)
                    if problem:
                        report.error("%s: %s: %s" % (label, relative, problem))
            print("%-40s %3d PDF(s), %3d other file(s): %s" % (
                label, len(pdfs), len(files) - len(pdfs),
                "OK" if len(report.errors) == errors_before else "PROBLEMS"), flush=True)
        if len(set(pdf_counts.values())) > 1:
            report.warning("%s: languages don't have the same number of PDFs: %s" % (game, pdf_counts))


# --------------------------------------------------------------------------------------------------- bundling

def iter_files(root):
    """Yield the files under a file or folder, skipping junk."""
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("___"))
        for name in sorted(filenames):
            if name in IGNORED_FILE_NAMES or Path(name).suffix in IGNORED_SUFFIXES or name.startswith("___"):
                continue
            yield Path(dirpath) / name


def is_other_language_file(path, lang):
    """Tell whether a file is named for another supported language, like "vocal_enigma_en.mp3" when lang is "fr"."""
    return any(path.stem.lower().endswith("_" + other) for other in LANGUAGES if other != lang)


def collect_entries(game, lang, report):
    """Return the (source path, relative path in the ZIP) pairs of a game bundle, and report missing sources."""
    game_folder = REPO_ROOT / game
    entries = []
    generated = output_dir(game, lang)
    for path in iter_files(generated):
        if path.relative_to(generated).parts[0] in EXCLUDED_OUTPUT_FOLDERS:
            continue
        entries.append((path, path.relative_to(generated).as_posix()))
    for media in BUNDLES[game]["media"]:
        source = game_folder / media
        if not source.exists():
            report.error("%s: media %s does not exist" % (game, media))
            continue
        media_files = list(iter_files(source))
        if source.is_dir() and not media_files:
            report.error("%s: media folder %s is empty" % (game, media))
        for path in media_files:
            if path.relative_to(game_folder).as_posix() in BUNDLES[game].get("excluded_media", [])                     or is_other_language_file(path, lang):
                continue
            entries.append((path, path.relative_to(game_folder).as_posix()))
    for project_file in BUNDLES[game].get("project_files", []):
        relative = project_file.format(lang=lang)
        source = game_folder / PROJECT_FOLDER_NAME / relative
        if not source.is_file():
            report.error("%s: project file %s does not exist" % (game, relative))
            continue
        entries.append((source, relative))
    return entries


def top_folder_name(game, lang):
    return "%s_%s" % (BUNDLES[game]["name"], lang)


def zip_path(game, lang, date):
    return RELEASES_DIR / ("%s_%s_%s.zip" % (date, BUNDLES[game]["name"], lang))


def bundle(games, languages, date, report):
    section("3. Bundling ZIPs into %s" % RELEASES_DIR)
    RELEASES_DIR.mkdir(exist_ok=True)
    for game in games:
        for lang in languages:
            target = zip_path(game, lang, date)
            errors_before = len(report.errors)
            entries = collect_entries(game, lang, report)
            if len(report.errors) > errors_before:
                report.error("%s: ZIP not created, since some files are missing" % target.name)
                continue
            names = [name for _, name in entries]
            if len({name.lower() for name in names}) != len(names):  # Windows extraction is case-insensitive
                report.error("%s [%s]: media and generated files have conflicting names" % (game, lang))
                continue
            if not any(name.endswith(".pdf") for name in names):
                report.error("%s [%s]: no PDF to bundle" % (game, lang))
                continue
            top_folder = top_folder_name(game, lang)
            temporary = target.with_name(target.name + ".part")
            start = time.monotonic()
            try:
                with zipfile.ZipFile(temporary, "w", allowZip64=True) as archive:
                    for path, name in entries:
                        compression = zipfile.ZIP_STORED if path.suffix.lower() in STORED_EXTENSIONS \
                            else zipfile.ZIP_DEFLATED
                        archive.write(path, "%s/%s" % (top_folder, name), compress_type=compression)
                temporary.replace(target)  # Only complete archives get the final name
            except (OSError, ValueError) as exc:  # E.g. unreadable file, or ZIP locked by another program
                temporary.unlink(missing_ok=True)
                report.error("%s: ZIP creation failed (%s: %s)" % (target.name, type(exc).__name__, exc))
                continue
            print("%-60s %5d files, %9s, %.0fs" % (
                target.name, len(entries), human_size(target.stat().st_size), time.monotonic() - start), flush=True)


# --------------------------------------------------------------------------------------------------- ZIP checks

def check_zips(games, languages, date, report):
    section("4. Checking the ZIPs")
    for game in games:
        for lang in languages:
            target = zip_path(game, lang, date)
            label = target.name
            if not target.is_file():
                report.error("%s: ZIP does not exist" % label)
                continue
            try:
                with zipfile.ZipFile(target) as archive:  # Raises BadZipFile on a missing/corrupted directory
                    bad_member = archive.testzip()  # Reads everything, verifying sizes and CRCs
                    names = [n for n in archive.namelist() if not n.endswith("/")]
            except (zipfile.BadZipFile, OSError) as exc:
                report.error("%s: invalid ZIP (%s)" % (label, exc))
                continue
            if bad_member:
                report.error("%s: corrupted member %s" % (label, bad_member))
                continue
            top_folder = top_folder_name(game, lang)
            if len(set(names)) != len(names):
                report.error("%s: duplicate entries" % label)
            if any(not n.startswith(top_folder + "/") for n in names):
                report.error("%s: entries outside of the top-level folder" % label)
            # Everything generated (and every media) must be in there
            expected = {"%s/%s" % (top_folder, n) for _, n in collect_entries(game, lang, Report())}
            missing = sorted(expected - set(names))
            if missing:
                report.error("%s: %d expected file(s) missing, e.g. %s" % (label, len(missing), missing[0]))
            pdf_count = sum(1 for n in names if n.lower().endswith(".pdf"))
            if pdf_count < BUNDLES[game]["min_pdfs"]:
                report.error("%s: only %d PDF(s) inside, at least %d expected" % (
                    label, pdf_count, BUNDLES[game]["min_pdfs"]))
            print("%-60s valid, %4d files (%d PDFs): %s" % (
                label, len(names), pdf_count, "OK" if not missing and pdf_count >= BUNDLES[game]["min_pdfs"] else "PROBLEMS"), flush=True)


def latest_bundling_date():
    dates = sorted({m.group(1) for p in RELEASES_DIR.glob("*.zip") if (m := DATE_PREFIX_RE.match(p.name))})
    return dates[-1] if dates else None


# --------------------------------------------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--game", action="append", choices=sorted(BUNDLES),
                        help="Game folder to process (can be repeated); all games if omitted")
    parser.add_argument("--lang", action="append", choices=LANGUAGES,
                        help="Language to process (can be repeated); all languages if omitted")
    parser.add_argument("--date", help="Date prefix of the ZIPs, YYYY-MM-DD (default: today)")
    parser.add_argument("--skip-build", action="store_true", help="Don't regenerate documents (reuse '_output/')")
    parser.add_argument("--skip-tests", action="store_true", help="Don't smoke-test the generated documents")
    parser.add_argument("--skip-bundle", action="store_true", help="Don't create ZIPs (and don't check them)")
    parser.add_argument("--check-only", action="store_true",
                        help="Only check existing ZIPs (those of --date, else of the latest date found)")
    parser.add_argument("--keep-going", action="store_true",
                        help="Continue with tests and bundling even if some builds or tests failed "
                             "(never overrides the private data check)")
    args = parser.parse_args()

    games = list(dict.fromkeys(args.game or BUNDLES))
    languages = list(dict.fromkeys(args.lang or LANGUAGES))
    date = args.date or datetime.date.today().isoformat()
    try:
        if not DATE_RE.fullmatch(date):
            raise ValueError(date)
        datetime.date.fromisoformat(date)
    except ValueError:
        parser.error("--date must be a valid YYYY-MM-DD date")

    report = Report()
    start = time.monotonic()

    if args.check_only:
        if not args.date:
            date = latest_bundling_date()
            if not date:
                raise SystemExit("No ZIP found in %s" % RELEASES_DIR)
        check_zips(games, languages, date, report)
    else:
        if not args.skip_bundle or not args.skip_build:
            check_private_data(games, report)
            if report.errors:
                print("\nAborting, since private data could leak into the documents")
                return 1
        build_start = None
        if not args.skip_build:
            build_start = time.time()
            if not build(games, languages, args.keep_going):
                report.error("some storygen builds failed")
                if not args.keep_going:
                    print("\nAborting before tests and bundling (use --keep-going to go on)")
                    return 1
        if not args.skip_tests:
            smoke_test(games, languages, build_start, report)
        if report.errors and not args.keep_going:
            print("\nAborting before bundling, since generated documents are faulty (use --keep-going to go on)")
            return 1
        if not args.skip_bundle:
            bundle(games, languages, date, report)
            check_zips(games, languages, date, report)

    section("Summary (%.0fs)" % (time.monotonic() - start))
    print("%d error(s), %d warning(s)" % (len(report.errors), len(report.warnings)))
    for message in report.errors:
        print("  ERROR: %s" % message)
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
