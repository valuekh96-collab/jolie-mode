/* ===== ساعة تفاعلية لاختيار الوقت ===== */
var CLK={list:[],mode:'',drag:false};
function clockClear(){var c=$('clockbox');if(c)c.innerHTML='';CLK.list=[]}
function hh24(t){return +t.slice(0,2)}
function mm(t){return +t.slice(3,5)}
function pickTime(t,quiet){
  S.time=t;var box=$('times');[].forEach.call(box.children,function(x){x.setAttribute('aria-pressed',x.dataset.t===t)});
  if(WIZ){syncSlot();scheduleSave();update();if(S.split)renderSlotbar();clockPaint();return}
  $('s2').classList.add('done');$('s3').classList.remove('off');$('s4').classList.remove('off');scheduleSave();update();clockPaint();
  if(!quiet)setTimeout(function(){$('s3').scrollIntoView({behavior:'smooth',block:'start'})},60)}
function clockPaint(){
  var h=$('c-hr'),m=$('c-mn'),ro=$('c-read'),svg=$('c-svg');if(!h||!ro)return;
  var t=S.time,base=t||CLK.list[0]||'10:00',H=hh24(base),M=mm(base);
  h.setAttribute('transform','rotate('+(((H%12)+M/60)*30)+')');m.setAttribute('transform','rotate('+(M*6)+')');
  svg.setAttribute('class',t?'on':'');
  if(t){ro.textContent=t12(t);ro.className='c-read ok'}else{ro.textContent='حرّكي العقارب';ro.className='c-read'}
  svg.setAttribute('aria-label',t?'الوقت المختار '+t12(t):'ساعة لاختيار الموعد')}
function clockSet(hour12,minute,mode){
  var list=CLK.list,cur=S.time||list[0]||'',pm=cur?hh24(cur)>=12:false,c;
  if(mode==='h'){
    c=list.filter(function(t){return hh24(t)%12===hour12%12});
    if(!c.length)return false;
    var keep=c.filter(function(t){return mm(t)===(cur?mm(cur):0)});if(keep.length)c=keep;
    var same=c.filter(function(t){return (hh24(t)>=12)===pm});if(same.length)c=same;
    pickTime(c[0],true);return true}
  c=list.filter(function(t){return hh24(t)===hh24(cur)&&mm(t)===minute});
  if(!c.length)return false;pickTime(c[0],true);return true}
function clockPoint(ev,svg){
  var r=svg.getBoundingClientRect(),x=(ev.clientX-r.left-r.width/2)/(r.width/2)*120,y=(ev.clientY-r.top-r.height/2)/(r.height/2)*120;
  return {x:x,y:y,r:Math.sqrt(x*x+y*y),deg:(Math.atan2(x,-y)*180/Math.PI+360)%360}}
function clockMove(ev){
  var svg=$('c-svg');if(!svg)return;var p=clockPoint(ev,svg),ok;
  if(CLK.mode==='h'){var hr=Math.round(p.deg/30)%12;ok=clockSet(hr===0?12:hr,0,'h')}
  else{ok=clockSet(0,(p.deg<90||p.deg>270)?0:30,'m')}
  if(!ok){svg.classList.add('nope');setTimeout(function(){svg.classList.remove('nope')},300)}
  else{var inp=$('c-in');if(inp&&document.activeElement!==inp){inp.value='';$('c-msg').textContent=''}}}
function parseTypedTime(raw){
  var s=String(raw||'').replace(/[٠-٩]/g,function(c){return '٠١٢٣٤٥٦٧٨٩'.indexOf(c)}).replace(/[۰-۹]/g,function(c){return '۰۱۲۳۴۵۶۷۸۹'.indexOf(c)}).toLowerCase().trim();
  if(!s)return null;
  var pm=/م|مساء|pm|p\.m/.test(s),am=/ص|صباح|am|a\.m/.test(s),n=s.replace(/[^0-9:.\s]/g,' ').trim(),h,mi;
  var a=n.match(/^(\d{1,2})\s*[:.\s]\s*(\d{1,2})$/);
  if(a){h=+a[1];mi=+a[2]}
  else if(/^\d{3,4}$/.test(n)){h=+n.slice(0,-2);mi=+n.slice(-2)}
  else if(/^\d{1,2}$/.test(n)){h=+n;mi=0}
  else return null;
  if(h>24||mi>59)return null;
  return {h:h,m:mi,pm:pm,am:am}}
