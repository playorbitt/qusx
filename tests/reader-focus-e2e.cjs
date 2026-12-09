const {chromium}=require('playwright-core');
const fs=require('node:fs'),a=require('node:assert/strict'),path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':undefined),args:['--ignore-certificate-errors']});
 const live=process.argv.includes('--live'),url='https://hadhr.pages.dev';
 try {
 for(const width of (process.argv.includes('--pane')?[648,320]:[1440,648,430,390,320])){
  console.log("Checking "+width+"px");
  const p=await browser.newPage({viewport:{width,height:width===648?600:844},deviceScaleFactor:1,hasTouch:width<500,serviceWorkers:'block'});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  if(!live)await p.route(/^https:\/\/hadhr\.pages\.dev\/(?:p\d+)?$/,r=>r.fulfill({body:fs.readFileSync(path.join(__dirname,'../index.html')),contentType:'text/html; charset=utf-8'}));
  await p.goto(url+'/p2',{waitUntil:'domcontentloaded'});
  const loc=id=>p.locator('#'+id), press=el=>width<500?el.tap():el.click();
  const page=p.locator('.mushaf-page.is-visible');
  await p.waitForFunction(()=>!readerLoading&&document.querySelector('.mushaf-page[data-page-num="2"].is-visible .mushaf-text'),null,{timeout:25000});
  await p.evaluate(()=>Promise.race([document.fonts.ready,new Promise(r=>setTimeout(r,7000))]));
  if(!live)await p.screenshot({path:path.join(require("node:os").tmpdir(),'Hadhr-Focus-'+width+'.png')});
  const prior=await page.evaluate(e=>[Math.round(e.getBoundingClientRect().left+e.getBoundingClientRect().width/2),e.dataset.pageNum]);
  a.equal(await loc('readerSidebar').isVisible(),false);
  a.equal(await loc('juzProgressCard').isVisible(),false);
  a.equal(await loc('readerNavToggle').innerText(),'Browse');
  await press(loc('readerNavToggle')); a.ok(await p.locator('dialog:modal').isVisible());
  const center=await page.evaluate(e=>[Math.round(e.getBoundingClientRect().left+e.getBoundingClientRect().width/2),e.dataset.pageNum]);
  a.equal(center[1],prior[1]);a.ok(Math.abs(center[0]-prior[0])<=1,"Browse shifted the Mushaf horizontally");
  await press(loc('readerSaved')); a.match(await loc('readerNavList').innerText(),/No saved verses/);
  await press(loc('readerBrowseClose')); a.equal(await loc('readerSidebar').isVisible(),false);
  await press(loc('chromeMoreBtn'));await press(p.locator('#readerProgressTools>summary'));await press(p.locator('#juzProgressOverview>summary'));a.equal(await p.locator('#juzProgressList button').count(),30);await press(loc('chromeMoreBtn'));
  await press(loc('xpMenuBtn'));a.ok(await loc('speedSelect').isVisible());await press(loc('xpMenuBtn'));
  await p.waitForFunction(()=>document.documentElement.scrollWidth<=innerWidth,null,{timeout:8000});
  if(width<=760){
   const [header,pager,browse,settings,dock]=await Promise.all(['#readerHeader','#pageNav','#readerNavToggle','#chromeMoreBtn','.controls'].map(s=>p.locator(s).boundingBox()));
   a.ok(pager.y>=header.y&&pager.y+pager.height<=header.y+header.height+1);
   a.ok(browse.x+browse.width<=pager.x&&pager.x+pager.width<=settings.x,'header buttons overlap');
   a.ok(dock.x===0&&dock.width>=width-18&&Math.abs(dock.y+dock.height-(width===648?600:844))<=1,'player not docked');
   a.equal(await p.locator('.page-float.next').isVisible(),false);
   await press(loc('pageNext'));
   await p.waitForFunction(()=>document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='3',null,{timeout:18000});
   a.equal(new URL(p.url()).pathname,'/p3');
   await press(loc('pagePrev'));
   await p.waitForFunction(()=>document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='2',null,{timeout:18000});
  }
  const layout=await p.locator('.controls').evaluate(e=>({width:document.documentElement.scrollWidth,controls:[...e.querySelectorAll('button,input')].filter(b=>b.offsetWidth&&b.offsetHeight).map(b=>[b.id,b.getBoundingClientRect().left,b.getBoundingClientRect().right])}));
  a.ok(layout.width<=width);
  for (const [id,l,r] of layout.controls) {a.ok(l>=0 && r<=width,id+' overflow at '+width);}
  await press(loc('juzFollowToggle'));a.equal(await loc('juzFollowToggle').getAttribute('aria-pressed'),'true');
  await press(loc('playBtn'));
  await p.waitForFunction(()=>{const a=document.querySelector('#player');return !a.paused&&!!document.querySelector('.mushaf-page.is-visible .word.active-word');},null,{timeout:20000});
  a.equal(new URL(p.url()).pathname,'/p2');
  await press(loc('juzFollowToggle'));a.equal(await loc('juzFollowToggle').getAttribute('aria-pressed'),'false');
  await press(loc('playBtn'));
  await press(loc('readerNavToggle'));await press(loc('readerJuz'));await press(p.locator('#readerNavList button').first());
  a.equal(await loc('readerSidebar').isVisible(),false);
  a.equal(await loc('hadhrAlbumTitle').innerText(),'Juz 1');
  const rows=p.locator('#hadhrAlbumTracks button');a.equal(await rows.count(),2);a.match(await rows.last().innerText(),/1[\u2013-]141/);
  await press(rows.last());
  await p.waitForFunction(()=>document.getElementById('hadhrJuzAlbum').hidden&&document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='2'&&!document.getElementById('player').paused,null,{timeout:20000});
  a.deepEqual(errors,[]);
  console.log('PASS '+width+'px: centered Mushaf, Browse, progress, options, Follow highlight and Juz playback');
  await p.close();
 }
 } finally {await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});

