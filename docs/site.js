"use strict";
// Vanilla JS, no chart library: four small charts do not justify a CDN
// dependency's supply-chain and offline costs. Every share shown is a
// composition among the nine selected causes, not a mortality rate or
// individual risk.

const data = window.SITE_DATA;
const tooltip = document.getElementById("tooltip");

function pct(share) {
  return (share * 100).toFixed(share < 0.01 ? 2 : 1) + "%";
}

function attachTooltip(el, text) {
  el.setAttribute("aria-label", text);
  const show = () => {
    tooltip.textContent = text;
    tooltip.hidden = false;
    const rect = el.getBoundingClientRect();
    tooltip.style.left =
      Math.max(4, Math.min(rect.left, window.innerWidth - 300)) + "px";
    tooltip.style.top = (rect.bottom + 6) + "px";
  };
  const hide = () => { tooltip.hidden = true; };
  el.addEventListener("mouseenter", show);
  el.addEventListener("mouseleave", hide);
  el.addEventListener("focus", show);
  el.addEventListener("blur", hide);
}

function barRow(label, value, maxValue, valueText, tooltipText, alt) {
  const row = document.createElement("div");
  row.className = "bar-row";
  row.tabIndex = 0;
  const name = document.createElement("span");
  name.textContent = label;
  const track = document.createElement("div");
  track.className = "bar-track";
  const fill = document.createElement("div");
  fill.className = "bar-fill" + (alt ? " alt" : "");
  fill.style.width = maxValue > 0
    ? Math.max(0.5, (value / maxValue) * 100) + "%"
    : "0.5%";
  track.appendChild(fill);
  const val = document.createElement("span");
  val.className = "bar-value";
  val.textContent = valueText;
  row.append(name, track, val);
  attachTooltip(row, tooltipText);
  return row;
}

function makeTable(caption, headers, rows) {
  const table = document.createElement("table");
  const cap = document.createElement("caption");
  cap.textContent = caption;
  table.appendChild(cap);
  const head = document.createElement("tr");
  headers.forEach(([text, num]) => {
    const th = document.createElement("th");
    th.textContent = text;
    if (num) th.className = "num";
    head.appendChild(th);
  });
  table.appendChild(head);
  rows.forEach((cells) => {
    const tr = document.createElement("tr");
    cells.forEach(([text, num]) => {
      const td = document.createElement("td");
      td.textContent = text;
      if (num) td.className = "num";
      tr.appendChild(td);
    });
    table.appendChild(tr);
  });
  return table;
}

function fillSelect(select, labels) {
  labels.forEach((label, index) => {
    const option = document.createElement("option");
    option.value = String(index);
    option.textContent = label;
    select.appendChild(option);
  });
}

/* Q1: mean share per indicator bin, as an SVG line with focusable points. */

const q1Cause = document.getElementById("q1-cause");
const q1Indicator = document.getElementById("q1-indicator");
fillSelect(q1Cause, data.causes);
fillSelect(q1Indicator, data.q1.indicators.map((i) => i.label));

function binLabel(indicator, bin) {
  if (indicator.format === "hdi") {
    return "HDI " + bin.lo.toFixed(2) + "–" + bin.hi.toFixed(2);
  }
  if (indicator.format === "years") {
    return bin.lo + "–" + bin.hi + " years";
  }
  const money = (v) => "$" + (v >= 1000 ? (v / 1000) + "k" : v);
  return money(bin.lo) + "–" + money(bin.hi);
}

