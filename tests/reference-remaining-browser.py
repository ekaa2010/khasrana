"""Offline checks of the remaining 14 approved screens; never contact services."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading, os, sys, json
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent.parent).resolve()
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--no-sandbox","--disable-dev-shm-usage"])
 c=b.new_context(viewport={"width":414,"height":808},is_mobile=True,has_touch=True,service_workers="block",locale="ar-EG",reduced_motion="reduce")
 c.route("**/*",lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 try:c.route_web_socket("**/*",lambda ws:ws.close())
 except:pass
 pg=c.new_page();pg.set_default_timeout(6000); errors=[];pg.on("pageerror",lambda e:errors.append(str(e)))
 pg.add_init_script("localStorage.setItem('khasrana_tutorial_done','1')")
 pg.goto(url,wait_until="domcontentloaded");pg.wait_for_timeout(2800)
 def ev(x):return pg.evaluate(x)
 def ok(msg,condition=True):
  assert condition,msg
  print("PASS",msg,flush=True)
 def click(id):pg.locator("#"+id).click();pg.wait_for_timeout(100)
 def home():
  ev("""if(tut.active)tutExit(); if(S)S.over=true; document.querySelectorAll('.page.show,.overlay.show,.chat-overlay.show').forEach(e=>e.classList.remove('show')); closeEmoteStrip(); hideModal(); rv6FeatureHeader(null); roomCode='';onlinePhase='idle';refreshRoomUI(); $('awardToast').hidden=true; showStartHome();$('startMenu').classList.add('show');""");pg.wait_for_timeout(130)
 ev("""acctSession={access_token:'fixture-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();acctGateDismiss();""") if ev("typeof acctGateDismiss==='function'") else ev("""acctSession={access_token:'fixture-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();$('acctOverlay').classList.remove('show');""")
 home();click("homeTourneyBtn")
 ok("tournament header uses single real profile",ev("document.querySelector('#tourneyOverlay #homeProfileBtn')!==null && document.querySelectorAll('#homeProfileBtn').length===1"))
 for n in (4,8,16):
  pg.locator(f'[data-tourney-size="{n}"]').click()
  ok(f"tournament bracket {n} players",ev(f"$('tourneyCountLabel').textContent.includes('{n}') && $('tourneyBracket').querySelectorAll('rect').length===2*({n}-1)"))
 click("tourneyBracketBtn");ok("expand real bracket",ev("$('tourneyBracketBtn').getAttribute('aria-expanded')==='true'"))
 click("tourneyBackBtn");ok("return original profile after tournament",ev("document.querySelector('#startHome #homeProfileBtn')!==null"))
 click("homeStoreBtn");ok("store has actual profile",ev("document.querySelector('#storeOverlay #homeProfileBtn')!==null"))
 ok("store honest coming soon",ev("$('storeOverlay').innerText.includes('قريباً')"))
 click("storeBackBtn");ok("store back",ev("document.querySelector('#startHome #homeProfileBtn')!==null"))
 click("homeStoreBtn");click("homeGearBtn");ok("settings reachable from store live header",ev("$('settingsOverlay').classList.contains('show')&&!$('storeOverlay').classList.contains('show')"))
 pg.locator('[data-settile="sound"]').click();ok("sound panel visible", pg.locator('#setSoundFx').is_visible())
 v=pg.locator('#setSoundFx').get_attribute("aria-checked");click("setSoundFx");ok("sound preference toggles",pg.locator('#setSoundFx').get_attribute("aria-checked")!=v);click("setSoundFx")
 pg.locator('[data-settile="sound"]').click();pg.locator('#setDiffChoices [data-diff="hard"]').click();ok("difficulty changes through native choice",ev("difficulty==='hard'"))
 click("settingsBackBtn");home()
 ev("""acctShowView('acctMatches');$('acctOverlay').classList.add('show');var rows=[{result:'win',mode:'online',played_at:'2026-12-05T09:00:00Z',my_score:34,winner_name:'ekaa',players:[{name:'ekaa',score:34},{name:'oppuser',score:100}]},{result:'loss',mode:'computer',my_score:100,players:[{name:'ekaa',score:100},{name:'الكمبيوتر',score:41}]}];acctPaintMatchStats(rows,$('acctMatchesStats'));$('acctMatchesList').innerHTML='';rows.forEach(m=>$('acctMatchesList').appendChild(acctMatchEl(m)));$('acctMatchesStatus').textContent=''""")
 ok("history reads actual score rows",ev("document.querySelectorAll('.match-item').length===2 && document.querySelector('.match-chip b').textContent==='34'"))
 ok("history computes rate",ev("document.querySelector('.mh-ring-txt b').textContent.includes('50%')"))
 home();ev("plOpen({uid:null,name:'fixture-player',avatar:'basha'})");ok("public profile uses provided name",ev("$('plName').textContent==='fixture-player'"));ok("guest profile does not claim champion title", not pg.locator("#plKing").is_visible());click("playerBackBtn")
 # Native card buttons, rendered seat count and actual geometry at all screen sizes.
 for w,h in [(320,568),(360,640),(414,808),(480,960),(844,390)]:
  pg.set_viewport_size({"width":w,"height":h});pg.wait_for_timeout(100)
  for n in (2,3,4):
   home();ev(f"$('startMenu').classList.remove('show');gameMode='cpu';playerCount={n};startMatch();S.busy=false;S.turn=0;render()");pg.wait_for_timeout(180)
   g=ev("""() => {let hand=[...document.querySelectorAll('#myHand .card')],floor=[...document.querySelectorAll('#floorCards .card')],rect=e=>e.getBoundingClientRect(),cross=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>1;return {seats:[...document.querySelectorAll('.seat')].filter(x=>getComputedStyle(x).display!=='none').length,hand:hand.length,floor:floor.length,overlap:hand.some(a=>floor.some(b=>cross(rect(a),rect(b)))),width:document.documentElement.scrollWidth,win:innerWidth};}""")
   ok(f"{n} players {w}x{h} live cards/seats: {g}",g['seats']==n and g['hand']==4 and g['floor']==4 and not g['overlap'] and g['width']==w)
   # The actual floor/hand cards continue to be labelled native interaction targets.
   ok(f"{n} players {w}x{h} accessible hand and floor",ev("[...document.querySelectorAll('#myHand .card,#floorCards .card')].every(e=>e.getAttribute('aria-label') && e.getAttribute('role')==='button')"))
   if h>=700 and h>w:
    ok(f"{n} players {w}x{h} round and player name do not overlap",ev("document.querySelector('.round-count').getBoundingClientRect().bottom <= document.querySelector('.seat-top .name-pill').getBoundingClientRect().top + 1"))
 pg.set_viewport_size({"width":414,"height":808});home();ev("$('startMenu').classList.remove('show');gameMode='cpu';playerCount=2;startMatch();S.turn=0;S.busy=false;render()")
 click("menuBtn");ok("match menu actual stats",ev("$('menuPanel').classList.contains('show') && $('statsTable').rows.length>=4"))
 click("appearanceToggle");ok("native table/card selector expands",pg.locator("#appearanceBody").is_visible());click("appearanceToggle");click("menuBackBtn")
 # Exercise actual round-scoring route, with an isolated deterministic fixture.
 ev("S.over=false;S.players.forEach(p=>{p.total=0;p.basraPts=p.human?10:0});S.players[0].cap=S.floor.slice(0,2);S.players[1].cap=S.floor.slice(0,3);finishRound()")
 ok("round result actual scoring table",ev("$('overlay').classList.contains('show') && $('modalBody').querySelector('table').rows.length===6"))
 old=ev("S.round");click("modalBtn");ok("round button advances engine",ev(f"S.round==={old+1}"))
 ev("hideModal();S.over=false;S.players.forEach(p=>{p.basraPts=0;p.cap=[]});S.players[0].total=34;S.players[1].total=100;S.acctRecorded=true;S.awardsRecorded=true;finishRound();if(matchPanelTimer){clearTimeout(matchPanelTimer);matchPanelTimer=null};$('matchPanel').classList.add('show')")
 ok("computer result dynamic score cards",ev("[...document.querySelectorAll('.mp-score-value')].map(x=>x.textContent).join(',')==='34,100'"))
 ok("computer result actual winner marker",ev("document.querySelectorAll('.mp-score-card.best').length===1 && $('matchPanel').dataset.rv6Win==='yes'"))
 pg.locator(".mp-detail summary").click();ok("CPU complete result breakdown accessible",pg.locator(".mp-detail table").is_visible())
 ev("hideMatchPanel();gameMode='online';roomCode='XYZ234';roomTarget=100;mySeat=0;O={players:[{name:'ekaa',avatar:'moalem'},{name:'oppuser',avatar:'basha'}]};shownSummaryKey=null;showOnlineSummary({round:3,phase:'matchOver',matchKey:'fixture-online',roundSummary:{round:3,matchOver:true,winner:0,counts:[11,13],basraPts:[10,20],basras:[1,2],roundPts:[10,50],totals:[45,100]}});if(matchPanelTimer){clearTimeout(matchPanelTimer);matchPanelTimer=null};$('matchPanel').classList.add('show');$('awardToast').hidden=true")
 ok("online result full native table",ev("$('matchPanelBody').querySelector('table').rows.length===6 && $('matchPanel').dataset.rv6Mode==='online'"))
 ok("online result rematch and exit controls",pg.locator("#matchAgainBtn").is_visible() and pg.locator("#matchExitBtn").is_visible())
 ev("""hideMatchPanel();gameMode='online';onlinePhase='playing';roomCode='XYZ234';O={players:[{name:'ekaa',avatar:'moalem'},{name:'oppuser',avatar:'basha'}]};mySeat=0;O.round=1;O.phase='playing';O.turn=1;O.deckCount=36;O.players[0].connected=true;O.players[1].connected=true;O.players[1].handCount=4;O.players[1].total=20;O.players[1].basraPts=10;O.floor=S.floor;O.yourHand=S.players[0].hand;O.forced=[];renderOnline();refreshRoomUI();clearChat();addChatMessage({seat:1,name:'oppuser',text:'أهلاً بيك'});addChatMessage({seat:0,name:'ekaa',text:'أهلاً'});""")
 ok("online renderer own and opponent identities",ev("$('stage').dataset.rv6Mode==='online' && $('name-top').textContent.includes('oppuser') && $('loss-top').textContent==='20'"));click("chatBtnGame");ok("chat native open and real message text",ev("$('chatOverlay').classList.contains('show') && $('chatMsgs').innerText.includes('أهلاً بيك')"))
 click("chatCloseBtn");ok("chat native close",ev("!$('chatOverlay').classList.contains('show')"))
 click("emoteBtnGame");ok("emote native strip",pg.locator('#emoteStrip').is_visible());ev("closeEmoteStrip()")
 home()
 # Each new non-game page remains inside narrow and wide/short viewports.
 for w,h in [(320,568),(360,640),(414,808),(480,960),(844,390)]:
  pg.set_viewport_size({"width":w,"height":h})
  for ctl,view in [("homeTourneyBtn","tourneyOverlay"),("homeStoreBtn","storeOverlay"),("homeGearBtn","settingsOverlay"),("homeMatchesBtn","acctOverlay")]:
   home()
   if view=="acctOverlay":
    # Re-establish the isolated account fixture after blocked online auth calls.
    ev("""acctSession={access_token:'fixture-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();""")
   click(ctl)
   ok(f"{view} {w}x{h} fits without horizontal document overflow",ev(f"$('{view}').classList.contains('show') && document.documentElement.scrollWidth==={w}"))
  home();ev("plOpen({uid:null,name:'very-long-public-player-name',avatar:'basha'})")
  ok(f"player profile {w}x{h} fits",ev(f"document.documentElement.scrollWidth==={w}"))
 pg.set_viewport_size({"width":414,"height":808});home();click("homeTutorialBtn");ok("tutorial actual lesson",ev("tut.active && tut.lesson===1"));click("tutNextBtn");ok("tutorial next changes lesson",ev("tut.lesson===2"));click("tutExitBtn");ok("tutorial exits and returns home",ev("!tut.active && !$('startHome').hidden"))
 # Alternate app and card skins remain unaffected by reference-specific CSS.
 ev("document.documentElement.dataset.app='a1';gameMode='cpu';playerCount=2;$('startMenu').classList.remove('show');startMatch();")
 ok("alternate skin pile label stays hidden",ev("getComputedStyle(document.querySelector('.rv6-pile-label')).display==='none'"))
 ok("alternate skin original game title",ev("getComputedStyle(document.querySelector('.gt-title')).backgroundImage==='none'"))
 ok("no JavaScript page errors",not errors);print('PAGE_ERRORS',json.dumps(errors),flush=True)
 b.close()
