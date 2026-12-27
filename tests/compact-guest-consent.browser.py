"""Actual guest UI, intercepted transfer API. No real uploads."""
from pathlib import Path
from urllib.parse import urlparse, parse_qs
from playwright.sync_api import sync_playwright
import tempfile, subprocess, os

ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with tempfile.TemporaryDirectory() as tmp:
    video=Path(tmp)/'demo.webm'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-f','lavfi','-i','color=orange:s=160x240:r=24','-t','1','-c:v','libvpx-vp9','-an','-y',str(video)],check=True)
    with sync_playwright() as pw:
      browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
      context=browser.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,reduced_motion='reduce')
      parts=[];errors=[]
      def route(r):
        q=r.request
        if q.url.startswith(SITE):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'abend.html').read_text())
        if '/functions/v1/pf-transfer-dec26?' in q.url:
          params=parse_qs(urlparse(q.url).query);action=params.get('a',[''])[0]
          head={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
          if q.method=='OPTIONS':return r.fulfill(status=204,headers=head)
          if action=='status':return r.fulfill(status=200,headers=head,json={'event':{'id':'a'*32,'name':'Beispielabend','end':'2030-01-03T11:10:00Z'},'left':10,'remaining':150000000})
          if action=='part':
            parts.append(params)
            return r.fulfill(status=200,headers=head,json={'ok':True,'complete':True,'slot':len(parts),'version':'PF-2026-12-26-R1'})
        return r.abort()
      context.route('**/*',route)
      page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(SITE+'abend.html?v=16#g='+'f'*64,wait_until='domcontentloaded')
      page.locator('#info').get_by_text('Beispielabend').wait_for()
      assert page.locator('#guest input[type=checkbox]').count()==2
      p=page.locator('#personal');assert p.get_attribute('aria-pressed')=='false'
      page.locator('#clip').set_input_files(video)
      page.locator('#send').click();assert 'Nutzungsrechte' in page.locator('#msg').inner_text() and not parts
      page.locator('#ok').check()
      page.locator('#send').click();assert 'Verarbeitung' in page.locator('#msg').inner_text() and not parts
      page.locator('#consent').check()
      page.locator('#send').click()
      page.locator('#thanks').wait_for(state='visible')
      assert parts[-1]['personal']==['no'] and all(parts[-1][k]==['yes'] for k in ['rights','license','consent'])
      page.locator('#again').click()
      page.locator('#clip').set_input_files(video)
      p.click();assert p.get_attribute('aria-pressed')=='true'
      p.click();assert p.get_attribute('aria-pressed')=='false'
      p.click()
      page.locator('#ok').check();page.locator('#consent').check()
      page.locator('#send').click()
      page.locator('#thanks').wait_for(state='visible')
      assert parts[-1]['personal']==['yes'] and all(parts[-1][k]==['yes'] for k in ['rights','license','consent'])
      page.locator('#again').click()
      assert not page.locator('#ok').is_checked() and not page.locator('#consent').is_checked() and p.get_attribute('aria-pressed')=='false'
      page.locator('#legalBtn').click();assert page.locator('#rights').get_attribute('open') is not None and page.locator('#policy').get_attribute('open') is not None
      assert not errors,errors
      print('PASS: 2 actual checkboxes, both required; separate optional affirmative toggle; actual request flags preserved; unchecked default; reset; detailed terms accessible; no real uploads.')
      browser.close()
if __name__=='__main__':run()
