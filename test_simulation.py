from trailer import Trailer
from rules import evaluate_rules
from commands import create_command
from fleet import Fleet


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
        status="in_transit"
    )

    telemetry = trailer.to_telemetry()
    alerts = evaluate_rules(telemetry)
    commands = create_command(alerts, telemetry)

    assert alerts
    assert commands
    assert any(command["type"] == "BOOST_COOLING" for command in commands)
    assert any(command["type"] == "REFUEL" for command in commands)
    assert any(command["type"] == "RECHARGE_BATTERY" for command in commands)
    assert any(command["type"] == "CLOSE_DOOR" for command in commands)

    for command in commands:
        result = trailer.apply_command(command)
        assert result["status"] == "ACKNOWLEDGED"

    assert trailer.set_point == 2.0
    assert trailer.temperature < 10.0
    assert trailer.cooling_efficiency >= 0.30
    assert trailer.fuel == 100.0
    assert trailer.battery == 100.0
    assert trailer.door_open is False


def test_temperature_excursion_clears_after_boosted_cooling():
    trailer = Trailer(
        trailer_id="TRAILER-001",
        temperature=7.0,
        set_point=2.0,
        fuel=80.0,
        battery=80.0,
        door_open=False,
        latitude=0.0,
        longitude=0.0,
        status="in_transit"
    )

    alerts = evaluate_rules(trailer.to_telemetry())
    commands = create_command(alerts, trailer.to_telemetry())
    for command in commands:
        trailer.apply_command(command)

    remaining_alerts = evaluate_rules(trailer.to_telemetry())
    assert not any(alert["type"] == "Temperature Excursion" for alert in remaining_alerts)


def test_fleet_step_returns_summary_and_trailers():
    fleet = Fleet.sample()
    snapshot = fleet.step()

    assert snapshot["summary"]["total_trailers"] == 4
    assert len(snapshot["trailers"]) == 4
    assert "recent_alerts" in snapshot
    assert "recent_commands" in snapshot


def test_fleet_can_force_demo_event():
    fleet = Fleet.sample()
    assert fleet.force_event("TRAILER-001", "open_door") is True
    snapshot = fleet.step()

    assert any(alert["type"] == "Door Open" for alert in snapshot["recent_alerts"])


if __name__ == "__main__":
    test_command_generation_and_application()
    test_temperature_excursion_clears_after_boosted_cooling()
    test_fleet_step_returns_summary_and_trailers()
    test_fleet_can_force_demo_event()
