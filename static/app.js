let selectedTrailerId = null;
let paused = false;
let state = null;

const elements = {
  totalTrailers: document.querySelector("#totalTrailers"),
  activeAlerts: document.querySelector("#activeAlerts"),
  averageTemperature: document.querySelector("#averageTemperature"),
  averageFuel: document.querySelector("#averageFuel"),
  tickLabel: document.querySelector("#tickLabel"),
  trailerList: document.querySelector("#trailerList"),
  selectedTitle: document.querySelector("#selectedTitle"),
  selectedStatus: document.querySelector("#selectedStatus"),
  detailTemp: document.querySelector("#detailTemp"),
  detailSetPoint: document.querySelector("#detailSetPoint"),
  detailFuel: document.querySelector("#detailFuel"),
  detailBattery: document.querySelector("#detailBattery"),
  detailDoor: document.querySelector("#detailDoor"),
  detailLocation: document.querySelector("#detailLocation"),
  alertFeed: document.querySelector("#alertFeed"),
  commandFeed: document.querySelector("#commandFeed"),
  pauseButton: document.querySelector("#pauseButton"),
  stepButton: document.querySelector("#stepButton"),
};

async function loadState(step = false) {
  const response = await fetch(step ? "/api/step" : "/api/state");
  state = await response.json();
  if (!selectedTrailerId && state.trailers.length) {
    selectedTrailerId = state.trailers[0].trailer_id;
  }
  render();
}

function render() {
  const summary = state.summary;
  elements.totalTrailers.textContent = summary.total_trailers;
  elements.activeAlerts.textContent = summary.active_alerts;
  elements.averageTemperature.textContent = `${summary.average_temperature} C`;
  elements.averageFuel.textContent = `${summary.average_fuel}%`;
  elements.tickLabel.textContent = `Tick ${state.tick}`;

  elements.trailerList.innerHTML = "";
  state.trailers.forEach((trailer) => {
    const card = document.createElement("button");
    card.className = `trailer-card ${trailer.trailer_id === selectedTrailerId ? "selected" : ""}`;
    card.type = "button";
    card.innerHTML = `
      <div><strong>${trailer.trailer_id}</strong><span>${trailer.temperature} C / ${trailer.fuel}% fuel</span></div>
      <span class="${statusClass(trailer)}">${statusLabel(trailer)}</span>
    `;
    card.addEventListener("click", () => {
      selectedTrailerId = trailer.trailer_id;
      render();
    });
    elements.trailerList.appendChild(card);
  });

  renderSelectedTrailer();
  renderFeed(elements.alertFeed, state.recent_alerts, formatAlert, "No recent alerts");
  renderFeed(elements.commandFeed, state.recent_commands, formatCommand, "No recent commands");
}

function renderSelectedTrailer() {
  const trailer = state.trailers.find((item) => item.trailer_id === selectedTrailerId);
  if (!trailer) return;

  elements.selectedTitle.textContent = trailer.trailer_id;
  elements.selectedStatus.textContent = statusLabel(trailer);
  elements.selectedStatus.className = `status-pill ${statusClass(trailer)}`;
  elements.detailTemp.textContent = `${trailer.temperature} C`;
  elements.detailSetPoint.textContent = `${trailer.set_point} C`;
  elements.detailFuel.textContent = `${trailer.fuel}%`;
  elements.detailBattery.textContent = `${trailer.battery}%`;
  elements.detailDoor.textContent = trailer.door_open ? "Open" : "Closed";
  elements.detailLocation.textContent = `${trailer.latitude}, ${trailer.longitude}`;
}

function renderFeed(container, items, formatter, emptyText) {
  container.innerHTML = "";
  if (!items.length) {
    container.innerHTML = `<p class="empty">${emptyText}</p>`;
    return;
  }

  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = `feed-item ${(item.severity || "").toLowerCase()}`;
    row.innerHTML = formatter(item);
    container.appendChild(row);
  });
}

function statusLabel(trailer) {
  if (trailer.temperature > trailer.set_point + 3) return "Temp alert";
  if (trailer.fuel < 20) return "Low fuel";
  if (trailer.battery < 20) return "Low battery";
  if (trailer.door_open) return "Door open";
  return "In transit";
}

function statusClass(trailer) {
  if (trailer.temperature > trailer.set_point + 3) return "danger";
  if (trailer.fuel < 20 || trailer.battery < 20 || trailer.door_open) return "warning";
  return "";
}

function formatAlert(alert) {
  return `<strong>${alert.type}</strong><span>${alert.trailer_id} - ${alert.severity} - ${alert.message}</span>`;
}

function formatCommand(command) {
  return `<strong>${command.type}</strong><span>${command.trailer_id} - ${command.reason} - ${command.status}</span>`;
}

elements.pauseButton.addEventListener("click", () => {
  paused = !paused;
  elements.pauseButton.textContent = paused ? "Resume" : "Pause";
});

elements.stepButton.addEventListener("click", () => loadState(true));

document.querySelectorAll("[data-event]").forEach((button) => {
  button.addEventListener("click", async () => {
    if (!selectedTrailerId) return;
    const response = await fetch("/api/event", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trailer_id: selectedTrailerId, event_type: button.dataset.event }),
    });
    state = await response.json();
    render();
  });
});

loadState();
setInterval(() => {
  if (!paused) loadState(true);
}, 1500);
