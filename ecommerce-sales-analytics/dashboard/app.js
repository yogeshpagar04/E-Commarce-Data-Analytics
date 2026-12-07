/* Interactive E-Commerce BI Dashboard Logic (100% client-side, zero external dependencies) */

const state = {
  data: null,
  dateFrom: "",
  dateTo: "",
  region: "ALL",
  category: "ALL",
  segment: "ALL",
};

const fmtCurrency = (v) =>
  (v < 0 ? "-$" : "$") +
  Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const fmtCompactMoney = (v) => {
  const abs = Math.abs(v);
  const sign = v < 0 ? "-" : "";
  if (abs >= 1e6) return `${sign}$${(abs / 1e6).toFixed(2)}M`;
  if (abs >= 1e3) return `${sign}$${(abs / 1e3).toFixed(1)}K`;
  return `${sign}$${abs.toFixed(0)}`;
};

const fmtInt = (v) => Math.round(v).toLocaleString("en-US");
const fmtPct = (v) => `${v.toFixed(2)}%`;

const marginBadgeClass = (m) => (m >= 16 ? "badge-good" : m >= 8 ? "badge-warn" : "badge-bad");

const tooltipEl = document.getElementById("tooltip");

function showTooltip(evt, html) {
  tooltipEl.innerHTML = html;
  tooltipEl.style.opacity = "1";
  tooltipEl.setAttribute("aria-hidden", "false");
  const x = Math.min(window.innerWidth - 240, evt.clientX + 14);
  const y = Math.min(window.innerHeight - 120, evt.clientY + 14);
  tooltipEl.style.left = `${x}px`;
  tooltipEl.style.top = `${y}px`;
}

function hideTooltip() {
  tooltipEl.style.opacity = "0";
  tooltipEl.setAttribute("aria-hidden", "true");
}

function populateControls() {
  const { meta, lookups } = state.data;
  const dateFromEl = document.getElementById("dateFrom");
  const dateToEl = document.getElementById("dateTo");

  dateFromEl.min = meta.min_date;
  dateFromEl.max = meta.max_date;
  dateToEl.min = meta.min_date;
  dateToEl.max = meta.max_date;
  dateFromEl.value = meta.min_date;
  dateToEl.value = meta.max_date;
  state.dateFrom = meta.min_date;
  state.dateTo = meta.max_date;

  document.getElementById("metaSummary").textContent =
    `${fmtInt(meta.total_records)} cleaned orders (${meta.min_date} to ${meta.max_date})`;

  const fillSelect = (id, items) => {
    const sel = document.getElementById(id);
    items.forEach((name, idx) => {
      const opt = document.createElement("option");
      opt.value = String(idx);
      opt.textContent = name;
      sel.appendChild(opt);
    });
  };

  fillSelect("regionFilter", lookups.regions);
  fillSelect("categoryFilter", lookups.categories);
  fillSelect("segmentFilter", lookups.segments);
}

function bindEvents() {
  document.getElementById("dateFrom").addEventListener("change", (e) => {
    state.dateFrom = e.target.value || state.data.meta.min_date;
    syncYearPills();
    renderDashboard();
  });

  document.getElementById("dateTo").addEventListener("change", (e) => {
    state.dateTo = e.target.value || state.data.meta.max_date;
    syncYearPills();
    renderDashboard();
  });

  document.getElementById("regionFilter").addEventListener("change", (e) => {
    state.region = e.target.value;
    renderDashboard();
  });

  document.getElementById("categoryFilter").addEventListener("change", (e) => {
    state.category = e.target.value;
    renderDashboard();
  });

  document.getElementById("segmentFilter").addEventListener("change", (e) => {
    state.segment = e.target.value;
    renderDashboard();
  });

  document.querySelectorAll(".year-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const yr = btn.dataset.year;
      if (yr === "ALL") {
        state.dateFrom = state.data.meta.min_date;
        state.dateTo = state.data.meta.max_date;
      } else {
        state.dateFrom = `${yr}-01-01`;
        state.dateTo = `${yr}-12-31`;
      }
      document.getElementById("dateFrom").value = state.dateFrom;
      document.getElementById("dateTo").value = state.dateTo;
      syncYearPills();
      renderDashboard();
    });
  });

  document.getElementById("resetFiltersBtn").addEventListener("click", () => {
    const { meta } = state.data;
    state.dateFrom = meta.min_date;
    state.dateTo = meta.max_date;
    state.region = "ALL";
    state.category = "ALL";
    state.segment = "ALL";

    document.getElementById("dateFrom").value = state.dateFrom;
    document.getElementById("dateTo").value = state.dateTo;
    document.getElementById("regionFilter").value = "ALL";
    document.getElementById("categoryFilter").value = "ALL";
    document.getElementById("segmentFilter").value = "ALL";
    syncYearPills();
    renderDashboard();
  });
}

