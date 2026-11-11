"""Definitions for the Silence Scooter integration."""
WRITABLE_SENSORS = {
    "scooter_last_trip_distance": {
        "name": "Distance du dernier trajet",
        "unit_of_measurement": "km",
        "icon": "mdi:map-marker-distance",
        "state_class": "measurement"
    },
    "scooter_last_trip_duration": {
        "name": "Durée du dernier trajet",
        "unit_of_measurement": "min",
        "icon": "mdi:clock-outline",
        "state_class": "measurement"
    },
    "scooter_last_trip_avg_speed": {
        "name": "Vitesse moyenne du dernier trajet",
        "unit_of_measurement": "km/h",
        "icon": "mdi:speedometer-medium",
        "state_class": "measurement"
    },
    "scooter_last_trip_max_speed": {
        "name": "Vitesse maximale du dernier trajet",
        "unit_of_measurement": "km/h",
        "icon": "mdi:speedometer",
        "state_class": "measurement"
    },
    "scooter_last_trip_battery_consumption": {
        "name": "Batterie consommée du dernier trajet",
        "unit_of_measurement": "%",
        "icon": "mdi:battery-clock",
        "state_class": "measurement"
    },
    "scooter_battery_display": {
        "name": "Niveau de batterie",
        "unit_of_measurement": "%",
        "device_class": "battery",
        "state_class": "measurement",
        "icon": "mdi:battery"
    },
    "scooter_odo_display": {
        "name": "Odomètre",
        "unit_of_measurement": "km",
        "icon": "mdi:counter",
        "state_class": "total_increasing"
    },
    "scooter_battery_percentage_regeneration": {
        "name": "Pourcentage énergie régénérée",
        "unit_of_measurement": "%",
        "icon": "mdi:battery-charging",
        "state_class": "measurement"
    }
}

INPUT_NUMBERS = {
    "scooter_pause_duration": {
        "name": "Durée totale des pauses",
        "min": 0,
        "max": 1440,
        "step": 0.1,
        "unit_of_measurement": "minutes",
        "internal": True
    },
    "scooter_odo_debut": {
        "name": "Odomètre début de trajet",
        "initial": 0,
        "min": 0,
        "max": 100000,
        "step": 0.1,
        "internal": True
    },
    "scooter_odo_fin": {
        "name": "Odomètre fin de trajet",
        "min": 0,
        "max": 100000,
        "step": 0.1,
        "unit_of_measurement": "km",
        "internal": True
    },
    "scooter_battery_soc_debut": {
        "name": "Batterie SOC début de trajet",
        "initial": 0,
        "min": 0,
        "max": 100,
        "step": 0.1,
        "unit_of_measurement": "%",
        "internal": True
    },
    "scooter_battery_soc_fin": {
        "name": "Batterie SOC fin de trajet",
        "initial": 0,
        "min": 0,
        "max": 100,
        "step": 0.1,
        "unit_of_measurement": "%",
        "internal": True
    },
    "scooter_tracked_distance": {
        "name": "Distance suivie (manuel)",
        "min": 0,
        "max": 100000,
        "step": 0.1,
        "unit_of_measurement": "km",
        "icon": "mdi:map-marker-path",
        "internal": True
    },
    "scooter_tracked_battery_used": {
        "name": "Batterie suivie (manuel)",
        "min": 0,
        # Cumul des % consommés : 10000 aurait été atteint vers 900 trajets et
        # faisait échouer number.set_value (même panne que la base énergie).
        "max": 10000000,
        "step": 0.1,
        "unit_of_measurement": "%",
        "icon": "mdi:battery-arrow-down-outline",
        "internal": True
    },
    "scooter_energy_consumption_base": {
        "name": "Base consommation énergie scooter",
        "min": 0,
        # 2026-09-11 : 1000 kWh était atteint après ~17 000 km (60 Wh/km) et
        # faisait échouer number.set_value dans update_trip_statistics à
        # chaque fin de trajet. Même plafond que tracked_distance.
        "max": 100000,
        "step": 0.001,
        "unit_of_measurement": "kWh",
        "initial": 0,
        "internal": True
    },
    # Capacité réelle de la batterie : sommes glissantes (oubli exponentiel,
    # voir update_trip_statistics) de l'énergie sortie et des % consommés sur
    # les derniers trajets. Leur rapport donne les kWh pour 100 % de charge.
    "scooter_capacity_energy_sum": {
        "name": "Capacité batterie - énergie cumulée",
        "min": 0,
        "max": 1000,
        "step": 0.001,
        "unit_of_measurement": "kWh",
        "initial": 0,
        "internal": True
    },
    "scooter_capacity_soc_sum": {
        "name": "Capacité batterie - % cumulés",
        "min": 0,
        "max": 10000,
        "step": 0.1,
        "unit_of_measurement": "%",
        "initial": 0,
        "internal": True
    },
}

