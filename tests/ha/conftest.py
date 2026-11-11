"""Banc de test : l'intégration chargée dans un vrai Home Assistant.

Lancement : voir tests/ha/README.md.
"""
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import pytest

if sys.platform == "win32":
    # Sous Windows la boucle asyncio ouvre une paire de sockets locale, que
    # le plugin interdit par défaut.
    import pytest_socket
    pytest_socket.disable_socket = lambda *args, **kwargs: None

import custom_components  # noqa: E402  (paquet de test du plugin)
from homeassistant.util import dt as dt_util  # noqa: E402
from pytest_homeassistant_custom_component.common import (  # noqa: E402
    MockConfigEntry,
    async_fire_time_changed,
)

# Le chargeur de Home Assistant cherche les intégrations dans ce paquet.
# SILENCE_COMPONENTS permet de viser une autre version du code (pour vérifier
# qu'un test échoue bien sur l'ancien).
custom_components.__path__ = [
    os.environ.get("SILENCE_COMPONENTS")
    or str(Path(__file__).resolve().parents[2] / "custom_components")
]

DOMAIN = "silencescooter"
RAW = "sensor.silence_scooter_"


@pytest.fixture(autouse=True)
def _custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def allowed_errors():
    """Fragments de messages ERROR attendus par le test."""
    return []


@pytest.fixture(autouse=True)
def _no_silent_error(caplog, allowed_errors):
    """Le moteur attrape ses exceptions : une ERROR journalisée fait échouer le test."""
    yield
    errors = [
        r.getMessage() for r in caplog.records
        if r.levelno >= logging.ERROR and r.name.startswith(f"custom_components.{DOMAIN}")
        and not any(frag in r.getMessage() for frag in allowed_errors)
    ]
    assert not errors, errors


class Bench:
    """Rejoue la télémétrie du serveur et fait avancer l'horloge."""

    def __init__(self, hass, freezer, trips, history_ok):
        self.hass = hass
        self.freezer = freezer
        self.trips = trips            # trajets passés à history.sh
        self.history_ok = history_ok  # [bool] : résultat simulé de history.sh
        # Le moteur ignore les arrêts dans les 10 s qui suivent son import
        freezer.move_to(dt_util.utcnow() + timedelta(hours=1))

    async def setup(self, data=None, expect_loaded=True):
        entry = MockConfigEntry(domain=DOMAIN, data=data or {}, title="Silence Scooter")
        entry.add_to_hass(self.hass)
        ok = await self.hass.config_entries.async_setup(entry.entry_id)
        await self.hass.async_block_till_done()
        assert ok is expect_loaded
        return entry

    async def settle(self):
        # Plusieurs passes : le moteur enchaîne tâches et écritures de fichier
        for _ in range(4):
            await self.hass.async_block_till_done(wait_background_tasks=True)

    def raw(self, **values):
        """Écrit des capteurs bruts dans l'ordre donné, sans attendre."""
        for key, value in values.items():
            self.hass.states.async_set(RAW + key, str(value))

    async def frame(self, age=0, **values):
        """Un relevé, dans l'ordre de publication du serveur : heure de mesure,
        heure de réception, puis les valeurs. `age` : retard de livraison (s)."""
        now = dt_util.now()
        self.raw(record_time=(now - timedelta(seconds=age)).isoformat(), last_update=now.isoformat())
        self.raw(**values)
        await self.settle()

    async def advance(self, seconds):
        self.freezer.tick(timedelta(seconds=seconds))
        async_fire_time_changed(self.hass)
        await self.settle()

    async def ride(self, seconds, step=15, **values):
        """Relevés identiques toutes les `step` secondes pendant `seconds`."""
        for _ in range(int(seconds // step)):
            await self.advance(step)
            await self.frame(**values)

    async def set_number(self, name, value):
        await self.hass.services.async_call(
            "number", "set_value", {"entity_id": f"number.scooter_{name}", "value": value}, blocking=True)

    def num(self, name):
        return float(self.hass.states.get(f"number.scooter_{name}").state)

    def state(self, entity_id):
        return self.hass.states.get(entity_id).state

    def trip_active(self):
        return self.state("datetime.scooter_end_time").startswith("1970")


@pytest.fixture
async def bench(hass, mqtt_mock, freezer, tmp_path):
    trips, history_ok = [], [True]

    async def fake_update_history(hass, **kwargs):
        trips.append(kwargs)
        return history_ok[0]

    with (
        patch(f"custom_components.{DOMAIN}._migrate_persistent_data"),
        patch(f"custom_components.{DOMAIN}.helpers.LOG_FILE", tmp_path / "silence_logs.log"),
        patch(f"custom_components.{DOMAIN}.automations.update_history", fake_update_history),
    ):
        yield Bench(hass, freezer, trips, history_ok)


@pytest.fixture
def event_log(tmp_path):
    """Lignes écrites dans silence_logs.log."""
    def read():
        path = tmp_path / "silence_logs.log"
        return path.read_text(encoding="utf-8") if path.exists() else ""
    return read