function syncYearPills() {
  const { min_date, max_date } = state.data.meta;
  let activeYear = "";
  if (state.dateFrom === min_date && state.dateTo === max_date) {
    activeYear = "ALL";
  } else if (state.dateFrom.endsWith("-01-01") && state.dateTo.endsWith("-12-31") && state.dateFrom.slice(0, 4) === state.dateTo.slice(0, 4)) {
    activeYear = state.dateFrom.slice(0, 4);
  }
  document.querySelectorAll(".year-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.year === activeYear);
  });
}

function filterRows() {
  const { rows } = state.data;
  const rFilter = state.region === "ALL" ? -1 : Number(state.region);
  const cFilter = state.category === "ALL" ? -1 : Number(state.category);
  const sFilter = state.segment === "ALL" ? -1 : Number(state.segment);

  const filtered = [];
  for (let i = 0; i < rows.length; i++) {
    const row = rows[i];
    if (row[0] < state.dateFrom || row[0] > state.dateTo) continue;
    if (cFilter !== -1 && row[2] !== cFilter) continue;
    if (rFilter !== -1 && row[5] !== rFilter) continue;
    if (sFilter !== -1 && row[6] !== sFilter) continue;
    filtered.push(row);
  }
  return filtered;
}

function renderKPIs(rows) {
  let rev = 0;
  let prof = 0;
  let units = 0;
  let lossOrders = 0;
  const custOrders = new Map();

  for (const r of rows) {
    rev += r[9];
    prof += r[10];
    units += r[11];
    if (r[10] < 0) lossOrders++;
    custOrders.set(r[8], (custOrders.get(r[8]) || 0) + 1);
  }

  const orders = rows.length;
  const aov = orders ? rev / orders : 0;
  const margin = rev ? (prof / rev) * 100 : 0;
  const uniqCust = custOrders.size;
  let repeatCust = 0;
  custOrders.forEach((cnt) => {
    if (cnt > 1) repeatCust++;
  });
  const repeatRate = uniqCust ? (repeatCust / uniqCust) * 100 : 0;

  document.getElementById("kpiRevenue").textContent = fmtCurrency(rev);
  document.getElementById("kpiRevenueSub").textContent = `${fmtInt(units)} total units sold`;

  document.getElementById("kpiProfit").textContent = fmtCurrency(prof);
  document.getElementById("kpiProfitSub").textContent = `${fmtInt(lossOrders)} loss-making orders (${orders ? ((lossOrders / orders) * 100).toFixed(1) : "0.0"}%)`;

  document.getElementById("kpiOrders").textContent = fmtInt(orders);
  document.getElementById("kpiOrdersSub").textContent = `${fmtInt(uniqCust)} unique customers`;

  document.getElementById("kpiAov").textContent = fmtCurrency(aov);
  document.getElementById("kpiAovSub").textContent = orders ? `${(units / orders).toFixed(2)} avg units / order` : "No orders";

  document.getElementById("kpiMargin").textContent = fmtPct(margin);
  document.getElementById("kpiMarginSub").textContent = `${repeatRate.toFixed(1)}% repeat buyer rate`;

  return custOrders;
}

