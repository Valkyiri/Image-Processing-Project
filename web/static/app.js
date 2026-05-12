const els = {
  imageInput: document.getElementById("imageInput"),
  image2Input: document.getElementById("image2Input"),
  drop1: document.getElementById("drop1"),
  drop2: document.getElementById("drop2"),
  filterSearch: document.getElementById("filterSearch"),
  filterGrid: document.getElementById("filterGrid"),
  liveToggle: document.getElementById("liveToggle"),
  p1Input: document.getElementById("p1Input"),
  p2Input: document.getElementById("p2Input"),
  p1Range: document.getElementById("p1Range"),
  p2Range: document.getElementById("p2Range"),
  p1Label: document.getElementById("p1Label"),
  p2Label: document.getElementById("p2Label"),
  p1Value: document.getElementById("p1Value"),
  p2Value: document.getElementById("p2Value"),
  applyBtn: document.getElementById("applyBtn"),
  undoBtn: document.getElementById("undoBtn"),
  status: document.getElementById("status"),
  spinner: document.getElementById("spinner"),
  inputPreview: document.getElementById("inputPreview"),
  outputPreview: document.getElementById("outputPreview"),
  downloadLink: document.getElementById("downloadLink"),
  compareTop: document.getElementById("compareTop"),
  compareSlider: document.getElementById("compareSlider"),
  history: document.getElementById("history"),
};

let filterMeta = [];
let selectedKey = null;
let outputUrl = null;
let latestRequestId = 0;
let history = [];
let historyIndex = -1;

const RANGE_PRESETS = {
  brighten: { p1: { min: 0, max: 255, step: 1 }, p2: null },
  darken: { p1: { min: 0, max: 255, step: 1 }, p2: null },
  solarize_below: { p1: { min: 0, max: 255, step: 1 }, p2: null },
  solarize_above: { p1: { min: 0, max: 255, step: 1 }, p2: null },
  median: { p1: { min: 1, max: 15, step: 2 }, p2: null },
  min: { p1: { min: 1, max: 15, step: 2 }, p2: null },
  max: { p1: { min: 1, max: 15, step: 2 }, p2: null },
  mean: { p1: { min: 1, max: 31, step: 2 }, p2: null },
  gaussian: { p1: { min: 0, max: 10, step: 0.1 }, p2: null },
  salt_pepper: { p1: { min: 0, max: 0.3, step: 0.01 }, p2: { min: 0, max: 1, step: 0.01 } },
  dilate: { p1: { min: 1, max: 31, step: 2 }, p2: null },
  erode: { p1: { min: 1, max: 31, step: 2 }, p2: null },
  open: { p1: { min: 1, max: 31, step: 2 }, p2: null },
  close: { p1: { min: 1, max: 31, step: 2 }, p2: null },
  bonus_sepia: { p1: { min: 0, max: 1, step: 0.01 }, p2: null },
  bonus_vignette: { p1: { min: 0, max: 1, step: 0.01 }, p2: null },
  bonus_pixelate: { p1: { min: 1, max: 60, step: 1 }, p2: null },
  bonus_sketch: { p1: { min: 0, max: 20, step: 0.5 }, p2: null },
  bonus_glitch: { p1: { min: 0, max: 60, step: 1 }, p2: null },
};

const PRESET_BUTTONS = {
  brighten: [{ name: "+40", p1: 40, p2: 0 }, { name: "+120", p1: 120, p2: 0 }],
  darken: [{ name: "-40", p1: 40, p2: 0 }, { name: "-120", p1: 120, p2: 0 }],
  gaussian: [{ name: "Soft", p1: 1.2, p2: 0 }, { name: "Strong", p1: 4.0, p2: 0 }],
  median: [{ name: "3x3", p1: 3, p2: 0 }, { name: "7x7", p1: 7, p2: 0 }],
  solarize_below: [{ name: "T=80", p1: 80, p2: 0 }, { name: "T=140", p1: 140, p2: 0 }],
  solarize_above: [{ name: "T=80", p1: 80, p2: 0 }, { name: "T=140", p1: 140, p2: 0 }],
  salt_pepper: [{ name: "Light", p1: 0.03, p2: 0.5 }, { name: "Heavy", p1: 0.1, p2: 0.5 }],
  bonus_sepia: [{ name: "Soft", p1: 0.55, p2: 0 }, { name: "Strong", p1: 1.0, p2: 0 }],
  bonus_vignette: [{ name: "Soft", p1: 0.35, p2: 0 }, { name: "Strong", p1: 0.8, p2: 0 }],
  bonus_pixelate: [{ name: "Chunky", p1: 18, p2: 0 }, { name: "Retro", p1: 32, p2: 0 }],
  bonus_sketch: [{ name: "Clean", p1: 3, p2: 0 }, { name: "Rough", p1: 10, p2: 0 }],
  bonus_glitch: [{ name: "Subtle", p1: 6, p2: 0 }, { name: "Wild", p1: 22, p2: 0 }],
};

