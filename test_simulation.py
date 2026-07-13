from trailer import Trailer
from rules import evaluate_rules
from commands import create_command
from fleet import Fleet


def apply_alert_commands(trailer):
    alerts = evaluate_rules(trailer.to_telemetry())
    commands = create_command(alerts, trailer.to_telemetry())
    for command in commands:
        result = trailer.apply_command(command)
        command["status"] = result["status"]
        assert result["status"] == "ACKNOWLEDGED"
    return alerts, commands


def test_command_generation_and_application():
    trailer = Trailer(
        trailer_id="TRAILER-001",
        temperature=10.0,
        set_point=2.0,
        fuel=15.0,
        battery=15.0,
        door_open=True,
        latitude=0.0,
        longitude=0.0,
        status="in_transit",
        door_toggle_probability=0.0,
        event_probability=0.0
    )

    alerts, commands = apply_alert_commands(trailer)

    assert alerts
    assert commands
    assert all(command["status"] == "ACKNOWLEDGED" for command in commands)
    assert any(command["type"] == "BOOST_COOLING" for command in commands)
    assert any(command["type"] == "REFUEL" for command in commands)
    assert any(command["type"] == "RECHARGE_BATTERY" for command in commands)
    assert any(command["type"] == "CLOSE_DOOR" for command in commands)
    assert trailer.set_point == 2.0
    assert trailer.temperature < 10.0
    assert trailer.cooling_efficiency >= 0.50
    assert trailer.fuel == 100.0
    assert trailer.battery == 100.0
    assert trailer.door_open is False


def test_closed_trailer_temperature_fluctuates_but_stays_safe():
    trailer = Trailer(
        trailer_id="TRAILER-001",
        temperature=2.0,
        set_point=2.0,
        fuel=80.0,
        battery=80.0,
        door_open=False,
        latitude=0.0,
        longitude=0.0,
        status="in_transit",
        door_toggle_probability=0.0,
        event_probability=0.0
    )

    temperatures = []
    for _ in range(120):
        trailer.update()
        temperatures.append(trailer.temperature)
        alerts = evaluate_rules(trailer.to_telemetry())
        assert not any(alert["type"] == "Temperature Excursion" for alert in alerts)

    assert max(temperatures) - min(temperatures) > 0.05
    assert trailer.temperature < trailer.set_point + 1.5


def test_temperature_excursion_clears_after_boosted_cooling():
    trailer = Trailer(
        trailer_id="TRAILER-001",
        temperature=8.0,
        set_point=2.0,
        fuel=80.0,
        battery=80.0,
        door_open=False,
        latitude=0.0,
        longitude=0.0,
        status="in_transit",
        door_toggle_probability=0.0,
        event_probability=0.0
    )

    apply_alert_commands(trailer)

    remaining_alerts = evaluate_rules(trailer.to_telemetry())
    assert not any(alert["type"] == "Temperature Excursion" for alert in remaining_alerts)


def test_fleet_step_returns_summary_and_trailers():
    fleet = Fleet.sample()
    snapshot = fleet.step()

    assert snapshot["summary"]["total_trailers"] == 4
    assert len(snapshot["trailers"]) == 4
    assert "active_alerts" in snapshot
    assert "recent_alerts" in snapshot
    assert "recent_commands" in snapshot


def test_forced_event_appears_before_next_step_and_clears_after_step():
    fleet = Fleet.sample()
    assert fleet.force_event("TRAILER-001", "open_door") is True

    event_snapshot = fleet.snapshot()
    assert any(alert["type"] == "Door Open" for alert in event_snapshot["active_alerts"])

    next_snapshot = fleet.step()
    assert not any(alert["type"] == "Door Open" for alert in next_snapshot["active_alerts"])
    assert any(alert["type"] == "Door Open" for alert in next_snapshot["recent_alerts"])


if __name__ == "__main__":
    test_command_generation_and_application()
    test_closed_trailer_temperature_fluctuates_but_stays_safe()
    test_temperature_excursion_clears_after_boosted_cooling()
    test_fleet_step_returns_summary_and_trailers()
    test_forced_event_appears_before_next_step_and_clears_after_step()
