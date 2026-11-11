"""Formulaires, service de restauration et templates, dans un vrai Home Assistant."""
from datetime import timedelta

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

DOMAIN = "silencescooter"
IMEI = "490154203237518"


async def test_multi_device_without_imei_asks_for_it_then_loads(bench, allowed_errors):
    allowed_errors.append("Multi-device mode requires IMEI")
    entry = await bench.setup({"multi_device": True}, expect_loaded=False)
    await bench.settle()

    flows = [f for f in bench.hass.config_entries.flow.async_progress() if f["handler"] == DOMAIN]
    assert len(flows) == 1 and flows[0]["step_id"] == "reauth_confirm"

    result = await bench.hass.config_entries.flow.async_configure(flows[0]["flow_id"], {"imei": IMEI})
    await bench.settle()
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reauth_successful"
    assert entry.data["imei"] == IMEI
    assert entry.state is ConfigEntryState.LOADED
    assert bench.hass.states.get("number.scooter_7518_odo_debut") is not None


async def options(bench, entry, user_input):
    flow = await bench.hass.config_entries.options.async_init(entry.entry_id)
    assert flow["type"] is FlowResultType.FORM
    result = await bench.hass.config_entries.options.async_configure(flow["flow_id"], user_input)
    await bench.settle()
    return flow, result


async def test_options_keep_or_clear_the_optional_sensors(bench):
    bench.hass.states.async_set("sensor.tarif", "0.25")
    bench.hass.states.async_set("sensor.meteo", "12")
    both = {"tariff_sensor": "sensor.tarif", "outdoor_temp_source": "external",
            "outdoor_temp_entity": "sensor.meteo"}
    entry = await bench.setup(dict(both))

    # le formulaire propose les valeurs actuelles, sans les imposer
    flow, result = await options(bench, entry, dict(both))
    suggested = {str(key): key.description for key in flow["data_schema"].schema}
    assert suggested["tariff_sensor"] == {"suggested_value": "sensor.tarif"}
    assert suggested["outdoor_temp_entity"] == {"suggested_value": "sensor.meteo"}
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert {k: entry.data[k] for k in both} == both

    # source externe sans capteur : refusé, rien n'est modifié
    _, result = await options(bench, entry, {"tariff_sensor": "sensor.tarif", "outdoor_temp_source": "external"})
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"outdoor_temp_entity": "temp_entity_required"}
    assert entry.data["outdoor_temp_entity"] == "sensor.meteo"

    # champs vidés : les deux capteurs sont retirés
    _, result = await options(bench, entry, {"outdoor_temp_source": "scooter"})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert "tariff_sensor" not in entry.data
    assert "outdoor_temp_entity" not in entry.data
    assert entry.state is ConfigEntryState.LOADED


METERS = [f"sensor.scooter_energy_charged_{cycle}" for cycle in ("daily", "weekly", "monthly", "yearly")]


async def test_restore_energy_costs_only_touches_the_periods_given(bench, allowed_errors):
    allowed_errors.append("No sensors were updated")
    await bench.setup()
    bench.raw(charged_energy=1200)
    await bench.settle()
    before = {meter: bench.state(meter) for meter in METERS}

    await bench.hass.services.async_call(DOMAIN, "restore_energy_costs", {}, blocking=True)
    assert {meter: bench.state(meter) for meter in METERS} == before

    await bench.hass.services.async_call(DOMAIN, "restore_energy_costs", {"daily": 0.5}, blocking=True)
    # 0,50 € au tarif par défaut (0,215 €/kWh), rendement chargeur 90 %
    assert float(bench.state(METERS[0])) == pytest.approx(0.5 * 0.9 / 0.215, abs=0.001)
    assert {meter: bench.state(meter) for meter in METERS[1:]} == {m: before[m] for m in METERS[1:]}


async def test_history_start_has_no_timezone_shift(bench):
    await bench.hass.config.async_set_time_zone("Europe/Paris")
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    end = dt_util.now() - timedelta(minutes=10)
    await bench.hass.services.async_call(
        "datetime", "set_value",
        {"entity_id": "datetime.scooter_end_time", "datetime": end.isoformat()}, blocking=True)
    await bench.settle()
    assert bench.state("sensor.scooter_history_start").startswith("10")
    assert bench.state("sensor.scooter_history_start").endswith("min ago")


@pytest.mark.parametrize(("capacity", "expected"), [("4.76", 0.95), ("unknown", 0.8), ("0", 0.8)])
async def test_battery_per_km_uses_the_measured_capacity(bench, capacity, expected):
    """Mode par défaut (sans distance suivie) : 450 kWh nets sur 10 000 km."""
    await async_setup_component(bench.hass, "homeassistant", {})
    await bench.setup()
    bench.raw(odo=10000, discharged_energy=500, regenerated_energy=50)
    await bench.settle()
    bench.hass.states.async_set("sensor.scooter_battery_capacity", capacity)
    await bench.hass.services.async_call(
        "homeassistant", "update_entity", {"entity_id": "sensor.scooter_battery_per_km"}, blocking=True)
    assert float(bench.state("sensor.scooter_battery_per_km")) == expected
