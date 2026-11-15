const stages = ["Input", "Router", "ANN", "Logic", "CSP", "Search", "Response"];
const cardIds = { ann: "card-ann", logic: "card-logic", csp: "card-csp", search: "card-search" };
const priorityStyles = { Low: "good", Normal: "info", High: "warn", Urgent: "hot" };
const alwaysOn = ["user_name", "user_role", "request_type"];
const selectFields = {
  user_role: "roles",
  request_type: "request_types",
  course: "courses",
  group: "groups",
  source: "places",
  destination: "places",
  route_mode: "route_modes",
};
const svgNamespace = "http://www.w3.org/2000/svg";
const mapSize = { width: 1000, height: 400, pad: 60 };

let options = {};

/** Find a page element by its ID. */
function element(id) {
  return document.getElementById(id);
}

/** Fill a dropdown with the available choices. */
function fillSelect(id, values) {
  const select = element(id);
  select.replaceChildren(...values.map((value) => new Option(value, value)));
}

/** Highlight the stages attempted by the service. */
function buildPipeline(litStages) {
  const strip = element("pipeline");
  strip.replaceChildren();
  for (const name of stages) {
    const chip = document.createElement("span");
    chip.className = litStages.includes(name) ? "chip lit" : "chip";
    chip.textContent = name;
    strip.appendChild(chip);
  }
}

/** Find the fields used by the selected request type. */
function activeFields() {
  const requestType = element("request_type").value;
  return alwaysOn.concat(options.fields_by_type[requestType] || []);
}

/** Disable fields that the selected pipeline does not need. */
function updateFields() {
  const active = activeFields();
  for (const field of document.querySelectorAll(".field")) {
    const isOn = active.includes(field.dataset.field);
    field.classList.toggle("off", !isOn);
    field.querySelector("input, select").disabled = !isOn;
  }
}

/** Display the current slider value. */
function updateSliderValue(slider) {
  const label = slider.closest(".field").querySelector(".value");
  label.textContent = slider.value;
}

/** Collect the active request fields. */
function readForm() {
  const request = {};
  for (const name of activeFields()) {
    request[name] = element(name).value;
  }
  return request;
}

/** Update one result card using safe text content. */
function setCard(step, style, headline, body) {
  const card = element(cardIds[step]);
  card.className = "card " + style;
  card.querySelector(".headline").textContent = headline;
  card.querySelector(".body").textContent = body;
}

/** Clear results from the previous request. */
function resetCards() {
  for (const step of Object.keys(cardIds)) {
    setCard(step, "unused", "Not used", "This module did not run for this request.");
  }
}

/** Display a module error. */
function showErrorCard(step, result) {
  setCard(step, "warn", "ERROR", result.message);
}

/** Display the dummy priority and confidence. */
function showAnn(result) {
  const style = priorityStyles[result.priority] || "info";
  setCard("ann", style, result.priority.toUpperCase(), "Confidence " + Math.round(result.confidence * 100) + "%\nThe ANN predicts priority only.");
}

/** Display permission and its proof. */
function showLogic(result) {
  const proof = result.proof.map((line) => "• " + line).join("\n");
  setCard("logic", result.allowed ? "good" : "bad", result.allowed ? "ALLOWED" : "REJECTED", result.reason + "\n" + proof);
}

/** Display the assigned group, slot, and room. */
function showCsp(result) {
  setCard("csp", "info", result.group + " · " + result.time, "Room: " + result.room);
}

/** Display the route result. */
function showSearch(result) {
  const body = result.path.join(" → ") + "\nCost: " + result.cost + "\nNodes explored: " + result.explored.length;
  setCard("search", "good", result.algorithm, body);
}

const cardShowers = { ann: showAnn, logic: showLogic, csp: showCsp, search: showSearch };

/** Render the modules attempted by this request. */
function showCards(results) {
  resetCards();
  for (const [step, result] of Object.entries(results)) {
    if (result.status === "error") {
      showErrorCard(step, result);
    } else {
      cardShowers[step](result);
    }
  }
}

/** Display the final status and summary. */
function showBanner(response) {
  element("banner").className = "banner " + response.status;
  element("banner-headline").textContent = response.headline;
  element("banner-summary").textContent = response.summary;
}

/** Scale one campus coordinate into the SVG canvas. */
function mapPoint(location, bounds) {
  const usableWidth = mapSize.width - 2 * mapSize.pad;
  const usableHeight = mapSize.height - 2 * mapSize.pad;
  const x = mapSize.pad + ((location[0] - bounds.minX) / (bounds.maxX - bounds.minX)) * usableWidth;
  const y = mapSize.pad + ((bounds.maxY - location[1]) / (bounds.maxY - bounds.minY)) * usableHeight;
  return [x, y];
}

