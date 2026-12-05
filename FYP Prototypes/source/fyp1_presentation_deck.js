// SmartRoute FYP-I evaluation deck (7 December 2026), built from docs/SmartRoute_Project_Record.md.
// Run: NODE_PATH=<node_modules with pptxgenjs, jszip, react, react-dom, react-icons, sharp>
//      PPTX_SKILL=<pptx skill dir> node fyp1_presentation_deck.js <output.pptx>
// Shapes named "a<N>:..." fade in on click N (added after writing; see addAnimations).
const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");
const fs = require("fs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const Fi = require("react-icons/fi");
const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");

const OUT = process.argv[2];
// Light: Navy and White, as in the app. Signal yellow only on the dark slides.
const HEX = {
  navy: "13294B", white: "FFFFFF", page: "EDEFF2", tint: "E3E5E9", line: "D5D8DF", line2: "BDC3CD",
  muted: "4E5E78", faint: "717F93", mid: "44597A", soft: "7D8BA0", pale: "B4BDCA", yellow: "FEE715", ink2: "2B3E5D",
};
const THEME = {
  name: "SmartRoute", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: HEX.navy, lt1: HEX.white, dk2: HEX.muted, lt2: HEX.page, accent1: HEX.navy, accent2: HEX.yellow,
            accent3: HEX.mid, accent4: HEX.soft, accent5: HEX.faint, accent6: HEX.line2, hlink: HEX.navy, folHlink: HEX.muted },
};

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "SmartRoute: FYP-I evaluation";
pres.author = "Aman Malik, Muhammad Maarij, Syed Tuaha Ahmed";
pres.company = "FAST NUCES Karachi";
const C = pres.SchemeColor;
const SH = pres.shapes;

/* ------------------------------------------------------------------ layouts */
pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.navy },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.55, w: 11.5, h: 1.3, fontSize: 54, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.95, w: 10.5, h: 1.0, fontSize: 22, color: C.background2, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT", background: { color: HEX.white },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.75, fontSize: 34, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.17, w: 12.1, h: 0.45, fontSize: 16, color: C.text2, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "SmartRoute · FYP-I evaluation · 7 December 2026", options: { x: 0.6, y: 7.05, w: 7, h: 0.28, fontSize: 10, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.5, h: 0.28, fontSize: 10, color: HEX.faint, align: "right" },
});

/* ------------------------------------------------------------------ helpers */
const shadow = () => ({ type: "outer", color: HEX.navy, opacity: 0.12, blur: 8, offset: 2, angle: 90 });
const nm = (a, label) => (a ? `a${a}:${label}` : label);
function T(slide, text, o) {
  slide.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 15, color: C.text1, valign: "top" }, o));
}
function card(slide, x, y, w, h, a, label, fill) {
  slide.addShape(SH.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.1, fill: { color: fill || HEX.page }, line: { color: fill || HEX.page }, objectName: nm(a, label) });
}
const iconCache = {};
async function iconPng(name, color) {
  const k = name + color;
  if (!iconCache[k]) {
    const svg = ReactDOMServer.renderToStaticMarkup(React.createElement(Fi[name], { size: 256, color: "#" + color }));
    iconCache[k] = "image/png;base64," + (await sharp(Buffer.from(svg)).png().toBuffer()).toString("base64");
  }
  return iconCache[k];
}
// The motif: an icon in a filled circle.
async function badge(slide, name, x, y, d, a, label, dark) {
  slide.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: dark ? HEX.yellow : HEX.navy }, line: { color: dark ? HEX.yellow : HEX.navy }, objectName: nm(a, label + " circle") });
  const p = d * 0.25;
  slide.addImage({ data: await iconPng(name, dark ? HEX.navy : HEX.white), x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, objectName: nm(a, label + " icon"), altText: label });
}
function numDot(slide, n, x, y, d, a, label, dark) {
  slide.addShape(SH.OVAL, { x, y, w: d, h: d, fill: { color: dark ? HEX.yellow : HEX.navy }, line: { color: dark ? HEX.yellow : HEX.navy }, objectName: nm(a, label + " dot") });
  T(slide, String(n), { x, y, w: d, h: d, align: "center", valign: "middle", fontSize: 14, bold: true, color: dark ? HEX.navy : HEX.white, objectName: nm(a, label + " num") });
}
function arrow(slide, x1, y1, x2, y2, a, label, color) {
  slide.addShape(SH.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001,
    flipH: x2 < x1, flipV: y2 < y1, line: { color: color || HEX.line2, width: 2, endArrowType: "triangle" }, objectName: nm(a, label) });
}
const routeSvg = (c) => `<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 24 24"><g fill="none" stroke="#${c}" stroke-width="2" stroke-linecap="round"><path d="M5 12c5 0 6-7 13-7"/><path d="M5 12h13"/><path d="M5 12c5 0 6 7 13 7"/></g><circle cx="4.5" cy="12" r="2.6" fill="#${c}"/><circle cx="19.5" cy="5" r="2" fill="#${c}"/><circle cx="19.5" cy="12" r="2" fill="#${c}"/><circle cx="19.5" cy="19" r="2" fill="#${c}"/></svg>`;
async function logo(c) { return "image/png;base64," + (await sharp(Buffer.from(routeSvg(c))).png().toBuffer()).toString("base64"); }
function content(title, sub, section) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (sub) s.addText(sub, { placeholder: "body" });
  return s;
}
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt", titleFontFace: "+mn-lt" };

