# Fleet Reefer Simulator

This project is a lightweight IoT fleet simulation for refrigerated trailers (reefers). It monitors trailer telemetry, detects alert conditions, and issues corrective commands when something goes wrong.

## What it does

The simulator models a small fleet of reefer trailers with:
- temperature and set point tracking
- fuel and battery monitoring
- door state monitoring
- simple location updates
- alert and command history

Each simulation step:
1. updates every trailer,
2. reads each trailer's telemetry,
3. evaluates alert rules,
4. creates corrective commands,
5. applies commands back to the trailer state,
6. exposes the current fleet state through either the terminal loop or web dashboard.

## Project structure

- [main.py](main.py) - runs the original terminal simulation loop
- [trailer.py](trailer.py) - defines the trailer model and command handling
- [fleet.py](fleet.py) - manages multiple trailers and fleet-level snapshots
- [rules.py](rules.py) - contains the alert evaluation logic
- [commands.py](commands.py) - maps alerts into action commands
- [web_server.py](web_server.py) - serves the browser dashboard and JSON API
- [static/](static/) - contains the dashboard HTML, CSS, and JavaScript
- [test_simulation.py](test_simulation.py) - provides regression checks for trailer and fleet behavior

## Alert types

The simulator currently detects:
- temperature excursions
- low fuel
- low battery
- an open trailer door

## How to run the terminal simulation

From the project directory, run:

```bash
python main.py
```

The loop will continue until you stop it with Ctrl+C.

## How to run the web dashboard

From the project directory, run:

```bash
python web_server.py
```

Then open:

```text
http://127.0.0.1:8000
```

The dashboard shows live fleet metrics, trailer-level telemetry, recent alerts, generated commands, and demo event buttons for forcing common IoT/fleet issues.

## Quick verification

You can run the regression checks with:

```bash
python test_simulation.py
```

If the checks pass, the script exits quietly.

## Notes

This is a simple prototype meant for demonstration and testing of IoT fleet alert-to-action logic. It is intentionally lightweight and uses only Python's standard library for the web dashboard, so it can be run without installing extra packages.