INPUT_BOOLEANS = {
    "stop_trip_now": {
        "name": "Arrêter le trajet maintenant",
        "icon": "mdi:stop-circle"
    }
}

INPUT_DATETIMES = {
    "scooter_start_time": {
        "name": "Heure de départ dernier trajet",
        "has_date": True,
        "has_time": True,
        "internal": True
    },
    "scooter_end_time": {
        "name": "Heure de fin du dernier trajet",
        "has_date": True,
        "has_time": True,
        "internal": True
    },
    "scooter_last_moving_time": {
        "name": "Dernier instant en mouvement",
        "has_date": True,
        "has_time": True,
        "internal": True
    },
    "scooter_pause_start": {
        "name": "Début de la pause",
        "has_date": True,
        "has_time": True,
        "internal": True
    }
}

TRIGGER_SENSORS = {
    "scooter_start_time_iso": {
        "name": "Heure de départ ISO",
        "triggers": [
            {"platform": "state", "entity_id": "datetime.scooter_start_time"},
            {"platform": "time_pattern", "minutes": "/1"}
        ],
        "value_template": """
            {% if states('datetime.scooter_start_time') not in ['unknown', 'unavailable'] %}
                {% set dt = as_datetime(states('datetime.scooter_start_time')) %}
                {{ dt.strftime('%Y-%m-%dT%H:%M:%S') if dt else '' }}
            {% else %}
                {{ '' }}
            {% endif %}
        """
    },
    "scooter_history_start": {
        "name": "History Start",
        "triggers": [
            {
                "platform": "time_pattern",
                "minutes": "/1"
            },
            {
                "platform": "state",
                "entity_id": "datetime.scooter_end_time"
            }
        ],
        "value_template": """
            {% set trip_status = states('sensor.scooter_trip_status') %}
            {% if trip_status == 'on' %}
                En cours
            {% elif states('datetime.scooter_end_time') not in ['unknown', 'unavailable'] %}
                {% set end_time = states('datetime.scooter_end_time') | as_datetime %}
                {% if end_time and end_time.year > 1971 %}
                    {% set now_time = now() %}
                    {% set diff = now_time - end_time %}
                    {% set hours = (diff.total_seconds() / 3600) | float %}
                    {% if hours < 0 or hours > 8760 %}
                        --
                    {% elif hours < 1 %}
                        {{ (diff.total_seconds() / 60) | round(0) }} min ago
                    {% else %}
                        {{ hours | round(0, 'ceil') }} hours ago
                    {% endif %}
                {% else %}
                    --
                {% endif %}
            {% else %}
                --
            {% endif %}
        """
    },
    "scooter_trip_status": {
        "name": "État du trajet",
        "triggers": [
            {
                "platform": "state",
                "entity_id": "sensor.silence_scooter_status"
            },
            {
                "platform": "state",
                "entity_id": "sensor.silence_scooter_last_update"
            }
        ],
        "value_template": """
            {% set status_raw = states('sensor.silence_scooter_status') %}
            {% set last_update_str = states('sensor.silence_scooter_last_update') %}
            
            {% if status_raw not in ['unknown', 'unavailable'] and last_update_str not in ['unknown', 'unavailable'] %}
                {% set status = status_raw | float(default=None) %}
                {% set last_update = as_timestamp(last_update_str) %}
                {% set now_ts = as_timestamp(now()) %}
                {% if status is not none and status in [3.0, 4.0] and last_update and (now_ts - last_update) < 300 %}
                    on
                {% else %}
                    off
                {% endif %}
            {% else %}
                off
            {% endif %}
        """
    },
    "scooter_is_moving": {
        "name": "En mouvement",
        # Mêmes déclencheurs que scooter_trip_status : simple template, il
        # n'était réévalué qu'au poll (30 s) et le départ était vu trop tard,
        # odomètre et batterie de départ déjà entamés.
        "triggers": [
            {"platform": "state", "entity_id": "sensor.silence_scooter_status"},
            {"platform": "state", "entity_id": "sensor.silence_scooter_last_update"},
            {"platform": "time_pattern", "minutes": "/1"}
        ],
        "value_template": """
            {% set status_raw = states('sensor.silence_scooter_status') %}
            {% set status = status_raw | float(default=None) %}
            {% set last_update_str = states('sensor.silence_scooter_last_update') %}
            {% if last_update_str not in ['unknown', 'unavailable', None] %}
                {% set last_update = as_timestamp(last_update_str) %}
                {% set now_ts = as_timestamp(now()) %}
                {% if status is not none and status in [3.0, 4.0] and (now_ts - last_update) < 300 %}
                    on
                {% else %}
                    off
                {% endif %}
            {% else %}
                off
            {% endif %}
        """
    },
    "scooter_active_trip_duration": {
        "name": "Durée du trajet en cours",
        "unit_of_measurement": "minutes",
        "triggers": [
            {
                "platform": "time_pattern",
                "minutes": "/1"
            }
        ],
        "value_template": """
            {% set end_time_state = states('datetime.scooter_end_time') %}
            {% set start_time_state = states('datetime.scooter_start_time') %}
            {% set status = states('sensor.scooter_trip_status') %}

            {% if start_time_state not in ['unknown', 'unavailable'] %}
                {% set start_time = start_time_state | as_datetime %}
                {% if start_time and start_time.year > 1971 %}
                    {% if status == 'on' %}
                        {% set dur = ((now() - start_time).total_seconds() / 60) | round(0) %}
                        {{ dur if dur >= 0 and dur < 1440 else 0 }}
                    {% elif end_time_state not in ['unknown', 'unavailable'] %}
                        {% set end_time = end_time_state | as_datetime %}
                        {% if end_time and end_time.year > 1971 %}
                            {% set dur = ((end_time - start_time).total_seconds() / 60) | round(0) %}
                            {{ dur if dur >= 0 and dur < 1440 else 0 }}
                        {% else %}
                            0
                        {% endif %}
                    {% else %}
                        0
                    {% endif %}
                {% else %}
                    0
                {% endif %}
            {% else %}
                0
            {% endif %}
        """
    },
    "scooter_energy_consumption": {
        "name": "Consommation d'énergie",
        "unit_of_measurement": "kWh",
        "device_class": "energy",
        "state_class": "total_increasing",
        "triggers": [
            {
                "platform": "state",
                "entity_id": [
                    "sensor.silence_scooter_discharged_energy",
                    "sensor.silence_scooter_regenerated_energy"
                ]
            }
        ],
        "value_template": """
            {% set discharged_state = states('sensor.silence_scooter_discharged_energy') %}
            {% set regenerated_state = states('sensor.silence_scooter_regenerated_energy') %}
            {% set base_state = states('number.scooter_energy_consumption_base') %}
            {% set current_state = states('sensor.scooter_energy_consumption') %}

            {# Hardened fallback computation: negative values (sensor glitches
               seen on 2026-04-18 -> -866.918 kWh) must never flow out of this
               template because they would poison every downstream utility
               meter and cost sensor. #}
            {% set base_val = base_state | float(-1) if base_state not in ['unknown', 'unavailable'] else -1 %}
            {% set initial_value = base_val if base_val >= 0 else 0 %}
            {% set current_val = current_state | float(-1) if current_state not in ['unknown', 'unavailable'] else -1 %}
            {% set safe_current = current_val if current_val >= 0 else initial_value %}

            {% if discharged_state not in ['unknown', 'unavailable'] and regenerated_state not in ['unknown', 'unavailable'] %}
                {% set discharged = discharged_state | float(-1) %}
                {% set regenerated = regenerated_state | float(-1) %}
                {% set max_variation = 5.6 %}

                {% if discharged > 0 and regenerated >= 0 %}
                    {% set new_value = discharged - regenerated %}
                    {% set current_value = safe_current %}
                    {% if new_value < 0 %}
                        {{ current_value }}
                    {% elif base_val == 0 and new_value > current_value %}
                        {# Base jamais initialisée (installation neuve) : on
                           prend le premier relevé tel quel. Base ILLISIBLE
                           (base_val = -1, entité pas encore chargée) : le
                           plafond reste en place. #}
                        {{ new_value | round(3) }}
                    {% elif initial_value > current_value %}
                        {# Le moteur a écrit une base en avance sur le capteur
                           (rattrapage après un trajet entier de retard, voir
                           update_trip_statistics) : on repart de la base. #}
                        {% if new_value >= initial_value and (new_value - initial_value) <= max_variation %}
                            {{ new_value | round(3) }}
                        {% else %}
                            {{ initial_value }}
                        {% endif %}
                    {# Sinon la hausse est plafonnée dans tous les cas : le
                       premier relevé après un trajet ou un redémarrage passait
                       sans plafond, et un pic du compteur brut figeait le
                       capteur trop haut. Une baisse (valeurs MQTT périmées
                       rejouées) garde la valeur courante. #}
                    {% elif new_value > current_value and (new_value - current_value) <= max_variation %}
                        {{ new_value | round(3) }}
                    {% else %}
                        {{ current_value }}
                    {% endif %}
                {% else %}
                    {{ safe_current }}
                {% endif %}
            {% else %}
                {# When MQTT sensors are unavailable, KEEP the last known value instead of returning 0 #}
                {{ safe_current }}
            {% endif %}
        """
    }
}