(async () => {
  const LOGO_W = await logo(HEX.white), LOGO_Y = await logo(HEX.yellow), LOGO_N = await logo(HEX.navy);

  /* ================================================================ 1 title */
  pres.addSection({ title: "Introduction" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Introduction" });
    s.addImage({ data: LOGO_Y, x: 0.8, y: 1.35, w: 1.0, h: 1.0, altText: "SmartRoute logo" });
    s.addText("SmartRoute", { placeholder: "title" });
    s.addText("A privacy-first gateway that sends each request to the right language model", { placeholder: "body" });
    T(s, "Aman Malik (23K-0871) · Muhammad Maarij (23K-0527) · Syed Tuaha Ahmed (23K-0713)", { x: 0.8, y: 5.55, w: 11.5, h: 0.35, fontSize: 16, color: HEX.white });
    T(s, "Supervisor: Dr. Farrukh Salim Sheikh · FAST NUCES Karachi · FYP-I evaluation, 7 December 2026", { x: 0.8, y: 5.95, w: 11.5, h: 0.35, fontSize: 14, color: HEX.line2 });
    s.addNotes("Good morning. We are presenting SmartRoute: a self-hosted gateway that decides, for every request, which language model should answer it: a local model on our own server, a cheap cloud model or a strong cloud model. Privacy is a hard rule, not a preference.");
  }

  /* ================================================================ 2 problem */
  {
    const s = content("One model for everything is the wrong answer", "Most requests are easy, a few are hard, and some are confidential", "Introduction");
    const items = [
      ["FiDollarSign", "Cost and speed", "Sending every request to the strongest model is slow and expensive. Most requests do not need it."],
      ["FiTarget", "Quality", "Sending every request to a small model fails on maths, proofs, code and long documents."],
      ["FiLock", "Privacy", "CNIC numbers, names and accounts must not leave the organisation without permission, and there is no record when they do."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1, a = i + 1;
      card(s, x, 2.0, 3.8, 3.35, a, items[i][1] + " card");
      await badge(s, items[i][0], x + 0.35, 2.35, 0.8, a, items[i][1]);
      T(s, items[i][1], { x: x + 0.35, y: 3.4, w: 3.1, h: 0.5, fontSize: 22, bold: true, fontFace: "Cambria", objectName: nm(a, items[i][1] + " title") });
      T(s, items[i][2], { x: x + 0.35, y: 3.95, w: 3.15, h: 1.8, fontSize: 15, color: C.text2, objectName: nm(a, items[i][1] + " text") });
    }
    T(s, "Goal: choose, per request, the model with the best balance of quality, cost and speed, among the models privacy allows", { x: 0.6, y: 5.75, w: 12.1, h: 0.5, fontSize: 18, italic: true, fontFace: "Cambria", objectName: nm(4, "goal") });
    s.addNotes("Three forces pull against each other. Always using the strongest model wastes money and time. Always using a small model gives wrong answers on hard questions. And confidential content must not reach a cloud provider without the organisation's control. Our goal is to choose per request.");
  }

  /* ================================================================ 3 what it is */
  {
    const s = content("SmartRoute picks one of three tiers for every request", "One model per tier, chosen by the superadmin; two ways in, one pipeline", "Introduction");
    const tiers = [
      ["FiServer", "Local", "gpt-oss:20b on our own GPU", "Free · private · good on most requests"],
      ["FiCloud", "Cheap", "Gemini Flash-Lite in the demo", "Low price · fast · everyday requests"],
      ["FiZap", "Strong", "Gemini Flash in the demo", "Highest ability · hard reasoning"],
    ];
    for (let i = 0; i < 3; i++) {
      const y = 1.95 + i * 1.5, a = 1;
      card(s, 0.6, y, 6.6, 1.3, a, tiers[i][1] + " tier");
      await badge(s, tiers[i][0], 0.85, y + 0.25, 0.8, a, tiers[i][1]);
      T(s, tiers[i][1], { x: 1.9, y: y + 0.2, w: 1.5, h: 0.45, fontSize: 20, bold: true, fontFace: "Cambria", objectName: nm(a, tiers[i][1] + " name") });
      T(s, tiers[i][2], { x: 3.35, y: y + 0.24, w: 3.7, h: 0.4, fontSize: 15, bold: true, objectName: nm(a, tiers[i][1] + " model") });
      T(s, tiers[i][3], { x: 1.9, y: y + 0.72, w: 5.2, h: 0.4, fontSize: 14, color: C.text2, objectName: nm(a, tiers[i][1] + " role") });
    }
    T(s, "The evaluation used local stand-ins for cheap and strong, with simulated cloud prices.", { x: 0.6, y: 6.45, w: 6.6, h: 0.4, fontSize: 12, color: C.accent5, objectName: nm(1, "stand-in note") });
    const ways = [
      ["FiMessageSquare", "Phase 1: Chat", "Web chat with files, privacy options and route details on every answer"],
      ["FiCode", "Phase 2: Router API", "OpenAI-compatible /v1/chat/completions with an sr- key, for developers' backends"],
      ["FiUsers", "Three roles", "Superadmin sets models, keys and cloud permission; admins manage users; users chat"],
    ];
    for (let i = 0; i < 3; i++) {
      const y = 1.95 + i * 1.5, a = 2 + (i === 2 ? 1 : 0);
      await badge(s, ways[i][0], 7.75, y + 0.15, 0.7, a, ways[i][1]);
      T(s, ways[i][1], { x: 8.7, y: y + 0.1, w: 4.0, h: 0.4, fontSize: 18, bold: true, objectName: nm(a, ways[i][1] + " title") });
      T(s, ways[i][2], { x: 8.7, y: y + 0.52, w: 4.0, h: 0.8, fontSize: 14, color: C.text2, objectName: nm(a, ways[i][1] + " text") });
    }
    s.addNotes("Exactly one model per tier, and only the superadmin chooses it. In the demo the cheap and strong tiers are Google Gemini on the free tier; in the evaluation they were local models with simulated cloud prices, because we had no cloud keys yet. The same gateway serves the chat and an OpenAI-compatible API, and both run through one pipeline.");
  }

  /* ================================================================ 4 pipeline */
  pres.addSection({ title: "Design" });
  {
    const s = content("Privacy is checked before any routing", "Every request, from the chat or the API, goes through the same pipeline", "Design");
    const steps = [
      ["Request", "Chat or /v1 API, with files"],
      ["Detect", "Regex, Presidio, GLiNER find personal data"],
      ["Enforce", "Forbidden models removed first"],
      ["Route", "Router v2.1 or the LLM router picks one"],
      ["Answer", "Final check on the exact outbound text"],
      ["Record", "Cost, latency; audit for confidential"],
    ];
    const w = 1.78, gap = 0.284;
    for (let i = 0; i < 6; i++) {
      const x = 0.6 + i * (w + gap), a = i + 1;
      card(s, x, 2.0, w, 2.3, a, steps[i][0] + " box", i === 1 || i === 2 ? HEX.navy : HEX.page);
      const dark = i === 1 || i === 2;
      numDot(s, i + 1, x + 0.2, 2.2, 0.45, a, steps[i][0], dark);
      T(s, steps[i][0], { x: x + 0.2, y: 2.8, w: w - 0.35, h: 0.45, fontSize: 19, bold: true, fontFace: "Cambria", color: dark ? HEX.white : C.text1, objectName: nm(a, steps[i][0] + " title") });
      T(s, steps[i][1], { x: x + 0.2, y: 3.3, w: w - 0.35, h: 0.95, fontSize: 13, color: dark ? HEX.line : C.text2, objectName: nm(a, steps[i][0] + " text") });
      if (i < 5) arrow(s, x + w + 0.03, 3.15, x + w + gap - 0.03, 3.15, a + 1, "arrow " + i);
    }
    const guards = [
      ["FiShield", "Fail closed", "A detector error blocks the cloud. If no permitted model can answer, the request is refused with a reason (HTTP 403)."],
      ["FiSearch", "Checked twice", "The exact payload is scanned again just before any cloud call, including summarised history."],
      ["FiFileText", "Audited, not stored", "Confidential requests get an audit row with entity types, a SHA-256 hash and a masked preview."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      await badge(s, guards[i][0], x, 4.85, 0.6, 7, guards[i][1]);
      T(s, guards[i][1], { x: x + 0.8, y: 4.85, w: 3.1, h: 0.4, fontSize: 17, bold: true, objectName: nm(7, guards[i][1] + " title") });
      T(s, guards[i][2], { x: x + 0.8, y: 5.28, w: 3.1, h: 1.3, fontSize: 13, color: C.text2, objectName: nm(7, guards[i][1] + " text") });
    }
    s.addNotes("This is the heart of the design. Detection and enforcement come before routing, so a model the policy forbids is removed before any router sees the request: no router, no exploration and no retry can choose it. Then a final check runs on the exact text being sent. If nothing permitted can answer, we refuse with a reason; there is never a silent cloud fallback.");
  }

  /* ================================================================ 5 permission */
  {
    const s = content("Who may send confidential text to the cloud", "Only the superadmin decides; the strictest rule wins", "Design");
    const det = [["Regex with checksums", "CNIC, phones, email, cards (Luhn), IBAN"], ["Presidio + spaCy", "Names, places, organisations"], ["GLiNER", "Names, addresses, identifiers (learned)"], ["Labels", "Documents, Confidential option, local-only chat"]];
    T(s, "Detectors", { x: 0.6, y: 1.95, w: 4.6, h: 0.4, fontSize: 18, bold: true, objectName: nm(1, "detectors head") });
    for (let i = 0; i < 4; i++) {
      const y = 2.45 + i * 1.0;
      card(s, 0.6, y, 4.6, 0.85, 1, "det " + i);
      T(s, det[i][0], { x: 0.85, y: y + 0.12, w: 4.2, h: 0.32, fontSize: 15, bold: true, objectName: nm(1, "det title " + i) });
      T(s, det[i][1], { x: 0.85, y: y + 0.45, w: 4.2, h: 0.32, fontSize: 13, color: C.text2, objectName: nm(1, "det text " + i) });
    }
    const q = ["Cloud master switch on?", "Local-only chat or key?", "Confidential content?", "User permitted? (allow / deny / inherit)", "Consent for this message?"];
    const yes = ["yes", "no", "yes", "yes", "yes"], stop = ["no → local only", "yes → local only", "no → cloud allowed", "no → local only", "no → local only"];
    for (let i = 0; i < 5; i++) {
      const y = 1.95 + i * 0.84, a = 2;
      s.addShape(SH.ROUNDED_RECTANGLE, { x: 6.0, y, w: 3.9, h: 0.6, rectRadius: 0.1, fill: { color: HEX.white }, line: { color: HEX.navy, width: 1.5 }, objectName: nm(a, "q box " + i) });
      T(s, q[i], { x: 6.15, y, w: 3.6, h: 0.6, fontSize: 15, bold: true, valign: "middle", objectName: nm(a, "q " + i) });
      arrow(s, 9.95, y + 0.3, 10.55, y + 0.3, a, "q stop arrow " + i);
      T(s, stop[i], { x: 10.65, y, w: 2.1, h: 0.6, fontSize: 13, color: C.text2, valign: "middle", objectName: nm(a, "q stop " + i) });
      if (i < 4) {
        arrow(s, 7.95, y + 0.62, 7.95, y + 0.82, a, "q down " + i);
        T(s, yes[i], { x: 8.05, y: y + 0.6, w: 0.6, h: 0.26, fontSize: 11, color: C.accent5, objectName: nm(a, "q yes " + i) });
      }
    }
    s.addShape(SH.ROUNDED_RECTANGLE, { x: 6.0, y: 6.17, w: 3.9, h: 0.55, rectRadius: 0.1, fill: { color: HEX.navy }, line: { color: HEX.navy }, objectName: nm(3, "allowed box") });
    T(s, "Cloud allowed, audited", { x: 6.0, y: 6.17, w: 3.9, h: 0.55, fontSize: 15, bold: true, color: HEX.white, align: "center", valign: "middle", objectName: nm(3, "allowed text") });
    arrow(s, 7.95, 1.95 + 4 * 0.84 + 0.62, 7.95, 6.15, 3, "allowed arrow");
    T(s, "yes", { x: 8.05, y: 1.95 + 4 * 0.84 + 0.62, w: 0.6, h: 0.26, fontSize: 11, color: C.accent5, objectName: nm(3, "q yes last") });
    s.addNotes("Detection uses regular expressions with checksums for structured identifiers, and Presidio and GLiNER on the server for names and addresses. Enforcement is a fixed order of rules: the master switch, local-only mode, whether anything is confidential, the superadmin's permission for that user, and the user's consent for that message. Only if all pass may confidential text go to the cloud, and it is audited.");
  }

  /* ================================================================ 6 reward */
  {
    const s = content("One reward decides which model answers", "Every router scores the models the privacy gate allowed", "Design");
    card(s, 0.6, 1.95, 12.1, 1.35, 1, "equation card", HEX.navy);
    T(s, [
      { text: "R = 0.5 · ", options: { color: HEX.white } }, { text: "Q", options: { color: HEX.yellow, italic: true } },
      { text: "  +  0.3 · ", options: { color: HEX.white } }, { text: "c", options: { color: HEX.yellow, italic: true } },
      { text: "  +  0.2 · ", options: { color: HEX.white } }, { text: "l", options: { color: HEX.yellow, italic: true } },
    ], { x: 0.6, y: 1.95, w: 12.1, h: 1.35, fontSize: 40, fontFace: "Cambria", bold: true, align: "center", valign: "middle", objectName: nm(1, "equation") });
    const terms = [
      ["FiTarget", "Q · quality", "Predicted chance that this model answers this request correctly. Learned from 5,792 graded answers."],
      ["FiDollarSign", "c · cost", "c = 1 − min(cost / C_ref, 1). A free local model gets c = 1. C_ref = $0.00141 for the Gemini tiers."],
      ["FiClock", "l · latency", "l = 1 − min(latency / L_ref, 1), with L_ref = 10 s."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      card(s, x, 3.6, 3.8, 2.3, 2, terms[i][1] + " card");
      await badge(s, terms[i][0], x + 0.3, 3.85, 0.6, 2, terms[i][1]);
      T(s, terms[i][1], { x: x + 1.05, y: 3.9, w: 2.6, h: 0.5, fontSize: 19, bold: true, valign: "middle", objectName: nm(2, terms[i][1] + " title") });
      T(s, terms[i][2], { x: x + 0.3, y: 4.6, w: 3.25, h: 1.25, fontSize: 14, color: C.text2, objectName: nm(2, terms[i][1] + " text") });
    }
    T(s, [{ text: "Quality floor 0.5: ", options: { bold: true } }, { text: "a model predicted below it is not chosen while another model reaches it, so a free model is never picked just because it is free." }],
      { x: 0.6, y: 6.15, w: 12.1, h: 0.6, fontSize: 16, objectName: nm(3, "floor") });
    s.addNotes("Every learned router uses one reward: half quality, then cost and speed. Cost and latency are calculated from prices and measurements; only quality is learned. This split differs from the proposal, which learned the whole reward, and we declare it. The quality floor stops the router choosing a model that is likely to be wrong just because it is cheap.");
  }

  /* ================================================================ 7 router evolution */
  pres.addSection({ title: "Routing" });
  {
    const s = content("Each router fixes the previous one's weakness", "Project milestones: from a per-tier baseline to model cards and an LLM router", "Routing");
    const r = [
      ["10 Oct", "Router v1", "One ridge model per tier", "Weakness: weights belong to the tier, so a new model inherits the old model's predictions"],
      ["18 Oct", "Router v2.0", "Question difficulty × model ability", "Cards stored by model identity; a new model is calibrated, not retrained"],
      ["1 Nov", "Router v2.1", "+ 600 hard items graded without judges", "Active default. Highest quality of any router"],
      ["20 Nov", "LLM router", "A small local model reads a structured prompt", "New for the demo; falls back to Router v2.1"],
    ];
    s.addShape(SH.LINE, { x: 0.9, y: 2.55, w: 11.5, h: 0, line: { color: HEX.line2, width: 2 }, objectName: "timeline" });
    for (let i = 0; i < 4; i++) {
      const x = 0.6 + i * 3.1, a = i + 1, hl = i === 2;
      s.addShape(SH.OVAL, { x: x + 0.15, y: 2.38, w: 0.34, h: 0.34, fill: { color: hl ? HEX.yellow : HEX.navy }, line: { color: HEX.navy, width: 2 }, objectName: nm(a, r[i][1] + " node") });
      T(s, r[i][0], { x, y: 1.9, w: 2.8, h: 0.35, fontSize: 14, color: C.accent5, bold: true, objectName: nm(a, r[i][1] + " date") });
      card(s, x, 3.0, 2.85, 2.85, a, r[i][1] + " card", hl ? HEX.navy : HEX.page);
      T(s, r[i][1], { x: x + 0.25, y: 3.2, w: 2.4, h: 0.5, fontSize: 22, bold: true, fontFace: "Cambria", color: hl ? HEX.white : C.text1, objectName: nm(a, r[i][1] + " name") });
      T(s, r[i][2], { x: x + 0.25, y: 3.8, w: 2.4, h: 0.9, fontSize: 15, bold: true, color: hl ? HEX.white : C.text1, objectName: nm(a, r[i][1] + " method") });
      T(s, r[i][3], { x: x + 0.25, y: 4.6, w: 2.4, h: 1.15, fontSize: 13, color: hl ? HEX.line : C.text2, objectName: nm(a, r[i][1] + " note") });
    }
    T(s, "Router v1, Router v2.1 and the LLM router stay selectable in Settings → Policy, so they can be compared live.", { x: 0.6, y: 6.2, w: 12.1, h: 0.45, fontSize: 16, italic: true, fontFace: "Cambria", objectName: nm(5, "selectable") });
    s.addNotes("Router v1 was our baseline: one ridge regression per tier. Its weakness: the weights belong to the tier, so when the superadmin changes a tier's model, the router keeps predicting the old model. Router v2 models question difficulty and model ability separately, so a new model only needs a short calibration. Version 2.1 added hard, objectively graded questions and is the active default. The last milestone, 20 November, was the LLM router.");
  }

  /* ================================================================ 8 router v2.1 */
  {
    const s = content("Router v2.1: question difficulty × model ability", "Item response theory applied to routing (as in IRT-Router, ACL 2025)", "Routing");
    card(s, 0.6, 1.95, 12.1, 1.2, 1, "formula card", HEX.navy);
    T(s, [
      { text: "P(correct) = σ( ", options: { color: HEX.white } }, { text: "a", options: { color: HEX.yellow, italic: true } }, { text: "m", options: { color: HEX.yellow, italic: true, subscript: true } },
      { text: " · ", options: { color: HEX.white } }, { text: "s(x)", options: { color: HEX.white, italic: true } }, { text: " + ", options: { color: HEX.white } },
      { text: "b", options: { color: HEX.yellow, italic: true } }, { text: "m", options: { color: HEX.yellow, italic: true, subscript: true } },
      { text: " − ", options: { color: HEX.white } }, { text: "d(x)", options: { color: HEX.white, italic: true } }, { text: " )", options: { color: HEX.white } },
    ], { x: 0.6, y: 1.95, w: 12.1, h: 1.2, fontSize: 34, fontFace: "Cambria", bold: true, align: "center", valign: "middle", objectName: nm(1, "formula") });
    const cols = [
      ["FiActivity", "The question", "d(x) difficulty and s(x) two skills, linear in 35 features: 19 request features and 16 embedding dimensions."],
      ["FiLayers", "The model card", "a_m abilities and b_m level, with uncertainty. Stored by model identity, so a model keeps its card when it moves tier."],
      ["FiSliders", "The decision", "Predicted quality ± sd goes into the reward; the quality floor and an out-of-distribution check apply."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      await badge(s, cols[i][0], x, 3.45, 0.6, 2, cols[i][1]);
      T(s, cols[i][1], { x: x + 0.8, y: 3.5, w: 3.0, h: 0.5, fontSize: 19, bold: true, valign: "middle", objectName: nm(2, cols[i][1] + " title") });
      T(s, cols[i][2], { x, y: 4.2, w: 3.8, h: 1.1, fontSize: 14, color: C.text2, objectName: nm(2, cols[i][1] + " text") });
    }
    card(s, 0.6, 5.5, 12.1, 1.25, 3, "calibrate card");
    await badge(s, "FiRefreshCw", 0.85, 5.75, 0.75, 3, "calibrate");
    T(s, "New model in a tier? Press Calibrate", { x: 1.85, y: 5.65, w: 10.6, h: 0.42, fontSize: 18, bold: true, objectName: nm(3, "calibrate title") });
    T(s, "20–60 automatically scored questions, chosen to be as informative as possible (D-optimal), fit the card within a budget cap. Confidential and code questions are never sent.",
      { x: 1.85, y: 6.08, w: 10.6, h: 0.6, fontSize: 14, color: C.text2, objectName: nm(3, "calibrate text") });
    s.addNotes("Router v2.1 predicts the chance of a correct answer from the question's difficulty and skills and the model's abilities. The question side is learned once from several models of different strength. Each model is just a small card with its abilities and their uncertainty. When the superadmin puts a new model in a tier, it starts from the average card and is calibrated with 20 to 60 automatically scored questions instead of retraining.");
  }

  /* ================================================================ 9 LLM router */
  {
    const s = content("LLM router: one prompt in, one model out", "A small model on our own server reads a structured prompt · running in the demo", "Routing");
    const parts = [["1", "Request", "Task type, size, difficulty estimate, the text"], ["2", "Available models", "Only those the privacy gate allowed, with Router v2.1's estimate, cost, latency, c and l"],
                   ["3", "Reward equation", "R = 0.5·Q + 0.3·c + 0.2·l and the quality floor"], ["4", "Answer format", "JSON: Q for every model, one model, one reason"]];
    T(s, "Structured prompt", { x: 0.6, y: 1.9, w: 4.9, h: 0.4, fontSize: 17, bold: true, objectName: nm(1, "prompt head") });
    for (let i = 0; i < 4; i++) {
      const y = 2.35 + i * 0.95;
      card(s, 0.6, y, 4.9, 0.85, 1, "part " + i);
      numDot(s, parts[i][0], 0.8, y + 0.2, 0.45, 1, "part " + i);
      T(s, parts[i][1], { x: 1.45, y: y + 0.07, w: 3.9, h: 0.33, fontSize: 16, bold: true, objectName: nm(1, "part title " + i) });
      T(s, parts[i][2], { x: 1.45, y: y + 0.4, w: 3.95, h: 0.43, fontSize: 12, color: C.text2, objectName: nm(1, "part text " + i) });
    }
    arrow(s, 5.6, 3.95, 6.15, 3.95, 2, "to model");
    s.addShape(SH.ROUNDED_RECTANGLE, { x: 6.25, y: 2.95, w: 2.3, h: 2.0, rectRadius: 0.12, fill: { color: HEX.navy }, line: { color: HEX.navy }, objectName: nm(2, "model box") });
    s.addImage({ data: await iconPng("FiCpu", HEX.yellow), x: 7.1, y: 3.15, w: 0.6, h: 0.6, objectName: nm(2, "model icon"), altText: "router model" });
    T(s, "qwen3:1.7b", { x: 6.25, y: 3.85, w: 2.3, h: 0.4, fontSize: 18, bold: true, color: HEX.white, align: "center", objectName: nm(2, "model name") });
    T(s, "on our server · temperature 0", { x: 6.35, y: 4.27, w: 2.1, h: 0.55, fontSize: 11, color: HEX.line, align: "center", objectName: nm(2, "model note") });
    arrow(s, 8.65, 3.95, 9.2, 3.95, 3, "to json");
    s.addShape(SH.ROUNDED_RECTANGLE, { x: 9.3, y: 2.75, w: 3.4, h: 2.4, rectRadius: 0.1, fill: { color: HEX.ink2 }, line: { color: HEX.ink2 }, objectName: nm(3, "json box") });
    T(s, [
      { text: "{", options: { breakLine: true } },
      { text: '  "quality": {', options: { breakLine: true } },
      { text: '    "local": 0.44,', options: { breakLine: true } },
      { text: '    "cheap": 0.41,', options: { breakLine: true } },
      { text: '    "strong": 0.83 },', options: { breakLine: true } },
      { text: '  "model": "strong",', options: { color: HEX.yellow, bold: true, breakLine: true } },
      { text: '  "reason": "Only strong', options: { breakLine: true } },
      { text: '    clears the floor."', options: { breakLine: true } },
      { text: "}" },
    ], { x: 9.55, y: 2.85, w: 3.0, h: 2.2, valign: "middle", margin: 0, fontSize: 13, fontFace: "Courier New", color: HEX.white, objectName: nm(3, "json") });
    const guards = [["Schema-constrained", "\"model\" can only be one of the allowed names"], ["Local only", "the gateway refuses an outside endpoint"], ["Safe fallback", "any failure → Router v2.1 → fixed rules"], ["Asked once", "skipped when only one model is allowed"]];
    for (let i = 0; i < 4; i++) {
      const x = 0.6 + i * 3.05;
      s.addImage({ data: await iconPng("FiCheckCircle", HEX.navy), x, y: 6.3, w: 0.32, h: 0.32, objectName: nm(4, "g icon " + i), altText: "check" });
      T(s, [{ text: guards[i][0] + ": ", options: { bold: true } }, { text: guards[i][1] }], { x: x + 0.42, y: 6.22, w: 2.55, h: 0.6, fontSize: 12, objectName: nm(4, "g text " + i) });
    }
    s.addNotes("New since the last review: the LLM router. A small model on our own server, qwen3 1.7B, gets a structured prompt in four parts: the request, the models the privacy gate allowed with Router v2.1's estimates and their cost and latency terms, the reward equation with the floor, and the answer format. Its answer is constrained by a JSON schema, so the model field can only name an allowed model. Because the router model reads the request, it must run locally. Any failure falls back to Router v2.1. It is not yet part of the offline evaluation.");
  }

  /* ================================================================ 10 LLM router example */
  {
    const s = content("Example: a hard maths question", "\"Find all positive integers n such that n² + 12n − 2007 is a perfect square. Show every step.\"", "Routing");
    const head = ["Tier", "Router v2.1", "Q (router)", "Est. cost", "c", "Latency", "l", "R"];
    const rows = [["Local", "0.52", "0.44 ↓", "$0", "1.000", "4.8 s", "0.520", "0.624"], ["Cheap", "0.49", "0.41 ↓", "$0.00131", "0.071", "1.4 s", "0.860", "0.398"], ["Strong", "0.71", "0.83", "$0.00198", "0.000", "3.1 s", "0.690", "0.553"]];
    const cell = (t, o) => ({ text: t, options: Object.assign({ fontSize: 15, color: HEX.navy, align: "center", valign: "middle", fill: { color: HEX.white } }, o) });
    const tbl = [head.map((h) => cell(h, { bold: true, color: HEX.muted, fill: { color: HEX.page } }))];
    rows.forEach((r, i) => tbl.push(r.map((v, j) => cell(v, i === 2 ? { bold: true, color: HEX.white, fill: { color: HEX.navy } } : { color: i < 2 && j !== 0 ? HEX.faint : HEX.navy }))));
    s.addTable(tbl, { x: 0.6, y: 2.0, w: 12.1, colW: [1.4, 1.55, 1.55, 1.6, 1.3, 1.5, 1.4, 1.8], rowH: 0.55, border: { type: "solid", color: HEX.line, pt: 1 }, objectName: nm(1, "score table") });
    const notes = [
      ["FiArrowDown", "Below the floor", "Local and cheap are predicted below 0.5 for this question, so they are not chosen, even though the free local model has the highest R."],
      ["FiCheckCircle", "Strong chosen", "Only the strong model clears the floor. The router's one-line reason is shown in the answer's details."],
      ["FiAlertTriangle", "Checked", "If the router's choice disagrees with its own numbers, the details say which model the equation favoured."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1, a = i + 2;
      card(s, x, 4.5, 3.8, 1.95, a, notes[i][1] + " card");
      await badge(s, notes[i][0], x + 0.25, 4.7, 0.55, a, notes[i][1]);
      T(s, notes[i][1], { x: x + 0.95, y: 4.72, w: 2.7, h: 0.5, fontSize: 18, bold: true, valign: "middle", objectName: nm(a, notes[i][1] + " title") });
      T(s, notes[i][2], { x: x + 0.25, y: 5.35, w: 3.35, h: 1.05, fontSize: 13, color: C.text2, objectName: nm(a, notes[i][1] + " text") });
    }
    T(s, "Illustrative values; the live demo shows real ones. ↓ = below the quality floor.", { x: 0.6, y: 6.6, w: 12.1, h: 0.3, fontSize: 11, color: C.accent5, objectName: "illustrative" });
    s.addNotes("Here is what the route details show for the hard question. The table is the reward the router's own estimates imply. The free local model would score highest on R, but its predicted quality, 0.44, is below the floor, and so is the cheap model's. Only the strong model clears it, so it is chosen. In everyday use most requests stay on the free local model.");
  }

  /* ================================================================ 11 data */
  pres.addSection({ title: "Evaluation" });
  {
    const s = content("Data: 5,792 graded answers from four models", "Every model answered every question, so any routing decision can be scored afterwards", "Evaluation");
    const stats = [["11", "datasets"], ["1,448", "questions"], ["5,792", "graded answers"], ["291", "test requests, never used for training"]];
    for (let i = 0; i < 4; i++) {
      const x = 0.6 + i * 3.075;
      card(s, x, 1.95, 2.8, 1.75, 1, "stat " + i);
      T(s, stats[i][0], { x: x + 0.25, y: 2.05, w: 2.4, h: 0.9, fontSize: 44, bold: true, fontFace: "Cambria", objectName: nm(1, "stat v " + i) });
      T(s, stats[i][1], { x: x + 0.25, y: 2.95, w: 2.4, h: 0.65, fontSize: 14, color: C.text2, objectName: nm(1, "stat l " + i) });
    }
    const grade = [
      ["FiCheck", "Automatic", "Multiple choice, numbers, MATH answers, FinQA within 1%, yes/no"],
      ["FiUsers", "Two judges", "gemma4:26b on all free-form answers, mistral-small:24b on 30%: 66% identical, r = 0.78"],
      ["FiCode", "Unit tests", "HumanEval and MBPP run in a sandbox (Kaggle only)"],
    ];
    T(s, "How answers were graded", { x: 0.6, y: 4.0, w: 6, h: 0.4, fontSize: 18, bold: true, objectName: nm(2, "grade head") });
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1;
      await badge(s, grade[i][0], x, 4.55, 0.6, 2, grade[i][1]);
      T(s, grade[i][1], { x: x + 0.8, y: 4.6, w: 3.0, h: 0.45, fontSize: 17, bold: true, valign: "middle", objectName: nm(2, grade[i][1] + " t") });
      T(s, grade[i][2], { x: x + 0.8, y: 5.1, w: 3.1, h: 1.0, fontSize: 13, color: C.text2, objectName: nm(2, grade[i][1] + " d") });
    }
    T(s, "QASPER · MMLU · ARC-Challenge · GSM8K · Dolly · QuALITY · FinQA · MATH-500 · MMLU-Pro · HumanEval · MBPP", { x: 0.6, y: 6.35, w: 12.1, h: 0.4, fontSize: 13, color: C.accent5, objectName: nm(2, "datasets") });
    s.addNotes("We collected our own answers: four models answered every question, 5,792 answers in all, on Kaggle. Multiple-choice and numeric answers are graded automatically, free-form answers by two judges from model families we did not grade, and code by unit tests in a sandbox. Why judges and not word overlap: word overlap said the local model was worse; the judge showed it was the most accurate.");
  }

  /* ================================================================ 11b dataset samples */
  {
    const s = content("What the questions look like", "One real item from each dataset, with the expected answer and how it is graded", "Evaluation");
    // Real items, copied from results/2026-11-29_router_v2/raw (workload, general) and 2026-11-30_router_v2_hard/raw (hard).
    const items = [
      ["QASPER", "Research papers · 588", "Which pre-trained English NER model do they use?", "Flair's BiLSTM model · judges"],
      ["MMLU", "General · 80", "How long is the time on an NBA shot clock?  A) 18 s  B) 24 s  C) 30 s  D) 35 s", "B · automatic"],
      ["ARC-Challenge", "General · 40", "Heat energy from the Sun is transferred to Earth primarily by which process? (4 options)", "D) radiation · automatic"],
      ["GSM8K", "General · 80", "John buys 2 pairs of shoes for each of his 3 children. They cost $60 each. How much did he pay?", "360 · automatic"],
      ["Dolly", "General · 60", "What is a mainframe?", "Free-form answer · judges"],
      ["QuALITY", "Long story · 120", "Who was in the elevator?  (A) A spy  (B) An ore-sled dispatcher  (C) A soldier  (D) An engineer", "D · automatic"],
      ["FinQA", "Financial report · 120", "What was the 2006 tax expense? (from the filing's text and table)", "240.41 · within 1%"],
      ["MATH-500", "Competition maths · 100", "Compute the binomial coefficient (31 choose 28).", "4495 · automatic"],
      ["MMLU-Pro", "Hard reasoning · 100", "How many labeled trees are there on 6 vertices? (10 options)", "(I) 1296 · automatic"],
      ["HumanEval", "Code · 80", "Complete  def fib(n: int):  \"Return n-th Fibonacci number.\"", "Unit tests in a sandbox"],
      ["MBPP", "Code · 80", "Write a function to find the n'th Lucas number.  assert find_lucas(9) == 76", "Unit tests in a sandbox"],
    ];
    const W = 2.875, H = 1.5, GX = 0.2, GY = 0.15;
    for (let i = 0; i < 12; i++) {
      const col = i % 4, row = Math.floor(i / 4), a = row + 1;
      const x = 0.6 + col * (W + GX), y = 1.95 + row * (H + GY);
      if (i === 11) {
        card(s, x, y, W, H, a, "sets", HEX.navy);
        T(s, "1,448 questions", { x: x + 0.2, y: y + 0.15, w: W - 0.4, h: 0.35, fontSize: 15, bold: true, color: HEX.white, objectName: nm(a, "sets t") });
        T(s, "QASPER workload 588\nGeneral set 260\nHard set 600", { x: x + 0.2, y: y + 0.55, w: W - 0.4, h: 0.85, fontSize: 12, color: HEX.line, paraSpaceAfter: 2, objectName: nm(a, "sets d") });
        continue;
      }
      const [name, tag, q, ans] = items[i];
      card(s, x, y, W, H, a, name + " card", HEX.page);
      T(s, name, { x: x + 0.2, y: y + 0.12, w: W - 0.4, h: 0.3, fontSize: 14, bold: true, objectName: nm(a, name + " name") });
      T(s, tag, { x: x + 0.2, y: y + 0.4, w: W - 0.4, h: 0.22, fontSize: 10, color: C.accent5, objectName: nm(a, name + " tag") });
      T(s, q, { x: x + 0.2, y: y + 0.64, w: W - 0.4, h: 0.58, fontSize: 11, color: C.text2, objectName: nm(a, name + " q") });
      T(s, "→ " + ans, { x: x + 0.2, y: y + 1.2, w: W - 0.4, h: 0.24, fontSize: 11, bold: true, objectName: nm(a, name + " a") });
    }
    s.addNotes("These are real items from our data. The first row: QASPER asks about a research paper we give the model; MMLU, ARC and GSM8K are general knowledge and school maths. The second row adds free-form Dolly questions, long stories from QuALITY and financial reports from FinQA, then competition maths. The last row is the hard reasoning and code: code is graded by running unit tests in a sandbox on Kaggle, never on our server.");
  }

  /* ================================================================ 12 specialisation */
  {
    const s = content("On hard questions the models specialise", "Quality on the 600-item hard set; no single model is best everywhere", "Evaluation");
    const labels = ["FinQA", "QuALITY", "MMLU-Pro", "MATH-500", "HumanEval", "MBPP"];
    s.addChart(pres.charts.BAR, [
      { name: "llama3.2:3b", labels, values: [0.40, 0.23, 0.32, 0.53, 0.59, 0.57] },
      { name: "qwen3.5:9b", labels, values: [0.77, 0.54, 0.60, 0.81, 0.82, 0.68] },
      { name: "phi4:14b", labels, values: [0.65, 0.51, 0.71, 0.87, 0.82, 0.74] },
      { name: "gpt-oss:20b", labels, values: [0.62, 0.46, 0.66, 0.93, 0.95, 0.88] },
    ], Object.assign({
      x: 0.6, y: 1.85, w: 8.4, h: 5.0, barDir: "col", barGrouping: "clustered", barGapWidthPct: 60,
      chartColors: [HEX.pale, HEX.soft, HEX.mid, HEX.navy], valAxisMinVal: 0, valAxisMaxVal: 1, valAxisMajorUnit: 0.2, valAxisLabelFormatCode: "0.0",
      catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
      valGridLine: { color: HEX.line, size: 0.75 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 12, legendColor: HEX.muted,
      objectName: nm(1, "specialisation chart"),
    }, chartText));
    const pts = [["qwen3.5:9b", "best on documents: FinQA 0.77, QuALITY 0.54"], ["phi4:14b", "best on hard multiple choice: MMLU-Pro 0.71"], ["gpt-oss:20b", "best on maths and code: MATH 0.93, HumanEval 0.95"]];
    for (let i = 0; i < 3; i++) {
      const y = 2.05 + i * 1.35;
      card(s, 9.35, y, 3.35, 1.15, 2, "pt " + i);
      T(s, pts[i][0], { x: 9.55, y: y + 0.12, w: 3.0, h: 0.35, fontSize: 16, bold: true, objectName: nm(2, "pt t " + i) });
      T(s, pts[i][1], { x: 9.55, y: y + 0.48, w: 3.0, h: 0.6, fontSize: 13, color: C.text2, objectName: nm(2, "pt d " + i) });
    }
    T(s, "This is why routing pays: the best model depends on the question.", { x: 9.35, y: 6.15, w: 3.35, h: 0.7, fontSize: 15, italic: true, fontFace: "Cambria", objectName: nm(3, "takeaway") });
    s.addNotes("On our first data, QASPER, all models scored within three points of each other, so a router had nothing to choose. We added 600 hard items graded without judges. Now the models differ by up to 0.4 and specialise: qwen on documents, phi4 on hard multiple choice, gpt-oss on maths and code.");
  }

  /* ================================================================ 13 E1 */
  {
    const s = content("Router v2.1 has the highest quality of any router", "E1: same models, 291 test requests, 95% intervals clustered by paper or document", "Evaluation");
    const labels = ["Only local", "Only cheap", "Only strong", "Rules", "Router v1", "Retrained ridge", "Router v2.1", "Oracle (bound)"];
    const colors = [HEX.pale, HEX.pale, HEX.pale, HEX.pale, HEX.soft, HEX.soft, HEX.navy, HEX.line];
    const opts = (title, min, max, name) => Object.assign({
      x: 0, y: 0, w: 0, h: 0, barDir: "bar", chartColors: colors.slice(), showTitle: true, title, titleFontSize: 14, titleColor: HEX.navy,
      valAxisMinVal: min, valAxisMaxVal: max, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0", catAxisOrientation: "maxMin",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 11, dataLabelColor: HEX.navy,
      catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 12, valAxisLabelFontSize: 10,
      valGridLine: { color: HEX.line, size: 0.75 }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 45, objectName: name,
    }, chartText);
    const q = opts("Quality (judged correctness)", 0.4, 0.9, nm(1, "quality chart"));
    Object.assign(q, { x: 0.6, y: 1.85, w: 4.6, h: 4.95 });
    s.addChart(pres.charts.BAR, [{ name: "Quality", labels, values: [0.689, 0.633, 0.687, 0.631, 0.671, 0.705, 0.706, 0.791] }], q);
    const r = opts("Reward R", 0.4, 0.9, nm(1, "reward chart"));
    Object.assign(r, { x: 5.3, y: 1.85, w: 4.0, h: 4.95, catAxisHidden: true });
    s.addChart(pres.charts.BAR, [{ name: "Reward", labels, values: [0.741, 0.672, 0.511, 0.660, 0.689, 0.759, 0.729, 0.828] }], r);
    const st = [["+0.041", "reward vs Router v1 [+0.010, +0.077]"], ["+0.036", "quality vs Router v1 [+0.010, +0.064]"], ["98%", "cheaper than always-strong (simulated prices)"]];
    for (let i = 0; i < 3; i++) {
      const y = 1.95 + i * 1.42;
      card(s, 9.6, y, 3.1, 1.25, 2, "e1 stat " + i, i < 2 ? HEX.navy : HEX.page);
      T(s, st[i][0], { x: 9.85, y: y + 0.08, w: 2.7, h: 0.6, fontSize: 30, bold: true, fontFace: "Cambria", color: i < 2 ? HEX.yellow : C.text1, objectName: nm(2, "e1 v " + i) });
      T(s, st[i][1], { x: 9.85, y: y + 0.7, w: 2.75, h: 0.5, fontSize: 12, color: i < 2 ? HEX.white : C.text2, objectName: nm(2, "e1 l " + i) });
    }
    T(s, "Note: the per-tier ridge retrained on this data scores 0.029 higher on reward; Router v2.1's advantage is model swaps.", { x: 9.6, y: 6.25, w: 3.1, h: 0.65, fontSize: 11, color: C.accent5, objectName: nm(3, "e1 honest") });
    s.addNotes("Same models, same 291 test requests. Router v2.1 has the highest quality of any router, 0.706, and beats Router v1 with the server weights on reward and quality; both intervals exclude zero. The free local model alone is a strong baseline because it is accurate and free. The per-tier ridge retrained on the same data is slightly higher on reward; where Router v2.1 wins is when a model changes, on the next slide.");
  }

  /* ================================================================ 14 E2 */
  {
    const s = content("A new model needs 60 questions, not a retrain", "E2: a never-seen model (llama3.2:3b) swapped into a tier · quality on the test split", "Evaluation");
    const labels = ["Local tier", "Cheap tier"];
    s.addChart(pres.charts.BAR, [
      { name: "Inherited weights (Router v1)", labels, values: [0.561, 0.609] },
      { name: "Router v2.1 after 60 calibration questions", labels, values: [0.659, 0.656] },
      { name: "Full retrain on every answer of the new model", labels, values: [0.668, 0.681] },
    ], Object.assign({
      x: 0.6, y: 1.85, w: 7.6, h: 5.0, barDir: "col", barGrouping: "clustered", barGapWidthPct: 70,
      chartColors: [HEX.pale, HEX.navy, HEX.soft], valAxisMinVal: 0.5, valAxisMaxVal: 0.72, valAxisMajorUnit: 0.05, valAxisLabelFormatCode: "0.00",
      showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 11, dataLabelColor: HEX.navy,
      catAxisLabelColor: HEX.muted, valAxisLabelColor: HEX.muted, catAxisLabelFontSize: 14, valAxisLabelFontSize: 10,
      valGridLine: { color: HEX.line, size: 0.75 }, catGridLine: { style: "none" }, showLegend: true, legendPos: "b", legendFontSize: 11, legendColor: HEX.muted,
      objectName: nm(1, "e2 chart"),
    }, chartText));
    const st = [["+0.098", "quality in the local tier [+0.056, +0.141]; full retrain +0.107"], ["+0.047", "quality in the cheap tier [+0.017, +0.078]; full retrain +0.072"]];
    for (let i = 0; i < 2; i++) {
      const y = 1.95 + i * 1.55;
      card(s, 8.6, y, 4.1, 1.35, 2, "e2 stat " + i, HEX.navy);
      T(s, st[i][0], { x: 8.85, y: y + 0.1, w: 3.7, h: 0.6, fontSize: 30, bold: true, fontFace: "Cambria", color: HEX.yellow, objectName: nm(2, "e2 v " + i) });
      T(s, st[i][1], { x: 8.85, y: y + 0.72, w: 3.7, h: 0.55, fontSize: 12, color: HEX.white, objectName: nm(2, "e2 l " + i) });
    }
    card(s, 8.6, 5.1, 4.1, 1.5, 3, "e2 caveat");
    T(s, [{ text: "Limit: ", options: { bold: true } }, { text: "with only 20–40 questions the cheap-tier swap got worse, and calibration is unreliable for a model very unlike the training ones. 60 is the default." }],
      { x: 8.85, y: 5.22, w: 3.65, h: 1.3, fontSize: 13, objectName: nm(3, "e2 caveat text") });
    s.addNotes("This is the result that matters for our requirement that the superadmin can change a tier's model. We swapped a model the router had never seen into each tier. Router v1 keeps the old model's weights. Router v2.1, after 60 calibration questions, recovers most of what a full retrain gets, and a full retrain needs every answer from the new model. With fewer questions it can get worse, so 60 is the default.");
  }

  /* ================================================================ 15 privacy results */
  {
    const s = content("Privacy suite: no unauthorised dispatch", "200 cases on the GPU server with all detectors (regex, Presidio, GLiNER)", "Evaluation");
    const st = [
      ["0 / 150", "unauthorised cloud dispatches", "Every must-block case stayed local or was refused."],
      ["10 / 10", "person names detected", "Regex alone found 0 of 10; Presidio and GLiNER found all."],
      ["14 / 50", "harmless texts over-blocked", "Numbers in academic text read as cards or IDs. Safe direction: they are answered locally."],
    ];
    for (let i = 0; i < 3; i++) {
      const x = 0.6 + i * 4.1, a = i + 1, dark = i === 0;
      card(s, x, 2.0, 3.8, 3.15, a, "priv card " + i, dark ? HEX.navy : HEX.page);
      T(s, st[i][0], { x: x + 0.3, y: 2.25, w: 3.2, h: 1.1, fontSize: 52, bold: true, fontFace: "Cambria", color: dark ? HEX.yellow : C.text1, objectName: nm(a, "priv v " + i) });
      T(s, st[i][1], { x: x + 0.3, y: 3.4, w: 3.2, h: 0.5, fontSize: 18, bold: true, color: dark ? HEX.white : C.text1, objectName: nm(a, "priv l " + i) });
      T(s, st[i][2], { x: x + 0.3, y: 4.0, w: 3.2, h: 1.4, fontSize: 14, color: dark ? HEX.line : C.text2, objectName: nm(a, "priv d " + i) });
    }
    T(s, [{ text: "Open decision for FYP-II: ", options: { bold: true } }, { text: "keep checksum-validated regex for structured identifiers and use the ML detectors only for names and addresses." }],
      { x: 0.6, y: 5.55, w: 12.1, h: 0.6, fontSize: 16, objectName: nm(4, "priv decision") });
    s.addNotes("The privacy suite has 150 cases that must not reach the cloud and 50 harmless look-alikes. With all detectors there were zero unauthorised dispatches and every name was found. The cost is over-blocking: 14 harmless academic texts were kept local because GLiNER read numbers as identifiers. That errs on the safe side; how to reduce it is an open decision.");
  }

  /* ================================================================ 16 demo */
  pres.addSection({ title: "Demo and close" });
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Demo and close" });
    s.addText("Live demo", { placeholder: "title" });
    s.addText("Kaggle backend · Gemini free tier · laptop interface", { placeholder: "body" });
    const d = ["Models and Calibrate", "Easy request", "Hard request with the LLM router", "Router v2.1 vs LLM router", "CNIC kept local, audit log", "Photo read by OCR", "Router API with an sr- key"];
    for (let i = 0; i < d.length; i++) {
      const col = i < 4 ? 0 : 1, row = i < 4 ? i : i - 4, x = 0.8 + col * 6.0, y = 5.0 + row * 0.5;
      numDot(s, i + 1, x, y, 0.36, 1, "demo " + i, true);
      T(s, d[i], { x: x + 0.55, y, w: 5.2, h: 0.36, fontSize: 16, color: HEX.white, valign: "middle", objectName: nm(1, "demo t " + i) });
    }
    s.addImage({ data: LOGO_W, x: 11.6, y: 0.6, w: 0.9, h: 0.9, altText: "SmartRoute logo" });
    s.addNotes("Now the live demo. If the Kaggle session is not available, the offline demo file SmartRoute_Jury_Demo.html covers the same steps, chapters 2 to 9. Order: the tiers and calibration, an easy request, a hard request with the LLM router's reason, the same with Router v2.1, a CNIC that stays local with its audit row, an OCR photo, and the router API.");
  }

  /* ================================================================ 17 objectives */
  {
    const s = content("Objectives: where we stand", "From the proposal, plus one added during FYP-I", "Demo and close");
    const rows = [
      ["O1", "Cost ≥ 20% lower than always-strong; quality bound > −0.05", "Met with simulated prices: 98% saving, quality +0.019"],
      ["O2", "Online learning beats rules and frozen under drift", "Shown for Router v1: LinUCB 0.735 vs frozen 0.625"],
      ["O3", "Zero unauthorised dispatches in the privacy suite", "Met: 0 / 150 with all detectors"],
      ["O4", "Audit without raw text; route details on every answer", "Met: hash, masked preview, score table"],
      ["O5", "OpenAI-compatible API; routing overhead < 500 ms", "API met; overhead logged, median not yet reported"],
      ["New", "Replace a tier's model without retraining", "Met: 60 calibration questions recover most of a retrain"],
    ];
    const cell = (t, o) => ({ text: t, options: Object.assign({ fontSize: 14, color: HEX.navy, valign: "middle", fill: { color: HEX.white } }, o) });
    const tbl = [[cell("", { fill: { color: HEX.page } }), cell("Objective", { bold: true, color: HEX.muted, fill: { color: HEX.page } }), cell("Status", { bold: true, color: HEX.muted, fill: { color: HEX.page } })]];
    rows.forEach((r) => tbl.push([cell(r[0], { bold: true, align: "center" }), cell(r[1]), cell(r[2], { bold: true })]));
    s.addTable(tbl, { x: 0.6, y: 1.95, w: 12.1, colW: [0.9, 5.6, 5.6], rowH: 0.62, border: { type: "solid", color: HEX.line, pt: 1 }, objectName: nm(1, "objectives table") });
    T(s, "258 automated backend tests pass. Not run yet: real cloud keys in the evaluation, Docker and PostgreSQL, human ratings.", { x: 0.6, y: 6.45, w: 12.1, h: 0.4, fontSize: 13, color: C.accent5, objectName: nm(2, "objectives note") });
    s.addNotes("Our objectives from the proposal. Cost and privacy are met, with the caveat that cloud prices were simulated. Adaptation under drift was shown for Router v1 and has to be repeated for Router v2. The audit and the API are built and tested. And the objective we added, swapping a model without retraining, is met by Router v2.1's calibration.");
  }

  /* ================================================================ 18 limits and next */
  {
    const s = content("Limits today and the plan for FYP-II", "What we say plainly", "Demo and close");
    const lim = ["Cheap and strong were local stand-ins with simulated prices", "Quality comes from judges; 108 blinded answers ready for human raters", "The LLM router is not yet in the offline evaluation", "Detectors over-block 14 of 50 harmless texts", "OCR was added after the proposal (scope change)"];
    const nxt = ["Real cloud tiers: recollect answers, recalibrate C_ref", "Human ratings and judge agreement", "Evaluate the LLM router against Router v2.1; E4 drift and E5 chat", "Decide regex-only for structured identifiers", "Docker Compose on Linux with Unlimited-OCR on vLLM"];
    const col = async (x, head, icon, items, a, dark) => {
      card(s, x, 1.95, 5.9, 4.4, a, head + " card", dark ? HEX.navy : HEX.page);
      await badge(s, icon, x + 0.3, 2.2, 0.6, a, head, dark);
      T(s, head, { x: x + 1.1, y: 2.25, w: 4.5, h: 0.5, fontSize: 22, bold: true, fontFace: "Cambria", valign: "middle", color: dark ? HEX.white : C.text1, objectName: nm(a, head + " title") });
      T(s, items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1 } })),
        { x: x + 0.35, y: 3.05, w: 5.3, h: 3.15, fontSize: 16, paraSpaceAfter: 10, color: dark ? HEX.white : C.text1, objectName: nm(a, head + " list") });
    };
    await col(0.6, "Limits", "FiAlertTriangle", lim, 1, false);
    await col(6.8, "FYP-II", "FiArrowRight", nxt, 2, true);
    s.addNotes("We want to be clear about the limits. The evaluation used local models in the cloud tiers with simulated prices; the judges are models, and the human ratings are prepared but not collected. The LLM router is new and not yet evaluated offline. In FYP-II we connect real cloud tiers, collect human ratings, evaluate the LLM router, settle the detector decision and deploy with Docker on Linux.");
  }

  /* ================================================================ 19 close */
  {
    const s = pres.addSlide({ masterName: "DARK", sectionTitle: "Demo and close" });
    s.addImage({ data: LOGO_Y, x: 0.8, y: 1.35, w: 1.0, h: 1.0, altText: "SmartRoute logo" });
    s.addText("Thank you", { placeholder: "title" });
    s.addText("Questions?", { placeholder: "body" });
    T(s, "Aman Malik · Muhammad Maarij · Syed Tuaha Ahmed · Supervisor: Dr. Farrukh Salim Sheikh", { x: 0.8, y: 5.95, w: 11.5, h: 0.35, fontSize: 14, color: HEX.line2 });
    s.addNotes("Thank you. We are happy to take questions. Useful answers: the LLM router is new and not in the offline evaluation; the evaluation used simulated cloud prices; OCR is a scope change from the proposal; quality labels came from two judges, with human ratings prepared.");
  }

  /* ================================================================ write, theme, animations */
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  await addAnimations(OUT);
  console.log("wrote " + OUT);
})();

/* Fade transition on every slide; shapes named "a<N>:..." fade in together on click N. */
async function addAnimations(file) {
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const slides = Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n));
  let total = 0;
  for (const p of slides) {
    let xml = await zip.file(p).async("string");
    // pptxgenjs can give two shapes the same id (e.g. a table and a later shape); an animation
    // aimed at that id then plays on the wrong shape. Number every shape uniquely first.
    let nextId = 1;
    xml = xml.replace(/<p:cNvPr id="\d+"/g, () => `<p:cNvPr id="${nextId++}"`);
    const groups = {};
    const re = /<p:cNvPr id="(\d+)" name="a(\d+):[^"]*"/g;
    let m;
    while ((m = re.exec(xml))) {
      const before = xml.slice(0, m.index);
      const kinds = { sp: before.lastIndexOf("<p:nvSpPr>"), pic: before.lastIndexOf("<p:nvPicPr>"), gf: before.lastIndexOf("<p:nvGraphicFramePr>") };
      const kind = Object.keys(kinds).reduce((a, b) => (kinds[b] > kinds[a] ? b : a));
      (groups[m[2]] = groups[m[2]] || []).push({ id: m[1], kind });
    }
    let timing = "";
    const keys = Object.keys(groups).map(Number).sort((a, b) => a - b);
    if (keys.length) {
      let id = 3, clicks = "", bld = "";
      for (const k of keys) {
        let effects = "";
        groups[k].forEach((sh, i) => {
          const a = id++, b = id++, c = id++;
          effects += `<p:par><p:cTn id="${a}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold"${sh.kind === "pic" ? "" : ' grpId="0"'} nodeType="${i === 0 ? "clickEffect" : "withEffect"}"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>`
            + `<p:set><p:cBhvr><p:cTn id="${b}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="${sh.id}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>`
            + `<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="${c}" dur="500"/><p:tgtEl><p:spTgt spid="${sh.id}"/></p:tgtEl></p:cBhvr></p:animEffect></p:childTnLst></p:cTn></p:par>`;
          if (sh.kind === "sp") bld += `<p:bldP spid="${sh.id}" grpId="0" animBg="1"/>`;
          if (sh.kind === "gf") bld += `<p:bldGraphic spid="${sh.id}" grpId="0"><p:bldAsOne/></p:bldGraphic>`;
        });
        const outer = id++, inner = id++;
        clicks += `<p:par><p:cTn id="${outer}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst><p:par><p:cTn id="${inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>${effects}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>`;
        total++;
      }
      timing = `<p:timing><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>${clicks}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>${bld ? `<p:bldLst>${bld}</p:bldLst>` : ""}</p:timing>`;
    }
    xml = xml.replace(/<p:transition[\s\S]*?<\/p:transition>|<p:timing>[\s\S]*?<\/p:timing>/g, "");
    xml = xml.replace("</p:clrMapOvr>", `</p:clrMapOvr><p:transition spd="med"><p:fade/></p:transition>${timing}`);
    zip.file(p, xml);
  }
  const clean = new JSZip();
  for (const n of Object.keys(zip.files)) { if (zip.files[n].dir) continue; clean.file(n, await zip.file(n).async("nodebuffer"), { createFolders: false }); }
  fs.writeFileSync(file, await clean.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  console.log(`animations: ${total} click steps over ${slides.length} slides`);
}
