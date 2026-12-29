"""Actual editor, generated silent video; all network blocked or intercepted."""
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
    page.wait_for_selector('#pfVP13List',state='attached')
    assert page.locator('#pfVP13Cut').is_disabled()
    page.evaluate("window.pfFoundation.go('edit')")
    page.locator('#file').set_input_files(files)
    page.wait_for_function('media.length===2&&!busy&&!sourceImport',timeout=30000)
    page.evaluate("()=>{for(const a of media){if(!segments.some(c=>c.assetId===a.id))addAsset(a.id)};document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()}")
    page.wait_for_function('segments.length===2&&!busy')
    page.locator('#pf16TimelineExtra > summary').click()
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(1)}")
    page.locator('#pfVP13List summary').click()
    rows=page.locator('#pfVP13Rows button')
    page.wait_for_function("document.querySelectorAll('#pfVP13Rows button').length===2")
    before=page.evaluate('JSON.stringify(segments)')
    initial_total=page.evaluate('totalDuration()')
    assert 'Orange Show' in rows.nth(0).text_content()
    assert 'Blue Flow' in rows.nth(1).text_content()
    page.locator('#pfVP13Sort').select_option('short')
    assert 'Blue Flow' in rows.nth(0).text_content()
    page.locator('#pfVP13Sort').select_option('long')
    assert 'Orange Show' in rows.nth(0).text_content()
    page.locator('#pfVP13Search').fill('blue')
    assert rows.count()==1 and 'Blue Flow' in rows.first.text_content()
    rows.first.click()
    page.wait_for_function("pf2241Target==='main-clip:'+segments[1].id&&Math.abs(playhead-clipOffset(1))<.05")
    assert rows.first.get_attribute('aria-current')=='true'
    page.locator('#pfVP13Search').fill('Clip 1')
    assert rows.count()==1 and 'Orange Show' in rows.first.text_content()
    page.locator('#pfVP13Search').fill('')
    page.locator('#pfVP13Filter').select_option('same')
    assert rows.count()==1 and 'Blue Flow' in rows.first.text_content()
    page.locator('#pfVP13Filter').select_option('short')
    assert rows.count()==0
    page.locator('#pfVP13Filter').select_option('all')
    assert page.evaluate('JSON.stringify(segments)')==before
    print('PASS real searchable clip list, duration sorts, filters, selected-row navigation and unchanged project')
    # Split the V1 clip at a real playhead position, not arbitrary source; exact geometry and history.
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(.75)}")
    page.locator('#pfVP12Quick summary').click()
    page.wait_for_function("!document.getElementById('pfVP13Cut').disabled")
    page.locator('#pfVP13Cut').click()
    page.wait_for_function('segments.length===3&&!busy')
    assert abs(page.evaluate('segments[0].end')-.75)<.02
    assert abs(page.evaluate('segments[1].start')-.75)<.02
    assert abs(page.evaluate('totalDuration()')-initial_total)<.02
    assert page.evaluate('JSON.stringify(segments[2])')==page.evaluate("JSON.stringify(JSON.parse("+repr(before)+")[1])")
    page.locator('#pfVP13Filter').select_option('short')
    assert rows.count()==1 and 'Orange Show' in rows.first.text_content()
    page.locator('#pfVP13Undo').click()
    page.wait_for_function('segments.length===2&&!restoring&&!busy')
    assert page.evaluate('JSON.stringify(segments)')==before
    page.locator('#pfVP13Redo').click()
    page.wait_for_function('segments.length===3&&!restoring&&!busy')
    assert abs(page.evaluate('totalDuration()')-initial_total)<.02
    print('PASS real split, source boundaries, unchanged neighbor and total, short filter, undo and redo')
    # Slip moves original section while preserving timeline length.
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(.3)}")
    page.wait_for_function("!document.getElementById('pfVP13Slip').disabled")
    page.locator('#pfVP13Slip').click()
    dialog=page.locator('#pf230Dialog')
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='slip'
    dialog.get_by_label('Neuer Start im Original (s)').fill('0.2')
    dialog.get_by_role('button',name='Abbrechen').click()
    assert abs(page.evaluate('segments[0].start'))<.01
    page.locator('#pfVP13Slip').click()
    dialog.get_by_label('Neuer Start im Original (s)').fill('0.2')
    dialog.get_by_role('button',name='Anwenden').click()
    page.wait_for_function('!busy&&Math.abs(segments[0].start-.2)<.01')
    assert abs(page.evaluate('segments[0].end')-.95)<.02
    assert abs(page.evaluate('totalDuration()')-initial_total)<.02
    page.evaluate("async()=>{await navigatePrecisely(0)}")
    page.wait_for_function("document.getElementById('pfVP13Cut').disabled")
    page.evaluate("pf2241Select('audio-original:'+segments[0].id)")
    page.wait_for_function("document.getElementById('pfVP13Cut').disabled&&document.getElementById('pfVP13Slip').disabled")
    print('PASS slip confirmation, cancellation, preserved duration and selection/edge guards')
    # Simulated missing source only, then restore; no upload or persistence.
    page.locator('#pfVP13Filter').select_option('missing')
    assert rows.count()==0
    page.evaluate("()=>{window.__testURL=media[1].url;media[1].url='';renderTimeline()}")
    page.wait_for_function("document.querySelectorAll('#pfVP13Rows button').length===1")
    assert 'Original fehlt' in rows.first.text_content()
    rows.first.click()
    page.wait_for_function("pf2241Target==='main-clip:'+segments[2].id")
    assert page.locator('#pfVP13Cut').is_disabled() and page.locator('#pfVP13Slip').is_disabled()
    page.evaluate("()=>{media[1].url=window.__testURL;renderTimeline()}")
    page.locator('#pfVP13Filter').select_option('all')
    page.locator('#pfVP13Sort').select_option('timeline')
    # Synthetic large in-memory timeline, no mutations made by paging.
    page.evaluate("()=>{window.__testClips=segments;segments=Array.from({length:45},(_,i)=>({...window.__testClips[i%3],id:'vp13-test-'+i}));renderTimeline()}")
    page.wait_for_function("document.querySelectorAll('#pfVP13Rows button').length===20")
    page.locator('#pfVP13Next').click()
    assert rows.first.locator('strong').first.text_content()=='21'
    page.locator('#pfVP13Next').click()
    assert rows.count()==5 and page.locator('#pfVP13Next').is_disabled()
    page.locator('#pfVP13Prev').click()
    assert rows.count()==20
    assert page.evaluate('segments.length')==45
    page.evaluate("()=>{segments=window.__testClips;renderTimeline();pf2241Select('main-clip:'+segments[0].id)}")
    print('PASS missing-original handling, bounded 20-row pagination and project unchanged by paging')
    page.locator('#pfVP13Filter').select_option('all')
    page.locator('#pfVP13Sort').select_option('timeline')
    page.wait_for_function("document.querySelectorAll('#pfVP13Rows button').length===3")
    for w,h in [(393,852),(844,390),(1440,900)]:
      page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(200)
      assert page.locator('#pfVP13List').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
      assert page.locator('#pfVP13Search').evaluate('e=>e.getBoundingClientRect().height>='+str(44 if w<=850 else 36))
      if os.getenv('VP_SCREENSHOTS') and w in (393,1440):
        page.locator('#pfVP13List').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/('v13-mobile-preview.png' if w==393 else 'v13-desktop-preview.png')))
    assert not errors,errors
    if offline: assert not requests,requests
    print('PASS mobile portrait/landscape, desktop, no page errors'+('; offline no HTTP requests' if offline else ''))
    browser.close()
if __name__=='__main__':run()
