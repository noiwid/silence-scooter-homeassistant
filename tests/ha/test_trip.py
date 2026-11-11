"""Moteur de trajets rejoué dans un vrai Home Assistant."""
import pytest


async def parked_at_18006(bench):
    """État du 11/11/2026 au soir : dernier trajet fini à 18006, puis le
    serveur en panne pendant ~25 km et un redémarrage de HA (odomètre inconnu)."""
    await bench.setup()
    await bench.frame(status=0, odo=18006, battery_soc=60, speed=0)
    await bench.set_number("odo_debut", 18002)
    await bench.set_number("odo_fin", 18006)
    await bench.set_number("tracked_distance", 5064.3)
    await bench.set_number("tracked_battery_used", 6836.8)
    bench.raw(odo="unknown", status="unavailable")
    await bench.advance(6 * 3600)
    assert not bench.trip_active()


async def finish(bench, odo, soc=50):
    """Arrêt : statut 0, relevés garé toutes les 15 s, délai de confirmation."""
    await bench.frame(status=0, odo=odo, battery_soc=soc, speed=0)
    await bench.ride(150, status=0, odo=odo, battery_soc=soc, speed=0)
    assert not bench.trip_active()


async def cruise(bench, odo, km, soc=76):
    """Roule `km` km à 40 km/h depuis `odo`, un relevé toutes les 15 s."""
    for i in range(1, km + 1):
        await bench.ride(90, status=4, odo=odo + i, battery_soc=soc, speed=40)


@pytest.mark.parametrize("order", ["odo_after_status", "odo_before_status", "same_burst"])
async def test_km_ridden_while_untracked_are_not_counted_in_the_next_trip(bench, event_log, order):
    await parked_at_18006(bench)

    if order == "odo_after_status":
        await bench.frame(status=4, battery_soc=58, speed=20)
        assert bench.trip_active()
        assert bench.num("odo_debut") == 18006  # repli sur l'ancienne valeur
        await bench.advance(3)
        bench.raw(odo=18031)
        await bench.settle()
    elif order == "odo_before_status":
        await bench.frame(odo=18031, battery_soc=58, speed=20)
        await bench.frame(status=4)
    else:
        await bench.frame(status=4, speed=20, battery_soc=58, odo=18031)

    assert bench.trip_active()
    assert bench.num("odo_debut") == 18031
    assert bench.num("tracked_distance") == pytest.approx(5064.3 + 25)
    assert "Untracked distance recovered: 25km" in event_log()

    await bench.ride(600, status=4, odo=18033, battery_soc=55, speed=30)
    await bench.ride(300, status=4, odo=18035, battery_soc=52, speed=30)
    await finish(bench, 18035)

    assert len(bench.trips) == 1
    assert float(bench.trips[0]["distance"]) == 4
    assert bench.num("tracked_distance") == pytest.approx(5064.3 + 25 + 4)


async def test_normal_trip_is_recorded(bench):
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(600)
    await bench.frame(status=3, odo=18040, battery_soc=80, speed=0)
    assert bench.trip_active()
    await bench.ride(300, status=4, odo=18042, battery_soc=78, speed=35)
    await bench.ride(300, status=4, odo=18045, battery_soc=75, speed=35)
    # feu rouge : le trajet continue
    await bench.ride(45, status=3, odo=18045, battery_soc=75, speed=0)
    await bench.ride(300, status=4, odo=18047, battery_soc=73, speed=35)
    assert bench.num("odo_debut") == 18040
    await finish(bench, 18047, soc=73)

    assert len(bench.trips) == 1
    trip = bench.trips[0]
    assert float(trip["distance"]) == 7
    assert 14 <= float(trip["duration"]) <= 17
    assert float(trip["battery"]) == 7
    assert float(trip["max_speed"]) == 35
    assert bench.num("odo_fin") == 18047


