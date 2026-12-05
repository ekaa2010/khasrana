"""Offline browser exercise of four approved social/progress screens."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import os,sys,threading
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent.parent).resolve()
out=Path(sys.argv[2] if len(sys.argv)>2 else 'reference-phase4-captures').resolve();out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
threading.Thread(target=srv.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{srv.server_port}'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 c=b.new_context(viewport={'width':443,'height':887},device_scale_factor=1,is_mobile=True,has_touch=True,service_workers='block',locale='ar-EG',reduced_motion='reduce')
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 try:c.route_web_socket('**/*',lambda ws:ws.close())
 except:pass
 pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.set_default_timeout(5000);pg.add_init_script("localStorage.setItem('khasrana_tutorial_done','1')")
 pg.goto(url,wait_until='domcontentloaded');pg.wait_for_timeout(2400)
 def ev(s):return pg.evaluate(s)
 def click(s):pg.locator(s).click();pg.wait_for_timeout(100)
 def shot(n):pg.wait_for_timeout(180);pg.screenshot(path=str(out/(n+'.png')),animations='disabled')
 def check(label,expr):
  res=ev(expr);assert res,(label,res);print('PASS',label,flush=True)
 ev("""acctSession={uid:'me',google:true,guest:false,access_token:'fixture'};acctProfile={id:'me',username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();document.documentElement.dataset.app='a21';window.fixtureStats={matches:7,wins:5,ties:1,onlineWins:5,bestStreak:2,oppBasras:0,unlocked:{win1:'2026-12-01',online5:'2026-12-05'}};statsLoad=()=>fixtureStats;acctLevelMatches=()=>12;window.fixtureActions=[];window.profileFixture=(id,username,avatar)=>({id,username,display_name:username,avatar,settings:{}});window.fixtureFriends=[{rowId:1,profile:profileFixture('opp1','oppuser','ostaz')},{rowId:2,profile:profileFixture('sara1','sara22','set')},{rowId:3,profile:profileFixture('omar1','omar99','zarif')}];window.fixtureRequests=[{rowId:4,profile:profileFixture('moh1','mohamed7','basha')},{rowId:5,profile:profileFixture('tam1','tamer10','omda')}];frFriends=fixtureFriends;frRequests=fixtureRequests;frLoadedOnce=true;presMap={opp1:{status:'online'},sara1:{status:'online'}};presSeen={opp1:Date.now(),sara1:Date.now()};frAccept=(id)=>fixtureActions.push(['accept',id]);frDecline=(id)=>fixtureActions.push(['decline',id]);frRemove=(id)=>fixtureActions.push(['remove',id]);frCreateRoomAndInvite=(id)=>fixtureActions.push(['play',id]);plOpen=(o)=>fixtureActions.push(['profile',o.uid]);roomCode='';window.copied=[];Object.defineProperty(navigator,'clipboard',{value:{writeText:t=>{copied.push(t);return Promise.resolve()}},configurable:true});window.phase4Open=(n)=>{document.querySelectorAll('.page.show,.overlay.show,.chat-overlay.show').forEach(e=>e.classList.remove('show'));if(n==='account'||n==='friends'){acctShowView(n==='account'?'acctIn':'acctFriends');$('acctOverlay').classList.add('show');acctRenderInView();if(n==='friends')frRender();}else if(n==='leaderboard'){$('leaderOverlay').classList.add('show');lbRender()}else{$('prizesOverlay').classList.add('show');paintPrizes()}};phase4Open('account');$('frBadge').hidden=false;$('frBadge').textContent='2'""")
 shot('account')
 check('live profile and rank', "$('acctDispName').textContent==='Ahmed Rashed'&&$('acctLevelNum').textContent==='3'&&$('acctLevelTxt').textContent==='40%'&&$('rv5AcctLevel').textContent.includes('3')")
 check('actual earned award', "$('acctAwardTitle').textContent.includes('ملك الأونلاين') && $('acctFriendCode').textContent==='EKAA11'")
 check('google account controls', "!$('acctGoogleStatus').hidden&&getComputedStyle($('acctPhotoBtn')).display==='none'")
 click('#acctCopyCodeBtn');check('account copy uses actual code',"copied.includes('EKAA11')")
 ev("acctProfile.display_name='Ahmed Rashed extremely long test account name';acctRenderInView()")
 check('long name wraps within screen', "$('acctDispName').scrollWidth<=$('acctDispName').clientWidth&&$('acctDispName').getBoundingClientRect().bottom<=$('acctAwardTitle').getBoundingClientRect().top")
 ev("acctProfile.display_name='Ahmed Rashed';acctSession.google=false;acctSession.guest=true;acctRenderInView()")
 check('guest linking and custom photo retained',"!$('acctLinkBox').hidden&&!$('acctGoogleStatus').matches(':not([hidden])')&&getComputedStyle($('acctPhotoBtn')).display!=='none'")
 ev("""acctSession.google=true;acctSession.guest=false;acctRenderInView();acctShowMatches=()=>fixtureActions.push(['history']);acctSignOut=()=>fixtureActions.push(['logout']);frLoad=()=>{frRender();return Promise.resolve()}""")
 click('#acctMatchesBtn');check('account history route', "fixtureActions.some(x=>x[0]==='history')")
 click('#acctPrizesBtn');check('account awards route', "$('prizesOverlay').classList.contains('show')")
 click('#prizesBackBtn');check('prize back route', "!$('prizesOverlay').classList.contains('show')")
 click('#acctLogoutBtn');check('account signout route', "fixtureActions.some(x=>x[0]==='logout')")
 click('#acctFriendsBtn');check('account friends route', "!$('acctFriends').hidden&&$('frList').children.length===3")
 ev("phase4Open('friends')")
 shot('friends')
 check('friend/request lists and counts', "$('frList').children.length===3&&$('frReqList').children.length===2&&$('rv5FrCount').textContent==='(3)'&&$('frReqBadge').textContent==='2'")
 check('dynamic presence', "document.querySelector('[data-pres=opp1]').classList.contains('on')&&!document.querySelector('[data-pres=omar1]').classList.contains('on')")
 click('#frCopyCodeBtn');check('friends copy real code',"copied.filter(x=>x==='EKAA11').length===2")
 click('#frList .fr-row:first-child .fr-play-btn');check('invite real friend',"fixtureActions.some(x=>x[0]==='play'&&x[1]==='opp1')")
 click('#frList .fr-row:first-child .fr-act .btn:not(.primary)');check('remove real friendship id',"fixtureActions.some(x=>x[0]==='remove'&&x[1]===1)")
 click('#frReqList .fr-row:first-child .primary');check('accept real request id',"fixtureActions.some(x=>x[0]==='accept'&&x[1]===4)")
 click('#frReqList .fr-row:nth-child(2) .btn:not(.primary)');check('decline real request id',"fixtureActions.some(x=>x[0]==='decline'&&x[1]===5)")
 click('#frList .fr-row:first-child .avatar');check('profile real friend id',"fixtureActions.some(x=>x[0]==='profile'&&x[1]==='opp1')")
 ev("window.sbOriginal=sb;sb=(path,opts)=>{fixtureActions.push(['search',path]);return Promise.resolve({ok:true,data:[]})}")
 pg.locator('#frSearchInput').fill('fixture_search');click('#frSearchBtn');pg.wait_for_timeout(200)
 check('friend search uses real lookup', "fixtureActions.some(x=>x[0]==='search'&&typeof x[1]==='string'&&x[1].toLowerCase().includes('fixture_search'))")
 ev("sb=sbOriginal;frFriends=[];frRequests=[];frRender()")
 check('empty friends list shows status', "$('frStatus').textContent.includes('لسه')&&$('frReqSection').hidden")
 ev("""frFriends=fixtureFriends;frRequests=fixtureRequests;frRender();window.leaderFixture=(uid,name,avatar,played,wins)=>({uid,name,username:name,avatar,played,wins,losses:played-wins,rate:wins/played,points:played+3*wins,level:Math.floor(played/5)+1});lbEntries=[leaderFixture('opp1','oppuser','ostaz',20,9),leaderFixture('me','ekaa','basha',12,5),leaderFixture('sara1','sara22','set',7,3),leaderFixture('ahm1','ahmed34','ostaz',7,2),leaderFixture('omar1','omar99','zarif',6,2),leaderFixture('tam1','tamer10','omda',5,2)];lbTab='points';lbKingUid='opp1';phase4Open('leaderboard')""")
 shot('leaderboard')
 check('podium plus all real ranked rows', "$('lbPodium').children.length===3&&$('lbList').children.length===6&&$('lbList').firstElementChild.textContent.includes('oppuser')")
 check('pinned rank uses sorted data', "$('lbMe').querySelector('.lb-metric b').textContent==='27'&&$('lbMe').querySelector('.lb-rank').dataset.rv5Rank.includes('2')")
 click('#lbList .lb-row:first-child');check('ranked row opens real player',"fixtureActions.filter(x=>x[0]==='profile'&&x[1]==='opp1').length===2")
 for tab in ['wins','level','rate','friends','points']:
  click(f'#lbTabs [data-lbtab="{tab}"]');check('leaderboard tab '+tab,f"lbTab==='{tab}'&&document.querySelector('.lb-tab.selected').dataset.lbtab==='{tab}'")
 check('all rows restored by points tab', "$('lbList').children.length===6")
 click('#leaderBackBtn');check('leaderboard back route', "!$('leaderOverlay').classList.contains('show')")
 ev("phase4Open('prizes')")
 shot('prizes')
 check('actual stat counts and ties excluded',"""Array.from($('awStats').querySelectorAll('b')).map(x=>x.textContent).join(',')==='7,5,1,3'""")
 check('unlocked and locked award state',"""document.querySelector('[data-rv5-award=win1]').classList.contains('unlocked')&&document.querySelector('[data-rv5-award=online5]').classList.contains('unlocked')&&document.querySelector('[data-rv5-award=win10]').classList.contains('locked')""")
 check('real progress and reward condition', """document.querySelector('[data-rv5-award=win10] .aw-bar-fill').style.width==='50%'&&document.querySelector('[data-rv5-award=win25] .aw-desc').textContent.includes('ذهبي الأبطال')&&document.querySelector('[data-rv5-award=online5] .aw-desc').textContent.includes('اكسب')""")
 check('all awards and exclusive previews retained', "$('awList').children.length===awardsList().length+1&&$('awShowcase').children.length===2")
 for w,h in [(320,568),(360,640),(414,808),(480,960),(844,390)]:
  pg.set_viewport_size({'width':w,'height':h})
  for name in ['account','friends','leaderboard','prizes']:
   ev(f"phase4Open('{name}')")
   check(f'{name}: {w}x{h} no horizontal overflow',"""(()=>{let e=document.querySelector('.page.show'),p=e.querySelector('.page-body');return e.scrollWidth<=e.clientWidth+2&&p.scrollWidth<=p.clientWidth+2})()""")
 ev("document.documentElement.dataset.app='a1';lbTab='points';phase4Open('leaderboard')")
 check('alternate theme keeps original list', "$('lbList').children.length===3")
 assert not errors,errors
 print('PASS no JS errors',flush=True)
 b.close()