/** Find the coordinate range of the campus map. */
function getBounds(locations) {
  const xs = Object.values(locations).map((location) => location[0]);
  const ys = Object.values(locations).map((location) => location[1]);
  return { minX: Math.min(...xs), maxX: Math.max(...xs), minY: Math.min(...ys), maxY: Math.max(...ys) };
}

/** Create an SVG element with attributes and optional text. */
function addSvg(parent, tag, attributes, text) {
  const node = document.createElementNS(svgNamespace, tag);
  for (const [name, value] of Object.entries(attributes)) {
    node.setAttribute(name, value);
  }
  if (text) {
    node.textContent = text;
  }
  parent.appendChild(node);
  return node;
}

/** Draw a line between two map points. */
function drawLine(svg, from, to, color, width, opacity) {
  addSvg(svg, "line", { x1: from[0], y1: from[1], x2: to[0], y2: to[1], stroke: color, "stroke-width": width, opacity: opacity });
}

/** Draw the static campus roads and weights. */
function drawRoads(svg, points) {
  for (const [placeA, placeB, weight] of options.map.roads) {
    drawLine(svg, points[placeA], points[placeB], "#243049", 2, 1);
    const middleX = (points[placeA][0] + points[placeB][0]) / 2;
    const middleY = (points[placeA][1] + points[placeB][1]) / 2;
    addSvg(svg, "text", { x: middleX, y: middleY - 4, fill: "#5b6478", "font-size": 11, "text-anchor": "middle" }, weight);
  }
}

/** Highlight the placeholder path on the map. */
function drawPath(svg, points, path) {
  for (let index = 0; index < path.length - 1; index++) {
    drawLine(svg, points[path[index]], points[path[index + 1]], "#39ff14", 10, 0.2);
    drawLine(svg, points[path[index]], points[path[index + 1]], "#39ff14", 3, 1);
  }
}

/** Draw campus locations and their labels. */
function drawPlaces(svg, points, path) {
  for (const [place, point] of Object.entries(points)) {
    let color = "#00f5ff";
    if (path.length > 0 && place === path[0]) color = "#ff2bd6";
    const onPath = path.includes(place);
    addSvg(svg, "circle", { cx: point[0], cy: point[1], r: onPath ? 9 : 6, fill: "#05060a", stroke: color, "stroke-width": 2 });
    addSvg(svg, "text", { x: point[0], y: point[1] + 24, fill: onPath ? "#e6f1ff" : "#8a94a8", "font-size": 12, "text-anchor": "middle" }, place.replaceAll("_", " "));
  }
}

/** Redraw the map for the current path. */
function drawMap(path) {
  const svg = element("map");
  svg.replaceChildren();
  const points = {};
  const bounds = getBounds(options.map.locations);
  for (const [place, location] of Object.entries(options.map.locations)) {
    points[place] = mapPoint(location, bounds);
  }
  drawRoads(svg, points);
  drawPath(svg, points, path);
  drawPlaces(svg, points, path);
}

/** Render the response cards, stages, and map. */
function showResponse(response) {
  showBanner(response);
  showCards(response.results);
  buildPipeline(response.stages);
  const search = response.results.search;
  drawMap(search && search.status === "ok" ? search.path : []);
}

/** Show a connection error and clear stale results. */
function showFailure() {
  resetCards();
  buildPipeline([]);
  if (options.map) drawMap([]);
  showBanner({status: "failed", headline: "CONNECTION ERROR", summary: "Check that Flask is running, then reload or try again."});
}

/** Send the request and handle server or connection failures. */
async function submitForm(event) {
  event.preventDefault();
  const button = document.querySelector('button[type="submit"]');
  button.disabled = true;
  try {
    const reply = await fetch("/api/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readForm()),
    });
    showResponse(await reply.json());
  } catch {
    showFailure();
  } finally {
    button.disabled = false;
  }
}

/** Refresh the value of the changed slider. */
function handleSlider(event) {
  updateSliderValue(event.target);
}

/** Load form choices and connect page event handlers. */
async function start() {
  const reply = await fetch("/api/options");
  options = await reply.json();
  for (const [field, key] of Object.entries(selectFields)) {
    fillSelect(field, options[key]);
  }
  element("destination").value = "Library";
  element("source").value = "Hostel";
  element("request_type").value = "Full_Service_Request";
  for (const slider of document.querySelectorAll("input[type=range]")) {
    updateSliderValue(slider);
    slider.addEventListener("input", handleSlider);
  }
  element("request_type").addEventListener("change", updateFields);
  element("request-form").addEventListener("submit", submitForm);
  updateFields();
  resetCards();
  buildPipeline([]);
  drawMap([]);
}

start().catch(showFailure);
