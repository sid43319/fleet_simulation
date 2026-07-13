let selectedTrailerId = null;
let paused = false;
let state = null;

const TEMP_ALERT_MARGIN = 4.0;

const elements = {
  totalTrailers: document.querySelector("#totalTrailers"),
  activeAlerts: document.querySelector("#activeAlerts"),
  highAlerts: document.querySelector("#highAlerts"),
  tickMetric: document.querySelector("#tickMetric"),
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
  elements.highAlerts.textContent = summary.high_alerts;
  elements.tickMetric.textContent = state.tick;
  elements.tickLabel.textContent = `Tick ${state.tick}`;

  elements.trailerList.innerHTML = "";
  state.trailers.forEach((trailer) => {
    const card = document.createElement("button");
    card.className = `trailer-card ${trailer.trailer_id === selectedTrailerId ? "selected" : ""} ${statusClass(trailer)}`;
    card.type = "button";
    card.innerHTML = `
      <div class="trailer-card-main">
        <strong>${trailer.trailer_id}</strong>
        <span>${trailer.temperature} C / ${trailer.set_point} C target</span>
      </div>
      <span class="status-pill ${statusClass(trailer)}">${statusLabel(trailer)}</span>
      <div class="trailer-card-meta">
        <span>Fuel ${trailer.fuel}%</span>
        <span>Battery ${trailer.battery}%</span>
        <span>${trailer.door_open ? "Door open" : "Door closed"}</span>
      </div>
    `;
    card.addEventListener("click", () => {
      selectedTrailerId = trailer.trailer_id;
      render();
    });
    elements.trailerList.appendChild(card);
  });

  renderSelectedTrailer();
  renderFeed(elements.alertFeed, state.active_alerts, formatAlert, "No active alerts");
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
  if (trailer.temperature > trailer.set_point + TEMP_ALERT_MARGIN) return "Temp alert";
  if (trailer.fuel < 20) return "Low fuel";
  if (trailer.battery < 20) return "Low battery";
  if (trailer.door_open) return "Door open";
  return "In transit";
}

function statusClass(trailer) {
  if (trailer.temperature > trailer.set_point + TEMP_ALERT_MARGIN) return "danger";
  if (trailer.fuel < 20 || trailer.battery < 20 || trailer.door_open) return "warning";
  return "ok";
}

function formatAlert(alert) {
  return `<strong>${alert.trailer_id} - ${alert.type}</strong><span>${alert.severity} severity - ${alert.message}</span>`;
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
