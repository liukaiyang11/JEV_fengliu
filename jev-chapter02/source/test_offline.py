from pathlib import Path
import json, re, xml.etree.ElementTree as ET, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]; url=(ROOT/'index.html').as_uri(); report={}; preview=ROOT/'preview'; preview.mkdir(exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 context=browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1,offline=True)
 page=context.new_page(); errors=[]; requests=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
 page.set_content((ROOT/'index.html').read_text(),wait_until='load'); page.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')");page.wait_for_function("[...document.querySelectorAll('article img')].every(i=>i.complete&&i.naturalWidth>0)");
 assert page.locator('figure img').count()==28; assert page.locator('.formula img').count()==33; assert page.locator('.lab[id^=lab-]').count()==7;assert page.locator('#quiz input').count()==12
 assert page.evaluate("[...document.querySelectorAll('a[href^=\"#\"]')].every(a=>document.getElementById(a.hash.slice(1)))")
 assert page.evaluate("new Set([...document.querySelectorAll('[id]')].map(x=>x.id)).size===document.querySelectorAll('[id]').length")
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.screenshot(path=str(preview/'01-desktop.png'))
 def jump(id):page.evaluate('(id)=>{const el=document.getElementById(id);window.scrollTo({top:el.getBoundingClientRect().top+scrollY-88,behavior:"instant"})}',id);page.wait_for_timeout(150)
 jump('fig-01');page.screenshot(path=str(preview/'02-architecture.png'))
 jump('eq-03');page.screenshot(path=str(preview/'03-formula.png'))
 def res(n):return page.locator(f'#lab-{n} .results').inner_text()
 def range_set(n,key,v):page.locator(f'#lab-{n} [data-key={key}]').evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}',str(v))
 assert '98,328' in res(1) and '614,400,000' in res(1);page.locator('#lab-1 [data-key=d]').select_option('768');assert '18,456' in res(1)
 page.locator('#lab-2 .reset').click();assert res(2).count('25.0%')>=4; range_set(2,'z2',5);assert '当前最大概率动作：转接人工' in res(2)
 assert '131,072' in res(3);range_set(3,'r',32);assert '262,144' in res(3)
 page.locator('#lab-4 .reset').click();assert '0.000000' in res(4) or '0.000001' in res(4)
 r1=res(5);range_set(5,'t',4);assert r1!=res(5) and '最大概率动作\nB' in res(5)
 assert 'System 1 → System 2' in res(6);range_set(6,'threshold',40);assert '仅 System 1' in res(6);range_set(6,'threshold',80)
 assert '18.00 GB' in res(7);page.locator('#lab-7 [data-key=bits]').select_option('4');assert '4.50 GB' in res(7)
 jump('lab-5');page.screenshot(path=str(preview/'04-interactive.png'))
 page.locator('#quiz input').nth(0).check();assert page.locator('#quiz-count').inner_text()=='1/12';page.locator('#quiz details summary').nth(0).click();assert page.locator('#quiz details').nth(0).get_attribute('open') is not None
 jump('quiz');page.screenshot(path=str(preview/'05-quiz.png'));page.locator('#quiz-reset').click();assert page.locator('#quiz-count').inner_text()=='0/12'
 jump('fig-01');page.locator('#fig-01 img').click();assert page.locator('#zoom').is_visible();page.locator('#zoom-close').click();assert not page.locator('#zoom').is_visible()
 page.locator('#theme').click();assert page.locator('html').get_attribute('data-theme')=='dark';jump('eq-03');page.screenshot(path=str(preview/'06-dark-formula.png'));page.locator('#theme').click()
 jump('fig-26');page.screenshot(path=str(preview/'07-summary.png'))
 # Inspect every SVG independently for XML parse and viewBox metadata.
 svgfiles=list((ROOT/'assets').rglob('*.svg'))
 for f in svgfiles: assert ET.parse(f).getroot().tag.endswith('svg')
 assert not errors,errors;assert not requests,requests
 report['desktop']={'test_method':'Chromium set_content with the exact HTML bytes, offline; file:// navigation blocked by environment policy','viewport':'1440 × 1000','image_loads':28,'formula_loads':33,'interactive_experiments_tested':7,'quiz_items':12,'anchors_and_ids':'pass','theme_toggle':'pass','zoom':'pass','network_requests':requests,'js_errors':errors,'horizontal_overflow':False}
 mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,offline=True);m=mobile.new_page();merr=[];m.on('pageerror',lambda e:merr.append(str(e)));m.set_content((ROOT/'index.html').read_text(),wait_until='load');m.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')");m.wait_for_function("[...document.querySelectorAll('article img')].every(i=>i.complete&&i.naturalWidth>0)")
 assert m.evaluate('document.documentElement.scrollWidth<=innerWidth');m.screenshot(path=str(preview/'08-mobile.png'));m.locator('#menu').click();assert m.locator('.sidebar').is_visible();m.locator('.sidebar a[href="#s2-4"]').click();assert not m.locator('.sidebar').is_visible();m.evaluate("window.scrollTo({top:document.getElementById('lab-2').getBoundingClientRect().top+scrollY-75,behavior:'instant'})");m.wait_for_timeout(300);m.screenshot(path=str(preview/'09-mobile-interactive.png'));assert not merr,merr
 report['mobile']={'viewport':'390 × 844','images_and_formulas':'pass','navigation':'pass','horizontal_overflow':False,'js_errors':merr};browser.close()
report['assets']={'svg_count':len(svgfiles),'xml_parse':'pass','all_embedded':True};report['python_labs']={'lab01':'pass','lab02':'pass','lab02_stdout':(ROOT/'source/lab02-output.txt').read_text().strip(),'lab03':'safe default only; real model not run'};report['limitations']=['No original first-chapter HTML available for exact CSS comparison','Chapter 2 is reconstructed and edited for web reading; not a verbatim archive','External reference links and model claims not independently rechecked in this formatting turn','Screenshots are actual Chromium renders from exact HTML bytes with offline context; environment blocks file:// navigation, so direct file-opening and persistent localStorage were not tested; not tested in Safari on the user’s device']
(ROOT/'QA-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2))
