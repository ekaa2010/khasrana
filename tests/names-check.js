"use strict";
// Offline test for the player-name cleaner (khNames) inside index.html.
// Same rules as the server's chatfilter.js and the database guard.
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "../index.html"), "utf8");
const m = html.match(/var khNames = \(function\(\)\{[\s\S]*?\n    \}\)\(\);/);
assert.ok(m, "khNames module not found in index.html");
const khNames = vm.runInNewContext(m[0] + "; khNames");

test("real names survive untouched", () => {
  ["خولة", "خولان", "نيكي", "Dick", "Scunthorpe", "Bitchell", "محمد", "راشد", "زبير", "Rashed", "أحمد كسبان", "نور ✨", "Ali_Hassan99"]
    .forEach((n) => { assert.equal(khNames.blocked(n), false, n); assert.equal(khNames.clean(n), n, n); });
});
test("links and clear profanity are blocked and fall back", () => {
  ["www.x.com", "wa.me/2010", "Ahmed.com", "site.io/abc", "TIKTOK.COM", "example dot com", "موقع دوت كوم",
   "شرموط", "يا ابن الكلب", "ابن الحرام", "كسمك", "ك.س.م.ك", "شرمووووطة", "fuck", "f u c k", "F.u.c.k", "fuuuuck", "koso mak"]
    .forEach((n) => { assert.equal(khNames.blocked(n), true, n); assert.equal(khNames.clean(n), "لاعب", n); });
});
test("sanitising", () => {
  assert.equal(khNames.clean(""), "لاعب");
  assert.equal(khNames.clean(null), "لاعب");
  assert.equal(khNames.clean("   "), "لاعب");
  assert.equal(khNames.clean("  علي   حسن  "), "علي حسن");
  assert.equal(khNames.clean("اب‮جد"), "ابجد");        // bidi override
  assert.equal(khNames.clean("زي​د"), "زيد");          // zero-width space
  assert.equal(khNames.clean("a\u0000b\u0007c"), "abc");      // control chars
  assert.equal(khNames.clean("a‍b"), "a‍b");        // ZWJ kept (emoji)
  assert.equal(khNames.clean("ا".repeat(30)), "ا".repeat(20));
  assert.equal(khNames.clean("😀".repeat(25)), "😀".repeat(20)); // code points, no split pair
});
test("custom fallback and length (invites)", () => {
  assert.equal(khNames.clean("www.spam.com", "صاحبك", 40), "صاحبك");
  assert.equal(khNames.clean(undefined, "صاحبك", 40), "صاحبك");
  assert.equal(khNames.clean("@" + "x".repeat(20), "صاحبك", 40), "@" + "x".repeat(20));
});
