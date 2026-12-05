"use strict";
// Offline, deliberately does not call Supabase or any live service.
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname,"../index.html"),"utf8");
test("inline scripts parse", () => {
  const scripts = [...html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/gi)];
  assert.ok(scripts.length >= 5);
  scripts.forEach(([,code],i) => new vm.Script(code,{filename:"inline-"+i+".js"}));
});
test("tournament tree has symmetric complete feeder rounds", () => {
  const match = html.match(/function tournamentGeometry\(size\) \{[\s\S]*?\n    \}/);
  assert.ok(match);
  const geom = vm.runInNewContext("("+match[0]+")");
  for(const n of [4,8,16]){
    const g=geom(n);
    assert.equal(g.nodes.length,2*(n-1));
    assert.equal(g.edges.length,2*(n-1));
    const depth=Math.log2(n)-1;
    for(const side of [true,false]){
      for(let round=0;round<=depth;round++){
        const nodes=g.nodes.filter(v=>v.right===side&&v.round===round);
        assert.equal(nodes.length,n/2**(round+1));
        for(const v of nodes){
          assert.ok(v.y>=12&&v.y<=292);
          assert.ok(g.nodes.some(w=>w.right!==side&&w.round===round&&w.y===v.y&&Math.abs(w.x+v.x-600)<1e-7));
        }
      }
    }
  }
  assert.throws(()=>geom(7));
});
test("approved embedded illustrations and button wiring exist", () => {
  for(const name of ["HOME_CAFE","ONLINE_CAFE","HOME_WORDMARK","ENTRY","RESET","SPLASH_BRAND","SPLASH_TABLE","STORE","CAFE","TROPHY"]){
    const match=html.match(new RegExp('var ASSET_'+name+'_IMG = "data:image/webp;base64,([^"]+)"'));
    assert.ok(match,name+" missing");
    const data=Buffer.from(match[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF"); assert.equal(data.subarray(8,12).toString(),"WEBP");
    assert.ok(data.length>1000);
  }
  assert.match(html,/\$\("homeTourneyBtn"\)\.addEventListener\("click", function\(\)\{[\s\S]*?openTournament\(\);/);
  assert.match(html,/\$\("homeStoreBtn"\)\.addEventListener\("click", function\(\)\{[\s\S]*?\$\("storeOverlay"\)\.classList\.add\("show"\)/);
  assert.match(html,/التسجيل أونلاين لسه مش متاح/);
});
