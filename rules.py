TEMP_ALERT_MARGIN = 4.0


def evaluate_rules(telemetry_data):
    """Inspect trailer telemetry and create alerts when a condition needs attention."""
    alerts = []
    trailer_id = telemetry_data["trailer_id"]
    temperature = telemetry_data["temperature"]
    fuel = telemetry_data["fuel"]
    set_point = telemetry_data["set_point"]
    battery = telemetry_data["battery"]
    door_open = telemetry_data["door_open"]

    # Trigger an alert when the actual temperature drifts too far above the set point.
    if temperature > set_point + TEMP_ALERT_MARGIN:
        alerts.append({
            "trailer_id": trailer_id,
            "type": "Temperature Excursion",
            "severity": "High",
            "message": f"Temperature {temperature}C exceeds safe threshold"
        })

    # Watch fuel and battery levels so the reefer can be serviced before shutdown.
    if fuel < 20:
        alerts.append({
            "trailer_id": trailer_id,
            "type": "Low Fuel",
            "severity": "Medium",
            "message": f"Fuel level {fuel}% is below safe threshold"
        })

    if battery < 20:
        alerts.append({
            "trailer_id": trailer_id,
            "type": "Low Battery",
            "severity": "Medium",
            "message": f"Battery level {battery}% is below safe threshold"
        })

    # Flag an open door because it can cause temperature loss and spoilage risk.
    if door_open:
        alerts.append({
            "trailer_id": trailer_id,
            "type": "Door Open",
            "severity": "Low",
            "message": "Trailer door is open"
        })

    return alerts
