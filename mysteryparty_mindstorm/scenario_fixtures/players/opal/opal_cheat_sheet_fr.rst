{{ current_player_id.upper() }}
##################################

<{ title_main_missions }/>
=============================================================

<{ opal_main_objectives }/>


{% if standalone %}
<{ title_major_recent_facts }/>
=========================================================

- il y a dix ans, Lydia, une connaissance de longue date, vous a présenté Khaal, votre fils alors âgé de 2 ans ; vous avez fini par fonder une famille avec eux  {% xfact 'lydia_presented_2_years_old_khaal_to_opal' %}
- vous avez ensuite développé un réseau de tavernes en Lordanie, en gardant quelques à-côtés discrets dans leurs arrière-salles (mais rien de passible de la prison)  {% xfact 'opal_develops_lordanian_taverns' as author %}
- depuis 2 ans, vous avez lancé une opération massive de transformation de vos tavernes en établissements haut de gamme, confiée à la société de construction {% symbol "LordaBild" for "opal_construction_contractor" %}  {% xfact 'opal_transform_taverns_into_classy_restaurants' as author %}
- vos forces déclinent anormalement depuis 1 an  {% xfact 'opal_has_become_ill_for_1_year' as author %}
- il y a 6 mois, vous avez déménagé près d'Alifir, tandis que Lydia se lançait dans la course au consulat d'Alifir {% xfact 'opal_lydia_moved_to_alifir_villa_6_months_ago' as author %} {% xfact 'lydia_runs_for_alifir_consul_election' %}

- dès le début des enchères, vous avez reçu des lettres de menaces {% xfact 'opal_receives_akarith_threat_letters' as author %}
- vos contacts ont identifié que les deux tentatives (échouées) de cambriolage du manoir de Loyd Georges étaient respectivement l'oeuvre de Peridot puis de Spinel  {% xfact 'peridot_robs_lg_manor_fail' %} {% xfact 'spinel_robs_lg_manor_fail' %}

- vous avez obtenu d'aménager dans le manoir de Loyd Georges avec femme et enfant pour la durée des enchères, il y a deux semaines {% xfact "opal_lydia_temporarily_moved_to_lg_manor_2_weeks_ago" as author %}

- vous savez que l'enchérisseur {{character_properties.spinel.official_name}} est en fait un agent masslave, qui a usurpé l'identité d'un vrai citoyen de son pays  {% xfact 'spinel_is_undercover' %}

- un internaute de pseudo "Garnet" a tenté, sans succès, d'embaucher un pickpocket pour spolier Loyd Georges  {% xfact 'garnet_attempts_lg_pickpocketing' %}
{% endif %}

- l'avant-veille, le laboratoire biochimique d'Alifir vous a appris que vos antihistaminiques contenaient des molécules "myotoxiques", qui détruisent les muscles ; et vous avez découvert que plusieurs collectionneurs d'antiquités akarites étaient morts prématurément ou avaient été assassinés, sans doute par une confrérie de fanatiques {% xfact 'opal_and_others_were_targeted_by_sect' as author %}
- Lydia et Khaal étaient partis pour une {% symbol "thalassothérapie dans les monts brumeux (près de la frontière Est de Sabarim)" for "khaal_isildis_location" %}, avec une cousine de votre femme

- la veille :

  - vers {% symbol "12h30" for "noon_opal_lydia_call_time" %}, Lydia vous a appelé pour vous annoncer qu'elle participerait finalement à la soirée de Loyd Georges, pour y "vendre un de ses vieux terrains"
  - vous êtes sorti en cab' à {% symbol "14h45" for "afternoon_opal_departure_time" %}, méconnaissable (moustache postiche, binocles factices), pour flâner dans le centre de Salima puis au café-théâtre "Aux Lucioles Salimiennes"
  - rentré en taxi vers {% symbol "21h30" for "evening_opal_return_time" %}, vous vous êtes endormi avec un comprimé de somnifère {% xfact "opal_alibi_is_average" as author %}


<{ title_last_minute_information }/>
=========================================================

{% if standalone %}
- vous avez toujours de bons liens avec votre ami "Le Docker" des services secrets sabarites  {% xfact "opal_has_friend_in_sabarith_spies_called_the_docker" as author %}
{% endif %}

- vous avez sur vous une liste des poisons les plus violents  {% xfact 'opal_researches_poisons' as author %} {% xitem 'deadliest_poisons_memo_for_opal' is provided %}

- les "purificateurs", secte vengeresse akarite, seraient bien implantés en Sabarim, et les services secrets masslaves seraient au courant mais cacheraient leurs informations par peur des retours de bâton  {% xfact 'misc_akarith_assassins_den_in_alifir_ignored_by_masslavians' %}

- un concile religieux, au contenu secret, vient de débuter en Akarie  {% xfact 'misc_akarith_council_begins' %}

- vous avez toujours votre tatouage des "Loups Rouges" sur la main  {% xfact 'opal_has_red_fir_tattoo' as author %}

- vous avez décidé de vendre votre plate-forme maritime "Hydrolande" au plus offrant ; étrangement, le pays de {% symbol "Balberith" for "waden_blackmailer_lady_country" %}, bien qu'à la traîne technologiquement, y a envoyé un navire-sondeur récemment pour inspecter ses hauts fonds  {% xfact "opal_owns_hydroland" as author %} {% xitem "hydroland_sale_poster" is needed %} {% xfact "balberith_has_poor_atom_analysis_technology" %}


{% if standalone %}
<{ title_past_infractions }/>
================================

Voici les actions dont vous vous êtes rendu coupable par le passé, et durant ces premières semaines en Sabarim :

- pillage d'un sanctuaire yodique à la barbe de Loyd Georges, il y a plus d'une décennie {% xfact 'opal_stole_lg_keroskian_artefacts' as author %}
- vol des cierges d'or dans les propres appartements de feu la duchesse de Dorie, mère du duc actuel (gang "les loups rouges") {% xfact 'opal_was_in_red_wolves_gang' as author %}
- vol du "collier de la reine", qui appartenait à Mme la Lord-maire d’Ouram (gang "les loups rouges") {% xfact 'opal_was_in_red_wolves_gang' as author %}
- chantage auprès du premier ministre Héliossar, pour récupérer les ferrets impériaux (gang "la main dorée") {% xfact 'opal_worked_with_golden_hand_gang' as author %}
- mort de l'agent lordanien Emerald (en lui faisant boire votre verre, qu'il avait empoisonné) à l’ambassade akarite en Dorie {% xfact 'opal_killed_emerald_agent' as author %}
- utilisation frauduleuse du compte réseau de l'agent Emerald (vol des identifiants dans son portefeuille), compte désormais détruit {% xfact 'opal_accesses_emerald_agent_web_account' as author %}  {% xfact 'emerald_account_is_now_destroyed' %}
- escroquerie (victoire frauduleuse au jeu d'échecs contre Loyd Georges) {% xfact 'opal_cheats_at_chess_against_lg' as author %}
{% endif %}



