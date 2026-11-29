{% set player = descent_rpg.players[current_player_id] %}
Chrysalis: Descent - {{ player.name }}
##########################################################


Stats
=====================

.. list-table::
   :widths: 10 10 10

   * - Constitution: {{ player.stats.constitution }}
     - Agility: {{ player.stats.agility }}
     - Observation: {{ player.stats.observation }}


Missions
=============

{{ player.missions }}


Skills
===============

{% for entry in player.abilities %}
- {{ entry }}
{% endfor %}



Equipment
============

Common: {{ descent_rpg.common_equipments | join("; ") }}.


Specific:

{% for entry in player.equipments %}
- {{ entry }}
{% endfor %}
