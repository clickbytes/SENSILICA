"use strict";
const $ = (id) => document.getElementById(id);
const NS = "http://www.w3.org/2000/svg";
const FID = { counted: "#7bd88f", assumed: "#ffb454", synthetic: "#4cc2ff" };
let scenarios = [], A = null, B = null, ti = 0, playing = false, last = 0, phase = 0;
let view = { x: 0, y: 0, k: 1 }, fitK = [1, 1], level = 1;

function fmt(v) {
  if (v >= 1e6) return (v / 1e6).toFixed(2) + " M";
  if (v >= 1e3) return (v / 1e3).toFixed(2) + " k";
  return v.toFixed(v < 10 ? 2 : 0);
}
function fmtP(pw) {   // pW (= pJ per second) to a readable unit
  if (pw >= 1e6) return (pw / 1e6).toFixed(2) + " \u00b5W";
  if (pw >= 1e3) return (pw / 1e3).toFixed(2) + " nW";
  return pw.toFixed(pw < 10 ? 2 : 0) + " pW";
}
const E_DEFAULT = { "e-mac": "0.3", "e-res": "0", "e-mem": "1" };
function energyQuery() { return `&e_mac_pj=${$("e-mac").value || 0}&e_resident_pj_per_byte=${$("e-res").value || 0}&e_mem_scale=${$("e-mem").value || 1}`; }
function modelLabel() {
  const own = Object.keys(E_DEFAULT).some((k) => +$(k).value !== +E_DEFAULT[k]);
  const l = $("model-label"); l.textContent = own ? "own assumption" : "assumed model"; l.className = "fid " + (own ? "synthetic" : "assumed");
}
function el(tag, attrs, parent, text) {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
  if (text !== undefined) e.textContent = text;
  if (parent) parent.appendChild(e);
  return e;
}
function design(p) {
  return `operator=${$(p + "-op").value}&weight_bits=${$(p + "-bits").value}&resident=${$(p + "-res").checked ? 1 : 0}`;
}
async function run(p) {
  const r = await fetch(`/api/run?scenario=${$("scenario").value}&${design(p)}${energyQuery()}`);
  if (!r.ok) throw new Error((await r.json()).error);
  return r.json();
}
async function refresh() {
  $("status").textContent = "computing";
  try {
    A = await run("a");
    B = $("b-on").checked ? await run("b") : null;
    $("status").textContent = "ready";
  } catch (e) { $("status").textContent = "error: " + e.message; return; }
  const sc = scenarios.find((s) => s.id === $("scenario").value);
  $("description").textContent = sc ? sc.description : "";
  $("slider").max = A.nbins - 1;
  buildDiagram(); totals(); drawChart(); update();
}

