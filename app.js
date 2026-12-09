/* Nova TV — قنوات مباشرة مجانية */
const CHANNELS=[{"cat": "أخبار", "name": "الجزيرة", "url": "https://live-hls-web-aja-fa.getaj.net/AJA/index.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "الجزيرة مباشر", "url": "https://live-hls-apps-ajm-fa.getaj.net/AJM/index.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "سكاي نيوز عربية", "url": "https://live-stream.skynewsarabia.com/c-horizontal-channel/horizontal-stream/index.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "BBC عربي", "url": "https://vs-hls-pushb-ww-live.akamaized.net/x=4/i=urn:bbc:pips:service:bbc_arabic_tv/mobile_wifi_main_hd_abr_v2.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "فرانس ٢٤", "url": "https://live.france24.com/hls/live/2037222-b/F24_AR_HI_HLS/master_5000.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "الشرق للأخبار", "url": "https://live-news.asharq.com/asharq.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "العربية", "url": "https://live.alarabiya.net/alarabiapublish/alarabiya.smil/playlist.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "الحدث", "url": "https://av.alarabiya.net/alarabiapublish/alhadath.smil/playlist.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "الإخبارية السعودية", "url": "https://shd-gcp-live.edgenextcdn.net/live/bitmovin-al-ekhbaria/297b3ef1cd0633ad9cfba7473a686a06/index.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "الغد", "url": "https://eazyvwqssi.erbvr.com/alghadtv/alghadtv.m3u8", "logo": "", "ic": "📰"}, {"cat": "أخبار", "name": "العربي", "url": "https://live.kwikmotion.com/alaraby1live/alaraby_abr/playlist.m3u8", "logo": "", "ic": "📰"}, {"cat": "وثائقية", "name": "الجزيرة الوثائقية", "url": "https://live-hls-web-ajd-fa.thehlive.com/AJD/index.m3u8", "logo": "", "ic": "🎬"}, {"cat": "وثائقية", "name": "الشرق وثائقية", "url": "https://svs.itworkscdn.net/asharqdocumentarylive/asharqdocumentary.smil/playlist_dvr.m3u8", "logo": "", "ic": "🎬"}, {"cat": "وثائقية", "name": "الشرق ديسكفري", "url": "https://svs.itworkscdn.net/asharqdiscoverylive/asharqd.smil/playlist_dvr.m3u8", "logo": "", "ic": "🎬"}, {"cat": "دينية", "name": "قناة القرآن الكريم", "url": "https://win.holol.com/live/quran/playlist.m3u8", "logo": "", "ic": "🕌"}, {"cat": "دينية", "name": "الرسالة", "url": "https://rotana.hibridcdn.net/rotananet/risala_net-7Y83PP5adWixDF93/playlist.m3u8", "logo": "", "ic": "🕌"}, {"cat": "دينية", "name": "اقرأ", "url": "https://playlist.fasttvcdn.com/pl/dlkqw1ftuvuuzkcb4pxdcg/Iqraafasttv3/playlist.m3u8", "logo": "", "ic": "🕌"}, {"cat": "دينية", "name": "أغابي", "url": "https://5b622f07944df.streamlock.net/aghapy.tv/aghapy.smil/playlist.m3u8", "logo": "", "ic": "🕌"}, {"cat": "دينية", "name": "الاستقامة", "url": "https://jmc-live.ercdn.net/alistiqama/alistiqama.m3u8", "logo": "", "ic": "🕌"}, {"cat": "دينية", "name": "الفتح السنة", "url": "https://alfat7-q.com:5443/alsona/streams/096709129419176949609301.m3u8", "logo": "", "ic": "🕌"}, {"cat": "أطفال", "name": "سبيستون", "url": "https://live-uae-next.spacetoongo.com/ST_MENA_NEXT/hls/r9p2hjipmw2kl.m3u8", "logo": "", "ic": "🧸"}, {"cat": "أطفال", "name": "كوجي", "url": "https://5d658d7e9f562.streamlock.net/koogi.tv/koogi.smil/playlist.m3u8", "logo": "", "ic": "🧸"}, {"cat": "أطفال", "name": "أطفال ومواهب", "url": "https://5aafcc5de91f1.streamlock.net/atfal1.com/atfal2/playlist.m3u8", "logo": "", "ic": "🧸"}, {"cat": "رياضة", "name": "الكويت سبورت", "url": "https://kwtspta.cdn.mangomolo.com/sp/smil:sp.stream.smil/chunklist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "الكويت سبورت بلس", "url": "https://kwtsplta.cdn.mangomolo.com/spl/smil:spl.stream.smil/chunklist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "عمان الرياضية", "url": "https://partneta.cdn.mgmlcdn.com/omsport/smil:omsport.stream.smil/chunklist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "الشارقة الرياضية", "url": "https://svs.itworkscdn.net/smc4sportslive/smc4tv.smil/playlist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "الأردن الرياضية", "url": "https://jrtv-live.ercdn.net/jordansporthd/jordansporthd.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "البحرين الرياضية ١", "url": "https://5c7b683162943.streamlock.net/live/ngrp:sportsone_all/playlist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "رياضة", "name": "البحرين الرياضية ٢", "url": "https://5c7b683162943.streamlock.net/live/ngrp:bahrainsportstwo_all/playlist.m3u8", "logo": "", "ic": "⚽"}, {"cat": "أفلام", "name": "روتانا سينما مصر", "url": "https://rotana.hibridcdn.net/rotananet/cinemamasr_net-7Y83PP5adWixDF93/playlist.m3u8", "logo": "", "ic": "🎥"}, {"cat": "أفلام", "name": "روتانا سينما", "url": "https://r.eu.cdn-redge.media/livehls/oeu/mt/live/rotana_cinema/live.livx/playlist.m3u8", "logo": "", "ic": "🎥"}, {"cat": "أفلام", "name": "أفلام", "url": "https://shd-amg-fast.edgenextcdn.net/tx001/playlist.m3u8", "logo": "", "ic": "🎥"}, {"cat": "منوعات", "name": "نجوم FM", "url": "https://nogoumtv.nrpstream.com/hls/stream.m3u8", "logo": "", "ic": "🎵"}, {"cat": "منوعات", "name": "٩٠٩٠", "url": "https://9090video.mobtada.com/hls/stream.m3u8", "logo": "", "ic": "🎵"}, {"cat": "منوعات", "name": "أغاني أغاني", "url": "https://cdn.streamlane.tv/hls/aghanitv/index.m3u8", "logo": "", "ic": "🎵"}, {"cat": "منوعات", "name": "فيروز", "url": "https://shd-amg-fast.edgenextcdn.net/tx029/playlist.m3u8", "logo": "", "ic": "🎵"}];
const $=s=>document.querySelector(s);
let hls=null,current=null;
const CATS=['الكل',...new Set(CHANNELS.map(c=>c.cat))];
function renderCats(){
  $('#cats').innerHTML=CATS.map((c,i)=>'<button class="chip'+(i===0?' on':'')+'" data-cat="'+c+'">'+c+'</button>').join('');
  document.querySelectorAll('#cats .chip').forEach(b=>b.onclick=()=>{
    document.querySelectorAll('#cats .chip').forEach(x=>x.classList.toggle('on',x===b));
    renderGrid(b.dataset.cat);
  });
}
function renderGrid(cat){
  const list=cat==='الكل'?CHANNELS:CHANNELS.filter(c=>c.cat===cat);
  $('#grid').innerHTML=list.map((c,i)=>{
    const idx=CHANNELS.indexOf(c);
    return '<button class="card" data-i="'+idx+'">'+
      '<span class="card-ic">'+c.ic+'</span>'+
      '<span class="card-nm">'+c.name+'</span>'+
      '<span class="card-cat">'+c.cat+'</span></button>';
  }).join('');
  document.querySelectorAll('#grid .card').forEach(b=>b.onclick=()=>play(+b.dataset.i));
}
function play(i){
  current=CHANNELS[i];
  const v=$('#player');
  $('#playName').textContent=current.name;
  $('#playCat').textContent=current.ic+' '+current.cat;
  $('#overlay').classList.add('show');
  $('#playErr').style.display='none';
  stopStream();
  v.muted=false;
  const fail=()=>{ $('#playErr').style.display='block'; };
  v.onerror=fail;
  if(v.canPlayType('application/vnd.apple.mpegurl')){
    v.src=current.url; v.play().catch(()=>{});
  }else if(window.Hls&&Hls.isSupported()){
    hls=new Hls({liveSyncDurationCount:3});
    hls.loadSource(current.url);
    hls.attachMedia(v);
    hls.on(Hls.Events.MANIFEST_PARSED,()=>v.play().catch(()=>{}));
    hls.on(Hls.Events.ERROR,(e,d)=>{ if(d&&d.fatal) fail(); });
  }else fail();
}
function stopStream(){
  const v=$('#player');
  v.pause(); v.removeAttribute('src'); v.load();
  if(hls){ try{hls.destroy();}catch(e){} hls=null; }
}
function closePlayer(){
  stopStream();
  $('#overlay').classList.remove('show');
}
document.addEventListener('DOMContentLoaded',()=>{
  renderCats(); renderGrid('الكل');
  $('#closeBtn').onclick=closePlayer;
  $('#overlay').addEventListener('click',e=>{ if(e.target.id==='overlay') closePlayer(); });
  document.addEventListener('keydown',e=>{ if(e.key==='Escape') closePlayer(); });
});
