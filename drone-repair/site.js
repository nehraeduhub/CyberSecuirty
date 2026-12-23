{
const C = window.SKYMEND || {}, $ = s => document.querySelector(s);
const wa = text => `https://wa.me/${(C.whatsapp || "").replace(/\D/g, "")}?text=${encodeURIComponent(text)}`;

const PARTS = [
  { id: "gimbal", name: "Camera and gimbal", tag: "Gimbal", signs: "Shaky or tilted video, a black picture, “Gimbal motor overloaded”, a scratched lens.", fix: "Replace the ribbon cable, arm, motor or lens glass, then calibrate. A full gimbal swap only if the parts can’t be saved." },
  { id: "motor", name: "Motors and propellers", tag: "Motors", signs: "Grinding noise, vibration, a propeller that won’t spin, a motor or ESC error.", fix: "Clear out sand and hair, replace the bent motor, and fit propellers in matched pairs." },
  { id: "arm", name: "Arms and legs", tag: "Arms", signs: "A cracked arm, a loose hinge, a snapped landing leg, a drone that sits unevenly.", fix: "Replace the arm or hinge and check the motor and antenna wires that run inside it." },
  { id: "board", name: "Main board and signal", tag: "Main board", signs: "Won’t switch on, no GPS, no video feed, won’t connect to the remote, water damage.", fix: "Clean off corrosion, test each circuit, then repair or replace the board that failed." },
  { id: "battery", name: "Battery and charging", tag: "Battery", signs: "Won’t charge, drains fast, shuts off in flight, a swollen case, burnt contacts.", fix: "Test the battery and charging circuit, clean or replace contacts, and supply a new battery if needed." },
  { id: "sensor", name: "Vision sensors", tag: "Sensors", signs: "“Vision sensor error”, drifting while hovering, stopping for obstacles that aren’t there.", fix: "Clean or replace the damaged sensor, then recalibrate the full vision system." },
  { id: "shell", name: "Body shell", tag: "Shell", signs: "Cracks, missing covers, a battery door or latch that won’t close.", fix: "Move the working parts into a new shell and replace seals, screws and clips." }
];
const SERIES = [
  ["Mini", ["Mini 2", "Mini 2 SE", "Mini 3", "Mini 3 Pro", "Mini 4K", "Mini 4 Pro", "Mini 5 Pro"]],
  ["Air", ["Mavic Air 2", "Air 2S", "Air 3", "Air 3S"]],
  ["Mavic", ["Mavic Pro", "Mavic 2 Pro", "Mavic 2 Zoom", "Mavic 3", "Mavic 3 Classic", "Mavic 3 Pro", "Mavic 4 Pro"]],
  ["Neo and Flip", ["Neo", "Neo 2", "Flip"]],
  ["Avata and FPV", ["Avata", "Avata 2", "DJI FPV"]],
  ["Phantom and Inspire", ["Phantom 3", "Phantom 4", "Inspire 1", "Inspire 2", "Inspire 3"]],
  ["Enterprise", ["Mavic 3 Enterprise", "Matrice 30", "Matrice 350 RTK", "Another work drone"]]
];
const HELP = [
  ["Emergencies", [
    ["It landed in water", "Switch it off and take the battery out. Don’t turn it on to test it and don’t charge it: power is what kills a wet circuit board. Rice doesn’t help. Salt water keeps corroding, so message us the same day."],
    ["The battery is swollen", "Stop using it. Don’t charge, press or pierce it. Keep it somewhere cool, away from anything that burns, and take it to a battery recycling point. A swollen battery can’t be repaired."],
    ["The drone is lost", "Open “Find My Drone” in DJI Fly for the last recorded position. If it still has power and signal, you can make it beep and flash."]
  ]],
  ["Common problems", [
    ["“Gimbal motor overloaded”", "Take off the gimbal cover and look for sand or grass around the camera. Put the drone on a flat surface, restart it, and run gimbal calibration in the DJI Fly control settings. If the message returns, a part is bent or a cable is torn."],
    ["Compass or GPS errors", "Move away from cars, metal and reinforced concrete, then calibrate the compass from the safety settings. Wait for the home point to be recorded before you take off."],
    ["The remote won’t connect", "Charge both, update both, and choose “Re-pair to aircraft” in DJI Fly. If they still don’t link, the fault is usually an antenna, a cable or the board."],
    ["It vibrates or tilts in the air", "Land and fit a new set of propellers. Even a small nick causes shaking. Turn each motor by hand with the power off: it should feel smooth and quiet."]
  ]],
  ["Sending your drone", [
    ["Prepare it", "Remove the memory card, photograph the drone from all sides and note its serial number."],
    ["Pack it safely", "Fit the gimbal cover, fold the arms and pad the box on all sides. Ask us before posting a battery, because couriers restrict lithium batteries, above all damaged ones."],
    ["Check your DJI cover", "Still under warranty or DJI Care Refresh? Ask DJI first. A repair by anyone else can affect that cover."]
  ]]
];

/* Tabs: click, or use the arrow, Home and End keys */
const tabs = (box, panel, items, show) => {
  box.innerHTML = items.map((n, i) => `<button type="button" role="tab" id="${box.id}${i}" aria-controls="${panel.id}">${n}</button>`).join("");
  const all = [...box.children];
  const go = (i, focus) => {
    all.forEach((b, k) => { b.setAttribute("aria-selected", k === i); b.tabIndex = k === i ? 0 : -1; });
    panel.setAttribute("aria-labelledby", all[i].id); if (focus) all[i].focus();
    const b = all[i]; if (box.scrollWidth > box.clientWidth) box.scrollLeft = b.offsetLeft - (box.clientWidth - b.offsetWidth) / 2;
    show(i);
  };
  box.addEventListener("click", e => { const i = all.indexOf(e.target.closest("button")); if (i >= 0) go(i); });
  box.addEventListener("keydown", e => {
    const i = all.indexOf(document.activeElement), n = all.length;
    const to = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1 + n, ArrowUp: i - 1 + n, Home: 0, End: n - 1 }[e.key];
    if (to !== undefined) { e.preventDefault(); go(to % n, true); }
  });
  return go;
};