// ---- diagram ----
const dom = { nodes: {}, edges: {}, groups: {}, gedges: [] };
function anchor(n, side) { return side === "r" ? [n.x + n.w, n.y + n.h / 2] : [n.x, n.y + n.h / 2]; }
function curve(p, q) { const dx = Math.max(30, (q[0] - p[0]) / 2); return `M${p[0]},${p[1]} C${p[0] + dx},${p[1]} ${q[0] - dx},${q[1]} ${q[0]},${q[1]}`; }
function buildDiagram() {
  const world = $("world"); world.innerHTML = "";
  const g = A.graph, byId = {}; g.nodes.forEach((n) => (byId[n.id] = n));
  const gl0 = el("g", { id: "l0" }, world), gl1 = el("g", { id: "l1" }, world);
  dom.l0 = gl0; dom.l1 = gl1; dom.nodes = {}; dom.edges = {}; dom.groups = {}; dom.gedges = [];
  // L0: one box per group, laid out on its own with room between them; flows between consecutive groups
  const gbox = {}, ng = g.groups.length, BW = 270, BH = 170, GAP = 130, cy = (Math.min(...g.nodes.map((n) => n.y)) + Math.max(...g.nodes.map((n) => n.y + n.h))) / 2;
  g.groups.forEach((gr, i) => { gbox[gr.id] = { x: i * (BW + GAP), y: cy - BH / 2, w: BW, h: BH }; });
  g.groups.forEach((gr) => {
    const b = gbox[gr.id], grp = el("g", {}, gl0);
    el("rect", { class: "group", x: b.x, y: b.y, width: b.w, height: b.h }, grp);
    el("text", { class: "t", style: "font-size:22px", x: b.x + 16, y: b.y + 36 }, grp, gr.label);
    dom.groups[gr.id] = { t1: el("text", { style: "font-size:20px", x: b.x + 16, y: b.y + 90 }, grp), t2: el("text", { class: "m", style: "font-size:15px", x: b.x + 16, y: b.y + 120 }, grp), box: b };
  });
  for (let i = 0; i + 1 < ng; i++) {
    const a = gbox[g.groups[i].id], b = gbox[g.groups[i + 1].id];
    const path = el("path", { class: "edge", d: curve([a.x + a.w, a.y + a.h / 2], [b.x, b.y + b.h / 2]) }, gl0);
    dom.gedges.push({ path, from: g.groups[i], to: g.groups[i + 1] });
  }
  dom.bb = [{ x0: 0, y0: cy - BH / 2, x1: ng * BW + (ng - 1) * GAP, y1: cy + BH / 2 },
            { x0: Math.min(...g.nodes.map((n) => n.x)), y0: Math.min(...g.nodes.map((n) => n.y)), x1: Math.max(...g.nodes.map((n) => n.x + n.w)), y1: Math.max(...g.nodes.map((n) => n.y + n.h)) }];
  // L1: nodes and edges
  g.edges.forEach((e) => {
    const path = el("path", { class: "edge", d: curve(anchor(byId[e.from], "r"), anchor(byId[e.to], "l")) }, gl1);
    dom.edges[e.id] = path;
  });
  g.nodes.forEach((n) => {
    const grp = el("g", {}, gl1);
    el("rect", { class: "node", x: n.x, y: n.y, width: n.w, height: n.h }, grp);
    el("rect", { x: n.x, y: n.y + 8, width: 4, height: n.h - 16, fill: FID[n.fidelity] }, grp);
    el("title", {}, grp, `${n.label}\nfidelity: ${n.fidelity}\n${n.note}`);
    el("text", { class: "t", x: n.x + 12, y: n.y + 19 }, grp, n.label);
    dom.nodes[n.id] = { m: el("text", { x: n.x + 12, y: n.y + 36 }, grp), b: el("text", { x: n.x + 12, y: n.y + 50 }, grp),
                        p: el("text", { class: "m", x: n.x + 12, y: n.y + 63 }, grp, n.fidelity) };
  });
  fit(level);
}
function fit(l) {
  if (l === undefined) l = level;
  const svg = $("diagram"), w = svg.clientWidth || 900, h = svg.clientHeight || 400, bb = dom.bb[l], m = 70;
  const k = Math.min((w - 2 * m) / (bb.x1 - bb.x0), (h - 2 * m) / (bb.y1 - bb.y0), 2.2);
  fitK[l] = k;
  view = { k, x: (w - (bb.x1 - bb.x0) * k) / 2 - bb.x0 * k, y: (h - (bb.y1 - bb.y0) * k) / 2 - bb.y0 * k };
  setLevel(l, true);
}
function applyView() { $("world").setAttribute("transform", `translate(${view.x},${view.y}) scale(${view.k})`); }
function setLevel(l, keepView) {
  level = l;
  if (dom.l0) { dom.l0.style.display = l === 0 ? "" : "none"; dom.l1.style.display = l === 1 ? "" : "none"; }
  if (!keepView) fit(l); else applyView();
}

