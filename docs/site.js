"use strict";
// Vanilla JS + HTML bars (no chart library): the chart is ten bars, so a
// CDN dependency would add supply-chain and offline costs for nothing.
// Every value shown is a composition share among the nine selected
// causes, not a mortality rate or individual risk.

const data = window.SITE_DATA;
const causeSelect = document.getElementById("cause");
const yearInput = document.getElementById("year");
const yearOutput = document.getElementById("year-output");
const summary = document.getElementById("summary");
const chart = document.getElementById("chart");
const tableWrap = document.getElementById("table-wrap");
const tooltip = document.getElementById("tooltip");

function pct(share) {
  return (share * 100).toFixed(share < 0.01 ? 2 : 1) + "%";
}

function tooltipText(entry, causeName, year) {
  const hdi = entry.hdi === null || entry.hdi === undefined
    ? "HDI not available"
    : "HDI " + entry.hdi.toFixed(3);
  return entry.country + ", " + year + ": " + pct(entry.share) +
    " of deaths among the nine selected causes were " + causeName +
    " (composition, not risk). " + hdi + ".";
}

function barRow(entry, causeName, year, maxShare, kind) {
  const row = document.createElement("div");
  row.className = "bar-row";
  row.tabIndex = 0;
  row.setAttribute("aria-label", tooltipText(entry, causeName, year));

  const name = document.createElement("span");
  name.textContent = entry.country;

  const track = document.createElement("div");
  track.className = "bar-track";
  const fill = document.createElement("div");
  fill.className = "bar-fill" + (kind === "bottom" ? " bottom" : "");
  fill.style.width = maxShare > 0
    ? Math.max(0.5, (entry.share / maxShare) * 100) + "%"
    : "0.5%";
  track.appendChild(fill);

  const value = document.createElement("span");
  value.className = "bar-value";
  value.textContent = pct(entry.share);

  row.append(name, track, value);

  const show = () => {
    tooltip.textContent = tooltipText(entry, causeName, year);
    tooltip.hidden = false;
    const rect = row.getBoundingClientRect();
    tooltip.style.left = Math.min(rect.left, window.innerWidth - 300) + "px";
    tooltip.style.top = (rect.bottom + 6) + "px";
  };
  const hide = () => { tooltip.hidden = true; };
  row.addEventListener("mouseenter", show);
  row.addEventListener("mouseleave", hide);
  row.addEventListener("focus", show);
  row.addEventListener("blur", hide);
  return row;
}

function render() {
  const cause = data.causes[Number(causeSelect.value)];
  const year = yearInput.value;
  yearOutput.textContent = year;
  const slice = cause.years[year];
  const maxShare = slice.top[0].share;

  summary.textContent =
    cause.name + ", " + year + ": median share across " + slice.n +
    " countries/territories was " + pct(slice.median) +
    " of deaths among the nine selected causes (composition, not risk).";

  chart.replaceChildren();
  for (const [kind, heading] of [
    ["top", "Five largest shares"],
    ["bottom", "Five smallest shares"],
  ]) {
    const h = document.createElement("h3");
    h.className = "group-heading";
    h.textContent = heading;
    chart.appendChild(h);
    for (const entry of slice[kind]) {
      chart.appendChild(barRow(entry, cause.name, year, maxShare, kind));
    }
  }

  const table = document.createElement("table");
  const caption = document.createElement("caption");
  caption.textContent =
    cause.name + ", " + year +
    " — share of deaths among the nine selected causes (composition, not risk)";
  table.appendChild(caption);
  const head = document.createElement("tr");
  for (const [text, num] of [["Group", false], ["Country/territory", false],
                             ["Share", true], ["HDI", true]]) {
    const th = document.createElement("th");
    th.textContent = text;
    if (num) th.className = "num";
    head.appendChild(th);
  }
  table.appendChild(head);
  for (const [kind, label] of [["top", "Largest"], ["bottom", "Smallest"]]) {
    for (const entry of slice[kind]) {
      const tr = document.createElement("tr");
      const cells = [
        [label, false],
        [entry.country, false],
        [pct(entry.share), true],
        [entry.hdi === null || entry.hdi === undefined
          ? "—" : entry.hdi.toFixed(3), true],
      ];
      for (const [text, num] of cells) {
        const td = document.createElement("td");
        td.textContent = text;
        if (num) td.className = "num";
        tr.appendChild(td);
      }
      table.appendChild(tr);
    }
  }
  tableWrap.replaceChildren(table);
}

data.causes.forEach((cause, index) => {
  const option = document.createElement("option");
  option.value = String(index);
  option.textContent = cause.name;
  causeSelect.appendChild(option);
});
yearInput.min = String(data.years[0]);
yearInput.max = String(data.years[data.years.length - 1]);
yearInput.value = String(data.years[data.years.length - 1]);

causeSelect.addEventListener("change", render);
yearInput.addEventListener("input", render);
render();
