import random


TEMP_ALERT_MARGIN = 4.0


class Trailer:
    """Represent a single reefer trailer in the fleet simulation."""

    def __init__(self, trailer_id, temperature, set_point, fuel, battery,
                 door_open, latitude, longitude, status, outside_temperature=35.0,
                 cooling_efficiency=0.22, door_toggle_probability=0.004,
                 event_probability=0.006):
        self.trailer_id = trailer_id
        self.temperature = temperature
        self.set_point = set_point
        self.fuel = fuel
        self.battery = battery
        self.door_open = door_open
        self.latitude = latitude
        self.longitude = longitude
        self.status = status
        self.outside_temperature = outside_temperature
        self.cooling_efficiency = cooling_efficiency
        self.door_toggle_probability = door_toggle_probability
        self.event_probability = event_probability

    def to_telemetry(self):
        """Return a JSON-friendly snapshot of the trailer state."""
        return {
            "trailer_id": self.trailer_id,
            "temperature": round(self.temperature, 2),
            "set_point": self.set_point,
            "fuel": round(self.fuel, 2),
            "battery": round(self.battery, 2),
            "door_open": self.door_open,
            "latitude": round(self.latitude, 6),
            "longitude": round(self.longitude, 6),
            "status": self.status
        }

    def update(self):
        """Advance the trailer by one simulation step."""
        self._maybe_create_random_event()

        heat_gain_rate = 0.04 if self.door_open else 0.0015
        warming = (self.outside_temperature - self.temperature) * heat_gain_rate
        cooling = max(0, self.temperature - self.set_point) * self.cooling_efficiency
        sensor_noise = random.uniform(-0.08, 0.08)

        self.temperature = max(
            self.set_point - 0.4,
            self.temperature + warming - cooling + sensor_noise
        )

        self.fuel = max(0, self.fuel - random.uniform(0.03, 0.07))
        self.battery = max(0, self.battery - random.uniform(0.01, 0.04))

        if random.random() < self.door_toggle_probability:
            self.door_open = not self.door_open

        self.latitude += random.uniform(-0.0001, 0.0001)
        self.longitude += random.uniform(-0.0001, 0.0001)
        self._refresh_status()

    def apply_command(self, command):
        """Apply a generated command to the trailer and return an acknowledgement."""
        command_type = command.get("command") or command.get("type")

        if command_type == "BOOST_COOLING":
            self.cooling_efficiency = max(self.cooling_efficiency, command.get("cooling_efficiency", 0.50))
            self.temperature = max(self.set_point, self.temperature - command.get("temperature_drop", 4.0))
            self._refresh_status()
            return self._acknowledge(command_type)
        elif command_type == "ADJUST_SET_POINT":
            self.set_point = command["new_set_point"]
            self._refresh_status()
            return self._acknowledge(command_type)
        elif command_type == "REFUEL":
            self.fuel = 100.0
            self._refresh_status()
            return self._acknowledge(command_type)
        elif command_type == "RECHARGE_BATTERY":
            self.battery = 100.0
            self._refresh_status()
            return self._acknowledge(command_type)
        elif command_type == "CLOSE_DOOR":
            self.door_open = False
            self._refresh_status()
            return self._acknowledge(command_type)

        return {
            "trailer_id": self.trailer_id,
            "command": command_type,
            "status": "UNKNOWN"
        }

    def _maybe_create_random_event(self):
        if random.random() >= self.event_probability:
            return

        event_type = random.choice(["heat_spike", "door_open", "fuel_drop", "battery_drop"])
        if event_type == "heat_spike":
            self.temperature += random.uniform(4.5, 6.0)
        elif event_type == "door_open":
            self.door_open = True
        elif event_type == "fuel_drop":
            self.fuel = min(self.fuel, random.uniform(10.0, 18.0))
        elif event_type == "battery_drop":
            self.battery = min(self.battery, random.uniform(10.0, 18.0))

    def _acknowledge(self, command_type):
        return {
            "trailer_id": self.trailer_id,
            "command": command_type,
            "status": "ACKNOWLEDGED"
        }

    def _refresh_status(self):
        if self.fuel <= 10:
            self.status = "low_fuel"
        elif self.battery <= 10:
            self.status = "low_battery"
        elif self.door_open:
            self.status = "door_open"
        elif self.temperature > self.set_point + TEMP_ALERT_MARGIN:
            self.status = "temperature_alert"
        else:
            self.status = "in_transit"
