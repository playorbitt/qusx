
const hadhrAlbum = document.getElementById('hadhrJuzAlbum');
let hadhrAlbumJuz=0;
function closeHadhrJuzAlbum(focus){
  if(hadhrAlbum.hidden)return;
  hadhrAlbum.hidden=true;
  document.body.classList.remove('hadhr-album-open');
  document.getElementById('hadhrShellTitle').textContent='Mushaf';
  if(focus)document.getElementById('readerNavToggle').focus({preventScroll:true});
  requestAnimationFrame(syncReaderChromeInsets);
}
async function playHadhrAlbumPart(juz,surah,start,end){
  const status=document.getElementById('hadhrAlbumStatus');
  document.getElementById('hadhrAlbumPlay').disabled=true;
  hadhrAlbum.querySelectorAll('.hadhr-album-track').forEach(row=>row.disabled=true);
  try{
    if(browseMode!=='juz'||currentJuz!==juz) await loadJuz(juz,{resumeSurah:surah,resumeAyah:start,keepPlaying:false});
    const idx=VERSES.findIndex(v=>v.surah===surah&&v.ayah>=start&&v.ayah<=end&&v.audio);
    if(loadStatusEl.classList.contains('error')||idx<0)throw new Error('Audio for this passage is unavailable right now.');
    closeHadhrJuzAlbum(false);
    seekVerseStart(idx,true);
    syncPageToVerse(idx,true);
    document.getElementById('playBtn').focus({preventScroll:true});
  }catch(e){status.textContent=e.message||'This juz could not be loaded.';}
  finally {
    document.getElementById('hadhrAlbumPlay').disabled=false;
    hadhrAlbum.querySelectorAll('.hadhr-album-track').forEach(row=>row.disabled=false);
  }
}
function openHadhrJuzAlbum(juz){
  const parts=MADANI_JUZ_INDEX[juz-1];
  if(!parts?.length)return;
  hadhrAlbumJuz=juz;
  const el=(id)=>document.getElementById(id);
  el('hadhrShellTitle').textContent='Juz';
  el('hadhrAlbumTitle').textContent='Juz '+juz;
  el('hadhrAlbumArtNumber').textContent=juz;
  el('hadhrAlbumReciter').textContent=RECITERS.find(row=>row[0]===RECITER_CONFIG)?.[1]||'Quran recitation';
  el('hadhrAlbumCount').textContent=parts.length+(parts.length===1?' surah':' surahs')+' · '+parts.reduce((n,p)=>n+p[2]-p[1]+1,0)+' ayahs';
  el('hadhrAlbumStatus').textContent='';
  const cover=hadhrAlbum.querySelector('.hadhr-album-art');cover.dataset.tone=String((juz-1)%5);
  const list=el('hadhrAlbumTracks');list.replaceChildren();
  for(const [i,[surah,start,end]] of parts.entries()){
    const meta=SURAH_INDEX.find(row=>row.num===surah);
    const li=document.createElement('li');const row=document.createElement('button');
    row.className='hadhr-album-track';row.type='button';
    const spans=[i+1,meta?.name||('Surah '+surah),start===end?String(start):start+'–'+end,meta?.nameArabic||''].map(t=>{const el=document.createElement('span');el.textContent=t;return el;});
    spans[2].setAttribute('aria-label','Ayahs '+spans[2].textContent);
    spans[3].lang='ar';spans[3].dir='rtl';
    row.append(...spans);li.append(row);list.append(li);
    row.onclick=()=>playHadhrAlbumPart(juz,surah,start,end);
  }
  el('hadhrAlbumPlay').onclick=()=>{const [surah,start,end]=parts[0];return playHadhrAlbumPart(juz,surah,start,end);};
  hadhrAlbum.hidden=false;
  document.body.classList.add('hadhr-album-open');
  scrollTo(0,0);
  el('hadhrAlbumTitle').focus({preventScroll:true});
}
document.getElementById('hadhrAlbumBack').addEventListener('click',()=>closeHadhrJuzAlbum(true));
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&!document.getElementById('readerSidebar').open&&!hadhrAlbum.hidden)closeHadhrJuzAlbum(true);
});
reciterSelect.addEventListener('change',()=>{
  if(!hadhrAlbum.hidden){
    const rec=RECITERS.find(row=>row[0]===reciterSelect.value);
    document.getElementById('hadhrAlbumReciter').textContent=rec?.[1]||'Quran recitation';
  }
});

