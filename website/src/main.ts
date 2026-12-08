import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Run { rounds: number; accepted_by_round: number[] }
interface Case { k: number; seed: number; n: number; t: number; direct: Run; hybrid: Run }

const PREFS_KEY = "malicious-gossip-viewer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const foot = document.querySelector<HTMLElement>("#foot")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const SVG = "http://www.w3.org/2000/svg";

let data: StudyData;
let cases: Case[] = [];
let current: Case;
let playback: Playback | undefined;

const ratio = (c: Case) => Math.round((c.hybrid.rounds / c.direct.rounds) * 1000) / 1000;
const claim = (id: string) => data.claims.find((c) => c.id === id)!;
// Group mean ratio for a k, taken from claim C1 so the page never computes its own headline number.
const groupMean = (k: number) => { const v = claim("C1").display_values; return k === Number(v[3]) ? v[2] : v[4]; };

function fillClaims(): void {
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => { el.textContent = claim(el.dataset.claim!).text.replace(/ = /g, "\u00a0=\u00a0"); });
  $("#sha").textContent = data.data_sha256;
  const first = cases[0];
  $("#saved-example").textContent = `k = ${first.k}, seed ${first.seed}: Direct needed ${first.direct.rounds} rounds and Hybrid ${first.hybrid.rounds}, a ratio of ${ratio(first).toFixed(3)}.`;
}

function el(name: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVG, name);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

function drawChart(upTo: number): void {
  const svg = $<HTMLElement>("#chart") as unknown as SVGSVGElement;
  svg.replaceChildren();
  const W = 640, H = 300, L = 44, R = 70, T = 16, B = 36;
  const maxR = Math.max(current.direct.rounds, current.hybrid.rounds);
  const total = current.n - current.t;
  const x = (r: number) => L + (r / maxR) * (W - L - R);
  const y = (v: number) => T + (1 - v / total) * (H - T - B);
  svg.append(el("line", { class: "axis", x1: L, y1: y(0), x2: W - R, y2: y(0) }));
  svg.append(el("line", { class: "axis", x1: L, y1: y(0), x2: L, y2: y(total) }));
  svg.append(el("line", { class: "half", x1: L, y1: y(total / 2), x2: W - R, y2: y(total / 2) }));
  for (const v of [0, total / 2, total]) svg.append(el("text", { class: "tick", x: L - 8, y: y(v) + 4, "text-anchor": "end" }, String(v)));
  svg.append(el("text", { class: "tick", x: L, y: H - 12 }, "round 0"));
  svg.append(el("text", { class: "tick", x: W - R, y: H - 12, "text-anchor": "end" }, `round ${maxR}`));
  for (const [proto, cls] of [["direct", "direct"], ["hybrid", "hybrid"]] as const) {
    const series = current[proto].accepted_by_round.slice(0, upTo + 1);
    let d = `M${x(0)},${y(series[0])}`;
    series.forEach((v, i) => { if (i > 0) d += `H${x(i)}V${y(v)}`; });
    svg.append(el("path", { class: `line-${cls}`, d }));
    const last = series.length - 1;
    svg.append(el("text", { class: `label-${cls}`, x: x(last) + 6, y: y(series[last]) + (proto === "direct" ? 14 : -4) }, proto === "direct" ? "Direct" : "Hybrid"));
  }
}

function showCase(): void {
  const c = current;
  $("#case-title").textContent = `k = ${c.k} uncorrupted sources, seed ${c.seed}, n = ${c.n}, t = ${c.t}`;
  const other = cases.find((d) => d.seed === c.seed && d.k !== c.k);
  const rows: [string, string][] = [
    ["Direct Diffusion", `${c.direct.rounds} rounds`],
    ["Hybrid Diffusion", `${c.hybrid.rounds} rounds`],
    ["Hybrid / Direct, this seed", ratio(c).toFixed(3)],
    [`Mean over the k = ${c.k} seeds`, groupMean(c.k)],
  ];
  if (other) rows.push([`Same seed number at k = ${other.k}`, `${ratio(other).toFixed(3)} (separate host layout)`]);
  $("#case-facts").replaceChildren(...rows.map(([dt, dd]) => {
    const div = document.createElement("div");
    const a = document.createElement("dt"); a.textContent = dt;
    const b = document.createElement("dd"); b.textContent = dd; b.className = "num";
    div.append(a, b);
    return div;
  }));
  const maxR = Math.max(c.direct.rounds, c.hybrid.rounds);
  $("#chart-desc").textContent = `Uncorrupted hosts that have accepted, out of ${c.n - c.t}, by round. Hybrid reaches all ${c.n - c.t} in ${c.hybrid.rounds} rounds and Direct in ${c.direct.rounds}. The dotted line marks half.`;
  drawChart(maxR);
  playback?.pause();
  playback = new Playback(maxR + 1, 40, (i) => drawChart(i), (s) => { $("#playstate").textContent = s; });
  $("#playstate").textContent = "paused";
}

function setupViewer(): void {
  const kSel = $<HTMLSelectElement>("#k");
  const seedSel = $<HTMLSelectElement>("#seed");
  const ks = [...new Set(cases.map((c) => c.k))];
  kSel.replaceChildren(...ks.map((k) => new Option(String(k), String(k))));
  const prefs = readPrefs(PREFS_KEY, { k: ks[0], seed: cases[0].seed });
  const pick = (k: number, seed: number) => cases.find((c) => c.k === k && c.seed === seed) ?? cases.find((c) => c.k === k) ?? cases[0];
  const fillSeeds = () => {
    const seeds = cases.filter((c) => c.k === Number(kSel.value)).map((c) => c.seed);
    seedSel.replaceChildren(...seeds.map((s) => new Option(String(s), String(s))));
  };
  current = pick(Number(prefs.k), Number(prefs.seed));
  kSel.value = String(current.k); fillSeeds(); seedSel.value = String(current.seed);
  const update = () => { current = pick(Number(kSel.value), Number(seedSel.value)); seedSel.value = String(current.seed); writePrefs(PREFS_KEY, { k: current.k, seed: current.seed }); showCase(); };
  kSel.addEventListener("change", () => { fillSeeds(); update(); });
  seedSel.addEventListener("change", update);
  $("#play").addEventListener("click", () => { if (reducedMotion.matches) return; playback!.reset(); playback!.play(); });
  $("#pause").addEventListener("click", () => playback?.pause());
  $("#reset").addEventListener("click", () => { playback?.pause(); playback?.jump(Math.max(current.direct.rounds, current.hybrid.rounds)); });
  $("#export").addEventListener("click", () => {
    const c = current;
    downloadJson(`gossip-run-k${c.k}-seed${c.seed}.json`, {
      case: { k: c.k, seed: c.seed, n: c.n, t: c.t, direct_rounds: c.direct.rounds, hybrid_rounds: c.hybrid.rounds, ratio: ratio(c), hybrid_faster: c.hybrid.rounds < c.direct.rounds,
        direct_accepted_by_round: c.direct.accepted_by_round, hybrid_accepted_by_round: c.hybrid.accepted_by_round },
      source: "results/extension/runs.jsonl via data.json",
    }, data, ["C1", "C3", "C4"]);
  });
  showCase();
}

function render(d: StudyData): void {
  data = d;
  cases = d.cases as Case[];
  fillClaims();
  setupViewer();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    foot.hidden = false;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    foot.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