function setStatus(msg) {
  els.status.textContent = msg;
}

function setDownloadDisabled(disabled) {
  els.downloadLink.setAttribute("aria-disabled", disabled ? "true" : "false");
  if (disabled) {
    els.downloadLink.href = "#";
  }
}

function showInputPreview() {
  const f = els.imageInput.files && els.imageInput.files[0];
  if (!f) {
    els.inputPreview.removeAttribute("src");
    return;
  }
  const url = URL.createObjectURL(f);
  els.inputPreview.src = url;
  els.inputPreview.onload = () => URL.revokeObjectURL(url);
}

function selectedFilter() {
  const key = selectedKey || (filterMeta[0] && filterMeta[0].key);
  return filterMeta.find((f) => f.key === key) || null;
}

function syncUI() {
  const f = selectedFilter();
  if (!f) return;

  els.p1Label.textContent = f.p1.label;
  els.p2Label.textContent = f.p2.label;

  const prevP1 = els.p1Input.value;
  const prevP2 = els.p2Input.value;

  els.p1Input.value = f.p1.enabled ? (prevP1 && prevP1 !== "0" ? prevP1 : f.p1.default) : "0";
  els.p2Input.value = f.p2.enabled ? (prevP2 && prevP2 !== "0" ? prevP2 : f.p2.default) : "0";
  els.p1Input.disabled = !f.p1.enabled;
  els.p2Input.disabled = !f.p2.enabled;

  const rp = RANGE_PRESETS[f.key] || null;
  _configureRange(els.p1Range, rp && rp.p1, f.p1.enabled);
  _configureRange(els.p2Range, rp && rp.p2, f.p2.enabled);

  els.p1Range.value = _coerceRangeValue(els.p1Input.value, els.p1Range);
  els.p2Range.value = _coerceRangeValue(els.p2Input.value, els.p2Range);
  _syncValueBadges();
  _setDrop2Enabled(f.needsSecondImage);
  renderFilterGrid();
}

async function loadFilters() {
  const res = await fetch("/api/filters");
  if (!res.ok) throw new Error("Failed to load filters");
  filterMeta = await res.json();
  selectedKey = filterMeta[0] ? filterMeta[0].key : null;
  renderFilterGrid();
  syncUI();
  setStatus("Ready.");
}

async function applyFilter() {
  const imgFile = els.imageInput.files && els.imageInput.files[0];
  if (!imgFile) {
    setStatus("Choose an image first.");
    return;
  }

  const f = selectedFilter();
  if (!f) {
    setStatus("Choose a filter.");
    return;
  }

  if (f.needsSecondImage) {
    const img2File = els.image2Input.files && els.image2Input.files[0];
    if (!img2File) {
      setStatus("This filter needs a second image.");
      return;
    }
  }

  const fd = new FormData();
  fd.append("filterKey", f.key);
  fd.append("p1", els.p1Input.value || "0");
  fd.append("p2", els.p2Input.value || "0");
  fd.append("image", imgFile);

  if (f.needsSecondImage) {
    fd.append("image2", els.image2Input.files[0]);
  }

  const requestId = ++latestRequestId;
  setStatus("Applying…");
  els.applyBtn.disabled = true;
  els.spinner.classList.add("on");
  setDownloadDisabled(true);

  try {
    const res = await fetch("/api/apply", { method: "POST", body: fd });
    if (requestId !== latestRequestId) return;
    if (!res.ok) {
      let msg = "Error applying filter.";
      try {
        const j = await res.json();
        if (j && j.error) msg = j.error;
        if (j && j.detail) msg = j.detail;
      } catch (_) {}
      throw new Error(msg);
    }
    const blob = await res.blob();
    const nextUrl = URL.createObjectURL(blob);
    pushHistory(nextUrl, f);
    setOutput(nextUrl);
    setStatus(`Applied: ${f.label}`);
  } catch (e) {
    setStatus(e instanceof Error ? e.message : String(e));
  } finally {
    if (requestId === latestRequestId) {
      els.applyBtn.disabled = false;
      els.spinner.classList.remove("on");
    }
  }
}