function renderMonthlyTrend(rows) {
  const container = document.getElementById("monthlyChart");
  if (!rows.length) {
    container.innerHTML = `<p class="panel-note">No records match the selected filters.</p>`;
    return;
  }

  const monthMap = new Map();
  for (const r of rows) {
    const ym = r[1];
    let entry = monthMap.get(ym);
    if (!entry) {
      entry = { ym, rev: 0, prof: 0, orders: 0 };
      monthMap.set(ym, entry);
    }
    entry.rev += r[9];
    entry.prof += r[10];
    entry.orders += 1;
  }

  const series = Array.from(monthMap.values()).sort((a, b) => a.ym.localeCompare(b.ym));
  const W = 680;
  const H = 250;
  const pad = { top: 20, right: 20, bottom: 38, left: 56 };
  const plotW = W - pad.left - pad.right;
  const plotH = H - pad.top - pad.bottom;

  const maxRev = Math.max(...series.map((d) => d.rev), 1000) * 1.12;
  const xStep = series.length > 1 ? plotW / (series.length - 1) : plotW / 2;

  const xPos = (i) => (series.length > 1 ? pad.left + i * xStep : pad.left + plotW / 2);
  const yPos = (val) => pad.top + plotH - (val / maxRev) * plotH;

  const revPts = series.map((d, i) => `${xPos(i).toFixed(1)},${yPos(d.rev).toFixed(1)}`);
  const profPts = series.map((d, i) => `${xPos(i).toFixed(1)},${yPos(Math.max(0, d.prof)).toFixed(1)}`);

  const areaPath =
    `M ${xPos(0).toFixed(1)},${(pad.top + plotH).toFixed(1)} ` +
    series.map((d, i) => `L ${xPos(i).toFixed(1)},${yPos(d.rev).toFixed(1)}`).join(" ") +
    ` L ${xPos(series.length - 1).toFixed(1)},${(pad.top + plotH).toFixed(1)} Z`;

  let gridLines = "";
  for (let g = 0; g <= 4; g++) {
    const val = (maxRev * g) / 4;
    const y = yPos(val).toFixed(1);
    gridLines += `<line x1="${pad.left}" y1="${y}" x2="${W - pad.right}" y2="${y}" stroke="#e2e8f0" stroke-dasharray="3,3"/>`;
    gridLines += `<text x="${pad.left - 8}" y="${Number(y) + 4}" text-anchor="end" font-size="11" fill="#64748b">${fmtCompactMoney(val)}</text>`;
  }

  const labelEvery = Math.max(1, Math.ceil(series.length / 8));
  let xLabels = "";
  series.forEach((d, i) => {
    if (i % labelEvery === 0 || i === series.length - 1) {
      xLabels += `<text x="${xPos(i).toFixed(1)}" y="${H - 10}" text-anchor="middle" font-size="10.5" fill="#64748b">${d.ym}</text>`;
    }
  });

  const circles = series
    .map((d, i) => {
      const cx = xPos(i).toFixed(1);
      const cyRev = yPos(d.rev).toFixed(1);
      const cyProf = yPos(Math.max(0, d.prof)).toFixed(1);
      return `
        <circle class="pt-hover" data-idx="${i}" cx="${cx}" cy="${cyRev}" r="4.2" fill="#1b365d" stroke="#fff" stroke-width="1.5"/>
        <circle class="pt-hover" data-idx="${i}" cx="${cx}" cy="${cyProf}" r="3.4" fill="#0d9488" stroke="#fff" stroke-width="1.2"/>
      `;
    })
    .join("");

  container.innerHTML = `
    <svg viewBox="0 0 ${W} ${H}" width="100%" height="100%" preserveAspectRatio="xMidYMid meet">
      <defs>
        <linearGradient id="revGrad" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stop-color="#1b365d" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#1b365d" stop-opacity="0.01"/>
        </linearGradient>
      </defs>
      ${gridLines}
      ${xLabels}
      <path d="${areaPath}" fill="url(#revGrad)"/>
      <polyline fill="none" stroke="#1b365d" stroke-width="2.4" points="${revPts.join(" ")}"/>
      <polyline fill="none" stroke="#0d9488" stroke-width="2.0" points="${profPts.join(" ")}"/>
      ${circles}
    </svg>
  `;

  container.querySelectorAll(".pt-hover").forEach((el) => {
    const d = series[Number(el.dataset.idx)];
    const margin = d.rev ? (d.prof / d.rev) * 100 : 0;
    el.addEventListener("mousemove", (evt) => {
      showTooltip(
        evt,
        `<strong>${d.ym}</strong><br/>Revenue: ${fmtCurrency(d.rev)}<br/>Profit: ${fmtCurrency(d.prof)}<br/>Margin: ${margin.toFixed(2)}%<br/>Orders: ${fmtInt(d.orders)}`
      );
    });
    el.addEventListener("mouseleave", hideTooltip);
  });
}