function flowStyle(path, v) {
  const lv = Math.log10(1 + v);
  path.style.strokeWidth = v > 0 ? 1.2 + 1.1 * lv : 0.8;
  path.style.stroke = v > 0 ? `hsl(${200 - 12 * Math.min(lv, 5)},75%,${45 + 4 * Math.min(lv, 5)}%)` : "#34414f";
  path.style.strokeDasharray = v > 0 ? "7 9" : "2 6";
  path._speed = v > 0 ? 12 + 26 * lv : 0;
}
function update() {
  if (!A) return;
  const i = Math.min(ti, A.nbins - 1);
  for (const id in dom.nodes) {
    const b = A.blocks[id], d = dom.nodes[id], pb = B && B.blocks[id];
    d.m.textContent = `${fmt(b.macs_per_s[i])} MAC/s` + (pb ? `  (B ${fmt(pb.macs_per_s[i])})` : "");
    d.b.textContent = `${fmt(b.bytes_per_s[i])} B/s` + (pb ? `  (B ${fmt(pb.bytes_per_s[i])})` : "");
    d.p.textContent = `${fmtP(b.power_pw[i])}` + (pb ? ` (B ${fmtP(pb.power_pw[i])})` : "") + " *";
  }
  for (const id in dom.edges) flowStyle(dom.edges[id], A.flows[id].bytes_per_s[i]);
  A.graph.groups.forEach((gr) => {
    const sum = (k) => gr.nodes.reduce((s, n) => s + A.blocks[n][k][i], 0);
    dom.groups[gr.id].t1.textContent = `${fmt(sum("macs_per_s"))} MAC/s, ${fmtP(sum("power_pw"))}`;
    dom.groups[gr.id].t2.textContent = `${fmt(sum("bytes_per_s"))} B/s in blocks (power assumed)`;
  });
  dom.gedges.forEach((ge) => {
    const inGroup = new Set(ge.from.nodes);
    const v = A.graph.edges.filter((e) => inGroup.has(e.from) && !inGroup.has(e.to) && ge.to.nodes.includes(e.to)).reduce((s, e) => s + A.flows[e.id].bytes_per_s[i], 0);
    flowStyle(ge.path, v);
  });
  $("slider").value = i;
  $("clock").textContent = `${(i * A.bin_s).toFixed(1)} s / ${A.duration_s} s`;
  const cur = $("cursor"); if (cur) cur.setAttribute("x1", (i / (A.nbins - 1)) * 1000), cur.setAttribute("x2", (i / (A.nbins - 1)) * 1000);
}
function totals() {
  const rows = [["", "A", ...(B ? ["B"] : [])], ["avg MAC/s", fmt(A.totals.avg_macs_per_s), ...(B ? [fmt(B.totals.avg_macs_per_s)] : [])],
    ["peak MAC/s", fmt(A.totals.peak_macs_per_s), ...(B ? [fmt(B.totals.peak_macs_per_s)] : [])],
    ["avg bytes/s", fmt(A.totals.avg_bytes_per_s), ...(B ? [fmt(B.totals.avg_bytes_per_s)] : [])],
    ["peak bytes/s", fmt(A.totals.peak_bytes_per_s), ...(B ? [fmt(B.totals.peak_bytes_per_s)] : [])],
    ["avg power*", fmtP(A.totals.avg_power_pw), ...(B ? [fmtP(B.totals.avg_power_pw)] : [])],
    ["peak power*", fmtP(A.totals.peak_power_pw), ...(B ? [fmtP(B.totals.peak_power_pw)] : [])],
    ["- MAC", fmtP(A.power.avg_terms_pw.mac), ...(B ? [fmtP(B.power.avg_terms_pw.mac)] : [])],
    ["- state memory", fmtP(A.power.avg_terms_pw.state), ...(B ? [fmtP(B.power.avg_terms_pw.state)] : [])],
    ["- weights", fmtP(A.power.avg_terms_pw.weight), ...(B ? [fmtP(B.power.avg_terms_pw.weight)] : [])]];
  if (B) rows.push(["B / A MAC", "", (B.totals.avg_macs_per_s / A.totals.avg_macs_per_s).toFixed(2)], ["B / A bytes", "", (B.totals.avg_bytes_per_s / A.totals.avg_bytes_per_s).toFixed(2)], ["B / A power*", "", (B.totals.avg_power_pw / A.totals.avg_power_pw).toFixed(2)]);
  $("totals").innerHTML = rows.map((r, i) => `<tr>${r.map((c) => (i === 0 ? `<th>${c}</th>` : `<td>${c}</td>`)).join("")}</tr>`).join("");
}
function drawChart() {
  const svg = $("chart"), m = $("metric").value; svg.innerHTML = "";
  const sa = A.totals[m], sb = B ? B.totals[m] : [];
  const mx = Math.max(1, ...sa, ...sb), n = sa.length;
  const pts = (s) => s.map((v, i) => `${(i / (n - 1)) * 1000},${115 - (v / mx) * 105}`).join(" ");
  el("polyline", { points: pts(sa), fill: "none", stroke: "#4cc2ff", "stroke-width": 1.6, "vector-effect": "non-scaling-stroke" }, svg);
  if (B) el("polyline", { points: pts(sb), fill: "none", stroke: "#ffb454", "stroke-width": 1.6, "stroke-dasharray": "5 4", "vector-effect": "non-scaling-stroke" }, svg);
  el("line", { id: "cursor", x1: 0, x2: 0, y1: 0, y2: 120, stroke: "#dbe3ee", "stroke-width": 1, "vector-effect": "non-scaling-stroke" }, svg);
  $("ymax").textContent = m === "power_pw" ? `max ${fmtP(mx)} (assumed model)` : `max ${fmt(mx)} ${m === "macs_per_s" ? "MAC/s" : "B/s"}`;
}

