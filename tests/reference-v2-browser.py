"""Isolated browser test of the exact reference rebuild. No production requests."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import threading, os, sys, json
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parent.parent).resolve()
out=Path(sys.argv[2] if len(sys.argv)>2 else "reference-v2-captures").resolve()
out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--no-sandbox","--disable-dev-shm-usage"])
 ctx=browser.new_context(viewport={"width":414,"height":808},device_scale_factor=1,is_mobile=True,has_touch=True,service_workers="block",locale="ar-EG",reduced_motion="reduce")
 ctx.route("**/*",lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
 try:ctx.route_web_socket("**/*",lambda ws:ws.close())
 except:pass
 page=ctx.new_page()
 errors=[]; page.on("pageerror",lambda e:errors.append(str(e)))
 page.add_init_script("localStorage.setItem('khasrana_tutorial_done','1')")
 page.set_default_timeout(5500)
 page.goto(url,wait_until="domcontentloaded")
 page.wait_for_timeout(2600)
 def ev(js):return page.evaluate(js)
 ev("""acctSession={access_token:'local-test-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'ekaa',display_name:'Ahmed Rashed',avatar:'moalem',friend_code:'EKAA11',settings:{}};acctProfileLoaded=true;acctGateEnter();$('onlineName').value='ekaa';""")
 def home():
  ev("""document.querySelectorAll('.page.show,.overlay.show,.chat-overlay.show').forEach(e=>{if(e.id!=='startMenu')e.classList.remove('show')});hideModal();showStartHome();$('startMenu').classList.add('show');document.querySelector('.ref-v2-home-scroll').scrollTop=0""")
  page.wait_for_timeout(120)
 def capture(name):
  page.wait_for_timeout(180)
  page.screenshot(path=str(out/(name+".png")),animations="disabled")
 def click(id_):
  page.locator("#"+id_).click()
  page.wait_for_timeout(120)
 def visible(id_):page.locator("#"+id_).wait_for(state="visible")
 def expect_route(control,dest):
  home();click(control);visible(dest);print("PASS",control,"->",dest,flush=True)
 home()
 ev("""$('homeName').textContent='Ahmed Rashed';$('homeTitle').hidden=false;$('homeTitle').textContent='ملك الأونلاين 🌐';$('homeLevel').textContent='3';$('homeProgFill').style.width='40%';$('homeProgTxt').textContent='40%'""")
 capture("home")
 for width,height in [(320,568),(360,640),(414,808),(480,960),(844,390)]:
  page.set_viewport_size({"width":width,"height":height});page.wait_for_timeout(100)
  ev("$('homeName').textContent='Ahmed Rashed Very Long Name 123456789'")
  page.wait_for_timeout(100)
  m=ev("""() => {let a=$('homeName').getBoundingClientRect(),b=$('homeTitle').getBoundingClientRect(),n=document.querySelector('.home-nav').getBoundingClientRect(),s=document.querySelector('.ref-v2-home-scroll');return {intersects:Math.min(a.right,b.right)>Math.max(a.left,b.left)&&Math.min(a.bottom,b.bottom)>Math.max(a.top,b.top),scrollWidth:document.documentElement.scrollWidth,navBottom:n.bottom,innerWidth,innerHeight,scrollable:s.scrollHeight>s.clientHeight}}""")
  assert not m["intersects"] and m["scrollWidth"]==width and abs(m["navBottom"]-height)<2,m
  if width==360:
   capture("home-small")
   # A row below the short screen is actually accessible by scrolling.
   click("homeRulesBtn");visible("rulesOverlay");home();print("PASS short viewport scroll and tap",flush=True)
  print("PASS viewport",width,height,m,flush=True)
 page.set_viewport_size({"width":414,"height":808});home()
 for control,dest in [("homeGearBtn","settingsOverlay"),("homeProfileBtn","acctOverlay"),("homeNotifFriends","acctFriends"),("homeFriendsBtn","acctFriends"),("homeFriendsNavBtn","acctFriends"),("homeMatchesBtn","acctMatches"),("homePrizesBtn","prizesOverlay"),("homeLeaderBtn","leaderOverlay"),("homeRulesBtn","rulesOverlay"),("homeStoreBtn","storeOverlay"),("homeTourneyBtn","tourneyOverlay"),("playCpuBtn","startSetup")]:
  expect_route(control,dest)
 home();click("homeNotifInvites");visible("homeToast");print("PASS invite inbox toast",flush=True)
 home();click("homeHomeBtn");visible("startHome");print("PASS home navigation",flush=True)
 home();click("onlineBtn");visible("onlineSetup");page.wait_for_timeout(180)
 assert ev("$('onlineSetup').classList.contains('ref-v2-collapsed')")
 capture("online")
 # Every hub button uses normal UI input, not a JS invocation.
 page.locator("#onlineSetup [data-hub-photo]").click();visible("hubIdentityFields")
 assert not ev("$('onlineSetup').classList.contains('ref-v2-collapsed')")
 click("hubIdentityDone")
 assert ev("$('onlineSetup').classList.contains('ref-v2-collapsed')")
 print("PASS identity edit and return",flush=True)
 ev("requestRoomList=function(){}") # test navigation, not live room API
 for control,dest in [("hubTourneyBtn","tourneyOverlay"),("hubGoCreate","hubCreateView"),("hubGoCode","hubCodeView"),("hubGoRooms","roomsView")]:
  home();click("onlineBtn");visible("onlineSetup");click(control);visible(dest)
  print("PASS",control,"->",dest,flush=True)
 ev("closeRoomsList()")
 home();click("onlineBtn");click("onlineBackBtn");visible("startHome");print("PASS online back",flush=True)
 # Switching the app skin clears every sprite rule; original semantic button
 # labels are visible and the original flow is restored.
 ev("document.documentElement.dataset.app='a1';showStartHome()")
 page.wait_for_timeout(120)
 assert ev("getComputedStyle(document.querySelector('.ref-v2-home-stage')).display==='contents'")
 assert ev("getComputedStyle($('playCpuBtn').querySelector('span')).opacity==='1'")
 capture("alternate-theme")
 ev("document.documentElement.dataset.app='a21'")
 home();click("homeTutorialBtn");visible("tutLayer");print("PASS tutorial",flush=True)
 print("PAGE_ERRORS",json.dumps(errors,ensure_ascii=False),flush=True)
 assert not errors,errors
 browser.close()
