"""Actual responsive Chromium checks; no network or production changes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    for width,height in [(1440,900),(393,852)]:
      ctx=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500)
      def route(r):
        if r.request.url.startswith(SITE):
          name=r.request.url[len(SITE):].split('?')[0]
          if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
          if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
        return r.abort()
      ctx.route('**/*',route)
      page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(SITE,wait_until='domcontentloaded')
      page.evaluate("window.pfFoundation.go('edit')")
      p=page.locator('#pfNavigationFocus');c=page.locator('#fFocus');nav=page.locator('#fNav')
      p.wait_for();assert nav.is_visible();assert p.get_attribute('aria-pressed')=='false'
      original=page.evaluate("Object.fromEntries(['.workspace>.library','.workspace>.editor','.timelineDock','#fStage','#export','#pf19WorkflowToggle'].map(s=>[s,!!document.querySelector(s)?.getClientRects().length]))")
      before=page.locator('body').evaluate("e=>getComputedStyle(e).paddingLeft")
      p.click();assert nav.is_hidden();assert p.is_visible();assert c.is_visible();assert p.get_attribute('aria-pressed')=='true';assert page.locator('body').evaluate("e=>getComputedStyle(e).paddingLeft")=='0px'
      assert page.locator('body').evaluate("e=>!e.classList.contains('fFocus')")
      after=page.evaluate("Object.fromEntries(['.workspace>.library','.workspace>.editor','.timelineDock','#fStage','#export','#pf19WorkflowToggle'].map(s=>[s,!!document.querySelector(s)?.getClientRects().length]))")
      assert after==original,(width,original,after);assert after['.timelineDock'] and after['#fStage'] and after['#export']
      with page.expect_file_chooser(timeout=5000) as pending:page.locator('#pfCleanImport').click()
      assert pending.value.element.get_attribute('type')=='file'
      p.click();assert nav.is_visible();assert page.locator('body').evaluate("e=>getComputedStyle(e).paddingLeft")==before
      # Legacy cinema mode is separately switchable, reversible, reachable even with hidden navigation.
      c.click();assert c.get_attribute('aria-pressed')=='true';assert nav.is_hidden();assert page.locator('.workspace>.editor').is_hidden();assert p.get_attribute('aria-pressed')=='false'
      c.click();assert nav.is_visible();assert c.get_attribute('aria-pressed')=='false'
      p.click();c.click();c.click();assert nav.is_hidden() and p.get_attribute('aria-pressed')=='true'
      page.keyboard.press('Escape');assert nav.is_visible() and p.get_attribute('aria-pressed')=='false'
      p.click();page.evaluate("window.pfFoundation.go('cloud')");nav.wait_for(state='visible');assert p.is_hidden()
      page.evaluate("window.pfFoundation.go('edit')");p.wait_for();assert p.get_attribute('aria-pressed')=='false'
      # Collapsed rail preference survives focus/unfocus.
      page.locator('#fCollapse').click();assert page.locator('body').evaluate("e=>e.classList.contains('fCollapsed')")
      p.click();assert nav.is_hidden();p.click();assert nav.is_visible();assert page.locator('body').evaluate("e=>e.classList.contains('fCollapsed')")
      assert not errors,errors
      print(f'PASS {width}x{height}: nav-only focus, timeline and editing preservation, accessible cinema, Escape, route reset and collapsed rail restoration')
      ctx.close()
    browser.close()
if __name__=='__main__':run()
