from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
import threading,json,sys,os
root=Path(sys.argv[1] if len(sys.argv)>1 else str(Path(__file__).resolve().parent.parent)).resolve()
out=Path(sys.argv[2] if len(sys.argv)>2 else 'visual-captures').resolve();out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':414,'height':808},device_scale_factor=1,is_mobile=True,has_touch=True,service_workers='block',locale='ar-EG',reduced_motion='reduce')
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 try:c.route_web_socket('**/*',lambda ws:ws.close())
 except:pass
 pg=c.new_page();pg.add_init_script("localStorage.setItem('khasrana_tutorial_done','1')");errors=[];failures=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_default_timeout(2500)
 def ev(s):return pg.evaluate(s)
 def shot(n):
  pg.wait_for_timeout(220);pg.screenshot(path=str(out/(n+'.png')),animations='disabled',timeout=4000);print('OK',n,flush=True)
 def step(n,s):
  try:ev(s);shot(n)
  except Exception as e:failures.append(n);print('FAIL',n,str(e)[:220],flush=True)
 def close():
  ev("document.querySelectorAll('.page.show,.overlay.show,.chat-overlay.show').forEach(e=>{if(e.id!=='startMenu')e.classList.remove('show')});document.getElementById('matchPanel').classList.remove('show');hideModal();")
 def home():
  close();ev('rv6FeatureHeader(null)');ev("showStartHome();document.getElementById('startMenu').classList.add('show');")
 pg.goto(url,wait_until='domcontentloaded');shot('01-splash')
 pg.wait_for_timeout(2600);shot('02-signin')
 step('03-reset',"acctShowView('acctReset')")
 step('04-setup',"acctShowView('acctSetup')")
 ev("""() => {acctSession={access_token:'fixture',uid:'00000000-0000-4000-8000-000000000001',google:true}; acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();showStartHome();document.getElementById('startMenu').classList.add('show');document.getElementById('homeName').textContent='Ahmed Rashed';let h=document.getElementById('homeTitle');h.textContent='ملك الأونلاين 🌐';h.hidden=false;document.getElementById('homeLevel').textContent='3';document.getElementById('homeProgFill').style.width='40%';document.getElementById('homeProgTxt').textContent='40%';document.getElementById('onlineName').value='ekaa';}""")
 shot('05-home')
 assert ev("getComputedStyle(document.querySelector('.ds-wordmark .wm-name')).display === 'none'")
 for w,h in [(360,640),(320,568),(414,808),(480,960),(844,390)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(70)
  layout=ev("""() => {let n=$('homeName'),t=$('homeTitle');n.textContent='Ahmed Rashed Very Long Name 123456789';let a=n.getBoundingClientRect(),b=t.getBoundingClientRect(),c=document.querySelector('.home-nav').getBoundingClientRect(),hero=document.querySelector('#startHome .ds-hero-img').getBoundingClientRect();return {overlap:Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)),scroll:document.documentElement.scrollWidth,viewport:innerWidth,navBottom:c.bottom,navTop:c.top,heroHeight:hero.height}}""")
  assert layout['overlap']==0 and layout['scroll']==w and abs(layout['navBottom']-h)<2,layout
  print('LAYOUT',w,h,layout,flush=True)
  if w==360:shot('05b-home-small')
 pg.set_viewport_size({'width':414,'height':808});ev("$('homeName').textContent='Ahmed Rashed'")
 step('06-tournament',"openTournament()")
 step('06b-bracket-expanded',"$('tourneyBracketBtn').click()")
 ev("closeTournament()")
 step('07-online',"showOnlineSetup()")
 assert ev("$('hubIdentityFields').classList.contains('v121-identity-collapsed')")
 step('07b-identity-editor',"hubIdentitySet(true)")
 step('08-create',"hubShowTab('create');$('onlineCountChoices').querySelector('[data-count=\"4\"]').click()")
 step('09-rooms',"showRoomsView();renderRoomsList([{code:'ABCD12',host:'oppuser',avatar:'moalem',size:4,joined:4,target:100},{code:'XYZ234',host:'sara22',avatar:'set',size:4,joined:1,target:150},{code:'MNO456',host:'omar99',avatar:'basha',size:4,joined:2,target:100}])")
 ev("document.querySelector('[data-room-filter=available]').click()")
 assert ev("document.querySelectorAll('#roomsList .room-card').length") == 2
 ev("document.querySelector('[data-room-filter=full]').click()")
 assert ev("document.querySelectorAll('#roomsList .room-card.full').length") == 1
 ev("document.querySelector('[data-room-filter=all]').click()")
 step('10-code',"hubShowTab('code');$('joinCode').value='XYZ234';paintCodeCells()")
 step('11-lobby',"""mySeat=0;renderLobby({code:'XYZ234',host:0,size:4,listed:false,turnTime:20,target:100,canStart:true,seats:[{name:'ekaa',avatar:'moalem',connected:true},{name:'oppuser',avatar:'basha',connected:true},{name:'sara22',avatar:'set',connected:true},null]})""")
 home()
 step('12-account',"acctShowView('acctIn');$('acctOverlay').classList.add('show');acctRenderInView()")
 close()
 step('13-friends',"""acctShowView('acctFriends');$('acctOverlay').classList.add('show');frFriends=[{rowId:1,profile:{id:'opp1',username:'oppuser',display_name:'oppuser',avatar:'basha'}},{rowId:2,profile:{id:'sara1',username:'sara22',display_name:'sara22',avatar:'set'}}];frRequests=[{rowId:3,profile:{id:'omar1',username:'omar99',display_name:'omar99',avatar:'zarif'}}];frRender()""")
 close()
 step('14-leaderboard',"""$('leaderOverlay').classList.add('show');lbEntries=[{uid:'opp1',name:'oppuser',username:'oppuser',display_name:'oppuser',avatar:'basha',played:20,wins:9,losses:11,points:47,level:5},{uid:acctSession.uid,name:'ekaa',username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',played:11,wins:5,losses:6,points:26,level:3},{uid:'sara1',name:'sara22',username:'sara22',display_name:'sara22',avatar:'set',played:7,wins:3,losses:4,points:16,level:2},{uid:'omar1',name:'omar99',username:'omar99',avatar:'omda',played:6,wins:2,losses:4,points:12,level:2},{uid:'ahmed1',name:'ahmed34',username:'ahmed34',avatar:'zarif',played:5,wins:2,losses:3,points:11,level:2}];lbKingUid='opp1';lbRender()""")
 close()
 step('15-prizes',"paintPrizes();$('prizesOverlay').classList.add('show')")
 close()
 step('16-settings',"openSettings()")
 close()
 step('17-history',"""acctShowView('acctMatches');$('acctOverlay').classList.add('show');var rows=[{result:'win',mode:'online',played_at:'2026-12-05T09:00:00Z',my_score:34,winner_name:'ekaa',players:[{name:'ekaa',score:34},{name:'oppuser',score:100}]},{result:'loss',mode:'computer',played_at:'2026-12-04T08:00:00Z',my_score:100,winner_name:'الكمبيوتر',players:[{name:'ekaa',score:100},{name:'الكمبيوتر',score:41}]},{result:'tie',mode:'computer',played_at:'2026-12-03T18:15:00Z',my_score:87,players:[{name:'ekaa',score:87},{name:'الكمبيوتر',score:87}]},{result:'win',mode:'online',played_at:'2026-12-02T14:00:00Z',my_score:20,winner_name:'ekaa',players:[{name:'ekaa',score:20},{name:'sara22',score:100}]}];acctPaintMatchStats(rows,$('acctMatchesStats'));$('acctMatchesList').innerHTML='';rows.forEach(m=>$('acctMatchesList').appendChild(acctMatchEl(m)));$('acctMatchesStatus').textContent=''""")
 close()
 step('18-player',"""lbKingUid='fixture-opp';plOpen({uid:null,name:'@oppuser',avatar:'basha'});plTarget.uid='fixture-opp';$('plKing').hidden=false;frFriends=[{rowId:1,profile:{id:'fixture-opp',username:'oppuser',avatar:'basha'}}];plPaintFriendBox();$('plLevelRow').style.display='';$('plStats').style.display='';$('plLevel').textContent='5';$('plPlayed').textContent='20';$('plWins').textContent='9';$('plLosses').textContent='11';$('plRate').textContent='45%';$('plStatus').textContent=''""")
 home()
 step('19-store',"$('homeStoreBtn').click()")
 home()
 step('20-cpu-setup',"showStartSetup()")
 step('21-table-4p',"$('startMenu').classList.remove('show');gameMode='cpu';playerCount=4;startMatch()")
 step('22-table-3p',"gameMode='cpu';playerCount=3;startMatch()")
 step('23-table-2p',"gameMode='cpu';playerCount=2;startMatch()")
 step('24-side-menu',"renderMenu();$('menuPanel').classList.add('show')")
 close()
 step('25-round-end',"""S.over=false;S.players.forEach(p=>{p.total=0;p.basraPts=p.human?10:0});S.players[0].cap=S.floor.slice(0,2);S.players[1].cap=S.floor.slice(0,3);finishRound()""")
 ev("hideModal()")
 step('26-match-end',"""S.over=false;S.players.forEach(p=>{p.cap=[];p.basraPts=0});S.floor=[];S.players[0].total=34;S.players[1].total=100;S.acctRecorded=true;S.awardsRecorded=true;finishRound()""")
 ev("if(typeof matchPanelTimer!=='undefined'&&matchPanelTimer){clearTimeout(matchPanelTimer);matchPanelTimer=null};$('matchPanel').classList.add('show')")
 shot('26-match-end')
 assert ev("document.querySelectorAll('.mp-score-card').length") == 2
 ev("hideModal();hideMatchPanel();gameMode='online';roomCode='XYZ234';roomTarget=100;mySeat=0;O={players:[{name:'ekaa',avatar:'moalem'},{name:'oppuser',avatar:'basha'}]};shownSummaryKey=null")
 ev("showOnlineSummary({round:3,phase:'matchOver',matchKey:'fixture-online',roundSummary:{round:3,matchOver:true,winner:0,counts:[11,13],basraPts:[10,20],basras:[1,2],roundPts:[10,50],totals:[45,100]}})")
 ev("if(matchPanelTimer){clearTimeout(matchPanelTimer);matchPanelTimer=null};$('matchPanel').classList.add('show');$('mpLevelBar').hidden=false;$('mpLevelBar').classList.add('on');$('mpLevelNum').textContent='3';$('mpLevelPoints').textContent='+4 نقاط';$('mpLevelFill').style.width='60%';$('mpLevelSub').textContent='فاضل ماتشين للمستوى الجاي'")
 ev("$('awardToast').hidden=true");shot('26b-online-match-end')
 ev("hideModal();hideMatchPanel();gameMode='cpu';S.over=false;startMatch();roomCode='XYZ234';O={players:[{name:'ekaa',avatar:'moalem'},{name:'oppuser',avatar:'basha'}]};mySeat=0")
 step('27-emotes',"$('awardToast').hidden=true;gameMode='online';onlinePhase='playing';roomCode='XYZ234';roomTarget=100;mySeat=0;O={round:1,phase:'playing',turn:1,deckCount:36,players:[{name:'ekaa',avatar:'moalem',connected:true,handCount:4,total:0},{name:'oppuser',avatar:'basha',connected:true,handCount:4,total:20,basraPts:10}],yourHand:S.players[0].hand,floor:S.floor,forced:[]};renderOnline();refreshRoomUI();openEmoteStrip()")
 step('28-chat',"""closeEmoteStrip();clearChat();mySeat=0;addChatMessage({seat:1,name:'oppuser',text:'أهلاً بيك في الغرفة 👋'});addChatMessage({seat:0,name:'ekaa',text:'أهلاً يلا بينا نلعب'});addChatMessage({seat:1,name:'oppuser',text:'بالتوفيق يا بطل، الجولة دي صعبة'});addChatMessage({seat:0,name:'ekaa',text:'شد حيلك انت، الفخ جاهز 😄'});addChatMessage({seat:1,name:'oppuser',text:'هنشوف مين هيخسر الأول 😂'});openChat()""")
 close()
 step('29-tutorial',"$('awardToast').hidden=true;roomCode='';onlinePhase='idle';refreshRoomUI();gameMode='cpu';$('stage').dataset.rv6Mode='cpu';tutStart()")
 print('PAGE_ERRORS',json.dumps(errors,ensure_ascii=False),flush=True)
 b.close()
 assert not errors and not failures, (errors,failures)
