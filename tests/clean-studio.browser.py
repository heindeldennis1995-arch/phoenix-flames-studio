"""Actual responsive Chromium UI; no external service requests."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    for width,height in [(1440,900),(393,852)]:
      context=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
      def route(r):
        if r.request.url.startswith(SITE):
          name=r.request.url[len(SITE):].split('?')[0]
          if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
          if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
        return r.abort()
      context.route('**/*',route)
      page=context.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(SITE,wait_until='domcontentloaded')
      page.wait_for_function("!!document.getElementById('pfCleanProjectDialog')")
      page.evaluate("window.pfFoundation.go('edit')")
      page.wait_for_function("document.body.classList.contains('pfCleanEdit')")
      assert page.locator('#pfPageIntro').is_hidden()
      assert page.locator('#pfCleanProjectDialog').is_hidden()
      assert page.locator('#pf250Export').is_hidden()
      assert page.locator('#export').is_visible()
      assert page.locator('#fStage').is_visible()
      assert page.locator('#fStage').evaluate('e=>e.getBoundingClientRect().top') < (400 if width>500 else 510)
      assert page.locator('#pfCleanManage').is_visible()
      assert page.locator('#pfCleanImport').is_visible()
      with page.expect_file_chooser(timeout=5000) as pending:
        page.locator('#pfCleanImport').click()
      assert pending.value.element.get_attribute('type')=='file'
      page.locator('#pfCleanManage').click()
      assert page.locator('#pfCleanProjectDialog').is_visible()
      for section,target in [('pfCleanProjectActions','#fActions'),('pfCleanStorage','#pf212Cache'),('pfCleanLayout','#pf242Profile'),('pfCleanAuto','#pf256AutoRow'),('pfCleanFeedback','.pf1844-dock')]:
        page.locator('#'+section+' > summary').click()
        assert page.locator('#'+section+' '+target).is_visible(),(width,section,target)
        page.locator('#'+section+' > summary').click()
      page.locator('#pfCleanProjectDialog').get_by_role('button',name='Schließen',exact=True).click()
      assert page.locator('#pfCleanProjectDialog').is_hidden()
      assert page.locator('#pfCleanMonitorMore').evaluate('e=>!e.open')
      page.locator('#pfCleanMonitorMore > summary').click()
      assert page.locator('#fZoom11').is_visible()
      g=page.locator('#fGuides11'); before=g.get_attribute('aria-pressed');g.click()
      assert g.get_attribute('aria-pressed')!=before
      g.click()
      page.locator('#pfCleanMonitorMore > summary').click()
      # Moving a shared widget must not remove it from non-editing views.
      page.evaluate("window.pfFoundation.go('cloud')")
      page.wait_for_function("!document.body.classList.contains('pfCleanEdit')")
      assert page.locator('#pfCleanProjectDialog #pf212Cache').count()==0
      assert page.locator('#pf212Cache').count()==1
      assert page.locator('#pfCleanProjectDialog .pf1844-dock').count()==0
      page.evaluate("window.pfFoundation.go('edit')")
      page.wait_for_function("document.body.classList.contains('pfCleanEdit')")
      assert page.locator('#pfCleanProjectDialog #pf212Cache').count()==1
      assert page.locator('#pfCleanProjectDialog .pf1844-dock').count()==1
      assert page.locator('#pfCleanProjectDialog').is_hidden()
      assert not errors,errors
      print(f'PASS {width}x{height}: compact layout, actual import chooser, original controls, guides and navigation restoration')
      context.close()
    browser.close()
if __name__=='__main__':run()