TEMPLATE_SENSORS = {
    "scooter_status_display": {
        "name": "Status",
        "value_template": """
            {% set status_raw = states('sensor.silence_scooter_status') %}
            {% set status = status_raw | int(default=-1) %}
            
            {% if status == 0 %}
                Éteint
            {% elif status == 2 %}
                Allumage
            {% elif status == 3 %}
                Prêt à conduire
            {% elif status == 4 %}
                En mouvement
            {% elif status == 5 %}
                Sans batterie
            {% elif status == 6 %}
                Batterie en charge
            {% else %}
                Inconnu
            {% endif %}
        """,
        "icon_template": """
            {% set status_raw = states('sensor.silence_scooter_status') %}
            {% set status = status_raw | int(default=-1) %}
            {% if status == 0 %}
                mdi:power-off
            {% elif status == 2 %}
                mdi:engine
            {% elif status == 3 %}
                mdi:car
            {% elif status == 4 %}
                mdi:car-connected
            {% elif status == 5 %}
                mdi:battery-remove
            {% elif status == 6 %}
                mdi:power-plug-battery
            {% else %}
                mdi:alert-circle-outline
            {% endif %}
        """
    },
    "scooter_estimated_range": {
        "name": "Autonomie estimée",
        "unit_of_measurement": "km",
        "icon": "mdi:map-marker-distance",
        "value_template": """
            {% set battery_remaining = states('sensor.scooter_battery_display') | float(0) %}
            {% set consumption_per_km = states('sensor.scooter_battery_per_km') | float(0) %}
            {% if consumption_per_km > 0 and battery_remaining > 0 %}
                {{ (battery_remaining / consumption_per_km) | round(1) }}
            {% else %}
                0
            {% endif %}
        """
    },
    "scooter_battery_status": {
        "name": "Battery Status",
        "value_template": """
            {% if is_state('binary_sensor.silence_scooter_battery_in', 'on') %}
                Présente
            {% elif is_state('binary_sensor.silence_scooter_battery_in', 'off') %}
                Absente
            {% else %}
                Inconnu
            {% endif %}
        """,
        "icon_template": """
            {% if is_state('binary_sensor.silence_scooter_battery_in', 'on') %}
                mdi:battery
            {% elif is_state('binary_sensor.silence_scooter_battery_in', 'off') %}
                mdi:battery-off
            {% else %}
                mdi:alert-circle-outline
            {% endif %}
        """
    },
    "scooter_battery_per_km": {
        "name": "Consommation par km",
        "unit_of_measurement": "%/km",
        "state_class": "measurement",
        "icon": "mdi:battery-clock-outline",
        "value_template": """
            {% set odo = states('sensor.silence_scooter_odo') | float(0) %}
            {% set discharged = states('sensor.silence_scooter_discharged_energy') | float(0) %}
            {% set regenerated = states('sensor.silence_scooter_regenerated_energy') | float(0) %}
            {% set capacity = states('sensor.scooter_battery_capacity') | float(0) %}
            {% set battery_capacity = capacity if 3 <= capacity <= 7 else 5.6 %}
            {% set net_consumption = [discharged - regenerated, 0] | max %}
            {% if odo > 0 and net_consumption > 0 %}
                {{ ((net_consumption / battery_capacity * 100) / odo) | round(2) }}
            {% else %}
                0
            {% endif %}
        """
    },
    "scooter_end_time_relative": {
        "name": "Dernier trajet",
        "value_template": """
            {% set end_time = states('datetime.scooter_last_moving_time') %}
            {% if end_time != 'unknown' and end_time != '1970-01-01 00:00:00' %}
                Il y a {{ relative_time(as_datetime(end_time)) }}
            {% else %}
                Pas de trajet récent
            {% endif %}
        """
    }
}