function setOutput(url) {
  outputUrl = url;
  els.outputPreview.src = url;
  els.downloadLink.href = url;
  setDownloadDisabled(false);
  setCompare(els.compareSlider.valueAsNumber);
}

function setCompare(v) {
  const pct = Math.max(0, Math.min(100, Number(v)));
  els.compareTop.style.width = `${pct}%`;
}

function _configureRange(el, spec, enabled) {
  if (!enabled) {
    el.disabled = true;
    el.min = "0";
    el.max = "1";
    el.step = "1";
    return;
  }
  el.disabled = false;
  const s = spec || { min: 0, max: 255, step: 1 };
  el.min = String(s.min);
  el.max = String(s.max);
  el.step = String(s.step);
}

function _coerceRangeValue(v, rangeEl) {
  const n = Number(v);
  if (Number.isNaN(n)) return rangeEl.min;
  const min = Number(rangeEl.min);
  const max = Number(rangeEl.max);
  if (n < min) return String(min);
  if (n > max) return String(max);
  return String(n);
}

function _syncValueBadges() {
  els.p1Value.textContent = els.p1Input.disabled ? "" : String(els.p1Input.value || "0");
  els.p2Value.textContent = els.p2Input.disabled ? "" : String(els.p2Input.value || "0");
}

function _setDrop2Enabled(needsSecond) {
  const enabled = Boolean(needsSecond);
  if (enabled) {
    els.drop2.style.display = "block";
    els.drop2.style.opacity = "1";
    els.drop2.style.pointerEvents = "auto";
  } else {
    els.drop2.style.display = "none";
  }
  els.image2Input.disabled = !enabled;
  if (!enabled) {
    els.image2Input.value = "";
  }
}

function renderFilterGrid() {
  const q = (els.filterSearch.value || "").trim().toLowerCase();
  const f = selectedFilter();
  const activeKey = f ? f.key : null;

  const items = filterMeta.filter((x) => {
    if (!q) return true;
    return x.label.toLowerCase().includes(q) || x.key.toLowerCase().includes(q);
  });

  els.filterGrid.innerHTML = "";
  for (const item of items) {
    const card = document.createElement("div");
    card.className = "filterCard" + (item.key === activeKey ? " active" : "");
    card.tabIndex = 0;
    const meta = [];
    if (item.needsSecondImage) meta.push("2 images");
    if (item.p1 && item.p1.enabled) meta.push("p1");
    if (item.p2 && item.p2.enabled) meta.push("p2");
    card.innerHTML = `
      <div class="filterName">${escapeHtml(item.label)}</div>
      <div class="filterMeta">${meta.length ? meta.join(" • ") : "one-tap"}</div>
    `;
    card.addEventListener("click", () => selectFilter(item.key));
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") selectFilter(item.key);
    });
    els.filterGrid.appendChild(card);
  }
}

function selectFilter(key) {
  selectedKey = key;
  syncUI();
  renderPresets();
  maybeLiveApply();
}

function renderPresets() {
  const f = selectedFilter();
  if (!f) return;
  const presets = PRESET_BUTTONS[f.key] || [];
  const existing = document.getElementById("presetRow");
  if (existing) existing.remove();
  if (!presets.length) return;

  const row = document.createElement("div");
  row.id = "presetRow";
  row.className = "presetRow";
  row.innerHTML = `<div class="presetTitle">Presets</div><div class="presetBtns"></div>`;
  const btns = row.querySelector(".presetBtns");
  for (const p of presets) {
    const b = document.createElement("button");
    b.className = "btn secondary";
    b.type = "button";
    b.textContent = p.name;
    b.addEventListener("click", () => {
      els.p1Input.value = String(p.p1);
      els.p2Input.value = String(p.p2);
      els.p1Range.value = _coerceRangeValue(els.p1Input.value, els.p1Range);
      els.p2Range.value = _coerceRangeValue(els.p2Input.value, els.p2Range);
      _syncValueBadges();
      maybeLiveApply(true);
    });
    btns.appendChild(b);
  }

  els.filterGrid.parentElement.insertBefore(row, els.filterGrid.nextSibling);
}

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function debounce(fn, ms) {
  let t = null;
  return (...args) => {
    if (t) clearTimeout(t);
    t = setTimeout(() => fn(...args), ms);
  };
}

