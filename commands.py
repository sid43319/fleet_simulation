def create_command(alerts, telemetry=None):
    """Translate detected alerts into actionable commands for a trailer."""
    telemetry = telemetry or {}
    if not alerts:
        return []

    commands = []
    for alert in alerts:
        trailer_id = alert.get("trailer_id")
        alert_type = alert.get("type")

        if alert_type == "Temperature Excursion":
            # Lower the set point slightly to help cool the reefer back into range.
            current_set_point = telemetry.get("set_point", 0)
            new_set_point = current_set_point - 2 if current_set_point > 0 else 0
            commands.append({
                "type": "ADJUST_SET_POINT",
                "trailer_id": trailer_id,
                "new_set_point": new_set_point,
                "reason": "Temperature excursion",
                "status": "PENDING",
            })
        elif alert_type == "Low Fuel":
            commands.append({
                "type": "REFUEL",
                "trailer_id": trailer_id,
                "reason": "Low fuel",
                "status": "PENDING",
            })
        elif alert_type == "Low Battery":
            commands.append({
                "type": "RECHARGE_BATTERY",
                "trailer_id": trailer_id,
                "reason": "Low battery",
                "status": "PENDING",
            })
        elif alert_type == "Door Open":
            commands.append({
                "type": "CLOSE_DOOR",
                "trailer_id": trailer_id,
                "reason": "Door open",
                "status": "PENDING",
            })

    return commands

