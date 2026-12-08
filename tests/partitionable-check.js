"use strict";
// Client side of the partitionable() regression suite. Extracts the function
// from index.html, runs it in an EMPTY vm context (proves it depends on no
// page globals) and checks it against the same golden vectors and the same
// independent reference the server suite uses. If a server engine.js can be
// found (SERVER_ENGINE env var, or ../../khasrana-server/engine.js) it also
// checks client == server on random inputs.
// Run from the repo root: node tests/partitionable-check.js
const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { mulberry32, referenceChecker, cardsFrom } = require("./partitionable-ref");
const VEC = JSON.parse(fs.readFileSync(path.join(__dirname, "partitionable-vectors.json"), "utf8"));
const html = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");

let pass = 0, fail = 0;
function check(name, cond, detail) { if (cond) pass++; else { fail++; console.log("FAIL  " + name + (detail ? "  " + detail : "")); } }

// brace-matched extraction of the (single) function
const start = html.indexOf("function partitionable(cards, V)");
check("index.html defines exactly one partitionable()", start > 0 && html.indexOf("function partitionable(", start + 10) === -1);
let depth = 0, end = -1;
for (let k = html.indexOf("{", start); k < html.length; k++) {
  if (html[k] === "{") depth++; else if (html[k] === "}") { depth--; if (depth === 0) { end = k + 1; break; } }
}
const src = html.slice(start, end);
check("no leftover V155 budget/bitmask code in the page", !/_budget/.test(html) && !/1 << n/.test(src) && !/mask/.test(src));
const ctx = vm.createContext({});
vm.runInContext(src + "\nthis.__p = partitionable;", ctx);
const P = ctx.__p;
check("function runs in an empty context (no page globals needed)", typeof P === "function");

let bad = 0;
for (const c of VEC.cases) if (P(cardsFrom(c.values), c.V) !== c.expected) { bad++; if (bad <= 3) console.log("  vector mismatch", JSON.stringify(c)); }
check("golden vectors: " + VEC.cases.length + " cases, 0 mismatches", bad === 0, "mismatches=" + bad);
const big = VEC.cases.filter((c) => c.values.length > 31);
check("vectors with >31 cards (" + big.length + ") all correct", big.every((c) => P(cardsFrom(c.values), c.V) === c.expected));
const fn = VEC.cases.filter((c) => c.tag === "v155-budget-false-negative");
check("V155 budget false negatives (" + fn.length + ") are accepted", fn.length >= 20 && fn.every((c) => P(cardsFrom(c.values), c.V) === true));

// seeded random vs reference
{
  const R = mulberry32(424242); let mis = 0, n = 0;
  for (let i = 0; i < 25000; i++) {
    const maxV = 1 + Math.floor(R() * 10), pool = [];
    for (let v = 1; v <= maxV; v++) for (let k = 0; k < 4; k++) pool.push(v);
    for (let a = pool.length - 1; a > 0; a--) { const b = Math.floor(R() * (a + 1)); [pool[a], pool[b]] = [pool[b], pool[a]]; }
    const vals = pool.slice(0, Math.floor(R() * (pool.length + 1))), V = 1 + Math.floor(R() * 10);
    n++; if (P(cardsFrom(vals), V) !== referenceChecker(vals, V)) mis++;
  }
  check("seeded random (seed 424242): " + n + " cases, 0 mismatches", mis === 0, "mis=" + mis);
}

// invalid inputs
const mk = (vals) => vals.map((v, i) => ({ id: i, value: v }));
const nt = (f) => { try { return f(); } catch (e) { return "THROW"; } };
check("empty floor -> true", P([], 5) === true);
check("face card -> false", P(mk([2, 3, null]), 5) === false);
for (const b of [0, -1, 1.5, NaN, Infinity, "3", undefined, 11, 2 ** 31]) check("invalid card value " + String(b) + " -> false", nt(() => P(mk([b, 3]), 3)) === false);
for (const V of [0, -5, 11, 1.5, NaN, Infinity, "5", undefined, null, 2 ** 31]) check("invalid target " + String(V) + " -> false", nt(() => P(mk([5, 5]), V)) === false);
{
  const cards = mk([9, 1, 5, 5, 8, 2, 4, 6, 3, 7, 10]), snap = JSON.stringify(cards);
  P(cards, 10); check("input not mutated", JSON.stringify(cards) === snap);
}

// client == server
let enginePath = process.env.SERVER_ENGINE || path.join(__dirname, "..", "..", "khasrana-server", "engine.js");
if (fs.existsSync(enginePath)) {
  const E = require(path.resolve(enginePath));
  const R = mulberry32(99); let mis = 0, n = 0;
  for (let i = 0; i < 20000; i++) {
    const deck = E.makeDeck().filter((c) => c.value !== null);
    for (let a = deck.length - 1; a > 0; a--) { const b = Math.floor(R() * (a + 1)); [deck[a], deck[b]] = [deck[b], deck[a]]; }
    const cards = deck.slice(0, Math.floor(R() * 41));
    for (let V = 0; V <= 11; V += 1) { n++; if (P(cards, V) !== E.partitionable(cards, V)) mis++; }
  }
  check("client == server on " + n + " seeded cases (server: " + enginePath + ")", mis === 0, "mis=" + mis);
} else {
  console.log("note: server engine.js not found; set SERVER_ENGINE to enable the client==server comparison");
}
console.log("partitionable-check: " + pass + " passed, " + fail + " failed");
process.exit(fail ? 1 : 0);