const maybeLiveApply = debounce((force = false) => {
  if (!els.liveToggle.checked && !force) return;
  const imgFile = els.imageInput.files && els.imageInput.files[0];
  if (!imgFile) return;
  applyFilter();
}, 250);

function setFileFromDrop(inputEl, file) {
  const dt = new DataTransfer();
  dt.items.add(file);
  inputEl.files = dt.files;
  inputEl.dispatchEvent(new Event("change", { bubbles: true }));
}

function wireDrop(zoneEl, inputEl, onFile) {
  zoneEl.addEventListener("dragover", (e) => {
    e.preventDefault();
    if (inputEl.disabled) return;
    zoneEl.classList.add("dragover");
  });
  zoneEl.addEventListener("dragleave", () => zoneEl.classList.remove("dragover"));
  zoneEl.addEventListener("drop", (e) => {
    e.preventDefault();
    if (inputEl.disabled) return;
    zoneEl.classList.remove("dragover");
    const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    if (!file) return;
    setFileFromDrop(inputEl, file);
    onFile();
  });
  inputEl.addEventListener("change", onFile);
}

function pushHistory(url, filter) {
  const entry = {
    url,
    key: filter.key,
    label: filter.label,
    p1: els.p1Input.value || "0",
    p2: els.p2Input.value || "0",
  };

  const dropped = history.slice(historyIndex + 1);
  dropped.forEach((x) => URL.revokeObjectURL(x.url));

  history = history.slice(0, historyIndex + 1);
  history.push(entry);
  while (history.length > 12) {
    const x = history.shift();
    if (x) URL.revokeObjectURL(x.url);
  }
  historyIndex = history.length - 1;
  renderHistory();
  updateUndo();
}

function renderHistory() {
  els.history.innerHTML = "";
  history.forEach((h, idx) => {
    const d = document.createElement("div");
    d.className = "histItem" + (idx === historyIndex ? " active" : "");
    d.title = `${h.label} (p1=${h.p1}, p2=${h.p2})`;
    d.innerHTML = `<img alt="result" src="${h.url}" />`;
    d.addEventListener("click", () => {
      historyIndex = idx;
      setOutput(history[historyIndex].url);
      renderHistory();
      updateUndo();
      setStatus(`Showing: ${history[historyIndex].label}`);
    });
    els.history.appendChild(d);
  });
}

function updateUndo() {
  const canUndo = historyIndex > 0;
  els.undoBtn.setAttribute("aria-disabled", canUndo ? "false" : "true");
}

function undo() {
  if (historyIndex <= 0) return;
  historyIndex -= 1;
  setOutput(history[historyIndex].url);
  renderHistory();
  updateUndo();
  setStatus(`Undo → ${history[historyIndex].label}`);
}

function syncRangeToText(rangeEl, textEl) {
  textEl.value = rangeEl.value;
  _syncValueBadges();
  maybeLiveApply();
}

function syncTextToRange(textEl, rangeEl) {
  rangeEl.value = _coerceRangeValue(textEl.value, rangeEl);
  _syncValueBadges();
  maybeLiveApply();
}

wireDrop(els.drop1, els.imageInput, () => {
  showInputPreview();
  setStatus("Ready.");
  maybeLiveApply(true);
});

wireDrop(els.drop2, els.image2Input, () => {
  setStatus("Second image ready.");
  maybeLiveApply(true);
});

els.filterSearch.addEventListener("input", () => renderFilterGrid());
els.applyBtn.addEventListener("click", () => applyFilter());
els.undoBtn.addEventListener("click", () => undo());

els.p1Range.addEventListener("input", () => syncRangeToText(els.p1Range, els.p1Input));
els.p2Range.addEventListener("input", () => syncRangeToText(els.p2Range, els.p2Input));
els.p1Input.addEventListener("input", () => syncTextToRange(els.p1Input, els.p1Range));
els.p2Input.addEventListener("input", () => syncTextToRange(els.p2Input, els.p2Range));

els.compareSlider.addEventListener("input", (e) => setCompare(e.target.value));
setCompare(50);

setDownloadDisabled(true);
updateUndo();
loadFilters()
  .then(() => {
    renderPresets();
    renderFilterGrid();
  })
  .catch((e) => setStatus(e instanceof Error ? e.message : String(e)));

window.addEventListener("beforeunload", () => {
  history.forEach((x) => URL.revokeObjectURL(x.url));
});
