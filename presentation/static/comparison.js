const comparisonForm = document.getElementById("comparison-form");
const comparisonButton = document.getElementById("compare-button");
const comparisonMessage = document.getElementById("comparison-message");
const comparisonTable = document.getElementById("comparison-table");
const comparisonBody = document.getElementById("comparison-body");
const comparisonCaption = document.getElementById("comparison-caption");
const sourceSelect = document.getElementById("compare-source");
const destinationSelect = document.getElementById("compare-destination");
const depthInput = document.getElementById("depth-limit");


/** Add campus locations to a dropdown. */
function fillLocations(select, places) {
  select.replaceChildren();

  for (const place of places) {
    select.add(new Option(place.replaceAll("_", " "), place));
  }
}


/** Add one table cell using safe text content. */
function addCell(row, value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  row.appendChild(cell);
}


/** Display the nine algorithm results in the comparison table. */
function showComparison(data) {
  comparisonBody.replaceChildren();

  for (const result of data.results) {
    const row = document.createElement("tr");
    row.className = result.status === "ok" ? "result-ok" : "result-error";

    const values = [
      result.algorithm,
      result.status === "ok" ? "Found" : "Not found",
      result.path.length ? result.path.join(" -> ") : "-",
      result.cost ?? "-",
      result.cost_unit,
      result.steps ?? "-",
      result.nodes_processed,
      result.message || "-",
    ];

    for (const value of values) {
      addCell(row, value);
    }

    comparisonBody.appendChild(row);
  }

  comparisonCaption.textContent =
    data.source.replaceAll("_", " ") +
    " to " +
    data.destination.replaceAll("_", " ") +
    " | DLS limit: " +
    data.depth_limit;

  comparisonTable.hidden = false;

  const found = data.results.filter(
    (result) => result.status === "ok"
  ).length;

  comparisonMessage.textContent =
    found + " of " + data.results.length + " algorithms found a route.";
}


/** Submit the selected locations and display the comparison response. */
async function submitComparison(event) {
  event.preventDefault();

  const depthLimit = Number(depthInput.value);

  if (!Number.isSafeInteger(depthLimit) || depthLimit < 0) {
    comparisonMessage.textContent =
      "Enter a nonnegative whole number for the DLS limit.";
    return;
  }

  comparisonButton.disabled = true;
  comparisonTable.hidden = true;
  comparisonBody.replaceChildren();
  comparisonMessage.textContent = "Running the comparison...";

  try {
    const reply = await fetch("/api/compare", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        source: sourceSelect.value,
        destination: destinationSelect.value,
        depth_limit: depthLimit,
      }),
    });

    const data = await reply.json();

    if (!reply.ok || data.status !== "ok") {
      comparisonMessage.textContent =
        data.message || "The comparison could not be completed.";
      return;
    }

    showComparison(data);
  } catch {
    comparisonMessage.textContent =
      "Could not load the comparison. Check Flask and try again.";
  } finally {
    comparisonButton.disabled = false;
  }
}


/** Load campus locations and prepare the comparison form. */
async function startComparison() {
  try {
    const reply = await fetch("/api/options");

    if (!reply.ok) {
      throw new Error("Could not load campus locations.");
    }

    const data = await reply.json();

    if (!Array.isArray(data.places) || data.places.length === 0) {
      throw new Error("No campus locations available.");
    }

    fillLocations(sourceSelect, data.places);
    fillLocations(destinationSelect, data.places);

    if (data.places.includes("Hostel")) {
      sourceSelect.value = "Hostel";
    }

    if (data.places.includes("AI_Lab")) {
      destinationSelect.value = "AI_Lab";
    }

    comparisonForm.addEventListener("submit", submitComparison);
    comparisonButton.disabled = false;
    comparisonMessage.textContent =
      "Choose locations and press COMPARE ALGORITHMS.";
  } catch {
    comparisonMessage.textContent =
      "Could not load campus locations. Check Flask and reload this page.";
  }
}


startComparison();