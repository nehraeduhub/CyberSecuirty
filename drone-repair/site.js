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
const TIPS = [
  ["“Gimbal motor overloaded”", "Take off the gimbal cover and look for sand or grass around the camera. Put the drone on a flat surface, restart it, and run gimbal calibration in the DJI Fly control settings. If the message returns, a part is bent or a cable is torn."],
  ["Compass or GPS errors", "Move away from cars, metal and reinforced concrete, then calibrate the compass from the safety settings. Wait for the home point to be recorded before you take off."],
  ["The remote won’t connect", "Charge both, update both, and choose “Re-pair to aircraft” in DJI Fly. If they still don’t link, the fault is usually an antenna, a cable or the board."],
  ["The drone is lost", "Open “Find My Drone” in DJI Fly for the last recorded position. If it still has power and signal, you can make it beep and flash."],
  ["It vibrates or tilts in the air", "Land and fit a new set of propellers. Even a small nick causes shaking. Turn each motor by hand with the power off: it should feel smooth and quiet."],
  ["Before you send us a drone", "Remove the memory card, photograph the drone from all sides and note its serial number. Ask us before posting a battery, because couriers restrict lithium batteries, above all damaged ones."]
];

/* Part explorer */
const chips = $(".chips"), detail = $(".detail"), tags = $(".tags");
chips.innerHTML = PARTS.map(p => `<button type="button" data-p="${p.id}">${p.name}</button>`).join("");
tags.innerHTML = PARTS.map(p => `<button type="button" tabindex="-1" data-p="${p.id}">${p.tag}</button>`).join("");
const pick = id => {
  const p = PARTS.find(x => x.id === id);
  document.querySelectorAll("[data-p]").forEach(b => b.setAttribute("aria-pressed", b.dataset.p === id));
  detail.innerHTML = `<h3>${p.name}</h3><p><b>Signs</b>${p.signs}</p><p><b>What we do</b>${p.fix}</p><a class="btn" href="#quote">Quote this repair</a>`;
  detail.querySelector("a").onclick = () => { const box = [...document.querySelectorAll("[name=fault]")].find(i => i.value === p.name); box.checked = true; compose(); };
  window.dispatchEvent(new CustomEvent("part", { detail: id }));
};
for (const box of [chips, tags]) box.addEventListener("click", e => { const b = e.target.closest("[data-p]"); if (b) pick(b.dataset.p); });

/* Models */
$(".series").innerHTML = SERIES.map(([n, m], i) => `<button type="button" data-s="${i}"><b>${n}</b><span>${m.join(", ")}</span><i>Get a quote</i></button>`).join("");
$("#model").insertAdjacentHTML("beforeend", SERIES.map(([n, m]) => `<optgroup label="${n}"><option>${n} series, not sure which</option>${m.map(x => `<option>${x}</option>`).join("")}</optgroup>`).join("") + "<option>Another drone</option>");
$(".series").addEventListener("click", e => {
  const b = e.target.closest("[data-s]"); if (!b) return;
  $("#model").value = `${SERIES[b.dataset.s][0]} series, not sure which`; compose();
  $("#quote").scrollIntoView(); $("#model").focus({ preventScroll: true });
});
$(".tips").innerHTML = TIPS.map(([h, p]) => `<article><h3>${h}</h3><p>${p}</p></article>`).join("");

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
  catch { getSelection().selectAllChildren($("#msg")); e.target.textContent = "Selected, now copy it"; }
  setTimeout(() => e.target.textContent = "Copy message", 2000);
});
document.querySelectorAll("[data-wa]").forEach(a => a.href = wa(`Hi ${C.name || "SkyMend"}, I need help with my drone.`));
$("#contact").textContent = [C.whatsapp && `WhatsApp +${C.whatsapp.replace(/\D/g, "")}`, C.email, C.address, C.hours].filter(Boolean).join("\n");

const solid = () => $("header").classList.toggle("solid", scrollY > innerHeight * .75);
addEventListener("scroll", solid, { passive: true }); solid();
compose(); pick("gimbal");
}
