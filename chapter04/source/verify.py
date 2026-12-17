#!/usr/bin/env python3
from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json,re,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
ROOT=Path(__file__).resolve().parents[1]
report={'checks':[],'limitations':['未进行原聊天逐字符自动比对；图表为矢量重建。','外部引用链接沿用原研究正文，未重新联网逐条校验。','使用 Chromium set_content 渲染验证（容器禁止 file:// 与 localhost 导航），未实测本地文件存储持久化或用户的 Mac / Safari。']}
def check(name,test,detail=''):
 report['checks'].append({'name':name,'passed':bool(test),'detail':str(detail)})
 assert test, name+': '+str(detail)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_port)
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--allow-file-access-from-files'])
 context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
 page=context.new_page();errors=[];requests=[]
 page.on('pageerror',lambda ex: errors.append(str(ex)));page.on('request',lambda r: requests.append(r.url))
 page.set_content((ROOT/'index.html').read_text(),wait_until='load')
 check('章节目录链接',page.locator('#toc a').count()==21,page.locator('#toc a').count())
 check('25 张编号图示',page.locator('figure').count()==25)
 check('8 个实验',page.locator('[data-lab]').count()==8)
 check('15 道自测题',page.locator('#quiz-items .quiz-item').count()==15)
 check('30 项决策场景',page.locator('#scene-body tr').count()==30)
 check('14 个参考资料',page.locator('tr[id^="r4-"]').count()==14)
 image_results=page.evaluate('''async()=>{const imgs=[...document.querySelectorAll('figure img')];for(const im of imgs){im.loading='eager';await im.decode()}return imgs.map(im=>({loaded:im.complete&&im.naturalWidth>0,w:im.naturalWidth,h:im.naturalHeight}))}''')
 check('所有 SVG 图示可解码',len(image_results)==25 and all(x['loaded'] for x in image_results))
 math=page.locator('math'); check('MathML 公式',math.count()>=7,math.count());check('数学公式已布局',page.evaluate('''()=>[...document.querySelectorAll('math')].every(m=>m.getBoundingClientRect().height>0)'''))
 expected=[['1,400 ms','830 ms','40.7%'],['¥300.00','¥215.00','¥2,550.00'],['78.3','补充事实核查'],['$1.200','$0.520','56.7%'],['100.0 小时','¥2,000','¥900','5.6 个月','¥5,800'],['¥5.00','¥2.00','2.00%'],['GEO 内容质检'],['¥4,000','¥3,300','50 小时','¥66.0']]
 for i,vals in enumerate(expected,1):
  value=page.locator(f'#lab-{i} .lab-results').inner_text();check(f'实验 4-{i} 默认计算',all(x in value for x in vals),value.replace('\n',' | '))
 # Each lab responds to an input change and reset.
 for i in range(1,9):
  lab=page.locator(f'#lab-{i}');out=lab.locator('.lab-results');old=out.inner_text()
  if i==7:lab.locator('input[value="engineering"]').check()
  else:
   inp=lab.locator('input[type="range"]').first
   inp.evaluate("e=>{e.value=e.min; e.dispatchEvent(new Event('input',{bubbles:true}));}")
  new=out.inner_text();check(f'实验 4-{i} 参数变化',old!=new)
  lab.get_by_role('button',name='恢复默认参数').click();check(f'实验 4-{i} 参数重置',out.inner_text()==old)
 # Content policy and risk branches
 page.locator('#lab-3-policy').uncheck();check('GEO 合规硬约束', '禁止发布' in page.locator('#lab-3 .lab-results').inner_text());page.locator('#lab-3').get_by_role('button',name='恢复默认参数').click()
 page.locator('#lab-3-evidence').check();check('GEO 事实核查分支','针对性修改' in page.locator('#lab-3 .lab-results').inner_text());page.locator('#lab-3').get_by_role('button',name='恢复默认参数').click()
 page.locator('#scene-filter').select_option('GEO');check('按行业筛选',page.locator('#scene-body tr').count()==5)
 page.locator('#scene-search').fill('事实');check('关键词与行业联合筛选',page.locator('#scene-body tr').count()==1 and '事实支持判断' in page.locator('#scene-body').inner_text())
 with page.expect_download() as d:page.locator('#scene-export').click()
 contents=d.value.path().read_text(encoding='utf-8-sig');check('CSV 导出当前筛选结果',len(contents.splitlines())==2 and '事实支持判断' in contents)
 page.locator('#scene-search').fill('不存在的场景');check('空搜索结果','未找到匹配场景' in page.locator('#scene-body').inner_text())
 page.locator('#scene-search').fill('');page.locator('#scene-filter').select_option('all')
 page.locator('#quiz-items details summary').first.click();check('自测答案展开',page.locator('#quiz-items details').first.get_attribute('open') is not None)
 page.locator('#q0').check();check('自测进度更新','1 / 15'==page.locator('#quiz-counter').inner_text())
 # about:blank origin blocks localStorage; verify reset and gracefully handled fallback.
 page.locator('#quiz-reset').click();check('自测进度重置','0 / 15'==page.locator('#quiz-counter').inner_text())
 page.locator('figure .diagram-link').first.click();check('SVG 图示放大',page.locator('dialog').evaluate('d=>d.open'));page.locator('#close-diagram').click()
 check('桌面布局无横向溢出',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
 page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.wait_for_timeout(500);page.screenshot(path=str(ROOT/'assets'/'preview-desktop.png'))
 page.locator('#lab-5').scroll_into_view_if_needed();page.wait_for_timeout(400);page.locator('#lab-5').screenshot(path=str(ROOT/'assets'/'preview-roi.png'))
 page.set_viewport_size({'width':390,'height':844});page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.wait_for_timeout(600);check('移动端布局无横向溢出',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),page.evaluate('document.documentElement.scrollWidth'))
 page.locator('#nav-toggle').click();check('移动端目录展开',page.locator('body').evaluate("e=>e.classList.contains('nav-open')"));page.locator('#toc a[href="#s4-6"]').click();check('移动端目录点击关闭',not page.locator('body').evaluate("e=>e.classList.contains('nav-open')"));page.evaluate("window.scrollTo({top:0,behavior:'instant'})");page.wait_for_timeout(500);page.screenshot(path=str(ROOT/'assets'/'preview-mobile.png'))
 check('JS 无未捕获异常',not errors,errors);check('离线加载无外部网络请求',not any(r.startswith(('http:','https:')) and not r.startswith(origin) for r in requests))
 # SVG glyph layout: bounding box check at source resolution
 overflow=[]
 for f in sorted((ROOT/'assets').glob('figure-*.svg')):
  page.set_content(f.read_text());violations=page.evaluate('''()=>{const svg=document.querySelector('svg'),v=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].filter(t=>{const b=t.getBBox();return b.x<0||b.x+b.width>v.width||b.y<0||b.y+b.height>v.height}).map(t=>t.textContent)}''')
  if violations:overflow.append([f.name,violations])
 check('SVG 文字未超出画布',not overflow,overflow)
 browser.close()
(ROOT/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('PASS',len(report['checks']),'checks')
