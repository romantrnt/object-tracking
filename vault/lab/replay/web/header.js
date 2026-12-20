// Both self-contained pages use the same controls and local preferences.
function readerControls($,changeLanguage){
 const icons=["<svg viewBox=\"0 0 60 36\"><path fill=\"#14336b\" d=\"M0 0H60V36H0Z\"/><path stroke=\"white\" stroke-width=\"8\" d=\"M0 0L60 36M60 0L0 36\"/><path stroke=\"#cc1734\" stroke-width=\"3.5\" d=\"M0 0L60 36M60 0L0 36\"/><path stroke=\"white\" stroke-width=\"12\" d=\"M30 0V36M0 18H60\"/><path stroke=\"#cc1734\" stroke-width=\"7\" d=\"M30 0V36M0 18H60\"/></svg>", "<svg viewBox=\"0 0 60 36\"><path fill=\"white\" d=\"M0 0H60V12H0Z\"/><path fill=\"#1550ac\" d=\"M0 12H60V24H0Z\"/><path fill=\"#e43839\" d=\"M0 24H60V36H0Z\"/></svg>", "<svg viewBox=\"0 0 60 36\"><path fill=\"#e02b23\" d=\"M0 0H60V36H0Z\"/><path id=\"star\" fill=\"#ffdc27\" d=\"M10 3L11.7 8H17L12.7 11L14.3 16L10 13L5.7 16L7.3 11L3 8H8.3Z\"/><use href=\"#star\" transform=\"translate(17 1) scale(.32)\"/><use href=\"#star\" transform=\"translate(21 6) scale(.32)\"/><use href=\"#star\" transform=\"translate(21 12) scale(.32)\"/><use href=\"#star\" transform=\"translate(17 17) scale(.32)\"/></svg>"];
 function contents(open){
  $('toc').setAttribute('aria-expanded',String(open));
  $('chapters').classList.toggle('open',open)
 }
 $('toc').onclick=()=>contents($('toc').getAttribute('aria-expanded')!=='true');
 $('chapters').onclick=()=>contents(false);
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&$('toc').getAttribute('aria-expanded')==='true'){
   contents(false);$('toc').focus()
  }
 });
 $('flag').onclick=changeLanguage;
 return function draw(i,night,base=''){
  $('flag').innerHTML=icons[i];
  $('flag').title=['Русский','中文','English'][i];
  $('flag').setAttribute('aria-label',$('flag').title);
  $('pdf').href=base+'Object-Tracking-'+['EN','RU','ZH'][i]+'.pdf';
  $('theme').textContent=night?'☀':'☾';
  $('theme').title=(night?['Light','Светлая','浅色']:['Dark','Тёмная','深色'])[i];
  $('theme').setAttribute('aria-label',$('theme').title);
  try{localStorage.setItem('otLanguage',String(i))}catch{}
 }
}