/* Part explorer */
const detail = $(".detail"), tags = $(".tags");
tags.innerHTML = PARTS.map((p, i) => `<button type="button" tabindex="-1" data-p="${p.id}" data-i="${i}">${p.tag}</button>`).join("");
const pick = tabs($("#parttabs"), detail, PARTS.map(p => p.name), i => {
  const p = PARTS[i];
  for (const b of tags.children) b.setAttribute("aria-pressed", b.dataset.p === p.id);
  detail.innerHTML = `<div><h3>Signs</h3><p>${p.signs}</p></div><div><h3>What we do</h3><p>${p.fix}</p></div><a class="btn" href="#quote">Quote this repair</a>`;
  detail.querySelector("a").onclick = () => { const box = [...document.querySelectorAll("[name=fault]")].find(x => x.value === p.name); box.checked = true; compose(); };
  window.part = p.id; window.dispatchEvent(new CustomEvent("part", { detail: p.id }));
});
tags.addEventListener("click", e => { const b = e.target.closest("button"); if (b) pick(+b.dataset.i); });

/* Models */
$(".series").innerHTML = SERIES.map(([n, m], i) => `<button type="button" data-s="${i}"><b>${n}</b><span>${m.join(", ")}</span><i>Get a quote</i></button>`).join("") + `<button type="button" data-s="x"><b>Not listed?</b><span>Tell us what you have and we’ll say if we can repair it.</span><i>Ask us</i></button>`;
$("#model").insertAdjacentHTML("beforeend", SERIES.map(([n, m]) => `<optgroup label="${n}"><option>${n} series, not sure which</option>${m.map(x => `<option>${x}</option>`).join("")}</optgroup>`).join("") + "<option>Another drone</option>");
$(".series").addEventListener("click", e => {
  const b = e.target.closest("[data-s]"); if (!b) return;
  $("#model").value = b.dataset.s === "x" ? "Another drone" : `${SERIES[b.dataset.s][0]} series, not sure which`; compose();
  $("#quote").scrollIntoView(); $("#model").focus({ preventScroll: true });
});
const help = tabs($("#helptabs"), $("#helppanel"), HELP.map(h => h[0]), i => $("#helppanel").innerHTML = HELP[i][1].map(([h, p]) => `<article><h3>${h}</h3><p>${p}</p></article>`).join(""));
document.querySelectorAll("[data-help]").forEach(a => a.addEventListener("click", () => help(+a.dataset.help)));