function renderCategoryChart(rows) {
  const { categories } = state.data.lookups;
  const agg = categories.map((name, idx) => ({ idx, name, rev: 0, prof: 0, orders: 0 }));

  for (const r of rows) {
    const item = agg[r[2]];
    item.rev += r[9];
    item.prof += r[10];
    item.orders += 1;
  }

  agg.sort((a, b) => b.rev - a.rev);
  const maxRev = Math.max(...agg.map((d) => d.rev), 1);

  const html = agg
    .map((d) => {
      const w = (d.rev / maxRev) * 100;
      const m = d.rev ? (d.prof / d.rev) * 100 : 0;
      const active = state.category === String(d.idx) ? "active-filter" : "";
      return `
        <div class="bar-item ${active}" data-cat="${d.idx}">
          <div class="bar-top">
            <span class="bar-name">${d.name}</span>
            <span class="bar-metrics">${fmtCompactMoney(d.rev)} <span class="badge ${marginBadgeClass(m)}">${m.toFixed(1)}%</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${w.toFixed(1)}%; background:#1b365d;"></div>
          </div>
          <div class="panel-note">${fmtInt(d.orders)} orders • Profit ${fmtCompactMoney(d.prof)}</div>
        </div>
      `;
    })
    .join("");

  const container = document.getElementById("categoryChart");
  container.innerHTML = `<div class="bar-list">${html}</div>`;
  container.querySelectorAll(".bar-item").forEach((el) => {
    el.addEventListener("click", () => {
      const val = el.dataset.cat;
      state.category = state.category === val ? "ALL" : val;
      document.getElementById("categoryFilter").value = state.category;
      renderDashboard();
    });
  });
}

function renderRegionChart(rows) {
  const { regions } = state.data.lookups;
  const agg = regions.map((name, idx) => ({ idx, name, rev: 0, prof: 0, orders: 0, discSum: 0 }));

  for (const r of rows) {
    const item = agg[r[5]];
    item.rev += r[9];
    item.prof += r[10];
    item.orders += 1;
    item.discSum += r[12];
  }

  agg.sort((a, b) => b.rev - a.rev);
  const maxRev = Math.max(...agg.map((d) => d.rev), 1);

  const html = agg
    .map((d) => {
      const w = (d.rev / maxRev) * 100;
      const m = d.rev ? (d.prof / d.rev) * 100 : 0;
      const avgDisc = d.orders ? (d.discSum / d.orders) * 100 : 0;
      const active = state.region === String(d.idx) ? "active-filter" : "";
      return `
        <div class="bar-item ${active}" data-reg="${d.idx}">
          <div class="bar-top">
            <span class="bar-name">${d.name}</span>
            <span class="bar-metrics">${fmtCompactMoney(d.rev)} <span class="badge ${marginBadgeClass(m)}">${m.toFixed(1)}%</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${w.toFixed(1)}%; background:#0d9488;"></div>
          </div>
          <div class="panel-note">Profit ${fmtCompactMoney(d.prof)} • Avg Disc ${avgDisc.toFixed(1)}%</div>
        </div>
      `;
    })
    .join("");

  const container = document.getElementById("regionChart");
  container.innerHTML = `<div class="bar-list">${html}</div>`;
  container.querySelectorAll(".bar-item").forEach((el) => {
    el.addEventListener("click", () => {
      const val = el.dataset.reg;
      state.region = state.region === val ? "ALL" : val;
      document.getElementById("regionFilter").value = state.region;
      renderDashboard();
    });
  });
}

