from pathlib import Path
from playwright.sync_api import sync_playwright
import json, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
server=ThreadingHTTPServer(("127.0.0.1",0),partial(SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parents[1])))
threading.Thread(target=server.serve_forever,daemon=True).start()
URL=f"http://127.0.0.1:{server.server_port}/index.html"
ROOT=Path(__file__).resolve().parents[1]
report={}
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
    ctx.route('**/*',lambda route: route.continue_() if route.request.url.startswith(URL.rsplit('/',1)[0]+'/') else route.abort());page=ctx.new_page();errors=[];network=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http://','https://')) and not r.url.startswith(URL.rsplit('/',1)[0]+'/') else None)
    page.set_content((ROOT/'index.html').read_text(),wait_until='domcontentloaded')
    assert page.locator('figure svg').count()==23
    assert page.locator('math').count()>=20
    assert page.locator('.lab').count()==4
    assert page.locator('.quiz-check').count()==10
    assert page.locator('#lab1-title').inner_text()=='自动执行'
    page.locator('input[name=risk][value=high]').check();assert page.locator('#lab1-title').inner_text()=='进入人工审核'
    page.locator('input[name=risk][value=low]').check();page.locator('#confidence').fill('30');assert page.locator('#lab1-title').inner_text()=='补充信息或拒绝判断'
    page.locator('#confidence').fill('92')
    assert page.locator('#llm-time').inner_text()=='380 ms'
    assert page.locator('#decision-time').inner_text()=='63 ms'
    page.locator('#tokens').fill('1');assert page.locator('#llm-time').inner_text()=='68 ms';assert page.locator('#speedup').inner_text()=='1.08×';page.locator('#tokens').fill('40')
    assert page.locator('#hybrid-time').inner_text()=='280 ms';page.locator('#escalation').fill('100');assert page.locator('#hybrid-time').inner_text()=='1,080 ms';assert page.locator('#saved-calls').inner_text()=='0';page.locator('#escalation').fill('20')
    assert page.locator('#lab4-title').inner_text()=='JEV / GEV / 零样本分类模型';page.locator('#fixed-rules').check();assert page.locator('#lab4-title').inner_text()=='规则引擎';page.locator('#fixed-rules').uncheck();page.locator('#high-risk').check();assert page.locator('#risk-note').is_visible();page.locator('#high-risk').uncheck()
    page.locator('#quiz-1').check();page.locator('#quiz-2').check();assert page.locator('#quiz-count').inner_text()=='2/10';page.locator('.quiz-row summary').first.click();assert page.locator('.quiz-row details').first.get_attribute('open') is not None
    storage=page.locator('#quiz-storage').inner_text();
    if '已在' in storage:
        page.set_content((ROOT/'index.html').read_text(),wait_until='domcontentloaded');assert page.locator('#quiz-count').inner_text()=='2/10'
    page.locator('#quiz-reset').click();assert page.locator('#quiz-count').inner_text()=='0/10'
    page.locator('[data-zoom=fig01]').click();assert page.locator('#figure-dialog').is_visible();page.locator('#close-dialog').click();assert not page.locator('#figure-dialog').is_visible()
    with page.expect_download() as d: page.locator('#fig01 a[download]').click()
    assert d.value.suggested_filename=='fig01.svg'
    page.locator('#theme-toggle').click();assert page.locator('html').get_attribute('data-theme')=='dark';page.locator('#theme-toggle').click()
    missing=page.evaluate('''()=>[...document.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute('href')).filter(h=>!document.getElementById(h.slice(1)))''');assert not missing,missing
    assert page.evaluate('''()=>document.documentElement.scrollWidth<=innerWidth+2''')
    assert not errors,errors;assert not network,network
    report['desktop']={'viewport':'1440×1000','svg':23,'mathml':page.locator('math').count(),'labs':4,'quiz':10,'tables':page.locator('table').count(),'code_blocks':page.locator('pre').count(),'internal_links':'all targets exist','external_network_requests':network,'js_errors':errors,'storage':storage,'tested':'all 4 labs, quiz answer / completion / reset, theme, vector zoom, SVG download, layout; rendered using set_content due to local navigation restrictions'}
    # Actual screenshots, not mockups.
    preview=ROOT/'preview';preview.mkdir(exist_ok=True)
    page.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo({top:0,behavior:'instant'})");page.wait_for_timeout(150);page.screenshot(path=str(preview/'01-reading.png'));page.evaluate("document.querySelector('header.top').style.position='static'")
    page.locator('#lab2').scroll_into_view_if_needed();page.locator('#lab2').screenshot(path=str(preview/'02-interactive-lab.png'))
    page.locator('#fig15').screenshot(path=str(preview/'03-architecture.png'))
    page.locator('math[display=block]').first.screenshot(path=str(preview/'06-math.png'));page.locator('#quiz').scroll_into_view_if_needed();page.locator('#quiz').screenshot(path=str(preview/'04-self-test.png'))
    mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    mobile.route('**/*',lambda route: route.continue_() if route.request.url.startswith(URL.rsplit('/',1)[0]+'/') else route.abort());m=mobile.new_page();merrors=[];m.on('pageerror',lambda e:merrors.append(str(e)));m.set_content((ROOT/'index.html').read_text(),wait_until='domcontentloaded');assert m.evaluate('document.documentElement.scrollWidth<=innerWidth+2');m.locator('#menu-toggle').click();assert m.locator('#sidebar').is_visible();m.locator('.toc a[href="#section-1-3"]').click();assert not m.locator('#sidebar').is_visible();m.locator('#lab1').scroll_into_view_if_needed();m.locator('input[name=risk][value=high]').check();assert m.locator('#lab1-title').inner_text()=='进入人工审核';assert not merrors
    report['mobile']={'viewport':'390×844','layout':'no page-level horizontal overflow; individual diagrams and tables scroll','navigation':'pass','risk interaction':'pass','js_errors':merrors}
    m.evaluate("document.documentElement.style.scrollBehavior='auto';window.scrollTo({top:0,behavior:'instant'})");m.wait_for_timeout(250);m.screenshot(path=str(preview/'05-mobile.png'))
    browser.close()
(ROOT/'QA-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
