const {chromium}=require('playwright-core');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const origin='https://hadhr.pages.dev';
const testPage=Number(process.env.TEST_PAGE||5);
const root=path.resolve(__dirname,'..');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'/usr/bin/chromium',args:['--no-sandbox','--ignore-certificate-errors','--mute-audio']});
  try{
    for(const width of [900,390]){
      const page=await browser.newPage({viewport:{width,height:850},serviceWorkers:'block'});
      const errors=[];page.on('pageerror',e=>errors.push(e.message));
      page.on('console',m=>{if(m.text().includes('DigitalKhatt')||m.text().includes('Madina'))console.log('console',m.type(),m.text().slice(0,320))});
      const vendorRequests=[];
      // Optional deterministic offline browser test: actual source XML downloaded
      // from the reader's canonical QUSX URLs and local generated timing shards.
      if(process.env.QUSX_TEST_FIXTURE){
        await page.route('**/*',async r=>{
          const u=new URL(r.request().url());
          const name=u.pathname.split('/').pop();
          let target=null;
          if(u.origin===origin)target=path.join(root,u.pathname.slice(1));
          else if(u.origin==='https://verses.quran.foundation'&&/^p\d+\.woff2$/.test(name))target=path.join(process.env.QUSX_TEST_FIXTURE,name);
          else if(u.origin==='https://raw.githubusercontent.com'&&/^\d{3}\.qusx\.xml$/.test(name))target=path.join(process.env.QUSX_TEST_FIXTURE,name);
          if(target&&fs.existsSync(target)&&fs.statSync(target).isFile()){
            const ext=path.extname(target);
            return r.fulfill({body:fs.readFileSync(target),headers:{'access-control-allow-origin':'*'},contentType:({'.xml':'application/xml','.json':'application/json','.js':'text/javascript','.woff2':'font/woff2','.wasm':'application/wasm'})[ext]||'application/octet-stream'});
          }
          return r.abort();
        });
      }
      await page.route(u=>u.origin===origin&&/^\/p\d+$/.test(u.pathname),r=>r.fulfill({body:fs.readFileSync(path.join(root,'index.html')),contentType:'text/html; charset=utf-8'}));
      await page.route(u=>u.origin===origin&&u.pathname.startsWith('/vendor/digitalkhatt/'),r=>{
        const u=new URL(r.request().url());vendorRequests.push(u.pathname);
        const target=path.join(root,u.pathname.slice(1)); assert.ok(target.startsWith(path.join(root,'vendor/digitalkhatt/')));
        const ext=path.extname(target);return r.fulfill({body:fs.readFileSync(target),contentType:({'.js':'text/javascript','.json':'application/json','.wasm':'application/wasm','.data':'application/octet-stream'})[ext]||'text/plain'});
      });
      await page.goto(origin+'/p'+testPage+'?pack=local_alhadr',{waitUntil:'domcontentloaded'});
      const visible=page.locator('.mushaf-page.is-visible[data-page-num="'+testPage+'"]');
      await visible.waitFor({timeout:35000}).catch(async e=>{console.error('reader status',await page.locator('body').innerText().then(x=>x.slice(0,700)),errors,await page.locator('.mushaf-page').count(),page.url());throw e});
      await visible.locator('.mushaf-text .word[data-word]').first().waitFor({timeout:35000});
      assert.equal(vendorRequests.length,0,'lazy load violated');
      const geom=()=>visible.evaluate(p=>({viewport:innerWidth,doc:document.documentElement.scrollWidth,body:document.body.scrollWidth,page:p.getBoundingClientRect().toJSON(),panel:p.querySelector('.digital-khatt-preview').getBoundingClientRect().toJSON()}));
      const initial=await geom();console.log('initial geometry',JSON.stringify(initial));
      const before=await visible.locator('.mushaf-text .word[data-word]').evaluateAll(els=>els.map(e=>[e.dataset.surah,e.dataset.ayah,e.dataset.word,e.textContent]));
      const preview=visible.locator('.digital-khatt-preview');
      await preview.locator('summary').click();
      await page.waitForFunction(()=>{const p=document.querySelector('.mushaf-page.is-visible .digital-khatt-preview');return p?.dataset.ready==='true'||p?.querySelector('[role=status]')?.textContent.includes('unavailable')},{timeout:45000});
      const result=await preview.evaluate(p=>({ready:p.dataset.ready,status:p.querySelector('[role=status]').textContent,width:p.clientWidth,scrollWidth:p.scrollWidth,rows:[...p.querySelectorAll('dk-text')].map(e=>({text:e.textContent,layout:e.layout,canvas:!!e.shadowRoot?.querySelector('canvas')}))}));
      console.log('width',width,'words',before.length,'ready',result.ready,'status',result.status,'rows',result.rows.length,'vendor requests',vendorRequests.length,'errors',JSON.stringify(errors));
      const opened=await geom(); console.log('opened geometry',JSON.stringify(opened));
      assert.ok(opened.doc<=width+2&&opened.panel.left>=-2&&opened.panel.right<=width+2,'reader overflow');
      assert.equal(result.ready,'true',JSON.stringify(result).slice(0,1000));
      assert.ok(result.rows.length>0&&result.rows.every(x=>x.canvas&&x.layout?.lines?.length),'missing rendered canvas');
      assert.ok(result.scrollWidth<=result.width+2,'preview overflow');
      const after=await visible.locator('.mushaf-text .word[data-word]').evaluateAll(els=>els.map(e=>[e.dataset.surah,e.dataset.ayah,e.dataset.word,e.textContent]));
      assert.deepEqual(after,before,'original word spans changed');
      await page.screenshot({path:'/tmp/hadhr-dk-'+testPage+'-'+width+'.png'});
      await preview.locator('summary').click();
      await page.waitForFunction(()=>document.querySelector('.mushaf-page.is-visible .digital-khatt-preview')?.querySelectorAll('dk-text').length===0);
      assert.deepEqual(await visible.locator('.mushaf-text .word[data-word]').evaluateAll(els=>els.map(e=>[e.dataset.surah,e.dataset.ayah,e.dataset.word,e.textContent])),before);
      assert.equal(new URL(page.url()).pathname,'/p'+testPage);
      await page.close();
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