function renderQ1() {
  const causeIndex = Number(q1Cause.value);
  const indicator = data.q1.indicators[Number(q1Indicator.value)];
  const cause = data.causes[causeIndex];
  const bins = indicator.bins;
  const values = bins.map((b) => b.means[causeIndex]);
  const maxValue = Math.max(...values) * 1.15 || 1;

  document.getElementById("q1-summary").textContent =
    cause + ": mean share goes from " + pct(values[0]) + " in the lowest " +
    indicator.label + " bin to " + pct(values[values.length - 1]) +
    " in the highest (pooled 1990–2019, n = " + data.q1.n +
    " country-years; composition, not risk).";

  const W = 640, H = 300, L = 56, R = 16, T = 16, B = 44;
  const x = (i) => L + (i / Math.max(1, bins.length - 1)) * (W - L - R);
  const y = (v) => T + (1 - v / maxValue) * (H - T - B);
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("class", "line-chart");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label",
    "Line chart of mean " + cause + " share by " + indicator.label + " bin");

  const el = (name, attrs, text) => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", name);
    for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
    if (text) node.textContent = text;
    svg.appendChild(node);
    return node;
  };
  // Axes and y gridlines at 0, half, and max.
  for (const frac of [0, 0.5, 1]) {
    const v = maxValue * frac;
    el("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" });
    el("text", { x: L - 6, y: y(v) + 4, class: "axis", "text-anchor": "end" },
       pct(v));
  }
  el("polyline", {
    points: bins.map((b, i) => x(i) + "," + y(values[i])).join(" "),
    class: "series",
  });
  bins.forEach((bin, i) => {
    const label = binLabel(indicator, bin);
    const point = el("circle", {
      cx: x(i), cy: y(values[i]), r: 6, class: "point", tabindex: "0",
    });
    attachTooltip(point,
      label + ": mean " + cause + " share " + pct(values[i]) +
      " of deaths among the nine selected causes (composition, not " +
      "risk), across " + bin.n + " country-years.");
    if (i === 0 || i === bins.length - 1 || bins.length <= 10) {
      el("text", {
        x: x(i), y: H - B + 18, class: "axis",
        "text-anchor": i === 0 ? "start" : i === bins.length - 1 ? "end" : "middle",
      }, label.replace(/^HDI /, ""));
    }
  });
  el("text", { x: (L + W - R) / 2, y: H - 4, class: "axis",
               "text-anchor": "middle" }, indicator.label + " bin");

  document.getElementById("q1-chart").replaceChildren(svg);
  document.getElementById("q1-table").replaceChildren(makeTable(
    "Mean " + cause + " share by " + indicator.label +
      " bin (composition, not risk)",
    [[indicator.label + " bin", false], ["Country-years", true],
     ["Mean share", true]],
    bins.map((bin, i) => [[binLabel(indicator, bin), false],
                           [String(bin.n), true], [pct(values[i]), true]]),
  ));
}
q1Cause.addEventListener("change", renderQ1);
q1Indicator.addEventListener("change", renderQ1);

/* Q2: mean share per development group. */

const q2Grouping = document.getElementById("q2-grouping");
const q2Cause = document.getElementById("q2-cause");
fillSelect(q2Grouping, data.q2.groupings.map((g) => g.label));
fillSelect(q2Cause, data.causes);

function renderQ2() {
  const grouping = data.q2.groupings[Number(q2Grouping.value)];
  const causeIndex = Number(q2Cause.value);
  const cause = data.causes[causeIndex];
  const maxValue = Math.max(...grouping.groups.map((g) => g.means[causeIndex]));

  document.getElementById("q2-summary").textContent =
    grouping.definition + " A KNN classifier recovered this grouping " +
    "from the death ratio with " + (grouping.accuracy * 100).toFixed(1) +
    "% accuracy in the notebook — in-sample, so not a held-out estimate.";

  const chart = document.getElementById("q2-chart");
  chart.replaceChildren(...grouping.groups.map((group) => barRow(
    group.label, group.means[causeIndex], maxValue, pct(group.means[causeIndex]),
    group.label + ": mean " + cause + " share " + pct(group.means[causeIndex]) +
      " of deaths among the nine selected causes (composition, not risk), " +
      "across " + group.n + " country-years.",
  )));
  document.getElementById("q2-table").replaceChildren(makeTable(
    "Mean " + cause + " share by " + grouping.label.toLowerCase() +
      " (composition, not risk)",
    [["Group", false], ["Country-years", true], ["Mean share", true]],
    grouping.groups.map((g) => [[g.label, false], [String(g.n), true],
                                 [pct(g.means[causeIndex]), true]]),
  ));
}
q2Grouping.addEventListener("change", renderQ2);
q2Cause.addEventListener("change", renderQ2);