# Coût = énergie entrée dans la batterie à la recharge (compteur « chargée »
# du scooter, qui ne bouge pas en roulant) x tarif / rendement du chargeur.
# L'ancien calcul partait de l'énergie nette consommée en roulant et ignorait
# les pertes de la batterie (~9 %) et du chargeur. "charger_efficiency = 0.90"
# et "sensor.tarif_base_ttc" sont remplacés par la configuration (sensor.py).
ENERGY_COST_SENSORS = {
    "scooter_energy_cost_daily": {
        "name": "Coût quotidien de la recharge",
        "unit_of_measurement": "€",
        "state_class": "measurement",
        "value_template": """
            {% set charged = states('sensor.scooter_energy_charged_daily') | float(0) %}
            {% set price_per_kwh = states('sensor.tarif_base_ttc') | float(0.215) %}
            {% set charger_efficiency = 0.90 %}
            {{ (charged * price_per_kwh / charger_efficiency) | round(2) }}
        """
    },
    "scooter_energy_cost_weekly": {
        "name": "Coût hebdo de la recharge",
        "unit_of_measurement": "€",
        "state_class": "measurement",
        "value_template": """
            {% set charged = states('sensor.scooter_energy_charged_weekly') | float(0) %}
            {% set price_per_kwh = states('sensor.tarif_base_ttc') | float(0.215) %}
            {% set charger_efficiency = 0.90 %}
            {{ (charged * price_per_kwh / charger_efficiency) | round(2) }}
        """
    },
    "scooter_energy_cost_monthly": {
        "name": "Coût mensuel de la recharge",
        "unit_of_measurement": "€",
        "state_class": "measurement",
        "value_template": """
            {% set charged = states('sensor.scooter_energy_charged_monthly') | float(0) %}
            {% set price_per_kwh = states('sensor.tarif_base_ttc') | float(0.215) %}
            {% set charger_efficiency = 0.90 %}
            {{ (charged * price_per_kwh / charger_efficiency) | round(2) }}
        """
    },
    "scooter_energy_cost_yearly": {
        "name": "Coût annuel de la recharge",
        "unit_of_measurement": "€",
        "state_class": "measurement",
        "value_template": """
            {% set charged = states('sensor.scooter_energy_charged_yearly') | float(0) %}
            {% set price_per_kwh = states('sensor.tarif_base_ttc') | float(0.215) %}
            {% set charger_efficiency = 0.90 %}
            {{ (charged * price_per_kwh / charger_efficiency) | round(2) }}
        """
    }
}

