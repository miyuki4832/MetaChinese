"use strict";
const byId = id => document.getElementById(id);
const {notes, versions} = JSON.parse(byId("records").textContent);
const field = (tag, text) => {
  const element = document.createElement(tag);
  element.textContent = text;
  return element;
};
const modes = ["all", "bounded", "open"];
let mode = "all";
let selected = 15;

function makeGrid(container, cell) {
  container.replaceChildren();
  for (const h of " 名乍然时则") container.append(field("b", h));
  notes.forEach((note, i) => {
    if (i % 5 === 0) container.append(field("b", note.slot[0]));
    container.append(cell(note, i));
  });
}

makeGrid(byId("grid"), (n, i) => {
  const b = field("button", n.character);
  b.title = n.slot + " · " + n.gloss;
  b.setAttribute("aria-label", n.character + " " + b.title + (n.review === "open" ? " 待审" : " 初审通过"));
  b.dataset.review = n.review;
  b.onclick = () => {
    show(i);
    history.pushState(null, "", "#" + n.character);
    if (matchMedia("(max-width:840px)").matches) byId("entry").scrollIntoView();
  };
  return b;
});
const buttons = [...byId("grid").querySelectorAll("button")];

function show(i) {
  selected = i;
  const n = notes[i];
  buttons.forEach((b, k) => b.setAttribute("aria-pressed", k === i));
  byId("char").textContent = n.character;
  byId("meta").textContent = n.slot[0] + " 行　/　" + n.slot[1] + " 列　·　" + (n.review === "open" ? "待审" : "有限初审通过");
  for (const name of ["gloss", "sense", "evidence", "choice", "boundary"]) byId(name).textContent = n[name];
  const trail = byId("trail");
  trail.replaceChildren();
  n.history.forEach(([version, ch], index) => {
    if (index) trail.append("→");
    const a = field("a", ch === "·" ? "空" : ch);
    a.href = "#v" + version;
    a.title = "查看此版的完整矩阵";
    a.append(field("small", "v" + version));
    trail.append(a);
  });
  const source = byId("source");
  source.hidden = !n.reference;
  if (n.reference) {
    source.href = n.reference[1];
    source.textContent = n.reference[0] + " ↗";
  } else source.removeAttribute("href");
  byId("copy").textContent = "复制此字链接";
}

function filter(nextMode) {
  mode = nextMode;
  for (const m of modes) byId(m).setAttribute("aria-pressed", m === mode);
  const q = byId("search").value.trim().toLowerCase();
  buttons.forEach((b, i) => {
    const n = notes[i];
    const text = [n.character, n.slot, n.gloss, n.sense, n.choice, n.evidence, n.boundary, ...n.history.map(h => h[1])].join(" ");
    b.disabled = (mode !== "all" && n.review !== mode) || !text.toLowerCase().includes(q);
  });
  const matches = buttons.filter(b => !b.disabled);
  byId("found").textContent = q ? (matches.length ? matches.length + " 项" : "无匹配") : "";
  byId("entry").hidden = !matches.length;
  if (matches.length && buttons[selected].disabled) {
    show(buttons.indexOf(matches[0]));
    history.replaceState(null, "", "#" + notes[selected].character);
  }
}
for (const m of modes) byId(m).onclick = () => {
  if (m === "all") byId("search").value = "";
  filter(m);
};
byId("search").oninput = () => filter(mode);
byId("copy").onclick = async () => {
  const url = new URL(location.href);
  url.hash = notes[selected].character;
  try {
    await navigator.clipboard.writeText(url.href);
    byId("copy").textContent = "已复制";
  } catch {
    prompt("复制此字链接", url.href);
  }
};

function replay(i) {
  const v = versions[i];
  byId("range").value = i;
  byId("prev").disabled = i === 0;
  byId("next").disabled = i === versions.length - 1;
  byId("rev").textContent = "v" + v.version + "　" + v.modified.slice(11,19) + "　" + v.count + "/35";
  byId("change").textContent = v.changes;
  makeGrid(byId("replay"), (n, k) => {
    const span = field("span", v.grid[k]);
    if (i && versions[i - 1].grid[k] !== v.grid[k]) span.className = "changed";
    return span;
  });
}
function step(i) {
  replay(i);
  history.replaceState(null, "", "#v" + versions[i].version);
}
byId("range").oninput = e => step(+e.target.value);
byId("prev").onclick = () => step(+byId("range").value - 1);
byId("next").onclick = () => step(+byId("range").value + 1);

function navigate() {
  let key;
  try { key = decodeURIComponent(location.hash.slice(1)); } catch { return; }
  const i = notes.findIndex(n => n.character === key);
  const v = versions.findIndex(r => "v" + r.version === key);
  if (i >= 0) {
    byId("search").value = "";
    show(i);
    filter("all");
    byId("entry").scrollIntoView();
  } else if (v >= 0) {
    replay(v);
    byId("versions").scrollIntoView();
  } else if (!key) {
    byId("search").value = "";
    filter("all");
    show(15);
  }
}
show(15);
replay(7);
navigate();
window.addEventListener("hashchange", navigate);