/* Q3: distance from the reference ratio. */

const q3View = document.getElementById("q3-view");
const q3Count = document.getElementById("q3-count");

function renderQ3() {
  const count = Number(q3Count.value);
  document.getElementById("q3-count-output").textContent = String(count);
  const ranked = data.q3.ranked;
  const slice = q3View.value === "closest"
    ? ranked.slice(0, count)
    : ranked.slice(-count).reverse();
  const maxValue = Math.max(...slice.map((e) => e.distance));

  document.getElementById("q3-summary").textContent =
    (q3View.value === "closest" ? "Closest" : "Farthest") + " " + count +
    " of " + ranked.length + " ranked countries/territories, 2019. " +
    "Reference: mean ratio of " + data.q3.referenceCountries.join(", ") +
    " (largest reference shares: neoplasms " + pct(data.q3.reference[3]) +
    ", cardiovascular " + pct(data.q3.reference[2]) + ").";

  const chart = document.getElementById("q3-chart");
  chart.replaceChildren(...slice.map((entry) => barRow(
    entry.country, entry.distance, maxValue, entry.distance.toFixed(3),
    entry.country + ", 2019: distance " + entry.distance.toFixed(3) +
      " from the reference ratio. " +
      (entry.hdi === null ? "HDI not available. "
                          : "HDI " + entry.hdi.toFixed(3) + ". ") +
      (entry.life === null ? "Life expectancy not available."
                           : "Life expectancy " + entry.life + " years."),
    q3View.value === "farthest",
  )));
  document.getElementById("q3-table").replaceChildren(makeTable(
    "Euclidean distance from the 2019 reference ratio",
    [["Country/territory", false], ["Distance", true], ["HDI", true],
     ["Life expectancy", true]],
    slice.map((e) => [[e.country, false], [e.distance.toFixed(3), true],
                       [e.hdi === null ? "—" : e.hdi.toFixed(3), true],
                       [e.life === null ? "—" : String(e.life), true]]),
  ));
}
q3View.addEventListener("change", renderQ3);
q3Count.addEventListener("input", renderQ3);

/* Q4: linear vs KNN MSE. */

const q4Metric = document.getElementById("q4-metric");

function renderQ4() {
  const metric = q4Metric.value;
  const countries = data.q4.countries;
  const maxValue = Math.max(...countries.flatMap(
    (c) => [c.linear[metric], c.knn[metric]]));
  const sci = (v) => v.toExponential(2);

  document.getElementById("q4-summary").textContent = metric === "holdout"
    ? "2019 holdout: KNN error is lower than linear regression for all " +
      "four countries. Trained per country on years before 2019."
    : "Cross-validation over the training years: the picture is mixed — " +
      "KNN is lower for Nigeria and Thailand, higher for the United " +
      "States and Germany. Hover a bar for the ± standard deviation.";

  const chart = document.getElementById("q4-chart");
  const rows = [];
  for (const country of countries) {
    const heading = document.createElement("h3");
    heading.className = "group-heading";
    heading.textContent = country.country;
    rows.push(heading);
    for (const [key, label, alt] of [["linear", "Linear regression", true],
                                     ["knn", "KNN", false]]) {
      const result = country[key];
      const std = metric === "cv"
        ? " (± " + sci(result.cvStd) + " across folds)" : "";
      rows.push(barRow(
        label, result[metric], maxValue, sci(result[metric]),
        country.country + ", " + label + ": " +
          (metric === "holdout" ? "2019 holdout" : "cross-validation") +
          " MSE " + sci(result[metric]) + std +
          " across the nine predicted shares; shorter is better.",
        alt,
      ));
    }
  }
  chart.replaceChildren(...rows);
  document.getElementById("q4-table").replaceChildren(makeTable(
    "Mean squared error across the nine predicted 2019 shares",
    [["Country", false], ["Linear regression", true], ["KNN", true]],
    countries.map((c) => [[c.country, false],
                           [sci(c.linear[metric]), true],
                           [sci(c.knn[metric]), true]]),
  ));
}
q4Metric.addEventListener("change", renderQ4);

renderQ1();
renderQ2();
renderQ3();
renderQ4();
