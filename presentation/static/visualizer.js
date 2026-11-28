const svgNamespace = "http://www.w3.org/2000/svg";
const algorithmInfo = {
  "BFS": {
    description: "Uses a FIFO queue to find the fewest-edge route",
    frontier: "Queue — next item on the left",
  },
  "DFS": {
    description: "Uses a LIFO stack without guaranteeing the shortest route",
    frontier: "Stack — top item on the right",
  },
  "DLS": {
    description: "Explores branches only up to the selected depth limit",
    frontier: "Current branch candidates — see the event message",
  },
  "IDS": {
    description: "Repeats depth-limited search with increasing limits",
    frontier: "Current branch candidates — see the event message",
  },
  "UCS": {
    description: "Selects minimum actual cost g to find a least-cost route",
    frontier: "Priority list — insertion order, minimum g is selected",
  },
  "Bidirectional BFS": {
    description: "Searches from both endpoints and joins their paths",
    frontier: "Active side's pending nodes — see Forward or Backward message",
  },
  "Greedy Best-First": {
    description: "Selects minimum heuristic h without guaranteeing minimum cost",
    frontier: "Priority list — insertion order, minimum h is selected",
  },
  "A*": {
    description: "Selects minimum f = actual cost g + heuristic h",
    frontier: "Priority list — insertion order, minimum f is selected",
  },
  "RBFS": {
    description: "Uses recursive branches, f-limits and revised scores",
    frontier: "Current recursive call's successors — not a global queue",
  },
};
let campusMap = null;
let searchResult = null;
let stepIndex = 0;
let timer = null;
let playing = false;
let loading = false;
/** Find a page element by its ID. */
function element(id) {
  return document.getElementById(id);
}
/** Format a campus location for display. */
function placeLabel(name) {
  return name ? name.replaceAll("_", " ") : "-";
}
/** Create an SVG element with safe text content. */
function addMapElement(tag, attributes, text = "") {
  const node = document.createElementNS(svgNamespace, tag);
  for (const [name, value] of Object.entries(attributes)) {
    node.setAttribute(name, value);
  }
  node.textContent = text;
  element("visual-map").appendChild(node);
  return node;
}
/** Scale campus coordinates into drawing positions. */
function getMapPoints(locations) {
  const coordinates = Object.values(locations);
  const xs = coordinates.map((point) => point[0]);
  const ys = coordinates.map((point) => point[1]);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const points = {};
  for (const [name, coordinate] of Object.entries(locations)) {
    points[name] = [
      90 + ((coordinate[0] - minX) / (maxX - minX || 1)) * 920,
      70 + ((maxY - coordinate[1]) / (maxY - minY || 1)) * 360,
    ];
  }
  return points;
}
/** Draw a road or highlighted path segment. */
function drawLine(first, second, className) {
  addMapElement("line", {
    x1: first[0],
    y1: first[1],
    x2: second[0],
    y2: second[1],
    class: className,
  });
}
/** Draw campus roads and their weights. */
function drawRoads(points) {
  for (const [start, end, weight] of campusMap.roads) {
    const first = points[start];
    const second = points[end];
    drawLine(first, second, "map-road");
    addMapElement("text", {
      x: (first[0] + second[0]) / 2,
      y: (first[1] + second[1]) / 2 - 8,
      class: "map-weight",
    }, String(weight));
  }
}
/** Highlight the current branch or completed route. */
function drawPath(points, step) {
  if (!step) {
    return;
  }
  const className = step.event === "goal" ? "final-road" : "branch-road";
  for (let index = 0; index < step.path.length - 1; index++) {
    drawLine(
      points[step.path[index]],
      points[step.path[index + 1]],
      className
    );
  }
}
/** Draw node states with separate endpoint rings. */
function drawLocations(points, step) {
  for (const [name, point] of Object.entries(points)) {
    let className = "map-node";
    if (step) {
      if (step.explored.includes(name)) {
        className += " is-visited";
      }
      if (step.frontier.includes(name)) {
        className += " is-waiting";
      }
      if (step.current === name) {
        className += " is-current";
      }
      if (step.event === "goal" && step.path.includes(name)) {
        className += " is-final";
      }
    }
    if (name === element("visual-source").value) {
      addMapElement("circle", {
        cx: point[0], cy: point[1], r: 18, class: "source-ring",
      });
    }
    if (name === element("visual-destination").value) {
      addMapElement("circle", {
        cx: point[0], cy: point[1], r: 23, class: "goal-ring",
      });
    }
    addMapElement("circle", {
      cx: point[0], cy: point[1], r: 10, class: className,
    });
    addMapElement("text", {
      x: point[0], y: point[1] + 40, class: "map-label",
    }, placeLabel(name));
  }
}
/** Render the campus map for one recorded event. */
function drawMap(step = null) {
  if (!campusMap) {
    return;
  }
  element("visual-map").replaceChildren();
  const points = getMapPoints(campusMap.locations);
  drawRoads(points);
  drawPath(points, step);
  drawLocations(points, step);
}
/** Display node names in their recorded order. */
function showNodeList(id, names) {
  const container = element(id);
  container.replaceChildren();
  if (names.length === 0) {
    container.textContent = "Empty";
    return;
  }
  for (const name of names) {
    const chip = document.createElement("span");
    chip.className = "node-chip";
    chip.textContent = placeLabel(name);
    container.appendChild(chip);
  }
}
/** Enable controls according to loading and playback state. */
function updateControls() {
  const ready = Boolean(campusMap) && !loading;
  const hasSteps = Boolean(searchResult && searchResult.steps.length);
  const finished = hasSteps && stepIndex === searchResult.steps.length - 1;
  for (const id of ["visual-source", "visual-destination", "visual-algorithm", "visual-run"]) {
    element(id).disabled = !ready;
  }
  const isDls = element("visual-algorithm").value === "DLS";
  element("depth-field").hidden = !isDls;
  element("visual-depth").disabled = !ready || !isDls;
  element("visual-depth").required = isDls;
  element("visual-play").disabled = loading || !hasSteps || finished;
  element("visual-next").disabled = loading || !hasSteps || finished;
  element("visual-reset").disabled = loading || !hasSteps;
  element("visual-play").textContent = playing ? "Pause" : "Play";
  element("visual-run").textContent = loading ? "LOADING..." : "START SEARCH";
}
/** Pause automatic replay without clearing its steps. */
function pausePlayback() {
  clearTimeout(timer);
  timer = null;
  playing = false;
  updateControls();
}
/** Show the selected event and its search details. */
function renderStep() {
  const step = searchResult.steps[stepIndex];
  drawMap(step);
  element("visual-message").textContent = step.message;
  element("current-location").textContent = placeLabel(step.current);
  element("processed-count").textContent = step.explored.length;
  element("step-count").textContent =
    "Step " + (stepIndex + 1) + " of " + searchResult.steps.length;
  element("step-progress").max = searchResult.steps.length;
  element("step-progress").value = stepIndex + 1;
  element("frontier-title").textContent =
    algorithmInfo[searchResult.algorithm].frontier;
  showNodeList("frontier-items", step.frontier);
  showNodeList("processed-items", step.explored);
  element("path-title").textContent =
    step.event === "goal" ? "Final route" : "Current branch";
  element("current-path").textContent =
    step.path.length ? step.path.map(placeLabel).join(" -> ") : "-";
  element("route-cost").textContent = step.event === "goal"
    ? searchResult.cost + " " + searchResult.cost_unit
    : step.event === "failed" ? "No route returned" : "Not available yet";
  updateControls();
}
/** Schedule the next event at the selected playback speed. */
function scheduleNextStep() {
  clearTimeout(timer);
  if (playing) {
    timer = setTimeout(
      advancePlayback,
      1200 / Number(element("visual-speed").value)
    );
  }
}
/** Advance automatic playback and stop at the final event. */
function advancePlayback() {
  timer = null;
  if (!playing || !searchResult) {
    return;
  }
  if (stepIndex < searchResult.steps.length - 1) {
    stepIndex += 1;
    renderStep();
  }
  if (stepIndex === searchResult.steps.length - 1) {
    pausePlayback();
  } else {
    scheduleNextStep();
  }
}
/** Start or pause the current search replay. */
function togglePlayback() {
  if (playing) {
    pausePlayback();
    return;
  }
  if (!searchResult || stepIndex === searchResult.steps.length - 1) {
    return;
  }
  playing = true;
  updateControls();
  scheduleNextStep();
}
/** Pause playback and advance one event manually. */
function nextStep() {
  pausePlayback();
  if (searchResult && stepIndex < searchResult.steps.length - 1) {
    stepIndex += 1;
    renderStep();
  }
}
/** Rewind the recorded search and leave it paused. */
function resetPlayback() {
  pausePlayback();
  if (searchResult) {
    stepIndex = 0;
    renderStep();
  }
}
/** Clear previous results when the request selection changes. */
function clearSearch() {
  pausePlayback();
  searchResult = null;
  stepIndex = 0;
  const info = algorithmInfo[element("visual-algorithm").value];
  element("algorithm-description").textContent = info.description;
  element("frontier-title").textContent = info.frontier;
  element("visual-message").textContent = "Choose a route and press START SEARCH";
  element("current-location").textContent = "-";
  element("processed-count").textContent = "0";
  element("route-cost").textContent = "Not available yet";
  element("step-count").textContent = "No search loaded";
  element("step-progress").value = 0;
  element("step-progress").max = 1;
  element("path-title").textContent = "Current branch";
  element("current-path").textContent = "-";
  showNodeList("frontier-items", []);
  showNodeList("processed-items", []);
  drawMap();
  updateControls();
}
/** Fetch the selected algorithm's trace and start replay. */
async function runSearch(event) {
  event.preventDefault();
  clearSearch();
  const algorithm = element("visual-algorithm").value;
  const depthLimit = Number(element("visual-depth").value);
  if (algorithm === "DLS" && (!Number.isSafeInteger(depthLimit) || depthLimit < 0)) {
    element("visual-message").textContent =
      "Enter a nonnegative whole-number depth limit";
    return;
  }
  loading = true;
  updateControls();
  element("visual-message").textContent = "Calculating search steps...";
  try {
    const reply = await fetch("/api/visualize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        source: element("visual-source").value,
        destination: element("visual-destination").value,
        algorithm: algorithm,
        depth_limit: depthLimit,
      }),
    });
    const data = await reply.json();
    if (!reply.ok || !Array.isArray(data.steps) || data.steps.length === 0) {
      throw new Error(data.message || "No visualization steps were returned.");
    }
    searchResult = data;
    campusMap = data.map;
    stepIndex = 0;
    loading = false;
    renderStep();
    togglePlayback();
  } catch (error) {
    pausePlayback();
    searchResult = null;
    drawMap();
    element("visual-message").textContent =
      error.message || "Search could not be loaded.";
  } finally {
    loading = false;
    updateControls();
  }
}
/** Apply a new speed to automatic playback. */
function changeSpeed() {
  element("speed-label").textContent = element("visual-speed").value + "x";
  if (playing) {
    scheduleNextStep();
  }
}
/** Load campus locations and connect the page controls. */
async function startVisualizer() {
  try {
    const reply = await fetch("/api/options");
    if (!reply.ok) {
      throw new Error("Could not load campus options.");
    }
    const data = await reply.json();
    if (!data.map || !Array.isArray(data.places) || data.places.length === 0) {
      throw new Error("Campus map data is missing.");
    }
    campusMap = data.map;
    for (const place of data.places) {
      element("visual-source").add(new Option(placeLabel(place), place));
      element("visual-destination").add(new Option(placeLabel(place), place));
    }
    if (data.places.includes("Hostel")) {
      element("visual-source").value = "Hostel";
    }
    if (data.places.includes("AI_Lab")) {
      element("visual-destination").value = "AI_Lab";
    }
    element("map-count").textContent =
      data.places.length + " locations | " + campusMap.roads.length + " roads";
    for (const id of ["visual-source", "visual-destination", "visual-algorithm"]) {
      element(id).addEventListener("change", clearSearch);
    }
    element("visual-depth").addEventListener("input", clearSearch);
    element("visual-form").addEventListener("submit", runSearch);
    element("visual-play").addEventListener("click", togglePlayback);
    element("visual-next").addEventListener("click", nextStep);
    element("visual-reset").addEventListener("click", resetPlayback);
    element("visual-speed").addEventListener("input", changeSpeed);
    clearSearch();
  } catch {
    campusMap = null;
    updateControls();
    element("visual-message").textContent =
      "Could not load the campus map — check Flask and reload this page.";
  }
}
startVisualizer();