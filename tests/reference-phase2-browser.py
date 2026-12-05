"""Phase 2 regression and reference captures; offline, synthetic accounts/rooms."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import os,sys,threading,json
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent.parent).resolve()
out=Path(sys.argv[2] if len(sys.argv)>2 else 'reference-phase2-captures').resolve();out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':438,'height':898},device_scale_factor=1,is_mobile=True,has_touch=True,service_workers='block',locale='ar-EG',reduced_motion='reduce')
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 try:c.route_web_socket('**/*',lambda ws:ws.close())
 except:pass
 pg=c.new_page();pg.on('pageerror',lambda e:errors.append(str(e)));errors=[]
 pg.add_init_script("localStorage.setItem('khasrana_tutorial_done','1')")
 pg.set_default_timeout(5000);pg.goto(url,wait_until='domcontentloaded');pg.wait_for_timeout(2600)
 def ev(s):return pg.evaluate(s)
 def click(s):pg.locator(s).click();pg.wait_for_timeout(100)
 def shot(n):pg.wait_for_timeout(150);pg.screenshot(path=str(out/(n+'.png')),animations='disabled')
 def check(label,expr):
  res=ev(expr);assert res,(label,res);print('PASS',label,flush=True)
 ev("""acctSession={access_token:'fixture-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'basha',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();$('onlineName').value='ekaa';showStartHome();$('startMenu').classList.add('show');requestRoomList=function(){};window.sent=[];acctEnsureFreshToken=()=>Promise.resolve();onlineConnect=(msg)=>{if(msg)sent.push(msg)};wsSend=(msg)=>{if(msg)sent.push(msg)};""")
 click('#onlineBtn');click('#hubGoCreate')
 click('#onlineCountChoices [data-count="4"]');click('#listedChoices [data-listed="1"]');click('#turnTimeChoices [data-secs="20"]');click('#onlineTargetChoices [data-target="100"]')
 ev("roomPickTable='t23';roomPickCards='c23';refreshRoomThemePickers()")
 shot('create')
 check('oasis previews bound to actual theme',"roomThemePick().table==='t23' && $('roomCrdSwatch').dataset.rv3Theme==='c23' && getComputedStyle($('roomTblSwatch')).backgroundImage.includes('data:image/webp')")
 click('#roomTblNext');check('table stepper changes selection',"roomThemePick().table!=='t23'");click('#roomTblPrev');check('table stepper restores theme',"roomThemePick().table==='t23'")
 click('#roomCrdNext');check('card stepper changes selection',"roomThemePick().cards!=='c23'");click('#roomCrdPrev');check('card stepper restores theme',"roomThemePick().cards==='c23'")
 for sel in ['#onlineCountChoices [data-count="3"]','#listedChoices [data-listed="0"]','#turnTimeChoices [data-secs="30"]','#onlineTargetChoices [data-target="150"]']:click(sel)
 check('four stateful selection groups',"onlineSize===3 && !onlineListed && onlineTurnTime===30 && onlineTarget===150")
 click('#createRoomBtn');pg.wait_for_timeout(120)
 check('create uses real selected payload',"sent.some(x=>x.t==='create'&&x.size===3&&!x.listed&&x.turnTime===30&&x.target===150&&x.theme.table==='t23'&&x.theme.cards==='c23')")
 ev("onlinePhase='idle';setOnlineBusy(null);showOnlineSetup()");click('#hubGoRooms')
 ev("""renderRoomsList([{code:'ABCD12',host:'oppuser',avatar:'omda',size:4,joined:4,target:100},{code:'XYZ234',host:'sara22',avatar:'set',size:4,joined:1,target:150},{code:'MNO456',host:'omar99',avatar:'basha',size:4,joined:2,target:100}])""")
 shot('rooms')
 check('real available/full counts',"document.querySelectorAll('#roomsList .room-card').length===3&&document.querySelectorAll('#roomsList .room-join').length===2")
 click('[data-room-filter="available"]');check('available filter',"document.querySelectorAll('#roomsList .room-card').length===2");click('[data-room-filter="full"]');check('full filter',"document.querySelectorAll('#roomsList .room-card.full').length===1");click('[data-room-filter="all"]')
 pg.locator('#roomsSearch').fill('sara');check('room name search',"document.querySelectorAll('#roomsList .room-card').length===1 && document.querySelector('#roomsList .room-host-name').textContent==='sara22'")
 click('#roomsList .room-join');pg.wait_for_timeout(100);check('room join payload',"sent.some(x=>x.t==='join'&&x.code==='XYZ234')")
 ev("onlinePhase='idle';setOnlineBusy(null);showOnlineSetup()");click('#hubGoCode')
 pg.locator('#joinCode').fill('XYZ');click('#joinRoomBtn');check('short code rejected',"!$('onlineErr').textContent.includes('undefined') && $('onlineErr').textContent.length>0 && $('v121CodeOk').hidden")
 pg.locator('#joinCode').fill('xyz٢٣٤');pg.wait_for_timeout(150)
 check('Arabic digits normalize to real input',"$('joinCode').value==='XYZ234' && [...$('codeCells').querySelectorAll('.code-cell')].map(e=>e.textContent).join('')==='XYZ234' && !$('v121CodeOk').hidden")
 ev("setOnlineErr('')");shot('code')
 click('#joinRoomBtn');pg.wait_for_timeout(120);check('join code payload',"sent.filter(x=>x.t==='join'&&x.code==='XYZ234').length>=2")
 ev("onlinePhase='idle';setOnlineBusy(null)")
 pg.set_viewport_size({'width':444,'height':887})
 ev("""mySeat=0;renderLobby({code:'XYZ234',host:0,size:4,listed:false,turnTime:20,target:100,canStart:false,seats:[{name:'ekaa',avatar:'basha',connected:true},{name:'oppuser',avatar:'moalem',connected:true},{name:'sara22',avatar:'set',connected:true},null]})""")
 shot('lobby')
 check('host lobby with real empty seat',"$('lobbyCode').textContent==='XYZ234' && $('lobbySeats').children.length===4 && $('lobbySeats').querySelectorAll('.empty').length===1 && $('lobbyStartBtn').disabled && $('lobbyBotsBtn').style.display!=='none'")
 click('#botDiffChoices [data-level="hard"]');check('bot difficulty action',"document.querySelector('#botDiffChoices [data-level=hard]').classList.contains('selected') && sent.some(x=>x.t==='botDifficulty'||x.t==='setBotDifficulty'||x.level==='hard'||x.difficulty==='hard')")
 ev("""Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async (v)=>{window.copied=v}}});window.open=(v)=>{window.opened=v}""")
 click('#copyCodeBtn');check('copy current room code',"copied==='XYZ234' && $('copyNote').textContent.includes('✓')")
 click('#copyLinkBtn');check('copy current room link',"copied==='https://khasrana.com/?room=XYZ234'")
 click('#shareWaBtn');check('WhatsApp share link',"opened.startsWith('https://wa.me/') && opened.includes('XYZ234')")
 click('#lobbyBotsBtn');check('start with bots payload',"sent.some(x=>x.t==='start'&&x.bots===true)")
 ev("""mySeat=1;renderLobby({code:'XYZ234',host:0,size:3,listed:true,turnTime:30,target:150,canStart:true,seats:[{name:'ekaa',avatar:'basha',connected:true},{name:'oppuser',avatar:'moalem',connected:true},{name:'A very long live player name',avatar:'set',connected:true}]})""")
 check('guest sees actual status and no host controls',"!$('lobbyHeadMsg').classList.contains('rv3-host') && $('botControls').style.display==='none' && $('lobbyStartBtn').style.display==='none'")
 ev("""mySeat=0;renderLobby({code:'XYZ234',host:0,size:2,listed:true,turnTime:10,target:50,canStart:true,seats:[{name:'ekaa',avatar:'basha',connected:true},{name:'oppuser',avatar:'moalem',connected:true}]})""")
 click('#lobbyStartBtn');check('normal start payload',"sent.some(x=>x.t==='start'&&!x.bots)")
 for w,h in [(320,568),(360,640),(414,808),(480,960),(844,390)]:
  pg.set_viewport_size({'width':w,'height':h})
  for view,action in [('hubCreateView',"hubShowTab('create')"),('hubCodeView',"hubShowTab('code')"),('roomsView',"showRoomsView()"),('lobbyView',"showLobbyView()")]:
   ev(action);pg.wait_for_timeout(70)
   m=ev(f"""() => {{let el=$('{view}'),body=el.querySelector('.view-body');return {{page:document.documentElement.scrollWidth,width:innerWidth,body:body.clientWidth,scroll:body.scrollWidth}}}}""")
   if m["scroll"]>m["body"]+1:print("OVERFLOW",view,w,ev("() => [...document.querySelectorAll('.start-view:not([hidden]) .view-body *')].filter(e=>{let r=e.getBoundingClientRect();return r.width>0&&(r.right>innerWidth+1||r.left<-1)}).slice(0,12).map(e=>[e.id,e.className,e.getBoundingClientRect().left,e.getBoundingClientRect().right])"),flush=True)
   assert m['page']==w and m['scroll']<=m['body']+1,(view,w,m)
  print('PASS responsive 4 views',w,h,flush=True)
 ev("document.documentElement.dataset.app='a1';hubShowTab('create')")
 check('other skins retain unwrapped flow',"getComputedStyle(document.querySelector('.rv3-setting')).display==='contents' && getComputedStyle($('createRoomBtn')).color!=='rgba(0, 0, 0, 0)'")
 print('PAGE_ERRORS',json.dumps(errors,ensure_ascii=False),flush=True);assert not errors,errors
 b.close()