BATTERY_HEALTH_SENSORS = {
    "scooter_battery_cell_imbalance": {
        "name": "Batterie - Déséquilibre cellules",
        "unit_of_measurement": "mV",
        "state_class": "measurement",
        "icon": "mdi:battery-alert-variant-outline",
        "value_template": """
            {% set raw = [
                states('sensor.silence_scooter_cell1_voltage'),
                states('sensor.silence_scooter_cell2_voltage'),
                states('sensor.silence_scooter_cell3_voltage'),
                states('sensor.silence_scooter_cell4_voltage'),
                states('sensor.silence_scooter_cell5_voltage'),
                states('sensor.silence_scooter_cell6_voltage'),
                states('sensor.silence_scooter_cell7_voltage'),
                states('sensor.silence_scooter_cell8_voltage'),
                states('sensor.silence_scooter_cell9_voltage'),
                states('sensor.silence_scooter_cell10_voltage'),
                states('sensor.silence_scooter_cell11_voltage'),
                states('sensor.silence_scooter_cell12_voltage'),
                states('sensor.silence_scooter_cell13_voltage'),
                states('sensor.silence_scooter_cell14_voltage')
            ] %}
            {% set valid = raw | reject('in', ['unknown', 'unavailable', 'None', ''])
                               | map('float', default=none)
                               | reject('none')
                               | select('greaterthan', 0)
                               | list %}
            {% if valid | length >= 2 %}
                {{ ((valid | max - valid | min) * 1000) | round(0) }}
            {% else %}
                {{ none }}
            {% endif %}
        """
    },
    "scooter_battery_capacity": {
        "name": "Batterie - Capacité réelle",
        "unit_of_measurement": "kWh",
        "state_class": "measurement",
        "icon": "mdi:battery-heart-variant",
        "value_template": """
            {# Énergie réellement sortie de la batterie pour 100 % de charge,
               moyennée sur les derniers trajets. Remplace l'ancien « SOC
               calculé » : sa table tension -> SOC supposait 100 % à 4,20 V par
               cellule alors que le pack s'arrête à 4,11 V, d'où un écart
               permanent de -12 à -20 % sans rapport avec la santé. #}
            {% set energy = states('number.scooter_capacity_energy_sum') | float(0) %}
            {% set soc = states('number.scooter_capacity_soc_sum') | float(0) %}
            {% if soc >= 30 and energy > 0 %}
                {{ (energy / soc * 100) | round(2) }}
            {% else %}
                {{ none }}
            {% endif %}
        """
    },
    "scooter_battery_health": {
        "name": "Batterie - État de santé",
        "unit_of_measurement": "%",
        "state_class": "measurement",
        "icon": "mdi:heart-pulse",
        "value_template": """
            {# Capacité réelle rapportée à la capacité nominale du pack
               (5,6 kWh = 51,1 V x 109 Ah). #}
            {% set capacity = states('sensor.scooter_battery_capacity') | float(0) %}
            {% set battery_capacity = 5.6 %}
            {% if capacity > 0 %}
                {{ (capacity / battery_capacity * 100) | round(0) }}
            {% else %}
                {{ none }}
            {% endif %}
        """
    },
    "scooter_battery_charge_cycles": {
        "name": "Batterie - Cycles équivalents",
        "unit_of_measurement": "cycles",
        "state_class": "total_increasing",
        "icon": "mdi:battery-sync",
        "value_template": """
            {% set charged_state = states('sensor.silence_scooter_charged_energy') %}
            {% set battery_capacity = 5.6 %}
            {% set current = states('sensor.scooter_battery_charge_cycles') %}
            {% if charged_state not in ['unknown', 'unavailable'] %}
                {% set charged = charged_state | float(0) %}
                {% if charged > 0 %}
                    {{ (charged / battery_capacity) | round(1) }}
                {% else %}
                    {{ current if current not in ['unknown', 'unavailable'] else 0 }}
                {% endif %}
            {% else %}
                {{ current if current not in ['unknown', 'unavailable'] else 0 }}
            {% endif %}
        """
    }
}

