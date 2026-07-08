import random


class Trailer:
    """Represent a single reefer trailer in the fleet simulation."""

    def __init__(self, trailer_id, temperature, set_point, fuel, battery,
                 door_open, latitude, longitude, status, outside_temperature=35.0,
                 cooling_efficiency=0.18):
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
        warming = (self.outside_temperature - self.temperature) * 0.01
        cooling = max(0, self.temperature - self.set_point) * self.cooling_efficiency

        self.temperature += warming - cooling

        self.fuel = max(0, self.fuel - 0.05)
        self.battery = max(0, self.battery - 0.02)

        if random.random() < 0.01:
            self.door_open = not self.door_open

        self.latitude += random.uniform(-0.0001, 0.0001)
        self.longitude += random.uniform(-0.0001, 0.0001)

        if self.fuel <= 10:
            self.status = "low_fuel"
        elif self.battery <= 10:
            self.status = "low_battery"
        else:
            self.status = "in_transit"

    def apply_command(self, command):
        """Apply a generated command to the trailer and return an acknowledgement."""
        command_type = command.get("command") or command.get("type")

        if command_type == "BOOST_COOLING":
            self.cooling_efficiency = max(self.cooling_efficiency, command.get("cooling_efficiency", 0.30))
            self.temperature = max(self.set_point, self.temperature - command.get("temperature_drop", 2.0))
            return {
                "trailer_id": self.trailer_id,
                "command": "BOOST_COOLING",
                "status": "ACKNOWLEDGED"
            }
        elif command_type == "ADJUST_SET_POINT":
            self.set_point = command["new_set_point"]
            return {
                "trailer_id": self.trailer_id,
                "command": "ADJUST_SET_POINT",
                "status": "ACKNOWLEDGED"
            }
        elif command_type == "REFUEL":
            self.fuel = 100.0
            return {
                "trailer_id": self.trailer_id,
                "command": "REFUEL",
                "status": "ACKNOWLEDGED"
            }
        elif command_type == "RECHARGE_BATTERY":
            self.battery = 100.0
            return {
                "trailer_id": self.trailer_id,
                "command": "RECHARGE_BATTERY",
                "status": "ACKNOWLEDGED"
            }
        elif command_type == "CLOSE_DOOR":
            self.door_open = False
            return {
                "trailer_id": self.trailer_id,
                "command": "CLOSE_DOOR",
                "status": "ACKNOWLEDGED"
            }

        return {
            "trailer_id": self.trailer_id,
            "command": command_type,
            "status": "UNKNOWN"
        }
