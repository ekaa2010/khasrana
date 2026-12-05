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

test("reference-v2 rebuild uses individual component textures, never a full screen", () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(__dirname,"reference-v2-assets.json"),"utf8"));
  assert.equal(Object.keys(manifest).length,31);
  for(const [name,a] of Object.entries(manifest)){
    const [x1,y1,x2,y2]=a.crop;
    assert.ok(x1>=0&&x2<=898&&y1>=0&&y2<=1751&&x2>x1&&y2>y1);
    assert.ok((x2-x1)*(y2-y1)<898*1751*.17, name+" is not an individual component");
    const asset=html.match(new RegExp('--rv2-'+name+':url\\("data:image/webp;base64,([^"]+)"\\)'));
    assert.ok(asset,name);
    const data=Buffer.from(asset[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
  }
  for(const id of ["homeGearBtn","homeNotifInvites","homeNotifFriends","playCpuBtn","onlineBtn","homeTourneyBtn","homePrizesBtn","homeMatchesBtn","homeFriendsBtn","homeLeaderBtn","homeRulesBtn","homeTutorialBtn","homeFriendsNavBtn","homeHomeBtn","homeStoreBtn","onlineBackBtn","hubTourneyBtn","hubGoCreate","hubGoRooms","hubGoCode"]){
    assert.equal([...html.matchAll(new RegExp('<button[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
    assert.match(html,new RegExp('<button[^>]*class="[^"]*rv2-sprite[^"]*"[^>]*id="'+id+'"'));
  }
});

test("phase 2 preserves semantic controls and uses only individual reference artwork", () => {
  const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,"reference-phase2-assets.json"),"utf8"));
  assert.equal(Object.keys(manifest).length,42);
  for(const [name,{crop}] of Object.entries(manifest)){
    const [x1,y1,x2,y2]=crop;
    assert.ok(x1>=0&&y1>=0&&x2<=444&&y2<=898&&x2>x1&&y2>y1);
    assert.ok((x2-x1)*(y2-y1)<444*898*.16,name);
    const asset=html.match(new RegExp('--rv3-'+name+':url\\("data:image/webp;base64,([^"]+)"\\)'));
    assert.ok(asset,name);
    const data=Buffer.from(asset[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
  }
  for(const id of ["createRoomBtn","joinRoomBtn","copyCodeBtn","copyLinkBtn","shareWaBtn","lobbyStartBtn","lobbyBotsBtn","roomTblPrev","roomTblNext","roomCrdPrev","roomCrdNext","roomsRefreshBtn"]){
    assert.equal([...html.matchAll(new RegExp('<button[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
  }
  assert.equal([...html.matchAll(/<input[^>]*id="joinCode"/g)].length,1);
});

test("phase 3 authenticates through existing native controls and individual component art", () => {
  const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,"reference-phase3-assets.json"),"utf8"));
  assert.equal(Object.keys(manifest).length,26);
  for(const [name,{crop}] of Object.entries(manifest)){
    const [x1,y1,x2,y2]=crop;
    assert.ok(x1>=0&&y1>=0&&x2<=441&&y2<=892&&x2>x1&&y2>y1);
    // The largest component is the independent decorative café scene.
    assert.ok((x2-x1)*(y2-y1)<441*892*.36,name);
    const asset=html.match(new RegExp('--rv4-'+name+':url\\("data:image/webp;base64,([^"]+)"\\)'));
    assert.ok(asset,name);
    const data=Buffer.from(asset[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
  }
  for(const id of ["acctGoogleBtn","acctGuestBtn","acctContinueBtn","acctLoginBtn","acctSignupBtn","acctForgotBtn","acctSetupBtn","acctResetSaveBtn","acctResetSendBtn","acctResetBackBtn"]){
    assert.equal([...html.matchAll(new RegExp('<button[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
  }
  for(const id of ["acctEmail","acctPass","acctUsername","acctResetPass","acctResetPass2","acctResetEmail"]){
    assert.equal([...html.matchAll(new RegExp('<input[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
  }
  assert.match(html,/Math\.floor\(\(now-startedAt\)\*100\/introMs\)/);
});

test("phase 4 uses independent artwork and preserves real social/progress controls", () => {
  const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,"reference-phase4-assets.json"),"utf8"));
  assert.equal(Object.keys(manifest).length,49);
  for(const [name,{crop}] of Object.entries(manifest)){
    const [x1,y1,x2,y2]=crop;
    assert.ok(x1>=0&&x2<=444&&y1>=0&&y2<=887&&x2>x1&&y2>y1);
    assert.ok((x2-x1)*(y2-y1)<444*887*.17,name);
    const asset=html.match(new RegExp('--rv5-'+name+':url\\("data:image/webp;base64,([^"]+)"\\)'));
    assert.ok(asset,name);
    const data=Buffer.from(asset[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
  }
  for(const id of ["acctCopyCodeBtn","acctMatchesBtn","acctFriendsBtn","acctPrizesBtn","acctPhotoBtn","acctLogoutBtn","frCopyCodeBtn","frSearchBtn","leaderBackBtn","prizesBackBtn"]){
    assert.equal([...html.matchAll(new RegExp('<button[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
  }
  assert.match(html,/stat: "onlineWins", target: 5/);
});

test("remaining reference views retain native game and overlay controls", () => {
  const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,"reference-remaining-assets.json"),"utf8"));
  assert.equal(Object.keys(manifest).length,24);
  for(const [name,{crop}] of Object.entries(manifest)){
    const [x1,y1,x2,y2]=crop;
    assert.ok(x1>=0&&x2<=444&&y1>=0&&y2<=898&&x1<x2&&y1<y2);
    assert.ok((x2-x1)*(y2-y1)<444*898*.38,name);
    const asset=html.match(new RegExp('--rv6-'+name+':url\\("data:image/webp;base64,([^"]+)"\\)'));
    assert.ok(asset,name);
    const data=Buffer.from(asset[1],"base64");
    assert.equal(data.subarray(0,4).toString(),"RIFF");
    assert.equal(data.subarray(8,12).toString(),"WEBP");
  }
  for(const id of ["homeProfileBtn","menuBtn","suggestBtn","confirmBtn","modalBtn","matchAgainBtn","matchExitBtn","chatSendBtn","chatCloseBtn","tutNextBtn","tutExitBtn","tourneyBracketBtn","storeBackBtn","setSoundFx","setBasraSound","appearanceToggle","playerBackBtn"]){
    assert.equal([...html.matchAll(new RegExp('<button[^>]*id="'+id+'"[^>]*>','g'))].length,1,id);
  }
  assert.match(html,/el\.dataset\.id = c\.id/);
  assert.match(html,/panel\.dataset\.rv6Win = winnerSeatPos === "me"/);
  assert.match(html,/التسجيل أونلاين لسه مش متاح/);
});
