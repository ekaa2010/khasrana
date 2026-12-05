"""Offline v122 account-theme migration regression (no real account or network)."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from playwright.sync_api import sync_playwright
import threading, sys, os
root = Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]).resolve()
out = Path(sys.argv[2] if len(sys.argv)>2 else "v122-theme-captures").resolve()
out.mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server = ThreadingHTTPServer(("127.0.0.1",0),partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH"),args=["--no-sandbox","--disable-dev-shm-usage"])
    c = b.new_context(viewport={"width":414,"height":808},is_mobile=True,has_touch=True,service_workers="block")
    c.route("**/*",lambda r:r.continue_() if r.request.url.startswith(url) else r.abort())
    c.route_web_socket("**/*",lambda ws:ws.close())
    page = c.new_page()
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.add_init_script("""localStorage.setItem('khasrana_tutorial_done','1');localStorage.setItem('khasrana_app_theme','a1');localStorage.setItem('khasrana_table_theme','t1');localStorage.setItem('khasrana_card_theme','c1');localStorage.setItem('khasrana_last_version','121')""")
    page.goto(url,wait_until="domcontentloaded")
    page.wait_for_timeout(2800)
    ev=page.evaluate
    def ok(name, condition):
        assert condition,name
        print("PASS",name,flush=True)
    def themes():
        return ev("""({app:appTheme,attr:document.documentElement.dataset.app,table:tableTheme,cards:cardTheme,saved:localStorage.getItem('khasrana_app_theme'),synced:acctCurrentSettings().appTheme})""")
    def expect(name,a,t,c):
        x=themes()
        ok(name,x=={"app":a,"attr":a,"table":t,"cards":c,"saved":a,"synced":a})
    expect('upgrade boot replaces legacy default before account restore','a21','t1','c1')
    ok("version 122",ev("APP_VERSION===122"))
    ev("""if($('updatedScreen').classList.contains('show')) $('updatedStartBtn').click(); acctSession={access_token:'fixture-only',uid:'00000000-0000-4000-8000-000000000001',google:true};acctProfile={id:acctSession.uid,username:'qa',display_name:'QA',avatar:'moalem',friend_code:'QA1111',settings:{}};acctProfileLoaded=true;acctGateEnter();$('acctOverlay').classList.remove('show');showStartHome();$('startMenu').classList.add('show');""")
    def restore(st):
        ev("(settings)=>{ acctProfile.settings=settings; acctApplyProfile(); }",st)
    restore({"tableTheme":"t1","cardTheme":"c1","appTheme":"a1","avatar":"moalem","name":"QA"})
    expect("legacy cloud a1 cannot hide the cafe","a21","t1","c1")
    ok("actual new home layout active",ev("getComputedStyle(document.querySelector('.ref-v2-home-scroll')).display!=='none'"))
    page.wait_for_timeout(250)
    page.screenshot(path=str(out/"01-upgraded-account-cafe.png"),animations="disabled")
    restore({"tableTheme":"t18","cardTheme":"c18","appTheme":"a1"})
    expect("intentional Pharaonic bundle preserved despite stale appTheme","a13","t18","c18")
    restore({"tableTheme":"t19","cardTheme":"c19","appTheme":"a21"})
    expect("intentional Cairo Nights bundle preserved","a14","t19","c19")
    restore({"tableTheme":"t2","cardTheme":"c3","appTheme":"a13"})
    expect("mixed card/table choices retained with official cafe","a21","t2","c3")
    restore({"tableTheme":"t1","cardTheme":"c1","appTheme":"a999"})
    expect("unknown account skin cannot restore old default","a21","t1","c1")
    restore({"tableTheme":"t1","cardTheme":"c1"})
    expect("missing account appTheme falls back to cafe","a21","t1","c1")
    ev("applyBundle(COMPLETE_DESIGNS.find(d=>d.id==='pharaonic'))")
    expect("user explicitly selects a complete alternative design","a13","t18","c18")
    ev("setTableTheme('t1')")
    expect("changing a bundle component returns to cafe","a21","t1","c18")
    ev("setCardTheme('c1')")
    expect("default table and cards stay cafe","a21","t1","c1")
    page.locator("#homeGearBtn").click()
    page.locator('[data-settile="designs"]').click()
    ok("official cafe is the first explicit full design in Settings",page.locator("#bundleGrid .bundle-opt").first.get_attribute("data-bundle")=="cafe")
    ok("official default tile marked selected",page.locator('[data-bundle="cafe"]').get_attribute("aria-pressed")=="true")
    page.locator('[data-bundle="pharaonic"]').click()
    expect("settings alternative design is selectable","a13","t18","c18")
    page.locator('[data-bundle="cafe"]').click()
    expect("one tap returns all components to the official default","a21","t1","c1")
    ok("official default selection marked accurately",page.locator('[data-bundle="cafe"]').get_attribute("aria-pressed")=="true")
    ok("alternative no longer selected",page.locator('[data-bundle="pharaonic"]').get_attribute("aria-pressed")=="false")
    page.screenshot(path=str(out/"02-settings-official-default.png"),animations="disabled")
    ok("no uncaught JavaScript errors",not errors)
    b.close()
