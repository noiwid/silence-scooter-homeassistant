"""Heure de mesure des relevés du scooter (sans dépendance à Home Assistant, donc testable)."""
from datetime import datetime, timedelta


def usable_record_time(
    state: str | None,
    now: datetime,
    max_age: timedelta,
    not_before: datetime | None = None,
) -> datetime | None:
    """Heure de MESURE du dernier relevé si elle est exploitable, sinon None.

    `state` est l'état de sensor.silence_scooter_record_time (ISO avec fuseau),
    publié par le serveur. Le module livre parfois des relevés restés en
    attente pendant des heures : une heure trop vieille (`max_age`), dans le
    futur, ou antérieure au départ du trajet (`not_before`) ne doit pas dater
    un événement du trajet en cours.
    """
    if not state or state in ("unknown", "unavailable"):
        return None
    try:
        record_dt = datetime.fromisoformat(state)
    except (ValueError, TypeError):
        return None
    if record_dt.tzinfo is None:
        return None
    if record_dt > now + timedelta(minutes=1) or record_dt < now - max_age:
        return None
    if not_before is not None and record_dt < not_before:
        return None
    return record_dt


def odo_start_is_stale(odo_debut: float, new_odo: float, elapsed_s: float | None) -> bool:
    """Vrai si l'odomètre noté au départ du trajet était une vieille valeur.

    Un relevé qui dépasse le départ noté de plus que ce qu'on peut rouler
    depuis l'heure de départ (100 km/h soutenus + 2 km de marge) prouve que
    ces km datent d'avant le trajet (trajets non suivis, serveur en panne).
    `elapsed_s` est None quand l'heure de départ est illisible : on ne touche
    alors à rien.
    """
    if odo_debut <= 0 or elapsed_s is None or elapsed_s < 0:
        return False
    return new_odo - odo_debut > elapsed_s / 3600.0 * 100.0 + 2.0
