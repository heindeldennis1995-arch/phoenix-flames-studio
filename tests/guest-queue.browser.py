"""Actual responsive Chromium guest UI, intercepted API, synthetic uploads only."""
from pathlib import Path
from urllib.parse import urlparse,parse_qs
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parents[1]
SITE='https://heindeldennis1995-arch.github.io/phoenix-flames-studio/'
def run():
  with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    for width,height in [(1440,900),(393,852)]:
      context=browser.new_context(viewport={'width':width,'height':height},is_mobile=width<500,has_touch=width<500,reduced_motion='reduce')
      parts=[];slots={};blocked=True;errors=[]
      def route(r):
        q=r.request
        if q.url.startswith(SITE):return r.fulfill(status=200,content_type='text/html',body=(ROOT/'abend.html').read_text())
        if '/functions/v1/pf-transfer-dec26?' in q.url:
          params=parse_qs(urlparse(q.url).query);action=params.get('a',[''])[0];head={'access-control-allow-origin':'*','access-control-allow-headers':'*'}
          if q.method=='OPTIONS':return r.fulfill(status=204,headers=head)
          if action=='status':return r.fulfill(status=200,headers=head,json={'event':{'id':'a'*32,'name':'Testabend','end':'2030-01-03T11:10:00Z'},'left':10,'remaining':150000000})
          if action=='part':
            key=params['key'][0];i=int(params['i'][0]);parts.append((key,i))
            if key not in slots:slots[key]=len(slots)+1
            if blocked and slots[key]==2 and i==1:return r.fulfill(status=503,headers=head,json={'error':'Abschnitt nicht gespeichert.'})
            return r.fulfill(status=200,headers=head,json={'ok':True,'complete':i==((int(params['size'][0])+4999999)//5000000)-1,'slot':slots[key],'version':'PF-2026-12-26-R1'})
        return r.abort()
      context.route('**/*',route);page=context.new_page();page.on('pageerror',lambda e: errors.append(str(e)))
      page.goto(SITE+'abend.html?v=16#g='+'f'*64,wait_until='domcontentloaded')
      page.locator('#info').get_by_text('Testabend').wait_for()
      assert page.locator('#clip').get_attribute('multiple') is not None
      page.locator('#clip').set_input_files([{'name':'ein.mp4','mimeType':'video/mp4','buffer':b'a'*24},{'name':'zwei.mp4','mimeType':'video/mp4','buffer':b'b'*5000100}])
      assert page.locator('#uploadQueue li').count()==2
      page.locator('#send').click();assert not parts
      page.locator('#ok').check();page.locator('#consent').check();page.locator('#send').click()
      page.get_by_text('Erneut versuchen',exact=True).wait_for(timeout=15000)
      assert page.locator('#uploadQueue li').nth(0).get_by_text('Gespeichert',exact=False).count()==1
      assert page.locator('#uploadQueue li').nth(1).get_by_text('Unterbrochen',exact=False).count()==1
      second=parts[-1][0];prior=len(parts);blocked=False
      page.locator('#send').click();page.locator('#thanks').wait_for()
      assert parts[prior:]==[(second,1)];assert 'CLIP 01' in page.locator('#receipt').inner_text() and 'CLIP 02' in page.locator('#receipt').inner_text()
      assert not errors,errors;print(f'PASS {width}x{height}: multi-selection, consent, per-file progress, interrupted retry and two receipts; no live upload')
      context.close()
    browser.close()
if __name__=='__main__':run()
