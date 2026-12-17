"""Browser acceptance tests. Run after source/build.py. No network access needed."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json, re, os
ROOT=Path(__file__).resolve().parents[1]; PRE=ROOT/'preview';PRE.mkdir(exist_ok=True)
checks={};errors=[];network=[];page_path=ROOT/'index.html'
with sync_playwright() as p:
    opts={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
    browser_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium')
    if Path(browser_path).is_file():opts['executable_path']=browser_path
    browser=p.chromium.launch(**opts)
    ctx=browser.new_context(viewport={'width':1536,'height':1000},device_scale_factor=1,offline=False)
    ctx.route('**/*',lambda r:r.abort());page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http://','https://')) else None)
    page.set_content(page_path.read_text(),wait_until='load');page.evaluate('document.fonts.ready');page.wait_for_timeout(100)
    checks['no_external_requests']=not network
    checks['figures_loaded']=page.locator('figure img').count()==35 and page.locator('figure img').evaluate_all('(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)')
    checks['formula_svgs_loaded']=page.locator('.formula img').count()==26 and page.locator('.formula img').evaluate_all('(imgs)=>imgs.every(i=>i.complete&&i.naturalWidth>0)')
    checks['formula_text_count']=page.locator('.formula-text').count()==2
    checks['numbered_figures']=page.locator('figure[id^=fig]').count()==28
    checks['no_placeholder']=not page.locator('article').inner_text().count('{{')
    checks['unique_ids']=page.evaluate('()=>{let a=[...document.querySelectorAll("[id]")].map(x=>x.id);return new Set(a).size===a.length}')
    checks['all_fragment_links_resolve']=page.evaluate('()=>[...document.querySelectorAll("a[href]")].filter(a=>a.getAttribute("href").startsWith("#")).every(a=>document.getElementById(a.getAttribute("href").slice(1)))')
    checks['desktop_three_columns']=page.locator('.rightbar').is_visible() and page.locator('.sidebar').is_visible()
    page.screenshot(path=str(PRE/'01-desktop-overview.png'))
    def txt(lab):return page.locator(f'#lab-{lab} .lab-results').inner_text()
    def slider(lab,key,value):page.locator(f'#lab-{lab} [data-key={key}]').fill(str(value))
    checks['lab1_initial']='18.00 GB' in txt(1) and '90.00 ms' in txt(1)
    page.locator('#lab-1 [data-key=p]').select_option('26');page.locator('#lab-1 [data-key=bits]').select_option('4');checks['lab1_updates']='13.00 GB' in txt(1) and '65.00 ms' in txt(1)
    page.locator('#lab-1 .reset').click();checks['lab1_reset']='18.00 GB' in txt(1)
    checks['lab2_initial']='55.0%' in txt(2) and '3.18%' in txt(2)
    slider(2,'tau',100);checks['lab2_no_coverage']='无样本' in txt(2) and '1,000' in txt(2)
    slider(2,'tau',99);checks['lab2_99']='10.0%' in txt(2) and '1.00%' in txt(2)
    page.locator('#lab-2 .reset').click()
    checks['lab3_initial']='11,000' in txt(3) and '2,000' in txt(3) and '81.8%' in txt(3)
    slider(3,'n',1);checks['lab3_one_question']='0.0%' in txt(3)
    page.locator('#lab-3 .reset').click()
    checks['lab4_initial']='$840.00' in txt(4) and '$126.00' in txt(4) and '$294.00' in txt(4) and '$546.00' in txt(4)
    slider(4,'esc',100);checks['lab4_all_escalated']='$966.00' in txt(4) and '增加' in txt(4)
    page.locator('#lab-4 .reset').click()
    checks['lab5_initial']='15,625,000' in txt(5)
    page.locator('#lab-5 [data-key=api]').fill('0.00001');checks['lab5_no_break_even']='不存在' in txt(5)
    page.locator('#lab-5 .reset').click()
    checks['lab6_initial']='550 ms' in txt(6) and '5,050 ms' in txt(6)
    slider(6,'rate',4);checks['lab6_under_p95_boundary']=page.locator('#lab-6 .metric').nth(1).inner_text().endswith('50 ms')
    slider(6,'rate',6);checks['lab6_above_p95_boundary']=page.locator('#lab-6 .metric').nth(1).inner_text().endswith('5,050 ms')
    page.locator('#lab-6 .reset').click()
    # screenshots in natural viewport; not replacements for actual SVGs
    def capture(selector,name):
        page.locator(selector).evaluate('(e)=>e.scrollIntoView({block:"start",behavior:"instant"})');page.wait_for_timeout(80);page.screenshot(path=str(PRE/name))
    capture('#fig07','02-model-benchmark.png');capture('#lab-2','03-risk-coverage-interactive.png');capture('#lab-4','04-cost-calculator.png')
    page.locator('#theme').click();checks['dark_mode']=page.locator('body').evaluate('(e)=>e.classList.contains("dark")')
    capture('#sec-3-2-3','05-dark-formula.png');page.locator('#theme').click()
    page.locator('#fig07 .zoom').click();checks['figure_zoom']=page.locator('#lightbox').is_visible() and page.locator('#lightbox img').evaluate('(e)=>e.naturalWidth>0');page.keyboard.press('Escape');checks['figure_zoom_close']=not page.locator('#lightbox').is_visible()
    checks['quiz_count']=page.locator('.quiz-item').count()==14
    page.locator('#quiz .quiz-item input').first.check();page.locator('#quiz .quiz-item summary').first.click();checks['quiz_expand']=page.locator('.quiz-item details').first.get_attribute('open') is not None and page.locator('#quiz-count').inner_text()=='1/14'
    capture('#quiz','06-self-test.png');checks['quiz_session_state']=page.locator('#quiz .quiz-item input').first.is_checked() and page.locator('#quiz-count').inner_text()=='1/14';page.locator('#quiz-reset').click();checks['quiz_reset']=page.locator('#quiz-count').inner_text()=='0/14'
    # Click a section link and check the anchor, then reload
    page.locator('nav a[data-section="sec-3-8"]').click();page.wait_for_timeout(400);checks['toc_jump']=page.evaluate('location.hash')=='#sec-3-8'
    checks['no_desktop_page_overflow']=page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    checks['no_js_errors']=not errors
    ctx.close()
    mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,offline=False)
    mobile.route('**/*',lambda r:r.abort());mp=mobile.new_page();mp.on('pageerror',lambda e:errors.append(str(e)));mp.set_content(page_path.read_text(),wait_until='load');mp.evaluate('document.fonts.ready')
    checks['mobile_no_page_overflow']=mp.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    checks['mobile_nav_initial_hidden']=not mp.locator('#sidebar').is_visible();mp.screenshot(path=str(PRE/'07-mobile-overview.png'));mp.locator('#menu').click();checks['mobile_nav_open']=mp.locator('#sidebar').is_visible();mp.locator('nav a[data-section="sec-3-8"]').click();checks['mobile_nav_closes']=not mp.locator('#sidebar').is_visible()
    mp.locator('#lab-6').evaluate('(e)=>e.scrollIntoView({block:"start",behavior:"instant"})');mp.screenshot(path=str(PRE/'08-mobile-interactive.png'));checks['mobile_no_js_errors']=not errors
    mobile.close();browser.close()
# static path and source validation
soup=BeautifulSoup(page_path.read_text(),'html.parser')
local_links=[a['href'] for a in soup.find_all('a',href=True) if not a['href'].startswith(('#','http:','https:','mailto:'))]
missing=[href for href in local_links if not (ROOT/href).is_file()];checks['local_files_exist']=not missing
checks['original_report_retained']=(ROOT/'labs/results.json').exists() and json.loads((ROOT/'labs/results.json').read_text())['evidence']=='transcribed_from_previous_chapter_report_not_original_log'
checks['rerun_exists']=(ROOT/'labs/rerun-results.json').exists()
report={'passed':all(checks.values()),'checks':checks,'passed_checks':sum(bool(x) for x in checks.values()),'total_checks':len(checks),'errors':errors,'unexpected_network_requests':network,'missing_local_paths':missing,'preview_count':len(list(PRE.glob('*.png'))),'limitations':['Managed Chromium blocks file and localhost navigation; the exact HTML was loaded through set_content on about:blank. Native localStorage persistence after reload and direct file navigation were not verified. In-session behavior tested.'],'scope':'Chromium desktop/mobile using set_content; all external requests blocked; all numbered figures and auxiliary SVGs; 26 formula SVGs + 2 text formulas; six calculators; self-test and navigation. Not a new research-source audit.'}
(ROOT/'QA-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,ensure_ascii=False,indent=2));assert report['passed'],[k for k,v in checks.items() if not v]
