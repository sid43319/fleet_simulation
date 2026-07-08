from trailer import Trailer
from rules import evaluate_rules
from commands import create_command


class Fleet:
    """Manage multiple reefer trailers and their alert-to-command cycles."""

    def __init__(self, trailers=None):
        self.trailers = trailers or []
        self.recent_alerts = []
        self.recent_commands = []
        self.tick_count = 0

    @classmethod
    def sample(cls):
        """Create a small demo fleet with varied starting conditions."""
        return cls([
            Trailer("TRAILER-001", 2.0, 2.0, 82.0, 88.0, False, 40.7128, -74.0060, "in_transit"),
            Trailer("TRAILER-002", 5.8, 2.0, 44.0, 73.0, False, 40.7350, -73.9900, "in_transit"),
            Trailer("TRAILER-003", 1.2, 2.0, 18.0, 65.0, False, 40.6900, -74.0300, "low_fuel"),
            Trailer("TRAILER-004", 3.5, 2.0, 67.0, 16.0, True, 40.7580, -73.9855, "door_open"),
        ])

    def step(self):
        """Advance every trailer one step and apply generated commands."""
        self.tick_count += 1
        alerts = []
        commands = []

        for trailer in self.trailers:
            trailer.update()
            telemetry = trailer.to_telemetry()
            trailer_alerts = evaluate_rules(telemetry)
            trailer_commands = create_command(trailer_alerts, telemetry)

            for command in trailer_commands:
                trailer.apply_command(command)

            alerts.extend(trailer_alerts)
            commands.extend(trailer_commands)

        self.recent_alerts = (alerts + self.recent_alerts)[:25]
        self.recent_commands = (commands + self.recent_commands)[:25]
        return self.snapshot()

    def snapshot(self):
        """Return the current fleet state for terminal or web clients."""
        trailers = [trailer.to_telemetry() for trailer in self.trailers]
        active_alerts = []
        for telemetry in trailers:
            active_alerts.extend(evaluate_rules(telemetry))

        return {
            "tick": self.tick_count,
            "summary": self._summary(trailers, active_alerts),
            "trailers": trailers,
            "active_alerts": active_alerts,
            "recent_alerts": self.recent_alerts,
            "recent_commands": self.recent_commands,
        }

    def force_event(self, trailer_id, event_type):
        """Inject a demo event so the UI can show the system reacting."""
        trailer = self.find_trailer(trailer_id)
        if trailer is None:
            return False

        if event_type == "heat_spike":
            trailer.temperature = trailer.set_point + 6
        elif event_type == "low_fuel":
            trailer.fuel = 12
        elif event_type == "low_battery":
            trailer.battery = 12
        elif event_type == "open_door":
            trailer.door_open = True
        else:
            return False

        return True

    def find_trailer(self, trailer_id):
        for trailer in self.trailers:
            if trailer.trailer_id == trailer_id:
                return trailer
        return None

    def _summary(self, trailers, active_alerts):
        high_alerts = sum(1 for alert in active_alerts if alert["severity"] == "High")
        average_temperature = sum(item["temperature"] for item in trailers) / len(trailers)
        average_fuel = sum(item["fuel"] for item in trailers) / len(trailers)
        average_battery = sum(item["battery"] for item in trailers) / len(trailers)

        return {
            "total_trailers": len(trailers),
            "active_alerts": len(active_alerts),
            "high_alerts": high_alerts,
            "average_temperature": round(average_temperature, 2),
            "average_fuel": round(average_fuel, 2),
            "average_battery": round(average_battery, 2),
        }
