const {chromium}=require('playwright-core');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const origin=process.env.HADHR_ORIGIN||'https://hadhr.pages.dev';
const live=process.argv.includes('--live');
const wait=(p,expr,arg)=>p.waitForFunction(expr,arg,{timeout:18000});
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||(process.platform==='win32'?'C:/Program Files/Google/Chrome/Application/chrome.exe':undefined),args:['--ignore-certificate-errors','--autoplay-policy=no-user-gesture-required','--mute-audio']});
 try{
 for(const pack of ['local_alhadr','local_para']){
  const p=await browser.newPage({viewport:{width:648,height:600},serviceWorkers:'block'});
  const errors=[]; p.on('pageerror',e=>errors.push(e.message));
  await p.addInitScript(()=>{
   const nativeScrollBy=window.scrollBy.bind(window);
   window.playbackScrolls=0;
   window.scrollBy=(...args)=>{window.playbackScrolls++;return nativeScrollBy(...args);};
  });
  if(!live)await p.route(u=>u.origin===origin&&/^\/p\d+$/.test(u.pathname),r=>r.fulfill({body:fs.readFileSync(path.join(__dirname,'../index.html')),contentType:'text/html; charset=utf-8'}));
  await p.goto(origin+'/p5?pack='+pack,{waitUntil:'domcontentloaded'});
  await wait(p,()=>!readerLoading&&!pendingAudioSeek&&document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='5'&&LOCAL_PACK_DIR===new URLSearchParams(location.search).get('pack'));
  assert.equal(await p.evaluate(()=>currentLayout),'madani-v2');
  await p.locator('#juzFollowToggle').click();
  await p.locator('#playBtn').click();
  await wait(p,()=>!audio.paused&&!!document.querySelector('.mushaf-page.is-visible .word.active-word'));
  const before=await p.evaluate(()=>({time:audio.currentTime,src:audio.currentSrc}));
  await p.locator('#pageNext').click();
  await wait(p,()=>document.querySelector('.mushaf-page.is-visible')?.dataset.pageNum==='6'&&location.pathname==='/p6');
  await p.evaluate(()=>{window.scrollTo({top:150,behavior:'instant'});window.playbackScrolls=0;});
  await p.waitForTimeout(850);
  const shifted=await p.evaluate(()=>({time:audio.currentTime,src:audio.currentSrc,paused:audio.paused,
    offPage:document.querySelectorAll('.mushaf-page:not(.is-visible) .word.active-word').length,
    visible:document.querySelectorAll('.mushaf-page.is-visible .word.active-word').length, scrolls:window.playbackScrolls}));
  assert.equal(shifted.paused,false,pack+' page shift paused audio');
  assert.equal(shifted.src,before.src);
  assert.ok(shifted.time>before.time&&shifted.time-before.time<4,pack+' page shift sought unexpectedly');
  assert.equal(shifted.visible,0,pack+' lit a wrong word on the new page');
  assert.equal(shifted.offPage,0,pack+' stale hidden-page word remained active');
  assert.equal(shifted.scrolls,0,pack+' hidden playback scrolled the displayed page');

  const sample=await p.evaluate(()=>{
   const page=document.querySelector('.mushaf-page.is-visible');
   for(const el of page.querySelectorAll('.word[data-ayah][data-word]')){
    const v=VERSES.find(x=>x.surah===+el.dataset.surah&&x.ayah===+el.dataset.ayah);
    const w=v?.words?.find(([i,start,end])=>i===+el.dataset.word&&end-start>260);
    if(v?.alignmentVerified&&w&&v.audio===currentAudioKey){
     audio.currentTime=(v.source_offset_ms+w[1]+50)/1000;
     return {s:v.surah,a:v.ayah,w:w[0]};
    }
   }
  });
  assert.ok(sample,pack+' no genuinely timed sample on p6');
  await wait(p,({s,a,w})=>!audio.paused&&!!document.querySelector('.mushaf-page.is-visible .word.active-word[data-surah="'+s+'"][data-ayah="'+a+'"][data-word="'+w+'"]'),sample);
  assert.equal(new URL(p.url()).pathname,'/p6');
  await p.locator('#pagePrev').click();
  await wait(p,()=>location.pathname==='/p5'&&!audio.paused);
  assert.equal(await p.locator('.mushaf-page.is-visible .word.active-word').count(),0);
  await p.locator('#pageNext').click();
  await wait(p,()=>location.pathname==='/p6'&&!audio.paused&&!!document.querySelector('.mushaf-page.is-visible .word.active-word'));

  const sparse=await p.evaluate(()=>{
   const v=VERSES[readerVisualIdx];if(!v)return null;
   const old=v.alignmentVerified;v.alignmentVerified=false;
   updateHighlight();
   const result={word:document.querySelectorAll('.mushaf-page.is-visible .word.active-word').length,
     ayah:document.querySelectorAll('.mushaf-page.is-visible .word.active-ayah').length,
     hidden:document.querySelectorAll('.mushaf-page:not(.is-visible) .word.active-ayah').length};
   v.alignmentVerified=old;updateHighlight();return result;
  });
  assert.ok(sparse&&sparse.word===0&&sparse.ayah>0&&sparse.hidden===0,pack+' unsafe missing-timing fallback '+JSON.stringify(sparse));
  assert.deepEqual(errors,[]);
  console.log(pack+': PASS /p5 ⇄ /p6, uninterrupted audio, no hidden-page scroll/glow, timed word + ayah-only fallback');
  await p.close();
 }
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
