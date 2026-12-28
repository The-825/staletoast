const type = document.body.dataset.catalog;
const escapeHtml = (value = "") => String(value).replace(/[&<>'"]/g, char => ({
  "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;"
}[char]));
const APPRAISAL_STATES = ["automated-screen", "source-screened"];
let items = [];
let claimsById = {};
let hot100Positions = {};
let page = 1;
let tableView = false;

const $ = selector => document.querySelector(selector);
const label = CatalogUI.titleCase;
const isAutomated = CatalogUI.isAutomated;
const detailLink = (kind, id, text) =>
  `<a href="detail.html?type=${kind}&id=${encodeURIComponent(id)}">${escapeHtml(text)}</a>`;
const safeHttps = value => {
  const raw = String(value ?? "").trim();
  return /^https:\/\/[^\s"'<>]+$/i.test(raw) ? raw : "";
};
const claimLinks = claims => claims.map(claim => `<a class="pill" href="claims.html#${encodeURIComponent(String(claim).toLowerCase())}">${escapeHtml(EvidenceTopics.label(claim))}</a>`).join("");
const fact = (name, value, note = "") => `<div><dt>${escapeHtml(name)}</dt><dd>${value}${note ? `<small>${escapeHtml(note)}</small>` : ""}</dd></div>`;
const hotBadge = item => {
  const pos = hot100Positions[item.id];
  if (!pos) return "";
  const q = encodeURIComponent(item.title || item.repository || "");
  const qs = type === "repositories" ? `?kind=repositories&q=${q}` : `?q=${q}`;
  return `<a class="pill hot-pill" href="charts.html${qs}">Hot 100 #${escapeHtml(pos)}</a>`;
};

function researchCard(item) {
  const automated = isAutomated(item);
  const depth = CatalogUI.researchDepth(item);
  const directness = CatalogUI.directnessText(item);
  const order = automated ? "Not ranked, awaiting appraisal" : `${item.evidenceOrder} of ${item.evidenceOrderCount}`;
  const sourceHref = safeHttps(item.url);
  return `<article class="record-card" data-record="${escapeHtml(item.id)}">
    <p class="badges"><span class="pill depth">${escapeHtml(depth.label)}</span>${hotBadge(item)}${item.record_state === "candidate-not-promoted" ? '<span class="pill">Candidate, not promoted</span>' : ""}</p>
    <h3>${detailLink("research", item.id, item.title)}</h3>
    <p class="finding">${escapeHtml(EvidenceTopics.text(item.finding))}</p>
    <dl class="facts">
      ${fact("Directness", escapeHtml(directness.short), directness.note)}
      ${fact("Time span", escapeHtml(CatalogUI.horizonText(item)))}
      ${fact("Evidence family", escapeHtml(item.familyLabel))}
      ${fact("Recorded order", escapeHtml(order), "Sorted by directness, then time span. Not a quality score.")}
      ${fact("Publication or review date", "Not recorded", "Check the original source for its date.")}
    </dl>
    ${item.claims.length ? `<p class="topics"><span class="topics-label">Topics</span> ${claimLinks(item.claims)}</p>` : ""}
    <p class="card-actions">${detailLink("research", item.id, "View profile")}${sourceHref ? ` <a class="button secondary" href="${escapeHtml(sourceHref)}">Open original source</a>` : ""}</p>
    <details class="reference"><summary>Reference details</summary>
      <p>${escapeHtml(depth.note)}</p>
      <p>Review number: <code>${escapeHtml(item.id)}</code></p>
      <p>Family code: <code>${escapeHtml(item.family)}</code></p>
      <p>Review depth: <code>${escapeHtml(item.review_depth)}</code></p>
      <p>Citation signal: ${escapeHtml(item.citationSignal)}</p>
    </details>
  </article>`;
}

function repositoryCard(item) {
  const automated = isAutomated(item);
  const depth = CatalogUI.repositoryDepth(item);
  const stars = item.stars_observed === null || item.stars_observed === undefined ? "Not collected" : `${Number(item.stars_observed).toLocaleString()} stars`;
  const starsNote = item.stars_observed === null || item.stars_observed === undefined ? "" : `Observed ${CatalogUI.dateOrNotRecorded(item.starsObservedDate)}. Popularity only, not quality.`;
  const mechanisms = automated
    ? `All ${item.mechanismTotal} unknown`
    : `${item.visibleMechanisms} visible, ${item.partialMechanisms} partial, ${item.unknownMechanisms} unknown, of ${item.mechanismTotal}`;
  const sourceHref = safeHttps(item.url);
  return `<article class="record-card" data-record="${escapeHtml(item.id)}">
    <p class="badges"><span class="pill depth">${escapeHtml(depth.label)}</span>${hotBadge(item)}${automated ? '<span class="pill">Unvetted third-party repository</span>' : ""}</p>
    <h3>${detailLink("repositories", item.id, item.repository)}</h3>
    <p class="finding">${escapeHtml(EvidenceTopics.text(item.evidence_note))}</p>
    <dl class="facts">
      ${fact("Category", escapeHtml(label(item.category)))}
      ${fact("Stars", escapeHtml(stars), starsNote)}
      ${fact("Mechanisms", escapeHtml(mechanisms), automated ? "Not appraised. Awaiting human review." : "Recorded from the evidence listed under reference details.")}
      ${fact("Source snapshot", escapeHtml(CatalogUI.dateOrNotRecorded(item.snapshot_date)), "The date the repository state was captured.")}
      ${fact(automated ? "Screen recorded" : "Review recorded", escapeHtml(CatalogUI.dateOrNotRecorded(item.lastReviewed)), "A metadata or README screen is not a full appraisal.")}
    </dl>
    ${item.claims.length ? `<p class="topics"><span class="topics-label">Topics</span> ${claimLinks(item.claims)}</p>` : ""}
    <p class="card-actions">${detailLink("repositories", item.id, "View profile")}${sourceHref ? ` <a class="button secondary" href="${escapeHtml(sourceHref)}">${automated ? "Open GitHub repository (unvetted)" : "Open GitHub repository"}</a>` : ""}</p>
    <details class="reference"><summary>Reference details</summary>
      <p>${escapeHtml(depth.note)}</p>
      <p>Record ID: <code>${escapeHtml(item.id)}</code></p>
      <p>Snapshot commit: <code>${escapeHtml(item.snapshot_commit ?? "not recorded")}</code></p>
      <p>Evidence depth: <code>${escapeHtml(item.evidence_depth)}</code></p>
      <p>Evidence pointer: <code>${escapeHtml(item.evidence_pointer ?? "not recorded")}</code></p>
    </details>
  </article>`;
}

function researchRow(item) {
  const automated = isAutomated(item);
  const directness = CatalogUI.directnessText(item);
  return `<tr data-record="${escapeHtml(item.id)}">
    <td class="rank">${escapeHtml(item.id)}</td>
    <td class="rank">${automated ? "Unranked<br><small>(awaiting appraisal)</small>" : `${item.evidenceOrder}<small> / ${item.evidenceOrderCount}</small>`}</td>
    <td><strong>${detailLink("research", item.id, item.title)}</strong>${item.record_state === "candidate-not-promoted" ? '<br><span class="pill">Candidate, not promoted</span>' : ""}<br><span class="pill">${escapeHtml(CatalogUI.researchDepth(item).label)}</span><br><a href="${escapeHtml(item.url)}">Original source</a></td>
    <td><strong>${automated ? "Not appraised" : `${item.directnessValue} / 3`}</strong>${automated ? "" : `<br><span class="pill">${escapeHtml(directness.short)}</span>`}</td>
    <td><strong>${automated ? "Not appraised" : `${item.horizonValue} / 3`}</strong>${automated ? "" : `<br><span class="pill">${escapeHtml(CatalogUI.horizonText(item))}</span>`}</td>
    <td><strong>${item.claimCount}</strong><br>${claimLinks(item.claims)}</td>
    <td>${escapeHtml(item.citationSignal)}</td>
    <td>${escapeHtml(EvidenceTopics.text(item.finding))}</td>
    <td>${escapeHtml(EvidenceTopics.text(item.impact))}</td>
    <td>${escapeHtml(EvidenceTopics.text(item.flags))}</td>
  </tr>`;
}

function repositoryRow(item) {
  const popularity = item.popularityOrder ? `${item.popularityOrder}<small> / ${item.popularityCount}</small>` : "Not collected";
  const categoryRank = item.categoryPopularityOrder ? `${item.categoryPopularityOrder} / ${item.categoryPopularityCount}` : "Not collected";
  const stars = item.stars_observed === null ? "Not collected" : `<strong>${Number(item.stars_observed).toLocaleString()}</strong><br><small>observed ${escapeHtml(item.starsObservedDate)}</small>`;
  const automated = isAutomated(item);
  return `<tr data-record="${escapeHtml(item.id)}">
    <td class="rank">${popularity}</td>
    <td><strong>${detailLink("repositories", item.id, item.repository)}</strong>${automated ? '<br><span class="pill">Unvetted third-party repository</span>' : ""}<br><a href="${escapeHtml(item.url)}">GitHub repository</a></td>
    <td><strong>${categoryRank}</strong></td>
    <td><span class="pill">${escapeHtml(label(item.category))}</span></td>
    <td>${escapeHtml(label(item.selection_aspect))}</td>
    <td>${stars}</td>
    <td><strong>${item.visibleMechanisms} / ${item.mechanismTotal}</strong> visible<br><strong>${item.partialMechanisms} / ${item.mechanismTotal}</strong> partial<br><strong>${item.unknownMechanisms} / ${item.mechanismTotal}</strong> unknown</td>
    <td><strong>${item.claimCount}</strong><br>${claimLinks(item.claims)}</td>
    <td><strong>${automated ? "Screen recorded" : "Review recorded"} ${escapeHtml(item.lastReviewed)}</strong><br><span class="pill">${escapeHtml(CatalogUI.repositoryDepth(item).label)}</span></td>
    <td>${escapeHtml(EvidenceTopics.text(item.evidence_note))}</td>
  </tr>`;
}

const selectedText = selector => {
  const control = $(selector);
  return control.options[control.selectedIndex].text;
};
const currentState = () => ({
  query: $("#search").value, filter: $("#filter").value, theme: $("#theme").value,
  claim: $("#claim").value, depth: $("#depth").value, sort: $("#sort").value
});

function visibleRecord(id) {
  const selector = tableView ? "tbody tr" : "#cards article";
  return Array.from(document.querySelectorAll(selector)).find(row => row.dataset.record === id);
}

function focusRecord(id, control) {
  const row = visibleRecord(id);
  const target = row && Array.from(row.querySelectorAll("a, summary")).find(node =>
    control ? node.getAttribute("href") === control.getAttribute("href") : node.matches('a[href^="detail.html"]'));
  (target || row?.querySelector('a[href^="detail.html"]') || $("#results")).focus();
}

function render(returnId) {
  // Read only the current page. Hidden cards also carry state during table view.
  const expanded = new Set(Array.from(document.querySelectorAll("#cards details[open]"),
    details => details.closest("article").dataset.record));
  const activeControl = document.activeElement;
  const focusedId = activeControl?.closest("[data-record]")?.dataset.record;
  const state = currentState();
  const matches = CatalogUI.sortItems(CatalogUI.filterItems(type, items, state, id => EvidenceTopics.label(id)), state.sort);
  const position = returnId && matches.findIndex(item => item.id === returnId);
  if (returnId && position >= 0) page = Math.floor(position / Number($("#page-size").value)) + 1;
  const range = CatalogUI.paginate(matches.length, page, Number($("#page-size").value));
  page = range.page;
  const visible = matches.slice(range.start ? range.start - 1 : 0, range.end);
  $("#cards").innerHTML = visible.map(type === "research" ? researchCard : repositoryCard).join("");
  $("tbody").innerHTML = visible.map(type === "research" ? researchRow : repositoryRow).join("");
  for (const details of document.querySelectorAll("#cards details")) {
    details.open = expanded.has(details.closest("article").dataset.record);
  }
  const count = CatalogUI.countText(items.length, matches.length, range, type === "research" ? "research records" : "repositories");
  if ($("#count").textContent !== count) $("#count").textContent = count;
  const filterDescriptors = [
    {selector: "#search", name: "Search", value: state.query.trim(), text: `"${state.query.trim()}"`},
    {selector: "#filter", name: type === "research" ? "Directness" : "Category", value: state.filter, text: state.filter ? selectedText("#filter") : ""},
    {selector: "#theme", name: type === "research" ? "Evidence family" : "Repository status", value: state.theme, text: state.theme ? selectedText("#theme") : ""},
    {selector: "#claim", name: "Topic", value: state.claim, text: state.claim ? selectedText("#claim") : ""},
    {selector: "#depth", name: "Evidence depth", value: state.depth, text: state.depth ? selectedText("#depth") : ""}
  ];
  const active = CatalogUI.activeFilters(filterDescriptors);
  $("#filter-summary").textContent = CatalogUI.filterSummaryText(active);
  const activeDescriptors = filterDescriptors.filter(entry => String(entry.value || "").trim());
  const chipsContainer = $("#active-filter-chips");
  chipsContainer.hidden = activeDescriptors.length === 0;
  chipsContainer.innerHTML = activeDescriptors.map(entry =>
    `<button type="button" class="filter-chip" data-clear="${escapeHtml(entry.selector)}" aria-label="Remove ${escapeHtml(entry.name)} filter">${escapeHtml(entry.name)}: ${escapeHtml(entry.text)} <span aria-hidden="true">&times;</span></button>`
  ).join("");
  $("#reset").disabled = active.length === 0 && state.sort === "rank";
  $("#empty").hidden = matches.length > 0;
  $("#pager").hidden = matches.length === 0;
  $("#prev").disabled = !range.hasPrev;
  $("#next").disabled = !range.hasNext;
  $("#page-status").textContent = `Page ${range.page} of ${range.pages}`;
  $("#cards").hidden = tableView || matches.length === 0;
  $("#table-view").hidden = !tableView || matches.length === 0;
  if (returnId) focusRecord(returnId);
  else if (focusedId) focusRecord(focusedId, activeControl);
}

function addOptions(control, pairs) {
  control.innerHTML += pairs.map(([value, text]) => `<option value="${escapeHtml(value)}">${escapeHtml(text)}</option>`).join("");
}

function depthOptionText(value) {
  if (type === "research") {
    return value === "abstract-only"
      ? "Abstract only (includes relevance checks awaiting appraisal)"
      : CatalogUI.researchDepth({review_depth: value}).label;
  }
  return CatalogUI.repositoryDepth({evidence_depth: value}).label;
}

function resetFilters() {
  for (const selector of ["#search", "#filter", "#theme", "#claim", "#depth"]) $(selector).value = "";
  $("#sort").value = "rank";
  page = 1;
  syncLocation();
  render();
  $("#search").focus();
}

function hasOptionValue(control, candidate) {
  if (!candidate || !control) return false;
  return Array.from(control.options || []).some(opt => opt.value === candidate);
}

function applyLocationFilters() {
  if (typeof location === "undefined" || !location.search) return;
  const params = new URLSearchParams(location.search);
  const query = (params.get("q") || params.get("query") || "").trim();
  if (query) $("#search").value = query.slice(0, 200);
  const claimParam = (params.get("claim") || "").trim().toUpperCase();
  if (hasOptionValue($("#claim"), claimParam)) $("#claim").value = claimParam;
  const filterParam = (params.get("filter") || "").trim();
  if (hasOptionValue($("#filter"), filterParam)) $("#filter").value = filterParam;
  const themeParam = (params.get("theme") || "").trim();
  if (hasOptionValue($("#theme"), themeParam)) $("#theme").value = themeParam;
  const depthParam = (params.get("depth") || "").trim();
  if (hasOptionValue($("#depth"), depthParam)) $("#depth").value = depthParam;
  const sortParam = (params.get("sort") || "").trim();
  if (hasOptionValue($("#sort"), sortParam)) $("#sort").value = sortParam;
}

function syncLocation() {
  if (typeof history === "undefined" || typeof history.replaceState !== "function" || typeof location === "undefined") return;
  const state = currentState();
  const params = new URLSearchParams();
  // Typed searches belong to this history entry, never to a copied URL.
  if (state.filter) params.set("filter", state.filter);
  if (state.theme) params.set("theme", state.theme);
  if (state.claim) params.set("claim", state.claim);
  if (state.depth) params.set("depth", state.depth);
  if (state.sort && state.sort !== "rank") params.set("sort", state.sort);
  const queryString = params.toString();
  const base = location.pathname || `${type}.html`;
  try {
    history.replaceState({catalog: type, query: state.query}, "", `${base}${queryString ? `?${queryString}` : ""}${location.hash || ""}`);
  } catch {
    // Rate limits on history writes must not interrupt filtering.
  }
}

function goToPage(delta) {
  page += delta;
  render();
  $("#results").focus({preventScroll: true});
  $("#results").scrollIntoView({block: "start"});
}

function setView(table, returnId) {
  tableView = table;
  $("#view-toggle").textContent = table ? "Show cards" : "Show comparison table";
  $("#view-toggle").setAttribute("aria-pressed", String(table));
  render(returnId);
}

function rememberProfile(event) {
  const link = event.target.closest('a[href^="detail.html"]');
  if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
  try {
    history.replaceState({
      catalog: type, ...currentState(), record: link.closest("[data-record]").dataset.record,
      page, size: $("#page-size").value, tableView
    }, "");
  } catch {
    // History restrictions must not prevent following a profile link.
  }
}

async function catalog() {
  if (!type) return;
  const response = await fetch(`data/${type}.json`);
  if (!response.ok) throw new Error("Catalog data unavailable");
  items = await response.json();
  if (items.some(item => !APPRAISAL_STATES.includes(item.appraisal_state))) throw new Error("Unknown appraisal state");
  if (type === "research") {
    $(".catalog-head .eyebrow").textContent = `Research · ${items.length} records`;
    const automated = items.filter(isAutomated).length;
    $(".catalog-head .lede").textContent =
      `${items.length - automated} records carry a recorded source screen, grade and order. ${automated} are abstract relevance checks awaiting appraisal: they have no directness or horizon grade and are listed after the others. A screen finds material to read. It does not validate a finding, and no record here is treated as fully appraised unless its profile says so.`;
  } else {
    const detailed = items.filter(item => item.evidence_depth === "readme-screened").length;
    const portable = items.filter(item => item.evidence_depth === "source-assessment").length;
    const relevance = items.filter(item => item.evidence_depth === "readme-relevance-screened").length;
    if (detailed + portable + relevance !== items.length) throw new Error("Unknown repository evidence depth");
    $(".catalog-head .eyebrow").textContent = `Repositories · ${items.length} records`;
    $(".catalog-head .lede").textContent =
      `${detailed} were README screened against a pinned revision, ${portable} are portable records (identity and provenance only), and ${relevance} are README relevance checks awaiting appraisal and are unvetted third-party repositories. Mechanisms stay unknown until a human appraises them. Stars are popularity only and do not establish quality.`;
  }
  const [claims, chartsPayload] = await Promise.all([
    fetch("data/claims.json").then(result => result.json()),
    fetch("data/charts.json").then(result => result.ok ? result.json() : null).catch(() => null)
  ]);
  EvidenceTopics.install(claims);
  claimsById = Object.fromEntries(claims.map(item => [item.id, item]));
  if (chartsPayload && chartsPayload.latest && chartsPayload.latest.charts && chartsPayload.latest.charts[type]) {
    hot100Positions = Object.fromEntries(chartsPayload.latest.charts[type].entries.map(entry => [entry.id, entry.position]));
  }
  if (type === "research") {
    addOptions($("#filter"), ["D3", "D2", "D1", "D0"].map(key => [key, CatalogUI.DIRECTNESS[key].name]));
    if (items.some(isAutomated)) addOptions($("#filter"), [[CatalogUI.UNAPPRAISED, "Awaiting appraisal (no grade yet)"]]);
    const families = new Map(items.map(item => [item.family, item.familyLabel]));
    addOptions($("#theme"), [...families].sort((a, b) => a[1].localeCompare(b[1])));
  } else {
    addOptions($("#filter"), [...new Set(items.map(item => item.category))].sort().map(value => [value, label(value)]));
    addOptions($("#theme"), [...new Set(items.map(item => item.lifecycle))].sort().map(value => [value, label(value)]));
  }
  const claimIds = new Set([...claims.map(item => item.id), ...items.flatMap(item => item.claims)]);
  addOptions($("#claim"), [...claimIds].sort().map(value => [value, EvidenceTopics.label(value)]));
  addOptions($("#depth"), [...new Set(items.map(item => CatalogUI.depthValue(type, item)))].sort().map(value => [value, depthOptionText(value)]));
  applyLocationFilters();
  for (const selector of ["#search", "#filter", "#theme", "#claim", "#depth", "#sort", "#page-size"]) {
    $(selector).addEventListener(selector === "#search" ? "input" : "change", () => { page = 1; syncLocation(); render(); });
  }
  $("#reset").addEventListener("click", resetFilters);
  $("#empty-reset").addEventListener("click", resetFilters);
  $("#active-filter-chips").addEventListener("click", event => {
    const button = event && event.target && typeof event.target.closest === "function" ? event.target.closest("button[data-clear]") : null;
    if (!button) return;
    const selector = button.getAttribute("data-clear");
    if (!selector || !$(selector)) return;
    $(selector).value = "";
    page = 1;
    syncLocation();
    render();
    $(selector).focus();
  });
  $("#prev").addEventListener("click", () => goToPage(-1));
  $("#next").addEventListener("click", () => goToPage(1));
  $("#view-toggle").addEventListener("click", () => setView(!tableView));
  $("#results").addEventListener("click", rememberProfile);
  const saved = typeof history !== "undefined" && history.state;
  if (saved && saved.catalog === type) {
    $("#search").value = saved.query;
    for (const key of ["filter", "theme", "claim", "depth", "sort"]) {
      const control = $("#" + key);
      if (saved[key] === "" || hasOptionValue(control, saved[key])) control.value = saved[key];
    }
    if (hasOptionValue($("#page-size"), saved.size)) $("#page-size").value = saved.size;
    page = saved.page || 1;
    setView(Boolean(saved.tableView), saved.record);
  } else render();
}

catalog().catch(() => {
  $("#count").textContent = "The catalog could not load.";
  $("#load-error").hidden = false;
  $("#empty").hidden = true;
  for (const control of document.querySelectorAll(".catalog-controls input, .catalog-controls select, .catalog-controls button")) control.disabled = true;
});