function renderTopProducts(rows) {
  const { products } = state.data.lookups;
  const prodMap = new Map();

  for (const r of rows) {
    const pid = r[4];
    let item = prodMap.get(pid);
    if (!item) {
      item = { name: products[pid], rev: 0, prof: 0, units: 0 };
      prodMap.set(pid, item);
    }
    item.rev += r[9];
    item.prof += r[10];
    item.units += r[11];
  }

  const top10 = Array.from(prodMap.values())
    .sort((a, b) => b.rev - a.rev)
    .slice(0, 10);

  const container = document.getElementById("topProductsChart");
  if (!top10.length) {
    container.innerHTML = `<p class="panel-note">No products in current selection.</p>`;
    return;
  }

  const maxRev = Math.max(top10[0].rev, 1);
  container.innerHTML = `<div class="bar-list">${top10
    .map((d, i) => {
      const w = (d.rev / maxRev) * 100;
      const m = d.rev ? (d.prof / d.rev) * 100 : 0;
      return `
        <div class="bar-item" style="padding:3px 6px;">
          <div class="bar-top">
            <span class="bar-name">${i + 1}. ${d.name}</span>
            <span class="bar-metrics">${fmtCompactMoney(d.rev)} <span class="badge ${marginBadgeClass(m)}">${m.toFixed(1)}%</span></span>
          </div>
          <div class="bar-track" style="height:7px;">
            <div class="bar-fill" style="width:${w.toFixed(1)}%; background:#2b4c7e;"></div>
          </div>
        </div>
      `;
    })
    .join("")}</div>`;
}

function renderMarginAnalysis(rows) {
  const bands = [
    { label: "0% (No Discount)", check: (d) => d === 0, rev: 0, prof: 0, orders: 0, loss: 0 },
    { label: "1% – 10% (Low)", check: (d) => d > 0 && d <= 0.1, rev: 0, prof: 0, orders: 0, loss: 0 },
    { label: "11% – 20% (Moderate)", check: (d) => d > 0.1 && d <= 0.2, rev: 0, prof: 0, orders: 0, loss: 0 },
    { label: "21% – 30% (High)", check: (d) => d > 0.2 && d <= 0.3, rev: 0, prof: 0, orders: 0, loss: 0 },
    { label: "> 30% (Heavy)", check: (d) => d > 0.3, rev: 0, prof: 0, orders: 0, loss: 0 },
  ];

  for (const r of rows) {
    const disc = r[12];
    const b = bands.find((item) => item.check(disc));
    if (b) {
      b.rev += r[9];
      b.prof += r[10];
      b.orders += 1;
      if (r[10] < 0) b.loss += 1;
    }
  }

  const maxAbsM = Math.max(...bands.map((b) => (b.rev ? Math.abs((b.prof / b.rev) * 100) : 0)), 25);
  const html = bands
    .map((b) => {
      const m = b.rev ? (b.prof / b.rev) * 100 : 0;
      const lossPct = b.orders ? (b.loss / b.orders) * 100 : 0;
      const w = (Math.abs(m) / maxAbsM) * 100;
      const color = m >= 10 ? "#0d9488" : m >= 0 ? "#d97706" : "#dc2626";
      return `
        <div class="bar-item">
          <div class="bar-top">
            <span class="bar-name">${b.label}</span>
            <span class="bar-metrics">${fmtInt(b.orders)} orders <span class="badge ${marginBadgeClass(m)}">${m.toFixed(1)}%</span></span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${w.toFixed(1)}%; background:${color};"></div>
          </div>
          <div class="panel-note">Profit ${fmtCompactMoney(b.prof)} • Loss Rate ${lossPct.toFixed(1)}%</div>
        </div>
      `;
    })
    .join("");

  document.getElementById("marginChart").innerHTML = `<div class="bar-list">${html}</div>`;
}