USAGE_STATISTICS_SENSORS = {
    "scooter_distance_per_charge": {
        "name": "Utilisation - Distance moy. par cycle",
        "unit_of_measurement": "km",
        "state_class": "measurement",
        "icon": "mdi:map-marker-distance",
        "value_template": """
            {% set odo = states('sensor.silence_scooter_odo') | float(0) %}
            {% set charged = states('sensor.silence_scooter_charged_energy') | float(0) %}
            {% set battery_capacity = 5.6 %}
            {% if charged > 0 and odo > 0 %}
                {{ (odo / (charged / battery_capacity)) | round(1) }}
            {% else %}
                0
            {% endif %}
        """
    },
    "scooter_cost_per_km": {
        "name": "Utilisation - Coût au kilomètre",
        "unit_of_measurement": "€/km",
        "state_class": "measurement",
        "icon": "mdi:currency-eur",
        "value_template": """
            {% set odo = states('sensor.silence_scooter_odo') | float(0) %}
            {% set charged = states('sensor.silence_scooter_charged_energy') | float(0) %}
            {% set price_per_kwh = states('sensor.tarif_base_ttc') | float(0.215) %}
            {% set charger_efficiency = 0.90 %}
            {% if odo > 0 %}
                {{ ((charged * price_per_kwh / charger_efficiency) / odo) | round(3) }}
            {% else %}
                0
            {% endif %}
        """
    },
    "scooter_average_trip_distance": {
        "name": "Utilisation - Distance moyenne par trajet",
        "unit_of_measurement": "km",
        "state_class": "measurement",
        "icon": "mdi:map-marker-path",
        "value_template": """
            {# Moyenne sur TOUT l'historique, calculée par sensor.scooter_trips
               (l'attribut history ne contient que les 10 derniers trajets). #}
            {{ state_attr('sensor.scooter_trips', 'average_distance') | float(0) }}
        """
    }
}