// ---- interaction ----
const svg = $("diagram");
svg.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = svg.getBoundingClientRect(), px = e.clientX - r.left, py = e.clientY - r.top, f = Math.exp(-e.deltaY * 0.0015);
  const k = Math.max(fitK[level] * 0.3, Math.min(fitK[level] * 8, view.k * f));
  view.x = px - ((px - view.x) / view.k) * k; view.y = py - ((py - view.y) / view.k) * k; view.k = k; applyView();
  // semantic zoom: out of the pipeline past 0.7 of its fit, into it past 1.6 of the overview's fit
  if (level === 1 && k < fitK[1] * 0.7) setLevel(0); else if (level === 0 && k > fitK[0] * 1.6) setLevel(1);
}, { passive: false });
let drag = null;
svg.addEventListener("pointerdown", (e) => { drag = [e.clientX, e.clientY, view.x, view.y]; svg.setPointerCapture(e.pointerId); svg.style.cursor = "grabbing"; });
svg.addEventListener("pointermove", (e) => { if (drag) { view.x = drag[2] + e.clientX - drag[0]; view.y = drag[3] + e.clientY - drag[1]; applyView(); } });
svg.addEventListener("pointerup", () => { drag = null; svg.style.cursor = "grab"; });
$("lvl0").onclick = () => setLevel(0); $("lvl1").onclick = () => setLevel(1);
$("play").onclick = () => { playing = !playing; $("play").textContent = playing ? "Pause" : "Play"; last = performance.now(); };
$("slider").oninput = (e) => { ti = +e.target.value; update(); };
$("metric").onchange = drawChart;
["scenario", "a-op", "a-bits", "a-res", "b-on", "b-op", "b-bits", "b-res", "e-mac", "e-res", "e-mem"].forEach((id) => ($(id).onchange = () => { modelLabel(); refresh(); }));
$("e-reset").onclick = () => { for (const k in E_DEFAULT) $(k).value = E_DEFAULT[k]; modelLabel(); refresh(); };
window.addEventListener("resize", () => { if (A) fit(level); });   // keep the chosen level
function frame(now) {
  const dt = Math.min(0.1, (now - last) / 1000); last = now; phase += dt;
  if (playing && A) { ti += (dt * +$("speed").value) / A.bin_s; if (ti >= A.nbins) ti = 0; update(); }
  for (const id in dom.edges) { const p = dom.edges[id]; if (p._speed) p.style.strokeDashoffset = -(phase * p._speed) % 16; }
  dom.gedges.forEach((g) => { if (g.path._speed) g.path.style.strokeDashoffset = -(phase * g.path._speed) % 16; });
  requestAnimationFrame(frame);
}

// ---- hot reload: the server says when a file of the simulator changed or the server restarted ----
let boot = null;
function listen() {
  if (location.search.includes("noreload")) return;   // no live channel: screenshots and tests
  const es = new EventSource("/api/events");
  es.addEventListener("hello", (e) => { const b = JSON.parse(e.data).boot; if (boot && boot !== b) location.reload(); boot = b; });
  es.addEventListener("reload", () => location.reload());
}
(async function init() {
  scenarios = await (await fetch("/api/scenarios")).json();
  $("scenario").innerHTML = scenarios.map((s) => `<option value="${s.id}">${s.title}</option>`).join("");
  // Design A starts at the scenario's design; B is the dense reference.
  const qp = new URLSearchParams(location.search);   // ?scenario=ID&level=0 deep-links a view
  if (qp.get("scenario")) $("scenario").value = qp.get("scenario");
  const o = (scenarios.find((s) => s.id === $("scenario").value) || scenarios[0]).operator; $("a-op").value = o.mode; $("a-bits").value = o.weight_bits; $("a-res").checked = o.resident;
  listen(); await refresh(); if (qp.get("level") === "0") setLevel(0); requestAnimationFrame(frame);
})();
