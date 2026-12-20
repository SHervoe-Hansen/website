// Fibril titration explorer: a stack of glutamates coloured by how often they are charged at the
// chosen pH, and the titration curve of the selected one. Data: assets/data/insulin-glu.json.
(function () {
  "use strict";

  var root = document.querySelector("[data-explorer]");
  if (!root) return;

  var SVG = "http://www.w3.org/2000/svg";
  var els = {
    layers: root.querySelector("[data-layers]"),
    ph: root.querySelector("[data-ph]"),
    phValue: root.querySelector("[data-ph-value]"),
    play: root.querySelector("[data-play]"),
    stack: root.querySelector("[data-stack]"),
    chart: root.querySelector("[data-chart]"),
    chartTitle: root.querySelector("[data-chart-title]"),
    readout: root.querySelector("[data-readout]")
  };
  var data = null;
  var state = { n: 7, res: "B13", layer: 0, i: 0 };
  var timer = null;

  function svg(tag, attrs, parent) {
    var el = document.createElementNS(SVG, tag);
    for (var k in attrs) el.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(el);
    return el;
  }
  function layerName(l) { return l > 0 ? "+" + l : String(l).replace("-", "−"); }
  // In prose, name the single layer and the middle layer rather than numbering them.
  function whereName() {
    if (state.n === 1) return "the single layer";
    return state.layer === 0 ? "the middle layer" : "layer " + layerName(state.layer);
  }
  function pct(f) { return Math.round(f * 100) + "%"; }
  function fmtPH(v) { return v.toFixed(1); }
  function system() { return data.fibrils[String(state.n)]; }
  function value(res, layer, i) {
    var s = system();
    var k = s.layers.indexOf(layer);
    return k < 0 || !s.values[res] ? null : s.values[res][k][i];
  }

  // A pie that fills clockwise from the top with the charged fraction f.
  function wedgePath(f) {
    if (f <= 0.002) return "";
    if (f >= 0.998) return "M0,-1A1,1 0 1 1 0,1A1,1 0 1 1 0,-1Z";
    var a = f * 2 * Math.PI;
    return "M0,0L0,-1A1,1 0 " + (f > 0.5 ? 1 : 0) + " 1 " + Math.sin(a).toFixed(4) + "," + (-Math.cos(a)).toFixed(4) + "Z";
  }

  // ------------------------------------------------------------------ the stack
  function buildStack() {
    var s = system();
    els.stack.textContent = "";
    var head = document.createElement("div");
    head.className = "fx-row fx-row-head";
    head.appendChild(document.createElement("span"));
    data.residues.forEach(function (res) {
      var h = document.createElement("span");
      h.className = "fx-col";
      h.textContent = "Glu " + res;
      head.appendChild(h);
    });
    els.stack.appendChild(head);
    // The top of the stack is the + end of the fibril axis.
    s.layers.slice().reverse().forEach(function (layer) {
      var row = document.createElement("div");
      row.className = "fx-row" + (layer === 0 ? " is-centre" : "");
      var lab = document.createElement("span");
      lab.className = "fx-layer";
      lab.textContent = layerName(layer);
      row.appendChild(lab);
      data.residues.forEach(function (res) {
        var b = document.createElement("button");
        b.type = "button";
        b.className = "fx-site";
        b.dataset.res = res;
        b.dataset.layer = layer;
        var g = svg("svg", { viewBox: "-1.25 -1.25 2.5 2.5", "aria-hidden": "true", focusable: "false" }, b);
        svg("circle", { r: "1", class: "fx-pie-bg" }, g);
        svg("path", { d: "", class: "fx-pie" }, g);
        svg("circle", { r: "1", class: "fx-pie-ring" }, g);
        b.addEventListener("click", function () { select(res, layer); });
        row.appendChild(b);
      });
      els.stack.appendChild(row);
    });
  }

  function paintStack() {
    var i = state.i;
    els.stack.querySelectorAll(".fx-site").forEach(function (b) {
      var res = b.dataset.res;
      var layer = Number(b.dataset.layer);
      var f = value(res, layer, i);
      b.querySelector(".fx-pie").setAttribute("d", wedgePath(f || 0));
      var on = res === state.res && layer === state.layer;
      b.classList.toggle("is-selected", on);
      b.setAttribute("aria-pressed", String(on));
      var where = state.n === 1 ? "single layer" : (layer === 0 ? "the middle layer" : "layer " + layerName(layer));
      b.setAttribute("aria-label", "Glu " + res + ", " + where + ": charged " + pct(f || 0) + " of the time");
      b.title = "Glu " + res + ", layer " + layerName(layer) + ": " + pct(f || 0) + " charged";
    });
  }

  // ------------------------------------------------------------------ the chart
  var W = 520, H = 330, M = { l: 46, r: 14, t: 14, b: 40 };
  var chart = {};
  function x(pH) { return M.l + (pH / 14) * (W - M.l - M.r); }
  function y(f) { return M.t + (1 - f) * (H - M.t - M.b); }

  function buildChart() {
    var c = svg("svg", { viewBox: "0 0 " + W + " " + H, class: "fx-svg", role: "img" }, els.chart);
    chart.svg = c;
    var grid = svg("g", { class: "fx-grid" }, c);
    [0, 0.25, 0.5, 0.75, 1].forEach(function (f) {
      svg("line", { x1: M.l, x2: W - M.r, y1: y(f), y2: y(f) }, grid);
      var t = svg("text", { x: M.l - 8, y: y(f) + 4, "text-anchor": "end", class: "fx-tick" }, c);
      t.textContent = f === 0 || f === 1 ? String(f) : String(f).replace(/^0/, "");
    });
    for (var p = 0; p <= 14; p += 2) {
      svg("line", { x1: x(p), x2: x(p), y1: y(0), y2: y(0) + 5, class: "fx-axis" }, c);
      var t = svg("text", { x: x(p), y: y(0) + 19, "text-anchor": "middle", class: "fx-tick" }, c);
      t.textContent = String(p);
    }
    svg("line", { x1: M.l, x2: W - M.r, y1: y(0), y2: y(0), class: "fx-axis" }, c);
    var xl = svg("text", { x: (M.l + W - M.r) / 2, y: H - 4, "text-anchor": "middle", class: "fx-axis-label" }, c);
    xl.textContent = "pH";
    var yl = svg("text", { x: 12, y: (M.t + H - M.b) / 2, "text-anchor": "middle", class: "fx-axis-label", transform: "rotate(-90 12 " + (M.t + H - M.b) / 2 + ")" }, c);
    yl.textContent = "charged fraction";
    chart.lines = svg("g", {}, c);
    chart.cursor = svg("line", { y1: y(1), y2: y(0), class: "fx-cursor" }, c);
    chart.dotMono = svg("circle", { r: 4.5, class: "fx-dot-mono" }, c);
    chart.dot = svg("circle", { r: 5.5, class: "fx-dot" }, c);
  }

  function pathFor(values) {
    var d = "", pen = false;
    values.forEach(function (f, i) {
      if (f === null || f === undefined) { pen = false; return; }
      d += (pen ? "L" : "M") + x(data.pH[i]).toFixed(1) + "," + y(f).toFixed(1);
      pen = true;
    });
    return d;
  }

  function drawLines() {
    var s = system();
    chart.lines.textContent = "";
    s.layers.forEach(function (layer, k) {
      if (layer === state.layer) return;
      svg("path", { d: pathFor(s.values[state.res][k]), class: "fx-curve-other" }, chart.lines);
    });
    if (data.monomer[state.res]) {
      svg("path", { d: pathFor(data.monomer[state.res]), class: "fx-curve-mono" }, chart.lines);
    }
    var k = s.layers.indexOf(state.layer);
    svg("path", { d: pathFor(s.values[state.res][k]), class: "fx-curve-sel" }, chart.lines);
    els.chartTitle.textContent = state.n === 1
      ? "Glu " + state.res + ", single layer"
      : "Glu " + state.res + ", " + whereName() + " of " + state.n;
    chart.svg.setAttribute("aria-label", "Titration curve of Glu " + state.res + " in layer " + layerName(state.layer) +
      " of the " + state.n + "-layer fibril, with the other layers and the native monomer for comparison");
  }

  function drawCursor() {
    var pH = data.pH[state.i];
    chart.cursor.setAttribute("x1", x(pH));
    chart.cursor.setAttribute("x2", x(pH));
    var f = value(state.res, state.layer, state.i);
    chart.dot.setAttribute("cx", x(pH));
    chart.dot.setAttribute("cy", y(f || 0));
    var m = data.monomer[state.res] ? data.monomer[state.res][state.i] : null;
    chart.dotMono.style.display = m === null || m === undefined ? "none" : "";
    if (m !== null && m !== undefined) {
      chart.dotMono.setAttribute("cx", x(pH));
      chart.dotMono.setAttribute("cy", y(m));
    }
  }

  // ------------------------------------------------------------------ the 3D view
  // The seven-layer model, drawn from its own coordinates: a backbone trace and one sphere per
  // glutamate. No external viewer, so nothing is loaded from another site.
  var view3d = { on: false, built: false, ry: 0.35, rx: -0.2, w: 400, h: 400 };

  function colourFor(f) {
    // protonated (pale teal) to charged (magenta)
    var a = [217, 233, 232], b = [190, 24, 93];
    return "rgb(" + a.map(function (v, i) { return Math.round(v + (b[i] - v) * f); }).join(",") + ")";
  }

  function build3d() {
    var box = root.querySelector("[data-3d-view]");
    var c = svg("svg", { viewBox: "0 0 400 400", class: "fx-3d-svg" }, box);
    view3d.svg = c;
    view3d.g = svg("g", {}, c);
    var drag = null;
    function down(e) {
      drag = { x: (e.touches ? e.touches[0] : e).clientX, y: (e.touches ? e.touches[0] : e).clientY };
      box.classList.add("is-dragging");
    }
    function move(e) {
      if (!drag) return;
      var p = e.touches ? e.touches[0] : e;
      view3d.ry += (p.clientX - drag.x) * 0.01;
      view3d.rx += (p.clientY - drag.y) * 0.01;
      view3d.rx = Math.max(-1.3, Math.min(1.3, view3d.rx));
      drag = { x: p.clientX, y: p.clientY };
      if (e.cancelable) e.preventDefault();
      paint3d();
    }
    function up() { drag = null; box.classList.remove("is-dragging"); }
    box.addEventListener("mousedown", down);
    window.addEventListener("mousemove", move);
    window.addEventListener("mouseup", up);
    box.addEventListener("touchstart", down, { passive: true });
    box.addEventListener("touchmove", move, { passive: false });
    box.addEventListener("touchend", up);
    box.addEventListener("keydown", function (e) {
      var step = 0.2, used = true;
      if (e.key === "ArrowLeft") view3d.ry -= step;
      else if (e.key === "ArrowRight") view3d.ry += step;
      else if (e.key === "ArrowUp") view3d.rx = Math.max(-1.3, view3d.rx - step);
      else if (e.key === "ArrowDown") view3d.rx = Math.min(1.3, view3d.rx + step);
      else used = false;
      if (used) { e.preventDefault(); paint3d(); }
    });
    view3d.built = true;
  }

  function rotate(p) {
    var cy = Math.cos(view3d.ry), sy = Math.sin(view3d.ry);
    var cx = Math.cos(view3d.rx), sx = Math.sin(view3d.rx);
    var x = p[0] * cy + p[2] * sy;
    var z = -p[0] * sy + p[2] * cy;
    var y = p[1] * cx - z * sx;
    z = p[1] * sx + z * cx;
    return [x, y, z];
  }

  function paint3d() {
    var st = data.structure, i = state.i;
    var scale = 9.4, cx = 200, cy = 200;
    function to2d(p) {
      var r = rotate(p);
      return [cx + r[0] * scale / 1.6, cy - r[1] * scale, r[2]];
    }
    var items = [];
    // A line through the selected glutamate's copies, to show how they stack along the axis.
    var ladder = st.glu.filter(function (g) { return g.res === state.res; })
      .sort(function (a, b) { return a.layer - b.layer; })
      .map(function (g) { return to2d(g.xyz); });
    if (ladder.length > 1) {
      items.push({ depth: ladder.reduce(function (a, p) { return a + p[2]; }, 0) / ladder.length - 0.1,
                   kind: "ladder", pts: ladder });
    }
    st.trace.forEach(function (seg) {
      var pts = seg.ca.map(to2d);
      var depth = pts.reduce(function (a, p) { return a + p[2]; }, 0) / pts.length;
      items.push({ depth: depth, kind: "trace", pts: pts, chain: seg.chain, layer: seg.layer });
    });
    st.glu.forEach(function (g) {
      var p = to2d(g.xyz);
      items.push({ depth: p[2], kind: "glu", p: p, res: g.res, layer: g.layer,
                   f: value(g.res, g.layer, i) });
    });
    items.sort(function (a, b) { return a.depth - b.depth; });

    view3d.g.textContent = "";
    items.forEach(function (it) {
      // Things further away are paler and thinner.
      var t = Math.max(0, Math.min(1, (it.depth + 26) / 52));
      if (it.kind === "trace" || it.kind === "ladder") {
        var d = it.pts.map(function (p, k) { return (k ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1); }).join("");
        if (it.kind === "ladder") {
          svg("path", { d: d, class: "fx-3d-ladder" }, view3d.g);
        } else {
          svg("path", { d: d, class: "fx-3d-trace fx-3d-chain-" + it.chain,
                        "stroke-width": (1.6 + 1.7 * t).toFixed(2), opacity: (0.42 + 0.5 * t).toFixed(2) }, view3d.g);
        }
      } else {
        var sel = it.res === state.res && it.layer === state.layer;
        var c = svg("circle", { cx: it.p[0].toFixed(1), cy: it.p[1].toFixed(1), r: (4 + 3 * t).toFixed(1),
                                fill: colourFor(it.f || 0), class: "fx-3d-glu" + (sel ? " is-selected" : ""),
                                opacity: (0.55 + 0.45 * t).toFixed(2) }, view3d.g);
        c.addEventListener("click", function () { select(it.res, it.layer); });
        var title = svg("title", {}, c);
        title.textContent = "Glu " + it.res + ", " + (it.layer === 0 ? "the middle layer" : "layer " + layerName(it.layer)) +
          ": " + pct(it.f || 0) + " charged";
      }
    });
  }

  function toggle3d() {
    view3d.on = !view3d.on;
    var btn = root.querySelector("[data-3d]");
    btn.setAttribute("aria-pressed", String(view3d.on));
    btn.querySelector("[data-label]").textContent = view3d.on ? "Layer view" : "3D view";
    root.querySelector("[data-3d-panel]").hidden = !view3d.on;
    els.stack.hidden = view3d.on;
    root.querySelector("[data-stack-title]").textContent = view3d.on
      ? "The seven-layer fibril" : "Glutamates by layer";
    if (view3d.on) {
      if (!view3d.built) build3d();
      if (state.n !== 7) setLength(7);
      paint3d();
    }
  }

  // ------------------------------------------------------------------ readout and state
  function readout() {
    var s = system(), i = state.i;
    var f = value(state.res, state.layer, i);
    var total = 0, count = 0;
    data.residues.forEach(function (res) {
      s.values[res].forEach(function (series) { total += series[i]; count += 1; });
    });
    var m = data.monomer[state.res] ? data.monomer[state.res][i] : null;
    var text = "At pH " + fmtPH(data.pH[i]) + ", Glu " + state.res + " in " + whereName() +
      " is charged " + pct(f) + " of the time";
    text += m === null || m === undefined
      ? ", and the native monomer was not simulated below pH 2."
      : ", against " + pct(m) + " in the native monomer.";
    text += " Averaged over the whole model, " + total.toFixed(1) + " of its " + count +
      " glutamates carry a charge.";
    els.readout.textContent = text;
  }

  function update() {
    els.phValue.textContent = fmtPH(data.pH[state.i]);
    els.ph.setAttribute("aria-valuetext", "pH " + fmtPH(data.pH[state.i]));
    paintStack();
    if (view3d.on) paint3d();
    drawCursor();
    readout();
  }

  function select(res, layer) {
    state.res = res;
    state.layer = layer;
    drawLines();
    update();
  }

  function setLength(n) {
    state.n = n;
    var layers = system().layers;
    if (layers.indexOf(state.layer) < 0) {
      // keep the selection near the middle of the new stack
      state.layer = layers.reduce(function (best, l) { return Math.abs(l) < Math.abs(best) ? l : best; }, layers[0]);
    }
    els.layers.querySelectorAll("button").forEach(function (b) {
      b.setAttribute("aria-pressed", String(Number(b.dataset.n) === n));
    });
    if (view3d.on && n !== 7) toggle3d();
    root.querySelector("[data-3d]").hidden = n !== 7;
    root.querySelector("[data-legend-other]").hidden = n === 1;
    buildStack();
    drawLines();
    update();
  }

  function stop() {
    if (!timer) return;
    clearInterval(timer);
    timer = null;
    els.play.setAttribute("aria-pressed", "false");
    els.play.querySelector("[data-label]").textContent = "Play";
  }

  function play() {
    if (timer) { stop(); return; }
    if (state.i >= data.pH.length - 1) state.i = 0;
    els.play.setAttribute("aria-pressed", "true");
    els.play.querySelector("[data-label]").textContent = "Pause";
    timer = setInterval(function () {
      if (state.i >= data.pH.length - 1) { stop(); return; }
      state.i += 1;
      els.ph.value = state.i;
      update();
    }, 420);
  }

  function init(json) {
    data = json;
    Object.keys(data.fibrils).map(Number).sort(function (a, b) { return a - b; }).forEach(function (n) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "fx-seg-btn";
      b.dataset.n = n;
      b.textContent = n;
      b.setAttribute("aria-label", "Show " + n + (n === 1 ? " layer" : " layers"));
      b.addEventListener("click", function () { setLength(n); });
      els.layers.appendChild(b);
    });
    els.ph.max = String(data.pH.length - 1);
    state.i = Math.max(0, data.pH.indexOf(5));
    els.ph.value = state.i;
    els.ph.disabled = false;
    els.play.disabled = false;
    els.ph.addEventListener("input", function () {
      stop();
      state.i = Number(els.ph.value);
      update();
    });
    els.play.addEventListener("click", play);
    root.querySelector("[data-3d]").addEventListener("click", toggle3d);

    buildChart();
    setLength(state.n);
  }

  fetch(root.dataset.src)
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(init)
    .catch(function () {
      els.readout.textContent = "The simulation data could not be loaded. Please reload the page.";
    });
})();