UTILITY_METERS = {
    "scooter_energy_consumption_daily": {
        "source": "sensor.scooter_energy_consumption",
        "cycle": "daily",
        "name": "Scooter Energy Consumption Daily"
    },
    "scooter_energy_consumption_weekly": {
        "source": "sensor.scooter_energy_consumption",
        "cycle": "weekly",
        "name": "Scooter Energy Consumption Weekly"
    },
    "scooter_energy_consumption_monthly": {
        "source": "sensor.scooter_energy_consumption",
        "cycle": "monthly",
        "name": "Scooter Energy Consumption Monthly"
    },
    "scooter_energy_consumption_yearly": {
        "source": "sensor.scooter_energy_consumption",
        "cycle": "yearly",
        "name": "Scooter Energy Consumption Yearly"
    },
    # max_step : le scooter n'émet rien pendant la recharge, plusieurs recharges
    # peuvent arriver d'un seul saut ; au-delà c'est un pic du compteur brut.
    "scooter_energy_charged_daily": {
        "source": "sensor.silence_scooter_charged_energy",
        "cycle": "daily",
        "name": "Scooter Energy Charged Daily",
        "max_step": 50
    },
    "scooter_energy_charged_weekly": {
        "source": "sensor.silence_scooter_charged_energy",
        "cycle": "weekly",
        "name": "Scooter Energy Charged Weekly",
        "max_step": 50
    },
    "scooter_energy_charged_monthly": {
        "source": "sensor.silence_scooter_charged_energy",
        "cycle": "monthly",
        "name": "Scooter Energy Charged Monthly",
        "max_step": 50
    },
    "scooter_energy_charged_yearly": {
        "source": "sensor.silence_scooter_charged_energy",
        "cycle": "yearly",
        "name": "Scooter Energy Charged Yearly",
        "max_step": 50
    }
}