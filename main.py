from trailer import Trailer
from rules import evaluate_rules
from commands import create_command
import time
import json


def main():
    """Run the reefer fleet simulation loop until the user stops it."""
    trailer = Trailer(
        trailer_id="TRAILER-001",
        temperature=2.0,
        set_point=2.0,
        fuel=80.0,
        battery=85.0,
        door_open=False,
        latitude=40.7128,
        longitude=-74.0060,
        status="in_transit"
    )

    while True:
        # Simulate the next time step for the trailer and collect its latest data.
        trailer.update()
        telemetry = trailer.to_telemetry()

        # Evaluate the current conditions and turn alerts into actions.
        alerts = evaluate_rules(telemetry)
        commands = create_command(alerts, telemetry)

        print("\nTelemetry Data:")
        print(json.dumps(telemetry, indent=2))

        if alerts:
            print("\nAlerts:")
            for alert in alerts:
                print(json.dumps(alert, indent=2))

        # Apply each generated command to the trailer state.
        for command in commands:
            trailer.apply_command(command)
            print("\nCommand Issued:")
            print(json.dumps(command, indent=2))

        time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSimulation stopped by user.")