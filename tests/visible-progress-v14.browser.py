"""Design V1.4 real editor, silent generated media and isolated network."""
from pathlib import Path
import tempfile, subprocess, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    files=[]
    for name,color,length in [('Orange Show','orange','3'),('Blue Flow','blue','2')]:
      f=Path(tmp)/(name+'.webm')
      subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i',f'color=c={color}:s=240x160:r=24','-t',length,'-c:v','libvpx-vp9','-an','-y',str(f)],check=True)
      files.append(str(f))
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
    offline=os.environ.get('VP_OFFLINE')
    requests=[]
    def route(r):
      if not offline and r.request.url.startswith(SITE):
        name=r.request.url[len(SITE):].split('?')[0]
        if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
        if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
      return r.abort()
    ctx.route('http**',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith(('http:','https:')) else None)
    page.on('dialog',lambda a:a.accept())
    page.goto(Path(offline).resolve().as_uri() if offline else SITE,wait_until='domcontentloaded')
    page.wait_for_selector('#pfVP14Favorites',state='attached')
    page.evaluate("window.pfFoundation.go('edit');document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()")
    page.wait_for_function("document.querySelector('.pf181scroll').nextElementSibling===document.querySelector('.pf181bar')")
    assert page.locator('.pf2239-primary').evaluate("e=>[...e.parentElement.children].filter(n=>n!==e&&n.getClientRects().length).every(n=>n.getBoundingClientRect().top>=e.getBoundingClientRect().top-1)")
    extra=page.locator('#pf16TimelineExtra')
    assert not extra.evaluate('e=>e.open')
    ids=['pfVPTimeline','pfVP14Favorites','pfVP12Quick','pfVP12Goal','pfVP12MarkerEntry','pfVP13History','pfVP13List','pf67audio']
    for id in ids:
      assert page.locator('#'+id).evaluate("e=>e.parentElement.id==='pf16TimelineExtra'")
      assert not page.locator('#'+id).is_visible()
    assert page.locator('.pf181bar button').filter(has_text='J-/L-Cut').count()==0
    extra.locator(':scope>summary').click()
    assert page.locator('#pfVP14Tool-cut').is_disabled()
    page.locator('#pf67audio > summary').click()
    assert page.locator('#pf2264Panel').count()==1
    assert page.locator('#pf2264Panel button').filter(has_text='J-Cut · Ton früher starten').count()==1
    page.locator('#pf67audio > summary').click()
    print('PASS mobile timeline directly adjacent to original tool bar, extra panels grouped, J-/L-Cut shortcut removed and audio tools retained')
    page.locator('#file').set_input_files(files)
    page.wait_for_function('media.length===2&&!busy&&!sourceImport',timeout=30000)
    page.evaluate("()=>{for(const a of media){if(!segments.some(c=>c.assetId===a.id))addAsset(a.id)};document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()}")
    page.wait_for_function('segments.length===2&&!busy')
    if os.getenv('VP_SCREENSHOTS'):
      extra.locator(':scope>summary').click()
      page.locator('.pf181scroll').scroll_into_view_if_needed()
      page.screenshot(path=str(ROOT.parent/'v14-clean-timeline-preview.png'))
      extra.locator(':scope>summary').click()
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(.75)}")
    page.wait_for_function("!document.getElementById('pfVP14Tool-cut').disabled")
    before=page.evaluate('JSON.stringify(segments)')
    initial=page.evaluate('totalDuration()')
    page.locator('#pfVP14Tool-cut').click()
    page.wait_for_function('segments.length===3&&!busy')
    assert abs(page.evaluate('segments[0].end')-.75)<.02
    assert abs(page.evaluate('totalDuration()')-initial)<.02
    page.locator('#pfVP14Tool-undo').click()
    page.wait_for_function('segments.length===2&&!restoring&&!busy')
    assert page.evaluate('JSON.stringify(segments)')==before
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(.6)}")
    page.locator('#pfVP14Tool-start').click()
    dialog=page.locator('#pf230Dialog')
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='trimStart'
    dialog.get_by_role('button',name='Abbrechen').click()
    assert page.evaluate('JSON.stringify(segments)')==before
    page.locator('#pfVP14Tool-marker').click()
    assert page.locator('#pfVP12MarkerName').evaluate('e=>document.activeElement===e')
    page.evaluate("pf2241Select('audio-original:'+segments[0].id)")
    page.wait_for_function("document.getElementById('pfVP14Tool-cut').disabled&&document.getElementById('pfVP14Tool-start').disabled")
    assert page.locator('#pfVP14Tool-marker').is_enabled()
    print('PASS actual favorite split, undo, precision dialog cancel, marker focus and A1 context guards')
    page.locator('#pfVP14Config summary').click()
    page.locator('#pfVP14Choice-next').check()
    assert page.locator('#pfVP14Tools button').count()==6
    assert page.locator('#pfVP14Choice-prev').is_disabled()
    page.locator('#pfVP14Choice-cut').uncheck()
    page.locator('#pfVP14Choice-prev').check()
    assert page.locator('#pfVP14Tool-cut').count()==0
    assert page.locator('#pfVP14Tools button').count()==6
    assert page.evaluate('JSON.stringify(segments)')==before
    assert 'prev' in page.evaluate("JSON.parse(localStorage.getItem('pf-studio-favorite-tools-v1'))")
    for w,h in [(393,852),(844,390),(1440,900)]:
      page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(250)
      assert page.locator('#pfVP14Favorites').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
      assert page.locator('#pf67audio').evaluate("e=>e.parentElement.id==='pf16TimelineExtra'")
      assert page.locator('.pf181bar button').filter(has_text='J-/L-Cut').count()==0
      if w<=850:
        assert page.locator('.pf181scroll').evaluate("e=>e.nextElementSibling.classList.contains('pf181bar')")
        assert page.locator('#pfVP14Tool-prev').evaluate('e=>e.getBoundingClientRect().height>=44')
      if os.getenv('VP_SCREENSHOTS') and w in (393,1440):
        page.locator('#pfVP14Favorites').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/('v14-mobile-preview.png' if w==393 else 'v14-desktop-preview.png')))
    print('PASS favorites maximum, custom selection, no project mutation, portrait/landscape/desktop layout')
    page.reload(wait_until='domcontentloaded')
    page.wait_for_selector('#pfVP14Favorites',state='attached')
    page.evaluate("window.pfFoundation.go('edit')")
    if not extra.evaluate('e=>e.open'): extra.locator(':scope>summary').click()
    assert page.locator('#pfVP14Tool-cut').count()==0
    assert page.locator('#pfVP14Tool-prev').count()==1
    page.locator('#pfVP14Config summary').click()
    page.locator('#pfVP14Reset').click()
    assert page.locator('#pfVP14Tool-cut').count()==1
    assert page.locator('#pfVP14Tools button').count()==5
    assert not errors,errors
    if offline: assert not requests,requests
    print('PASS local device preference survives reload, reset, no browser errors'+('; offline no HTTP requests' if offline else ''))
    browser.close()
if __name__=='__main__':run()
