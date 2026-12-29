"""Opens the built app, adds a scanned PDF, draws a box and checks the words that come back.
Usage: python tools/ocr_check.py <app folder>. Everything outside the app folder is blocked, as if offline."""
import sys,time,threading,functools,http.server,difflib,re
from playwright.sync_api import sync_playwright
root=sys.argv[1];shim=None
if len(sys.argv)>2:sys.path.insert(0,sys.argv[2]);import fake;shim=fake
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8977),functools.partial(H,directory=root));threading.Thread(target=srv.serve_forever,daemon=True).start()
want="A lamp does not see the room it lights. This old remark is usually made in order to say something about the mind. The mind makes other things known, but it is not itself one of the things that it makes known."
with sync_playwright() as p:
    b=p.chromium.launch();x=b.new_context(viewport={'width':1280,'height':800},service_workers='block');blocked=[]
    def rt(r):
        u=r.request.url
        if '127.0.0.1' in u or u[:4] in('blob','data'):return r.continue_()
        blocked.append(u);r.abort()
    x.route('**/*',rt);x.add_init_script("localStorage.setItem('galaxy.zauto','false')");g=x.new_page();g.on('console',lambda m:print('  console:',m.text[:200]) if m.type in('error','warning') and 'ERR_FAILED' not in m.text else None);g.on('pageerror',lambda e:print('  page error:',e))
    if shim:g.expose_function('pyocr',shim.pyocr);g.add_init_script(shim.SHIM)
    g.goto('http://127.0.0.1:8977/index.html');g.wait_for_timeout(1500);g.set_input_files('#r-file','tools/sample-scan.pdf');g.wait_for_timeout(1500)
    for c in g.locator('#dlgbody input[type=checkbox]').all():c.uncheck()
    g.click('#dlgyes');g.wait_for_timeout(3000)
    if not g.locator('#rview').is_visible():
        if g.evaluate("document.querySelector('#dlg').open"):g.locator('#dlgno').click()
        g.locator('.shelf-row').first.get_by_role('button',name='Read').first.click();g.wait_for_timeout(3000)
    g.click('#r-cards');g.wait_for_timeout(3000);r=g.locator('.rpage').first.bounding_box()
    P=lambda a,c:(r['x']+a*r['width'],r['y']+c*r['height']);t=time.time()
    g.mouse.move(*P(.14,.122));g.mouse.down();g.mouse.move(*P(.5,.17));g.mouse.move(*P(.87,.222));g.mouse.up()
    g.wait_for_function("document.querySelector('#cd-t')&&(document.querySelector('#cd-t').value||document.querySelector('.cd-er'))",timeout=120000)
    got=g.input_value('#cd-t');print('first box: %.1f s'%(time.time()-t));print('got:',got);s=difflib.SequenceMatcher(None,want.split(),got.split()).ratio();print('words matching: %.0f%%'%(s*100))
    g.click('#cards [data-x=save]');g.wait_for_timeout(500);t=time.time();P2=P;g.mouse.move(*P2(.14,.225));g.mouse.down();g.mouse.move(*P2(.5,.26));g.mouse.move(*P2(.87,.30));g.mouse.up();g.wait_for_function("document.querySelector('#cd-t')&&document.querySelector('#cd-t').value",timeout=60000);print('second box: %.1f s'%(time.time()-t));g.screenshot(path='ocr-check.png')
    fonts=g.evaluate("(async()=>{const o={};for(const f of['600 16px Inter','700 16px \\"Space Grotesk\\"','400 16px \\"EB Garamond\\"'])o[f]=(await document.fonts.load(f,'Aa')).length;return o})()");print('typefaces in the app:',fonts)
    label=g.inner_text('#rpno');print('page shown as:',label)
    print('blocked:',sorted({u.split('/')[2] for u in blocked}));b.close()
bad=not all(fonts.values()) or bool(blocked)
if bad:print('SOMETHING STILL NEEDS THE INTERNET')
sys.exit(0 if s>.9 and (shim or not bad) else 1)
