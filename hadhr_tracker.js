
/* Hadhr local listening tracker. No network, analytics, or content storage. */
const HadhrCoverage = (() => {
  const merge = ranges => {
    const out = [];
    for (const [a,b] of ranges.filter(x => Array.isArray(x) && Number.isFinite(x[0]) && Number.isFinite(x[1]) && x[0]>=0 && x[1]>x[0]).sort((x,y)=>x[0]-y[0])) {
      const last = out.at(-1);
      if (last && a<=last[1]+0.005) last[1]=Math.max(last[1],b);
      else out.push([a,b]);
    }
    return out;
  };
  const covered = (ranges,a,b) => Number.isFinite(a)&&Number.isFinite(b)&&b>a&&
    ranges.some(([start,end])=>start<=a+0.025&&end>=b-0.025);
  return {merge,covered};
})();
(function () {
  const el=id=>document.getElementById(id);
  const card=el('juzProgressCard'), label=el('juzProgressLabel'), action=el('juzProgressContinue');
  const overview=el('juzProgressOverview'), list=el('juzProgressList'), read=el('juzProgressRead');
  const status=el('juzProgressStatus'), follow=el('juzFollowToggle');
  const empty=()=>({version:1,listened:{},read:{},ranges:{},readChanged:{},resume:null});
  let data=empty(), db, ready=false, dirty=false, pending=false, lastSample=-Infinity, goal=null, plan=null;
  let storageKey='state', switching=false, switchQueue=Promise.resolve(), guestSnapshot=null, exclusion=null;
  const key=v=>v.surah+':'+v.ayah;
  const validRef=s=>typeof s==='string'&&/^\d{1,3}:\d{1,3}$/.test(s)&&s.split(':').every(n=>+n>0);
  const safeJuz=x=>Number.isInteger(x)&&x>=1&&x<=30;
  const pack=()=>isLocalReciter() ? LOCAL_PACK_DIR : '';
  const clean=x=>{
    const y=empty();
    if(!x||x.version!==1)return y;
    for(const kind of ['listened','read'])for(const [k,v] of Object.entries(x[kind]||{}))if(validRef(k)&&safeJuz(v))y[kind][k]=v;
    for(const [k,v] of Object.entries(x.ranges||{}).slice(0,200))if(k.length<200&&/^[\w.:%-]+$/.test(k)&&Array.isArray(v))y.ranges[k]=HadhrCoverage.merge(v.slice(0,300));
    for(const [k,t] of Object.entries(x.readChanged||{}))if(validRef(k)&&Number.isFinite(t)&&t>=0)y.readChanged[k]=t;
    if(Number.isSafeInteger(x.cloudGeneration)&&x.cloudGeneration>=1)y.cloudGeneration=x.cloudGeneration;
    const r=x.resume;
    if(r&&safeJuz(r.juz)&&validRef(r.ref)&&Number.isFinite(r.at)&&r.at>=0&&Number.isFinite(r.updated)&&typeof r.pack==='string'&&typeof r.file==='string')y.resume={ref:r.ref,juz:r.juz,at:r.at,updated:r.updated,pack:r.pack,file:r.file};
    return y;
  };
  const combine=(a,b)=>{
    const y={...a,listened:{...a.listened,...b.listened},read:{...a.read},readChanged:{...a.readChanged},ranges:{...a.ranges},resume:(b.resume?.updated||0)>(a.resume?.updated||0)?b.resume:a.resume};
    for(const k of new Set([...Object.keys(b.read),...Object.keys(b.readChanged)])){
      const at=b.readChanged[k]||0;
      if(at<(a.readChanged[k]||0))continue;
      y.readChanged[k]=at;
      if(b.read[k])y.read[k]=b.read[k]; else delete y.read[k];
    }
    for(const [k,v] of Object.entries(b.ranges))y.ranges[k]=HadhrCoverage.merge([...(y.ranges[k]||[]),...v]);
    return y;
  };
  const showStatus=s=>{status.textContent=s;};
  function save(){
    if(!db||!dirty||pending)return;
    dirty=false;pending=true;
    try{
      const target=storageKey, tx=db.transaction('tracker','readwrite'), store=tx.objectStore('tracker'), get=store.get(target);
      get.onsuccess=()=>{const old=clean(get.result); if(old.cloudGeneration===data.cloudGeneration) data=combine(old,data); store.put(data,target);};
      tx.oncomplete=()=>{pending=false;if(dirty)save();};
      tx.onerror=tx.onabort=()=>{pending=false;dirty=true;showStatus('Progress could not be saved on this device.');};
    }catch{pending=false;dirty=true;showStatus('Progress could not be saved on this device.');}
  }
  try{
    const req=indexedDB.open('hadhr-juz-progress',1);
    req.onupgradeneeded=()=>req.result.createObjectStore('tracker');
    req.onsuccess=()=>{db=req.result;const get=db.transaction('tracker').objectStore('tracker').get('state');get.onsuccess=()=>{data=combine(clean(get.result),data);ready=true;render();save();};get.onerror=()=>{ready=true;render();showStatus('Saved progress could not be loaded.');};};
    req.onerror=req.onblocked=()=>{ready=true;render();showStatus('Progress can only be kept for this visit.');};
  }catch{ready=true;showStatus('Progress can only be kept for this visit.');}
  const heard=v=>data.listened[key(v)]!==undefined;
  const marked=v=>data.read[key(v)]!==undefined;
  const done=v=>heard(v)||marked(v);
  function activeJuz(){
    return (browseMode==='juz'&&safeJuz(+currentJuz))?+currentJuz:(goal||data.resume?.juz||+(VERSES[currentVerseIdx]?.localJuz)||1);
  }
  function refreshPlan(){
    if(!LOCAL_MANIFEST||!pack())return;
    if(plan?.manifest===LOCAL_MANIFEST)return;
    const byJuz=Array.from({length:31},()=>[]);
    const seen=new Set();
    const add=a=>{
      const j=+a.juz,k=key(a);
      if(safeJuz(j)&&validRef(k)&&!seen.has(k)){seen.add(k);byJuz[j].push(a);}
    };
    if(LOCAL_MANIFEST.juzRefs){
      for(const [j,refs] of Object.entries(LOCAL_MANIFEST.juzRefs))
        for(const [surah,ayah] of refs)add({juz:+j,surah,ayah});
    }else{
      for(const sn of LOCAL_MANIFEST.surahNumbers||[])
        for(const a of LOCAL_MANIFEST.surahs[String(sn)]?.ayahs||[])add(a);
    }
    for(const a of byJuz)a.sort((a,b)=>a.surah-b.surah||a.ayah-b.ayah);
    plan={manifest:LOCAL_MANIFEST,byJuz};
  }
  function ayahs(j){refreshPlan();return plan?.byJuz[j]||[];}
  const packSupported=()=>['local_alhadr','local_para'].includes(RECITER_CONFIG);
  function render(){
    card.hidden=!packSupported();
    follow.setAttribute('aria-pressed',String(document.body.dataset.view==='follow'));
    if(card.hidden)return;
    const juz=activeJuz(), verses=ayahs(juz), todo=verses.filter(v=>!done(v));
    const resumeIndex=verses.findIndex(x=>key(x)===data.resume?.ref);
    const gaps=verses.slice(0,Math.max(0,resumeIndex)).filter(v=>!done(v));
    const completed=verses.length&&todo.length===0;
    const later=completed?Array.from({length:30-juz},(_,i)=>i+juz+1).find(j=>ayahs(j).some(v=>!done(v))):null;
    const last=verses.at(-1), resume=data.resume?.juz===juz?data.resume:null;
    label.textContent='Juz '+juz+' \u00b7 '+(completed?'Complete':!verses.length?'Listening plan':(verses.length-todo.length)+'/'+verses.length+' ayahs');
    action.textContent=completed?(later?'Next juz':'Replay'): (resume?'Continue':'Start');
    action.disabled=!ready;
    const gap=el('juzProgressGap');
    const atLast=resume&&last&&resume.ref===key(last);
    gap.hidden=!gaps.length&&!(atLast&&todo.length);
    gap.dataset.ref=(!gap.hidden?key(gaps[0]||todo[0]):'');
    read.disabled=!VERSES[currentVerseIdx];
    const v=VERSES[currentVerseIdx];
    read.textContent=v?(marked(v)?'Undo read at ':'Mark read at ')+key(v):'Mark current ayah read';
    if(overview.open){
      el('juzProgressSummary').textContent=verses.filter(heard).length+' listened \u00b7 '+verses.filter(marked).length+' marked read';
      for(const b of list.children){
        const j=+b.dataset.juz,a=ayahs(j),n=a.filter(done).length;
        b.textContent=String(j)+(a.length&&n===a.length?' \u2713':'');
        b.classList.toggle('started',n>0); b.setAttribute('aria-current',j===juz?'true':'false');
        b.setAttribute('aria-label','Juz '+j+(a.length?', '+n+' of '+a.length+' ayahs complete':''));
      }
    }
  }
  function collect(force=false){
    if(switching)return;
    const now=performance.now();
    if(!force&&now-lastSample<950)return;
    lastSample=now;
    if(packSupported()&&!readerLoading&&currentAudioKey&&readerAudioMatches(currentAudioKey)&&audio.played.length){
      const file=readerAudioName(currentAudioKey), activePack=pack(), rk=activePack+':'+file;
      let native=[];
      for(let i=0;i<audio.played.length;i++)native.push([audio.played.start(i),audio.played.end(i)]);
      if(exclusion&&exclusion.src!==(audio.currentSrc||audio.src))exclusion=null;
      if(exclusion)for(const [l,r] of exclusion.ranges)native=native.flatMap(([a,b])=>r<=a||l>=b?[[a,b]]:[[a,Math.min(b,l)],[Math.max(a,r),b]].filter(([x,y])=>y>x));
      const ranges=HadhrCoverage.merge([...(data.ranges[rk]||[]),...native]);
      if(JSON.stringify(data.ranges[rk])!==JSON.stringify(ranges)){data.ranges[rk]=ranges;dirty=true;}
      for(const v of VERSES){
        if(v.audio!==currentAudioKey||!safeJuz(+v.localJuz)||heard(v))continue;
        const start=Number(v.source_offset_ms)/1000,end=start+Number(v.duration_ms)/1000;
        if(HadhrCoverage.covered(ranges,start,end)){data.listened[key(v)]=+v.localJuz;dirty=true;}
      }
      const at=audio.currentTime, v=VERSES[currentVerseIdx];
      if(v?.audio===currentAudioKey&&safeJuz(+v.localJuz)&&!audio.seeking&&!pendingAudioSeek&&
        native.some(([a,b])=>at>=a&&at<=b+0.035)&&
        (data.resume?.file!==file||data.resume?.pack!==activePack||Math.abs((data.resume?.at??-1)-at)>0.025)){
        data.resume={juz:+v.localJuz,ref:key(v),file,pack:activePack,at,updated:Date.now()};dirty=true;
      }
    }
    render();if(force||now-lastSave>4000){lastSave=now;save();}
  }
  let lastSave=0;
  for(const e of ['pause','ended'])audio.addEventListener(e,()=>collect(true));
  audio.addEventListener('timeupdate',()=>collect());
  el('reciterSelect').addEventListener('change',()=>collect(true),{capture:true});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)collect(true);});
  window.addEventListener('pagehide',()=>collect(true));
  function start(j,ref,at=null,file=null,autoplay=true){
    goal=j;
    if(!el('chromeMore').hidden)el('chromeMoreBtn').click();
    if(autoplay&&document.body.dataset.view!=='follow')setFollow(true);
    const [s,a]=(ref||'').split(':').map(Number);
    return loadJuz(j,{keepPlaying:autoplay,resumeSurah:s||null,resumeAyah:a||null,resumeAt:at,resumeAudio:file}).finally(render);
  }
  action.onclick=()=>{
    collect(true);
    const j=activeJuz(), vs=ayahs(j), left=vs.filter(v=>!done(v));
    if(vs.length&&!left.length){
      const next=Array.from({length:30-j},(_,i)=>i+j+1).find(n=>ayahs(n).some(v=>!done(v)));
      return start(next||j,next?key(ayahs(next).find(v=>!done(v))):null);
    }
    const r=data.resume?.juz===j?data.resume:null, samePack=r?.pack===pack();
    const end=vs.at(-1);
    if(r&&end&&r.ref===key(end)&&left.length&&(heard(end)||marked(end))) return start(j,key(left[0]));
    return start(j,r?.ref||(left[0]&&key(left[0])),samePack?r.at:null,samePack?r.file:null);
  };
  el('juzProgressGap').onclick=e=>start(activeJuz(),e.currentTarget.dataset.ref);
  for(let j=1;j<=30;j++){
    const b=document.createElement('button');b.type='button';b.dataset.juz=j;b.textContent=j;
    b.onclick=()=>{goal=j;overview.open=false;const first=ayahs(j).find(v=>!done(v));start(j,first&&key(first),null,null,false);};list.append(b);
  }
  overview.addEventListener('toggle',render);
  read.onclick=()=>{
    if(switching)return;
    const v=VERSES[currentVerseIdx],j=+(v?.localJuz??v?.juz);
    if(!v||!safeJuz(j))return;
    const k=key(v), was=marked(v);
    if(was)delete data.read[k];else data.read[k]=j;
    data.readChanged[k]=Date.now();dirty=true;save();render();showStatus(was?'Reading mark removed.':'Marked '+k+' read.');
  };
  el('juzProgressExport').onclick=()=>{
    collect(true);const url=URL.createObjectURL(new Blob([JSON.stringify(data)],{type:'application/json'}));
    const a=document.createElement('a');a.href=url;a.download='hadhr-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  const fileInput=el('juzProgressFile');
  el('juzProgressImport').onclick=()=>fileInput.click();
  fileInput.onchange=async()=>{
    const f=fileInput.files[0], target=storageKey;fileInput.value='';if(!f||switching)return;
    try{if(f.size>2e6)throw Error();const x=JSON.parse(await f.text());if(x?.version!==1||target!==storageKey||switching)throw Error();data=combine(data,clean(x));dirty=true;save();render();showStatus('Progress combined.');}
    catch{showStatus('Could not read this Hadhr backup.');}
  };
  function setFollow(on){
    el('viewSwitch').querySelector('[data-view="'+(on?'follow':'read')+'"]').click();
    if(hadhrExternalPlayback?.active)hadhrExternalPlayback.followNow();else if(on&&!audio.paused)updateHighlight();
    render();
  }
  follow.onclick=()=>setFollow(document.body.dataset.view!=='follow');
  new MutationObserver(render).observe(document.body,{attributes:true,attributeFilter:['data-view']});
  new MutationObserver(render).observe(loadStatusEl,{childList:true});
  render();

  // Cloud progress uses isolated local stores. Guest data never enters an account
  // unless the reader explicitly imports it.
  const sleep=ms=>new Promise(r=>setTimeout(r,ms));
  const waitFor=async predicate=>{for(let i=0;i<200&&!predicate();i++)await sleep(25);if(!predicate())throw Error('Local progress is busy. Try again.');};
  const snapshot=()=>structuredClone(data);
  const activate=owner=>{
    if(owner!==null&&!/^[0-9a-f-]{36}$/i.test(owner))return Promise.reject(Error('Invalid account'));
    const target=owner?'account:'+owner:'state';
    const operation=async()=>{
      if(target===storageKey)return;
      await waitFor(()=>ready);
      if(!db)throw Error('Local storage is unavailable');
      collect(true);await waitFor(()=>!pending);
      switching=true;
      try{
        if(storageKey==='state')guestSnapshot=snapshot();
        const next=await new Promise((resolve,reject)=>{const tx=db.transaction('tracker'),q=tx.objectStore('tracker').get(target);q.onsuccess=()=>resolve(clean(q.result));q.onerror=()=>reject(q.error);});
        const ranges=[];for(let i=0;i<audio.played.length;i++)ranges.push([audio.played.start(i),audio.played.end(i)]);exclusion={src:audio.currentSrc||audio.src,ranges};
        storageKey=target;data=next;dirty=false;goal=null;render();
      }finally{switching=false;}
    };
    const result=switchQueue.then(operation,operation);switchQueue=result.catch(()=>{});return result;
  };
  const bridge={
    activate,
    owner:()=>storageKey==='state'?null:storageKey.slice(8),
    snapshot,
    normalize:clean, merge:(a,b)=>combine(clean(a),clean(b)),
    async absorb(owner,remote,generation,reset=false){
      if(storageKey!=='account:'+owner||switching)return false;
      await waitFor(()=>!pending);
      if(storageKey!=='account:'+owner||switching)return false;
      const next=clean(remote);
      data=reset||(data.cloudGeneration!=null&&data.cloudGeneration!==generation)?next:combine(data,next);
      data.cloudGeneration=generation;dirty=true;save();render();return true;
    },
    importGuest(owner){
      if(storageKey!=='account:'+owner||!guestSnapshot||switching)return false;
      data=combine(data,clean(guestSnapshot));dirty=true;save();render();return true;
    },
    stats(){
      const read=Object.keys(data.read).length,listened=Object.keys(data.listened).length;
      const unique=new Set([...Object.keys(data.read),...Object.keys(data.listened)]).size;
      const seconds=Object.values(data.ranges).flat().reduce((s,[a,b])=>s+b-a,0);
      return {read,listened,unique,seconds,resume:data.resume};
    }
  };
  // An unavailable account module must never interrupt the public reader.
  import(new URL('/hadhr_account.mjs',location.origin).href).then(m=>m.mountHadhrAccount(bridge)).catch(()=>{});

})();