/* Quote builder */
const opts = (box, name, type, list) => $(box).innerHTML = list.map((v, i) => `<label><input type="${type}" name="${name}" id="${name}${i}" value="${v}"><span>${v}</span></label>`).join("");
opts("#faults", "fault", "checkbox", [...PARTS.map(p => p.name), "Remote controller", "Not sure"]);
opts("#causes", "cause", "radio", ["Crash", "Water", "It just stopped working", "Something else"]);
opts("#powers", "power", "radio", ["Yes", "No", "Yes, with an error"]);
const val = n => [...document.querySelectorAll(`[name=${n}]:checked`)].map(i => i.value).join(", ");
const text = () => {
  const f = { model: $("#model").value, city: $("#city").value.trim(), person: $("#person").value.trim(), notes: $("#notes").value.trim() };
  const lines = [["Drone", f.model], ["Needs fixing", val("fault")], ["What happened", val("cause")], ["Switches on", val("power")], ["City", f.city], ["Notes", f.notes]].filter(l => l[1]).map(l => `${l[0]}: ${l[1]}`);
  return `Hi ${C.name || "SkyMend"}, ${f.person ? `I’m ${f.person}. ` : ""}I’d like a quote for a drone repair.` + (lines.length ? `\n\n${lines.join("\n")}` : "");
};
const form = $("form"), KEY = "skymend-quote";
function compose() {
  const t = text(); $("#msg").textContent = t; $("#send").href = wa(t);
  const s = {}; for (const e of form.elements) if (e.id) s[e.id] = /checkbox|radio/.test(e.type) ? e.checked : e.value;
  try { sessionStorage.setItem(KEY, JSON.stringify(s)); } catch {}
}
try { const s = JSON.parse(sessionStorage.getItem(KEY) || "{}"); for (const id in s) { const e = document.getElementById(id); if (e) typeof s[id] === "boolean" ? e.checked = s[id] : e.value = s[id]; } } catch {}
form.addEventListener("input", compose);
form.addEventListener("submit", e => { e.preventDefault(); $("#send").focus(); });
$("#copy").addEventListener("click", async e => {
  try { await navigator.clipboard.writeText(text()); e.target.textContent = "Copied"; }
  catch { getSelection().selectAllChildren($("#msg")); e.target.textContent = "Selected"; }
  setTimeout(() => e.target.textContent = "Copy", 2000);
});
$("#clear").addEventListener("click", () => { form.reset(); compose(); });
document.querySelectorAll("[data-wa]").forEach(a => a.href = wa(`Hi ${C.name || "SkyMend"}, I need help with my drone.`));
$("#contact").textContent = [C.whatsapp && `WhatsApp +${C.whatsapp.replace(/\D/g, "")}`, C.email, C.address, C.hours].filter(Boolean).join("\n");

$("#year").textContent = new Date().getFullYear();

/* Mobile menu */
const menu = $(".menu"), nav = $("#nav");
const open = on => { menu.setAttribute("aria-expanded", on); nav.classList.toggle("open", on); };
menu.addEventListener("click", () => open(menu.getAttribute("aria-expanded") !== "true"));
nav.addEventListener("click", () => open(false));
addEventListener("keydown", e => { if (e.key === "Escape" && nav.classList.contains("open")) { open(false); menu.focus(); } });

/* Policies share this page: #privacy, #terms and so on show them */
const POL = window.POLICIES, main = $("#main"), pol = $("#policies");
const showPolicy = tabs($("#poltabs"), $("#polpanel"), POL.map(p => p.tab), i => {
  $("#polpanel").innerHTML = `<h2>${POL[i].title}</h2>${POL[i].body}`;
  if (!pol.hidden && location.hash.slice(1) !== POL[i].id) history.replaceState(null, "", "#" + POL[i].id);
});
const route = () => {
  const id = location.hash.slice(1), i = POL.findIndex(p => p.id === id), was = !pol.hidden;
  main.hidden = i >= 0; pol.hidden = i < 0;
  if (i >= 0) { showPolicy(i); scrollTo({ top: 0, behavior: "instant" }); }
  else if (was) (document.getElementById(id) || document.body).scrollIntoView({ behavior: "instant" });
};
showPolicy(0); addEventListener("hashchange", route); route();

compose(); pick(0); help(0);

/* The 3D code loads after the page is readable. With data saver on, the picture stays. */
const load = src => new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = no; document.body.append(s); });
const start = () => { if (!navigator.connection?.saveData) load("vendor/three.min.js").then(() => load("scene.js")).catch(() => {}); };
const soon = () => window.requestIdleCallback ? requestIdleCallback(start, { timeout: 1500 }) : setTimeout(start, 200);
document.readyState === "complete" ? soon() : addEventListener("load", soon);
}
