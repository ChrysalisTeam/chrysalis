{{ current_player_id.upper() }}
##################################

<{ title_main_missions }/>
=============================================================

Your main task is to protect Sabarim from the many external and internal threats:

<{ obsidian_main_objectives_to_defend_sabarim }/>

**The Voluto Affair** also retains its importance; while waiting to obtain investigations into the professor's Anthropia account, and perhaps to recover the surveillance recordings of the Alifir Academy, you can always look into his former colleagues: {% symbol "Doctor Marloff of the applied optics department, the young physicist Waden Shaw, and Professor Idn Gark of the New Energies division" for "voluto_suspicious_colleagues" %}. {% xfact "voluto_death_day_academy_recordings_disappeared" %} {% xfact "voluto_anthropia_account_is_being_investigated_by_sabariths" %} {% xfact 'agent_mission_investigate_voluto' %}

Above all, no one must learn that the professor died because of you: his heart gave out when you pinned him to the ground, during the search of his home (the affair was hushed up).


{% if standalone %}
<{ title_major_recent_facts }/>
=========================================================

- you suspect {{character_properties.opal.official_name}} of having belonged to the "Red Wolves" gang in the past, a gang which stole the golden candles of the Duchess of Doria, mother of the current Duke; he is also said to have, in the past, rendered services to the Sabarith secret services under the supervision of your colleague "The Docker"  {% xfact 'opal_was_in_red_wolves_gang' %} {% xfact "opal_has_friend_in_sabarith_spies_called_the_docker" as author %}
- according to the press, a certain "{{character_properties.spinel.official_name}}" had both legs broken the day before during a mouflon attack, in the desert hinterland of Sabarim...  {% xfact 'spinel_official_breaks_leg' %}
{% endif %}


<{ title_last_minute_information }/>
=========================================================

- you have on you a document of "Elements of Sabarith Law" {% xitem 'sabarith_law_summary_for_obsidian' is needed %} as well as an extract from an "Akarith Lexicon" {% xitem 'akarith_lexicon_for_obsidian' is needed %}
- Shark prevented you from keeping your weapon for the evening, as a precaution  {% xfact "obsidian_was_forbidden_by_shark_to_have_weapon" %}
- it seems that the gambling dens of Sabarim's underbelly are used by infiltrated Akariths, but the consuls do not want to make waves there {% xfact "akarith_use_sabarith_taverns_as_bases_and_consuls_know_it" %}
- you have learned that your cousin {{character_properties.cynthia.official_name}}, a journalist, was part of Loyd Georges' close circle  {% xfact "cynthia_and_obsidian_are_cousins" as author %}

