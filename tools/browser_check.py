"""Optional Playwright test. Inlines the exact local HTML, CSS and JS to avoid browser URL policies."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]/'src'
html=(root/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','').replace('<script src="calc.js" defer></script>','')
with sync_playwright() as p:
    chromium=shutil.which('chromium') or shutil.which('chromium-browser')
    browser=p.chromium.launch(executable_path=chromium,headless=True,args=['--disable-dev-shm-usage'])
    page=browser.new_page(viewport={'width':1000,'height':900});errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(html)
    page.add_style_tag(content=(root/'style.css').read_text())
    page.add_script_tag(content=(root/'calc.js').read_text())
    for a,op,b,result in [('1/3','+','1/6','1/2'),('144','sqrt','0','12'),('10','comb','3','120'),('2','pow','-3','0.125'),('1','/','0','Деление на ноль')]:
        page.locator('[name=a]').fill(a);page.locator('[name=op]').select_option(op);page.locator('[name=b]').fill(b);page.locator('form > button').click();actual=page.locator('output').inner_text();assert actual==result,(op,actual,result)
    page.locator('#iterations').fill('100000');page.locator('#bench').click();page.wait_for_function("document.querySelector('#bench-result').textContent.includes('контрольная сумма')");assert not errors,errors
    assert page.locator('#history li').count()==4
    assert page.locator('#copy').is_disabled()
    page.locator('#language').click();assert page.locator('html').get_attribute('lang')=='en';assert page.locator('output').inner_text()=='Division by zero';assert 'checksum' in page.locator('#bench-result').inner_text()
    page.locator('#clear').click();assert page.locator('#history li').count()==0
    page.locator('[name=a]').fill('123456789012345678901234567890');page.locator('[name=op]').select_option('*');page.locator('[name=b]').fill('2');page.locator('form > button').click();assert page.locator('output').inner_text()=='246913578024691357802469135780'
    page.locator('#language').click();assert page.locator('html').get_attribute('lang')=='ru'
    for width in (320,390,768,1280):
        page.set_viewport_size({'width':width,'height':900});assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
    assert not errors,errors
    print('PASS: 6 UI calculations, benchmark, history, locale switch, four viewport widths, no JS page errors.')
    browser.close()