function renderSegmentAndRetention(rows, custOrders) {
  const { segments } = state.data.lookups;
  const segAgg = segments.map((name, idx) => ({ idx, name, rev: 0, prof: 0, orders: 0 }));

  for (const r of rows) {
    const item = segAgg[r[6]];
    item.rev += r[9];
    item.prof += r[10];
    item.orders += 1;
  }

  segAgg.sort((a, b) => b.rev - a.rev);
  const maxRev = Math.max(...segAgg.map((d) => d.rev), 1);

  const segHtml = segAgg
    .map((d) => {
      const w = (d.rev / maxRev) * 100;
      const aov = d.orders ? d.rev / d.orders : 0;
      const m = d.rev ? (d.prof / d.rev) * 100 : 0;
      const active = state.segment === String(d.idx) ? "active-filter" : "";
      const colors = { Corporate: "#1b365d", Consumer: "#0d9488", "Home Office": "#d97706" };
      return `
        <div class="bar-item ${active}" data-seg="${d.idx}">
          <div class="bar-top">
            <span class="bar-name">${d.name}</span>
            <span class="bar-metrics">${fmtCompactMoney(d.rev)} (AOV ${fmtCompactMoney(aov)})</span>
          </div>
          <div class="bar-track">
            <div class="bar-fill" style="width:${w.toFixed(1)}%; background:${colors[d.name]};"></div>
          </div>
          <div class="panel-note">${fmtInt(d.orders)} orders • Margin ${m.toFixed(1)}%</div>
        </div>
      `;
    })
    .join("");

  // Customer retention tiers within filtered slice
  const custRev = new Map();
  for (const r of rows) {
    custRev.set(r[8], (custRev.get(r[8]) || 0) + r[9]);
  }
  const tiers = {
    "One-Time (1)": { count: 0, rev: 0 },
    "Repeat (2-4)": { count: 0, rev: 0 },
    "Loyal (5+)": { count: 0, rev: 0 },
  };
  custOrders.forEach((cnt, cid) => {
    const key = cnt === 1 ? "One-Time (1)" : cnt <= 4 ? "Repeat (2-4)" : "Loyal (5+)";
    tiers[key].count += 1;
    tiers[key].rev += custRev.get(cid) || 0;
  });

  const totalRev = rows.reduce((acc, r) => acc + r[9], 0) || 1;
  const tierHtml = Object.entries(tiers)
    .map(([label, t]) => {
      const share = (t.rev / totalRev) * 100;
      return `
        <div class="mini-stat">
          <div class="m-title">${label}</div>
          <div class="m-val">${share.toFixed(1)}% rev</div>
          <div class="m-sub">${fmtInt(t.count)} buyers</div>
        </div>
      `;
    })
    .join("");

  const container = document.getElementById("segmentChart");
  container.innerHTML = `
    <div class="bar-list">${segHtml}</div>
    <div class="divider"></div>
    <div class="sub-heading">Customer Retention Tiers (Filtered)</div>
    <div class="mini-grid">${tierHtml}</div>
  `;

  container.querySelectorAll(".bar-item").forEach((el) => {
    el.addEventListener("click", () => {
      const val = el.dataset.seg;
      state.segment = state.segment === val ? "ALL" : val;
      document.getElementById("segmentFilter").value = state.segment;
      renderDashboard();
    });
  });
}

function updateFilterSummary(filteredCount) {
  const { lookups, rows } = state.data;
  const parts = [`${state.dateFrom} to ${state.dateTo}`];
  if (state.region !== "ALL") parts.push(`Region: ${lookups.regions[Number(state.region)]}`);
  if (state.category !== "ALL") parts.push(`Category: ${lookups.categories[Number(state.category)]}`);
  if (state.segment !== "ALL") parts.push(`Segment: ${lookups.segments[Number(state.segment)]}`);

  document.getElementById("activeFilterSummary").textContent =
    `Showing ${fmtInt(filteredCount)} of ${fmtInt(rows.length)} orders • ${parts.join(" | ")}`;
}

function renderDashboard() {
  const filtered = filterRows();
  const custOrders = renderKPIs(filtered);
  renderMonthlyTrend(filtered);
  renderCategoryChart(filtered);
  renderRegionChart(filtered);
  renderTopProducts(filtered);
  renderMarginAnalysis(filtered);
  renderSegmentAndRetention(filtered, custOrders);
  updateFilterSummary(filtered.length);
}

async function init() {
  const resp = await fetch("dashboard_data.json");
  state.data = await resp.json();
  populateControls();
  bindEvents();
  syncYearPills();
  renderDashboard();
}

init().catch((err) => {
  console.error("Failed to initialize dashboard:", err);
  document.getElementById("metaSummary").textContent = "Error loading dashboard_data.json";
});