function typedApply(){
  var inp=$('c-in'),msg=$('c-msg');if(!inp)return;var raw=inp.value;
  if(!raw.trim()){msg.textContent='';msg.className='c-msg';return}
  var p=parseTypedTime(raw);
  if(!p){msg.textContent='اكتبي الوقت مثل: 3:30 م';msg.className='c-msg err';return}
  var want=[];
  if(p.h>=13||p.h===0)want=[p.h%24];
  else if(p.pm)want=[p.h===12?12:p.h+12];
  else if(p.am)want=[p.h===12?0:p.h];
  else want=[p.h,(p.h+12)%24];
  var hit=CLK.list.filter(function(t){return want.indexOf(hh24(t))>=0&&mm(t)===p.m});
  if(hit.length){var pref=hit.filter(function(t){return hh24(t)>=12});pickTime((!p.am&&!p.pm&&pref.length&&p.h<9?pref:hit)[0],true);
    msg.textContent='تم اختيار '+t12(S.time);msg.className='c-msg ok';return}
  var tgt=(want[0]%24)*60+p.m,best='',bd=1e9;
  CLK.list.forEach(function(t){var d=Math.abs(hh24(t)*60+mm(t)-(p.pm||p.am||p.h>=13?tgt:((p.h%12)+(hh24(t)>=12?12:0))*60+p.m));if(d<bd){bd=d;best=t}});
  msg.className='c-msg err';msg.textContent='هذا الوقت غير متاح في هذا اليوم'+(best?'، أقرب وقت متاح: '+t12(best):'');}
function drawClock(list){
  var box=$('clockbox');if(!box)return;CLK.list=list;
  var ns='http://www.w3.org/2000/svg',nums='',ticks='',i;
  for(i=1;i<=12;i++){
    var a=i*Math.PI/6,x=Math.sin(a)*78,y=-Math.cos(a)*78,has=list.some(function(t){return hh24(t)%12===i%12});
    nums+='<text x="'+x.toFixed(1)+'" y="'+(y+6).toFixed(1)+'" text-anchor="middle" class="cn'+(has?'':' off')+'">'+i+'</text>'}
  for(i=0;i<60;i++){var b=i*Math.PI/30,big=i%5===0;
    ticks+='<line x1="'+(Math.sin(b)*(big?99:103)).toFixed(1)+'" y1="'+(-Math.cos(b)*(big?99:103)).toFixed(1)+'" x2="'+(Math.sin(b)*108).toFixed(1)+'" y2="'+(-Math.cos(b)*108).toFixed(1)+'" class="tk'+(big?' big':'')+'"/>'}
  box.innerHTML='<div class="c-wrap"><div class="c-read" id="c-read" aria-live="polite"></div>'
   +'<svg id="c-svg" viewBox="-120 -120 240 240" role="slider" tabindex="0" aria-label="ساعة لاختيار الموعد">'
   +'<circle r="116" class="face"/><circle r="110" class="rim"/>'+ticks+nums
   +'<text x="0" y="-60" text-anchor="middle" class="mm">00</text><text x="0" y="68" text-anchor="middle" class="mm">30</text>'
   +'<g id="c-hr"><line x1="0" y1="8" x2="0" y2="-46" class="hand hr"/><circle cx="0" cy="-46" r="6" class="knob hk"/></g>'
   +'<g id="c-mn"><line x1="0" y1="14" x2="0" y2="-68" class="hand mn"/><circle cx="0" cy="-68" r="6" class="knob mk"/></g>'
   +'<circle r="7" class="cap"/></svg>'
   +'<p class="c-help">اسحبي <b>العقرب القصير</b> لاختيار الساعة، و<b>الطويل</b> لـ٠٠ أو ٣٠ دقيقة</p>'
   +'<label class="c-lb" for="c-in">أو اكتبي الوقت بنفسكِ</label>'
   +'<input id="c-in" class="c-in" type="text" inputmode="text" autocomplete="off" placeholder="مثال: 3:30 م" dir="rtl">'
   +'<div id="c-msg" class="c-msg" aria-live="polite"></div></div>';
  var svg=$('c-svg');
  svg.addEventListener('pointerdown',function(ev){
    var p=clockPoint(ev,svg);CLK.mode=p.r<56?'h':'m';CLK.drag=true;
    try{svg.setPointerCapture(ev.pointerId)}catch(e){}
    ev.preventDefault();clockMove(ev)});
  svg.addEventListener('pointermove',function(ev){if(CLK.drag)clockMove(ev)});
  var end=function(){CLK.drag=false};svg.addEventListener('pointerup',end);svg.addEventListener('pointercancel',end);
  svg.addEventListener('keydown',function(ev){
    var k=ev.key,l=CLK.list,i=S.time?l.indexOf(S.time):-1;
    if(k==='ArrowUp'||k==='ArrowRight'||k==='ArrowLeft'||k==='ArrowDown'){
      ev.preventDefault();var d=(k==='ArrowUp'||k==='ArrowRight')?1:-1;i=i<0?(d>0?0:l.length-1):Math.max(0,Math.min(l.length-1,i+d));pickTime(l[i],true)}});
  var inp=$('c-in');inp.addEventListener('input',typedApply);inp.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();typedApply();inp.blur()}});
  clockPaint()}
