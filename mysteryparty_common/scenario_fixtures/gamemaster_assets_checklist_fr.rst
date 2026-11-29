Checklist des Objets du Jeu
================================

{% set minor_items = namespace(found=false) %}{% for _section, section_item_structs in murder_party_items %}{% for section_item_struct in section_item_structs if not section_item_struct.item_is_important %}{% set minor_items.found = true %}{% endfor %}{% endfor %}
{% if minor_items.found %}
*Les objets non cruciaux pour le scénario sont marqués en italique.*
{% endif %}

{% for section, section_item_structs in murder_party_items %}

{{section|dangerous_render}}

{% for section_item_struct in section_item_structs %}
- {% if not section_item_struct.item_is_important %}*{% endif%}{{section_item_struct.item_label|dangerous_render|trim}}{% if not section_item_struct.item_is_important %}*{% endif%}
{% endfor %}

{% endfor %}
