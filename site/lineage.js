"use strict";
const escLineage = (value = "") => String(value ?? "").replace(/[&<>'"]/g, character => ({"&":"&amp;","<":"&lt;",">":"&gt;","'":"&#39;",'"':"&quot;"}[character]));
const LINEAGE_LABELS = {shipped: "Shipped", docketed: "Docketed", bookmark: "Bookmark", passed: "Passed"};

function lineageCard(row) {
  const batch = row.scout_batch ? `<p><small>Scout batch: ${escLineage(row.scout_batch)}</small></p>` : "";
  const url = /^https:\/\//.test(row.url) ? row.url : "#";
  return `<article class="record-card" data-status="${escLineage(row.status)}"><p class="badges"><span class="pill depth">${escLineage(LINEAGE_LABELS[row.status] || row.status)}</span><span class="pill">${escLineage(row.date)}</span></p><h3><a href="${escLineage(url)}" rel="noopener">${escLineage(row.label)}</a></h3><p>${escLineage(row.concept)}</p>${batch}</article>`;
}

function lineageMatches(row, query, status) {
  if (status && row.status !== status) return false;
  if (!query) return true;
  return [row.label, row.url, row.concept, row.scout_batch || ""].join(" ").toLowerCase().includes(query);
}

async function loadLineagePage() {
  const list = document.querySelector("#lineage");
  try {
    const response = await fetch("data/sources-we-built-on.json");
    if (!response.ok) throw new Error("Lineage unavailable");
    const record = await response.json();
    const rows = record.rows;
    const counts = record.counts;
    const parts = Object.keys(LINEAGE_LABELS).map(key => `${counts[key]} ${LINEAGE_LABELS[key].toLowerCase()}`);
    document.querySelector("#lineage-counts").textContent = `${record.total} sources as of ${record.as_of}: ${parts.join(", ")}. Recorded ${record.recorded}.`;
    const definitions = Object.keys(LINEAGE_LABELS).map(key => `<li><strong>${escLineage(LINEAGE_LABELS[key])}:</strong> ${escLineage(record.status_definitions[key])}</li>`).join("");
    document.querySelector("#lineage-principles").innerHTML = `<p class="eyebrow">Two principles</p><h2>${escLineage(record.principle)}</h2><p>${escLineage(record.docket_rule)}</p><ul class="plain-list">${definitions}</ul><p><small>${escLineage(record.provenance)}</small></p>`;
    const chips = document.querySelector("#status-chips");
    chips.innerHTML = [["", `All (${record.total})`], ...Object.keys(LINEAGE_LABELS).map(key => [key, `${LINEAGE_LABELS[key]} (${counts[key]})`])]
      .map(([key, label]) => `<button class="filter-chip" type="button" data-status="${escLineage(key)}" aria-pressed="${key === "" ? "true" : "false"}">${escLineage(label)}</button>`).join("");
    const search = document.querySelector("#search");
    let status = "";
    const render = () => {
      const query = search.value.trim().toLowerCase();
      const shown = rows.filter(row => lineageMatches(row, query, status));
      list.innerHTML = shown.map(lineageCard).join("");
      document.querySelector("#count").textContent = `Showing ${shown.length} of ${rows.length} sources.`;
      document.querySelector("#empty").hidden = shown.length > 0;
    };
    chips.querySelectorAll(".filter-chip").forEach(chip => chip.addEventListener("click", () => {
      status = chip.dataset.status;
      chips.querySelectorAll(".filter-chip").forEach(other => other.setAttribute("aria-pressed", other === chip ? "true" : "false"));
      render();
    }));
    search.addEventListener("input", render);
    render();
  } catch {
    list.textContent = "The lineage record could not load. Use the public repository record instead.";
  }
}

if (typeof document !== "undefined" && document.querySelector("#lineage")) {
  loadLineagePage();
}
