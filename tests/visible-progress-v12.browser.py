"""Actual Live 1.21 + V1.2 editor UI test with silent generated video and intercepted network."""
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
    def route(r):
      if r.request.url.startswith(SITE):
        name=r.request.url[len(SITE):].split('?')[0]
        if name in ('','index.html'):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'index.html').read_text())
        if name=='release.json':return r.fulfill(status=200,content_type='application/json',body=(ROOT/'release.json').read_text())
      return r.abort()
    ctx.route('**/*',route);page=ctx.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('dialog',lambda a:a.accept())
    page.goto(SITE,wait_until='domcontentloaded')
    page.wait_for_selector('#pfVP12Quick',state='attached')
    assert page.locator('#pfVP12MarkerAdd').is_disabled()
    page.evaluate("window.pfFoundation.go('edit')")
    page.locator('#file').set_input_files(files)
    page.wait_for_function('media.length===2&&!busy&&!sourceImport',timeout=30000)
    page.evaluate("()=>{for(const a of media){if(!segments.some(c=>c.assetId===a.id))addAsset(a.id)};document.querySelector('.pf211-mobile-nav [data-tab=edit]').click()}")
    page.wait_for_function('segments.length===2&&!busy')
    page.locator('#pf16TimelineExtra > summary').click()
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(1)}")
    page.locator('#pfVP12Quick summary').click()
    page.wait_for_function("!document.getElementById('pfVP12TrimStart').disabled&&!document.getElementById('pfVP12TrimEnd').disabled")
    assert 'Orange Show' in page.locator('#pfVP12Context').text_content()
    assert page.locator('#pfVP12SourceUsed').evaluate("e=>parseFloat(e.style.width)>99")
    assert page.locator('#pfVP12SourceHead').is_visible()
    assert page.locator('#pfVP12TrimStart').evaluate("e=>e.getBoundingClientRect().height>=44")
    before=page.evaluate('JSON.stringify(segments)')
    initial_total=page.evaluate('totalDuration()')
    second=page.evaluate('JSON.stringify(segments[1])')
    # Planning target is independent of all project settings/clips.
    setting=page.evaluate("document.getElementById('length').value")
    page.locator('#pfVP12GoalTarget').fill('4')
    assert 'über Ziel' in page.locator('#pfVP12GoalText').text_content()
    page.locator('#pfVP12GoalTarget').fill('6')
    assert 'bis Ziel' in page.locator('#pfVP12GoalText').text_content()
    assert page.evaluate("document.getElementById('length').value")==setting
    assert page.evaluate('JSON.stringify(segments)')==before
    print('PASS selected V1 context, original range/playhead, mobile targets and independent length planner')
    # Inline marker uses existing marker creation/history and remains visible in V1.1 marker list.
    page.locator('#pfVP12MarkerName').fill('Fire Highlight')
    page.locator('#pfVP12MarkerAdd').click()
    page.wait_for_function("reelMarkers.some(m=>m.name==='Fire Highlight'&&Math.abs(m.time-1)<.01)")
    assert 'Fire Highlight' in page.locator('#pfVP12MarkerStatus').text_content()
    assert page.locator('#pfVP12MarkerName').input_value()==''
    page.wait_for_function("[...document.getElementById('pfVPMarkerPick').options].some(o=>o.textContent.includes('Fire Highlight'))")
    print('PASS named marker added at actual playhead, synchronized with timeline overview')
    # Direct trim action opens existing precision dialog preconfigured; cancel is edit-free.
    dialog=page.locator('#pf230Dialog')
    page.locator('#pfVP12TrimStart').click()
    page.wait_for_selector('#pf230Dialog[open]')
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='trimStart'
    assert dialog.get_by_role('button',name='Anwenden').is_enabled()
    dialog.get_by_role('button',name='Abbrechen').click()
    assert page.evaluate('JSON.stringify(segments)')==before
    page.locator('#pfVP12TrimStart').click()
    dialog.get_by_role('button',name='Anwenden').click()
    page.wait_for_function('Math.abs(segments[0].start-1)<.01&&!busy')
    assert page.evaluate('JSON.stringify(segments[1])')==second
    assert abs(page.evaluate('totalDuration()')-(initial_total-1))<.02
    assert page.locator('#pfVP12SourceUsed').evaluate('e=>parseFloat(e.style.left)>30')
    # Undo using genuine original undo path, not mutation.
    page.evaluate("document.getElementById('undo').click()")
    page.wait_for_function("Math.abs(segments[0].start)<.01&&!restoring&&!busy")
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(1)}")
    page.wait_for_function("!document.getElementById('pfVP12TrimEnd').disabled")
    page.locator('#pfVP12TrimEnd').click()
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='trimEnd'
    dialog.get_by_role('button',name='Anwenden').click()
    page.wait_for_function('Math.abs(segments[0].end-1)<.01&&!busy')
    assert page.evaluate('JSON.stringify(segments[1])')==second
    page.evaluate("document.getElementById('undo').click()")
    page.wait_for_function("Math.abs(segments[0].end-3)<.03&&!restoring&&!busy")
    print('PASS actual start/end trims, exact source geometry, cancellation, undo and unchanged neighboring clip')
    # Tempo uses same existing atomic precision plan and confirmation.
    page.evaluate("pf2241Select('main-clip:'+segments[0].id)")
    page.locator('#pfVP12Speed0').click()
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='rate'
    assert dialog.get_by_label('Clip-Tempo (0,25–4×)').input_value()=='0.5'
    dialog.get_by_role('button',name='Anwenden').click()
    page.wait_for_function('segments[0].rate===.5&&!busy')
    assert abs(page.evaluate('totalDuration()')-(initial_total+3))<.06
    assert page.evaluate('JSON.stringify(segments[1])')==second
    page.evaluate("document.getElementById('undo').click()")
    page.wait_for_function('segments[0].rate===1&&!restoring&&!busy')
    page.evaluate("pf2241Select('main-clip:'+segments[0].id)")
    page.locator('#pfVP12Split').click()
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='split'
    assert dialog.get_by_label('Anzahl Abschnitte').input_value()=='2'
    dialog.get_by_role('button',name='Anwenden').click()
    page.wait_for_function('segments.length===3&&!busy')
    assert abs(page.evaluate('totalDuration()')-initial_total)<.02
    assert page.evaluate('JSON.stringify(segments[2])')==second
    page.evaluate("document.getElementById('undo').click()")
    page.wait_for_function('segments.length===2&&!restoring&&!busy')
    page.evaluate("pf2241Select('main-clip:'+segments[0].id)")
    page.locator('#pfVP12Range').click()
    assert dialog.get_by_label('Bearbeitungsart').input_value()=='range'
    dialog.get_by_role('button',name='Abbrechen').click()
    # Guards at clip edge and wrong track.
    page.evaluate("async()=>{await navigatePrecisely(0)}")
    page.wait_for_function("document.getElementById('pfVP12TrimStart').disabled&&document.getElementById('pfVP12TrimEnd').disabled")
    page.evaluate("pf2241Select('audio-original:'+segments[0].id)")
    page.wait_for_function("document.getElementById('pfVP12QuickBody').hidden")
    assert page.evaluate("window.pfVP12PrecisionOpen('rate',2)") is False
    assert not dialog.is_visible()
    print('PASS actual tempo preset and equal subdivision, undo, range shortcut, edge and A1 selection guards')
    page.evaluate("async()=>{pf2241Select('main-clip:'+segments[0].id);await navigatePrecisely(1)}")
    page.wait_for_function("!document.getElementById('pfVP12QuickBody').hidden")
    if os.getenv('VP_SCREENSHOTS'):
      page.locator('#pfVP12Quick').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/'v12-mobile-preview.png'))
    page.set_viewport_size({'width':844,'height':390})
    page.wait_for_timeout(400)
    assert page.locator('#pfVP12Quick').evaluate('e=>e.getBoundingClientRect().right<=innerWidth+1')
    page.set_viewport_size({'width':1440,'height':900})
    page.wait_for_timeout(400)
    if os.getenv('VP_SCREENSHOTS'):
      page.locator('#pfVP12Quick').scroll_into_view_if_needed();page.screenshot(path=str(ROOT.parent/'v12-desktop-preview.png'))
      page.locator('#pfVP12TrimStart').click();page.screenshot(path=str(ROOT.parent/'v12-confirm-preview.png'));dialog.get_by_role('button',name='Abbrechen').click()
    assert not errors,errors
    print('PASS portrait, landscape and desktop layouts; no uncaught browser errors')
    browser.close()
if __name__=='__main__':run()