async def test_offline_riding_is_not_mistaken_for_a_stale_start(bench):
    """Trou de près de 5 min en roulant puis l'odomètre saute de 4 km : c'est du roulage."""
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(600)
    await bench.frame(status=4, odo=18040, battery_soc=80, speed=30)
    await bench.advance(280)
    await bench.frame(status=4, odo=18044, battery_soc=76, speed=30)
    assert bench.num("odo_debut") == 18040
    await bench.ride(120, status=4, odo=18045, battery_soc=75, speed=30)
    await finish(bench, 18045)
    assert float(bench.trips[0]["distance"]) == 5


@pytest.mark.parametrize("delay", [480, 1500])
async def test_backlog_delivered_in_a_burst_keeps_its_km(bench, delay):
    """Le module livre d'un coup des relevés restés en attente : les km
    roulés entre le premier et le dernier appartiennent au trajet.
    480 s : l'heure de mesure date le départ ; 1500 s : trop vieille pour ça."""
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(3600)
    await bench.frame(age=delay, status=4, odo=18040, battery_soc=80, speed=30)
    assert bench.trip_active()
    await bench.advance(2)
    await bench.frame(age=delay - 240, status=4, odo=18043, battery_soc=77, speed=30)
    await bench.advance(2)
    await bench.frame(age=delay - 470, status=4, odo=18046, battery_soc=74, speed=30)
    assert bench.num("odo_debut") == 18040
    await cruise(bench, 18046, 4)
    await finish(bench, 18050)
    assert bench.num("odo_debut") == 18040
    assert float(bench.trips[0]["distance"]) == 10


@pytest.mark.parametrize("temperature", ["None", "", "unknown", "abc"])
async def test_unreadable_temperature_does_not_drop_the_trip(bench, temperature):
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(600)
    bench.raw(ambient_temperature=temperature)
    await bench.frame(status=4, odo=18040, battery_soc=80, speed=30)
    await cruise(bench, 18040, 4)
    await finish(bench, 18044)
    assert len(bench.trips) == 1
    assert float(bench.trips[0]["distance"]) == 4


async def test_km_of_a_trip_that_is_not_recorded_are_recovered(bench, event_log, allowed_errors):
    allowed_errors.append("Failed to update history")
    await bench.setup()
    await bench.set_number("tracked_distance", 1000)
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(600)
    await bench.frame(status=4, odo=18040, battery_soc=80, speed=30)
    await cruise(bench, 18040, 4)
    bench.history_ok[0] = False
    await finish(bench, 18044)
    assert bench.num("tracked_distance") == 1000  # trajet non compté
    assert bench.num("odo_fin") == 18040          # ses km restent à récupérer

    bench.history_ok[0] = True
    await bench.advance(1800)
    await bench.frame(status=4, odo=18044, battery_soc=76, speed=30)
    assert bench.num("odo_debut") == 18044
    assert bench.num("tracked_distance") == pytest.approx(1004)
    assert "Untracked distance recovered: 4km" in event_log()


async def test_fresh_status_0_during_signal_loss_closes_the_trip(bench, event_log):
    """9feb2dd : statut illisible (perte de signal) puis statut 0 mesuré à l'instant."""
    await bench.setup()
    await bench.frame(status=0, odo=18040, battery_soc=80, speed=0)
    await bench.advance(600)
    await bench.frame(status=4, odo=18040, battery_soc=80, speed=30)
    await cruise(bench, 18040, 4)
    bench.raw(status="unavailable")
    await bench.settle()
    await bench.advance(130)
    assert bench.trip_active()  # tolérance « perte de signal » : 15 min
    await bench.frame(status=0, odo=18044, battery_soc=76, speed=0)
    await bench.ride(150, status=0, odo=18044, battery_soc=76, speed=0)
    assert not bench.trip_active()
    assert "Auto stop trip (status 0 after signal loss)" in event_log()
    assert float(bench.trips[0]["distance"]) == 4
