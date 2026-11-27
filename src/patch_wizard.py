s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-wizard.html', 'w', encoding='utf8').write(s)
f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-wizard.js', 'w', encoding='utf8').write(f)


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


# ------------------------------------------------------------------ CSS
rep(".cathint{", r"""/* ===== الخطوات: كل قسم في صفحة، ومؤشر تقدّم في الأسفل ===== */
body.wiz section{display:none;margin-top:12px}
body.wiz[data-step="1"] #s1,body.wiz[data-step="2"] #s2,body.wiz[data-step="3"] #s3,body.wiz[data-step="4"] #s4{display:block}
body.wiz section.off{opacity:1;pointer-events:auto}
body.wiz h2 .n{display:none}
body.wiz .wrap{padding-bottom:200px}
body.wiz:not([data-step="1"]) .hero{display:none}
body.wiz:not([data-step="1"]) .wrap{padding-top:10px}
body.wiz .bar{padding-top:8px}
.steps{display:flex;margin:0 0 8px}
.steps .st{flex:1;position:relative;display:flex;flex-direction:column;align-items:center;gap:3px;background:none;border:0;padding:2px 0 0;font:inherit;font-size:12.5px;color:var(--muted);cursor:default}
.steps .st i{position:relative;z-index:1;width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font:700 13px Cairo,sans-serif;font-style:normal;background:#efe6d6;color:#8a7766;border:2px solid #e3d6c0;transition:all .25s}
.steps .st:not(:last-child):after{content:"";position:absolute;top:16px;inset-inline-start:50%;width:100%;height:3px;background:#e3d6c0;z-index:0}
.steps .st.ok:not(:last-child):after{background:var(--bronze)}
.steps .st.ok i{background:var(--bronze);border-color:var(--bronze);color:#fff}
.steps .st.ok i:before{content:"✓"}
.steps .st.ok i b{display:none}
.steps .st.on i{background:var(--brown);border-color:var(--brown);color:#f6dfb8;box-shadow:0 0 0 4px rgba(168,123,79,.22)}
.steps .st.on{color:var(--brown);font-weight:700}
.steps .st.ok.on i:before{content:none}.steps .st.ok.on i b{display:inline}
.steps .st.go{cursor:pointer}
.bar .brow{display:flex;align-items:center;gap:8px}
.bar .brow .sum{flex:1;min-width:0;margin:0;font-size:13.5px;line-height:1.35}
.bar .brow .sum b{color:var(--bronze-d)}
.bar .brow .sum .lnk{padding:0 4px}
.bar .back{flex:none;font:inherit;font-size:14.5px;color:var(--brown);background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;cursor:pointer}
.bar .brow .go,.bar #wz-next{flex:none;width:auto;min-width:130px}
.cathelp{margin:6px 0 2px;padding:20px 14px;border:1.5px dashed #d9c2a0;border-radius:16px;background:#fffaf0;text-align:center;color:var(--brown2);font-weight:700}
.cathelp span{display:block;font-size:26px;margin-bottom:2px}
.tip{position:fixed;inset-inline:12px;top:76px;z-index:30;max-width:520px;margin:0 auto;display:flex;align-items:flex-start;gap:10px;background:var(--brown);color:#f6e6c8;border-radius:16px;padding:12px 14px;box-shadow:0 16px 36px rgba(43,29,23,.45);animation:tipin .35s ease}
.tip p{margin:0;flex:1;font-size:14.5px;line-height:1.6}
.tip button{flex:none;font:inherit;border:0;background:rgba(255,255,255,.14);color:#fff;border-radius:50%;width:26px;height:26px;cursor:pointer}
.tip .off{display:block;margin-top:4px;background:none;border-radius:0;width:auto;height:auto;font-size:12px;color:#d8c3a5;text-decoration:underline;padding:0}
@keyframes tipin{from{transform:translateY(-14px);opacity:0}to{transform:none;opacity:1}}
.slotbar{margin:0 0 12px}
.modes{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.modes button{font:inherit;font-size:14px;line-height:1.35;padding:10px 8px;border:1.5px solid var(--line);border-radius:14px;background:#fff;color:var(--brown);cursor:pointer}
.modes button[aria-pressed=true]{border-color:var(--bronze);background:#fbf3e6;font-weight:700;box-shadow:0 0 0 3px rgba(168,123,79,.16)}
.stabs{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}
.stabs button{font:inherit;font-size:13.5px;line-height:1.3;padding:8px 8px;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--brown);cursor:pointer;text-align:center}
.stabs button b{display:block;font-size:12px;color:var(--muted);font-weight:500}
.stabs button[aria-pressed=true]{background:var(--brown);color:#f6dfb8;border-color:var(--brown)}
.stabs button[aria-pressed=true] b{color:#e8d3ae}
.stabs button.dn:after{content:" ✓"}
.shade2{position:fixed;inset:0;z-index:40;background:rgba(30,20,15,.55);display:grid;align-items:end;justify-items:center}
.sheet2{width:100%;max-width:560px;background:var(--paper);border-radius:22px 22px 0 0;padding:18px 16px calc(18px + env(safe-area-inset-bottom));box-shadow:0 -20px 50px rgba(0,0,0,.35);max-height:85vh;overflow:auto}
.sheet2 h3{margin:0 0 8px;font:700 19px Cairo,sans-serif}
.selrow{display:flex;align-items:center;justify-content:space-between;gap:10px;padding:10px 12px;border:1.5px solid var(--line);border-radius:14px;margin-top:8px;background:#fff}
.selrow b{font-size:15px}.selrow button{flex:none;font:inherit;border:0;background:#f3e6d2;color:var(--brown);border-radius:10px;padding:6px 12px;cursor:pointer}
.cathint{""")

# ------------------------------------------------------------------ HTML
rep('<body>\n<div class="offer" id="offer">', '<body>\n<div id="tip" class="tip" style="display:none" role="status"></div>\n<div class="offer" id="offer">')
rep('<div id="cats" class="cats"></div><div id="services" class="svcs">', '<div id="cats" class="cats"></div><div id="cathelp" class="cathelp" style="display:none"><span>👆</span>اضغطي على أحد التصنيفات أعلاه لتظهر خدماته</div><div id="services" class="svcs">')
rep('<div id="e1"></div><div id="selbar" class="selbar" style="display:none"></div>', '<div id="e1"></div>')
rep('<section id="s2" class="off"><h2><span class="n">2</span>اختاري الموعد</h2>', '<section id="s2" class="off"><h2><span class="n">2</span>اختاري الموعد</h2>\n      <div id="slotbar" class="slotbar"></div>')
rep('<div class="bar" id="bar"><div class="in"><p class="sum" id="sum"></p><button class="go" id="go" disabled>إرسال طلب الحجز</button></div></div>',
    '<div class="bar" id="bar"><div class="in"><div class="steps" id="steps"></div><div class="brow"><p class="sum" id="sum"></p><button type="button" class="back" id="wz-back" style="display:none">رجوع</button><button type="button" class="go" id="wz-next" disabled>متابعة</button><button class="go" id="go" disabled style="display:none">إرسال طلب الحجز</button></div></div></div>')
rep('<div><span id="r-dpl">دفعة التثبيت</span>', '<div id="r-ap2row" style="display:none"><span>موعد الخدمة الثانية</span><b id="r-ap2"></b></div><div><span id="r-dpl">دفعة التثبيت</span>')

# ------------------------------------------------------------------ JS: state, tips, steps
rep("var MULTI=!!FS;S.sel=[];", r"""var MULTI=!!FS,WIZ=MULTI;S.sel=[];S.step=1;S.slots=[{date:'',time:''},{date:'',time:''}];S.cur=0;S.split=false;
if(WIZ){document.body.classList.add('wiz');document.body.dataset.step='1'}
/* ----- نصائح منبثقة تظهر مرة واحدة لكل حركة ----- */
var TIPS={};try{TIPS=JSON.parse(localStorage.getItem('jm_tips')||'{}')}catch(e){}
var tipT;
function tip(key,text,force){
  if(!WIZ||!text||TIPS.off||(!force&&TIPS[key]))return;
  TIPS[key]=1;try{localStorage.setItem('jm_tips',JSON.stringify(TIPS))}catch(e){}
  var t=$('tip');t.innerHTML='';var p=el('p','',text),x=el('button','','✕'),o=el('button','off','لا تُظهري لي النصائح');x.type='button';o.type='button';
  x.setAttribute('aria-label','إغلاق');x.onclick=function(){t.style.display='none'};o.onclick=function(){TIPS.off=1;try{localStorage.setItem('jm_tips',JSON.stringify(TIPS))}catch(e){}t.style.display='none'};
  p.appendChild(o);t.appendChild(p);t.appendChild(x);t.style.display='flex';t.style.animation='none';void t.offsetWidth;t.style.animation='';
  clearTimeout(tipT);tipT=setTimeout(function(){t.style.display='none'},9000)}
var STEPN=['الخدمة','الموعد','بياناتكِ','الدفع'];
function nameOk(){return $('name').value.trim().length>=2}
function syncSlot(){S.slots[S.cur]={date:S.date,time:S.time}}
function slotOk(x){return !!(x&&x.date&&x.time)}
function slotsOk(){syncSlot();if(!slotOk(S.slots[0]))return false;return !(S.split&&S.service&&S.service.combo)||slotOk(S.slots[1])}
function payComplete(){return S.pay==='cash'||(S.pay==='sham'&&!!S.receipt&&payChosen())}
function stepOk(n){if(n===1)return !!S.service;if(n===2)return slotsOk();if(n===3)return nameOk()&&!!normPhone($('phone').value)&&!S.existing;if(n===4)return payComplete();return false}
function maxStep(){var n=1;while(n<4&&stepOk(n))n++;return n}
function renderSteps(){
  var box=$('steps'),m=maxStep();box.innerHTML='';
  for(var n=1;n<=4;n++)(function(n){var b=el('button','st'+(n===S.step?' on':'')+(stepOk(n)&&n!==S.step?' ok':'')+(n<=m&&n!==S.step?' go':''));b.type='button';
    var i=el('i');i.appendChild(el('b','',String(n)));b.appendChild(i);b.appendChild(el('span','',STEPN[n-1]));
    b.onclick=function(){if(n<=m&&n!==S.step)setStep(n)};box.appendChild(b)})(n)}
function setStep(n){
  if(!WIZ)return;n=Math.max(1,Math.min(4,n));S.step=n;document.body.dataset.step=String(n);
  if(n===2){renderSlotbar();drawCal();loadTimes()}
  window.scrollTo({top:0,behavior:'smooth'});update();
  var two=S.service&&S.service.combo;
  if(n===2)tip('s2',two?'اختاري اليوم من التقويم ثم الساعة. وإن أردتِ كل خدمة في يوم مختلف فاضغطي «موعد لكل خدمة».':'اختاري اليوم من التقويم ثم الساعة المناسبة لكِ.');
  if(n===3)tip('s3','اكتبي اسمكِ ورقم واتساب صحيحاً، فسنرسل لكِ تأكيد الحجز عليه.');
  if(n===4)tip('s4','اختاري طريقة الدفع. دفعة التثبيت هي التي تثبّت موعدكِ.')}
function goNext(){if(WIZ&&S.step<4&&stepOk(S.step))setStep(S.step+1)}
/* ----- الخدمات المختارة: ملخّص في الشريط السفلي ونافذة للتعديل ----- */
function selSheet(){
  var sh=el('div','shade2'),s=el('div','sheet2');sh.appendChild(s);sh.onclick=function(e){if(e.target===sh)sh.remove()};
  s.appendChild(el('h3','','الخدمات المختارة'));
  S.sel.forEach(function(x){var r=el('div','selrow');r.appendChild(el('b','',x.name));var b=el('button','','إزالة');b.type='button';b.onclick=function(){sh.remove();chooseService(x);if(S.sel.length)selSheet()};r.appendChild(b);s.appendChild(r)});
  if(S.sel.length<2)s.appendChild(el('div','hint','يمكنكِ إضافة خدمة ثانية من أي تصنيف.'));
  var c=el('button','btn full','تم');c.type='button';c.style.marginTop='14px';c.onclick=function(){sh.remove()};s.appendChild(c);document.body.appendChild(sh)}
function curName(){var p=S.service&&S.service.combo?S.service.parts:[S.service];return (p[S.split?S.cur:0]||p[0]).name}
function renderSlotbar(){
  var box=$('slotbar');if(!box)return;box.innerHTML='';if(!S.service||!S.service.combo){box.style.display='none';return}box.style.display='';
  var md=el('div','modes'),a=el('button','','نفس اليوم والساعة للخدمتين'),b=el('button','','موعد لكل خدمة (يومان مختلفان)');a.type='button';b.type='button';
  a.setAttribute('aria-pressed',!S.split);b.setAttribute('aria-pressed',S.split);
  a.onclick=function(){if(!S.split)return;syncSlot();S.split=false;S.cur=0;S.date=S.slots[0].date;S.time=S.slots[0].time;renderSlotbar();redrawSlot();update()};
  b.onclick=function(){if(S.split)return;syncSlot();S.split=true;S.cur=0;renderSlotbar();redrawSlot();update();tip('split','اختاري موعد الخدمة الأولى، ثم اضغطي تبويب الخدمة الثانية لتحديد موعدها.')};
  md.appendChild(a);md.appendChild(b);box.appendChild(md);
  if(S.split){var tb=el('div','stabs');S.service.parts.forEach(function(p,i){var t=el('button',(slotOk(S.slots[i])&&i!==S.cur)?'dn':'');t.type='button';t.setAttribute('aria-pressed',i===S.cur);
      t.appendChild(document.createTextNode(p.name));t.appendChild(el('b','',slotOk(S.slots[i])?(longDate(S.slots[i].date)+' · '+t12(S.slots[i].time)):'لم يُحدَّد الموعد'));
      t.onclick=function(){if(i===S.cur)return;syncSlot();S.cur=i;S.date=S.slots[i].date;S.time=S.slots[i].time;renderSlotbar();redrawSlot();update()};tb.appendChild(t)});box.appendChild(tb)}}
function redrawSlot(){
  if(S.date){var p=parts(S.date);S.cm={y:p.y,m:p.m};$('picked').textContent=longDate(S.date)}else{$('picked').textContent='';var t=parts(S.setup.today);S.cm={y:t.y,m:t.m}}
  drawCal();$('times').innerHTML='';if(S.date)loadTimes();else{$('thint').className='hint';$('thint').textContent='اختاري تاريخاً لتظهر الأوقات.'}}""")

# ------------------------------------------------------------------ categories: nothing is pre-selected
rep("    b.onclick=function(){S.cat=c;renderCats();renderServices()};box.appendChild(b)});",
    "    b.onclick=function(){S.cat=c;renderCats();renderServices();tip('cat','هذه خدمات «'+c+'». اضغطي على الخدمة لاختيارها، ويمكنكِ الانتقال إلى أي تصنيف آخر في أي وقت.')};box.appendChild(b)});")
rep("  var list=S.setup.services.filter(function(s){return s.category===S.cat});\n  if(!list.length){",
    "  var ch=$('cathelp');if(ch)ch.style.display=(WIZ&&S.bookOpen&&!S.cat)?'':'none';\n  if(WIZ&&S.bookOpen&&!S.cat){box.innerHTML='';return}\n  var list=S.setup.services.filter(function(s){return s.category===S.cat});\n  if(!list.length){")

# ------------------------------------------------------------------ choosing services: no auto-jump, tips instead
i = s.index("function chooseService(s){")
j = s.index("var WK=")
chooser = s[i:j]
new_choose = r"""function chooseService(s){
  if(!S.bookOpen)return;
  if(MULTI){
    var at=-1,i;for(i=0;i<S.sel.length;i++)if(S.sel[i].id===s.id)at=i;
    if(at>=0)S.sel.splice(at,1);
    else{var g=grpKey(s);if(g)for(i=0;i<S.sel.length;i++)if(grpKey(S.sel[i])===g){S.sel.splice(i,1);break}
      if(S.sel.length>=2){selHint('يمكنكِ اختيار خدمتين كحدٍّ أقصى. أزيلي واحدة لاختيار غيرها.');return}
      S.sel.push(s)}
    S.service=S.sel.length?makeCombo(S.sel):null;S.payChoice='';S.payCustom=0;
    if(S.sel.length<2){S.split=false;S.cur=0}
    renderServices();scheduleSave();update();
    if(S.sel.length===1)tip('svc1','تم اختيار الخدمة ✓ يمكنكِ اختيار خدمة ثانية أيضاً (حتى خدمتين من أي تصنيف)، أو اضغطي «متابعة».');
    if(S.sel.length===2)tip('svc2','اخترتِ خدمتين ✓ اضغطي «متابعة» لاختيار الموعد.');
    return}
  S.service=s;S.time='';renderServices();scheduleSave();
  $('s1').classList.add('done');$('s2').classList.remove('off');
  if(S.date)loadTimes();
  update();
  setTimeout(function(){$('s2').scrollIntoView({behavior:'smooth',block:'start'})},320);
}
"""
s = s[:i] + new_choose + s[j:]
rep("function renderSelbar(){", "function renderSelbar(){return;")

# ------------------------------------------------------------------ times: no auto scroll in step mode
rep("h.textContent='الأوقات المتاحة لخدمة «'+S.service.name+'»';", "h.textContent='الأوقات المتاحة لخدمة «'+(WIZ?curName():S.service.name)+'»';")
rep("""    b.onclick=function(){S.time=t;[].forEach.call(box.children,function(x){x.setAttribute('aria-pressed',x.dataset.t===t)});$('s2').classList.add('done');$('s3').classList.remove('off');$('s4').classList.remove('off');scheduleSave();update();
      setTimeout(function(){$('s3').scrollIntoView({behavior:'smooth',block:'start'})},60)};""",
    """    b.onclick=function(){S.time=t;[].forEach.call(box.children,function(x){x.setAttribute('aria-pressed',x.dataset.t===t)});
      if(WIZ){syncSlot();scheduleSave();update();if(S.split)renderSlotbar();return}
      $('s2').classList.add('done');$('s3').classList.remove('off');$('s4').classList.remove('off');scheduleSave();update();
      setTimeout(function(){$('s3').scrollIntoView({behavior:'smooth',block:'start'})},60)};""")

# ------------------------------------------------------------------ update(): wizard navigation, step texts
rep("""  var ok=S.service&&S.date&&S.time&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2&&(S.pay!=='sham'||payChosen());
  $('go').disabled=!ok||S.busy;""",
    """  if(WIZ)syncSlot();
  var ok=S.service&&(WIZ?slotsOk():(S.date&&S.time))&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2&&(S.pay!=='sham'||payChosen());
  $('go').disabled=!ok||S.busy;""")
rep("""  $('sum').textContent=txt;
  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();""",
    """  $('sum').textContent=txt;
  if(WIZ){
    var n=S.step,sm=$('sum');sm.innerHTML='';
    if(n===1){if(!S.sel.length)sm.textContent='اختاري خدمة للبدء';
      else{sm.appendChild(el('b','',S.sel.length===1?'خدمة واحدة':'خدمتان'));sm.appendChild(document.createTextNode(' · '+withCur(priceNow(S.service))+' '));var lk=el('button','lnk','عرض / تعديل');lk.type='button';lk.onclick=selSheet;sm.appendChild(lk)}}
    else if(n===2){var sl=S.slots;sm.textContent=slotOk(sl[0])?((S.split?'الأولى: ':'')+longDate(sl[0].date)+' · '+t12(sl[0].time)+(S.split&&slotOk(sl[1])?' | الثانية: '+longDate(sl[1].date)+' · '+t12(sl[1].time):'')):'اختاري اليوم ثم الساعة'}
    else if(n===3)sm.textContent=S.existing?txt:(!nameOk()?'اكتبي اسمكِ':!normPhone($('phone').value)?'اكتبي رقم واتساب صحيحاً':'بياناتكِ جاهزة ✓');
    else sm.textContent=txt;
    $('wz-next').style.display=n<4?'':'none';$('wz-next').disabled=!stepOk(n);$('wz-back').style.display=n>1?'':'none';$('go').style.display=n===4?'':'none';renderSteps()}
  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();""")
rep("S.step=1;S.slots=", "S.step=1;S.slots=") if False else None

# ------------------------------------------------------------------ boot: nothing pre-selected
rep("  S.cats=[];s.services.forEach(function(x){if(S.cats.indexOf(x.category)<0)S.cats.push(x.category)});S.cat=S.cats[0];",
    "  S.cats=[];s.services.forEach(function(x){if(S.cats.indexOf(x.category)<0)S.cats.push(x.category)});S.cat=(WIZ&&S.bookOpen)?'':S.cats[0];")
rep("if(S.cats.indexOf(S.cat)<0)S.cat=S.cats[0];", "if(S.cats.indexOf(S.cat)<0)S.cat=(WIZ&&S.bookOpen)?'':S.cats[0];")
rep("renderCats();renderServices();renderDates();renderPay();restoreDraft();update();booted=true}",
    "renderCats();renderServices();renderDates();renderPay();restoreDraft();update();booted=true;\n  if(WIZ&&S.bookOpen)setTimeout(function(){tip('start','أهلاً بكِ 🤍 اضغطي على أحد التصنيفات (الشعر، البشرة، الأظافر…) لتري خدماته، ويمكنكِ تصفّح كل التصنيفات.')},700)}")

# ------------------------------------------------------------------ draft: remember both appointments
rep("sids:MULTI?S.sel.map(function(x){return x.id}):null,date:S.date,time:S.time,", "sids:MULTI?S.sel.map(function(x){return x.id}):null,sl:WIZ?(syncSlot(),S.slots):null,split:S.split,date:S.date,time:S.time,")
rep("    S.date=d.date;var p=parts(d.date);S.cm={y:p.y,m:p.m};$('picked').textContent=longDate(d.date);drawCal();\n    if(d.time){S.time=d.time;$('s3').classList.remove('off');$('s4').classList.remove('off')}\n    loadTimes();\n  }",
    """    S.date=d.date;var p=parts(d.date);S.cm={y:p.y,m:p.m};$('picked').textContent=longDate(d.date);drawCal();
    if(d.time){S.time=d.time;$('s3').classList.remove('off');$('s4').classList.remove('off')}
    loadTimes();
  }
  if(WIZ&&d.sl){S.slots=d.sl.map(function(x){return (x&&x.date>=S.setup.today&&x.date<=S.setup.lastDate)?x:{date:'',time:''}});S.split=!!d.split&&svc&&svc.combo;S.cur=0;S.date=S.slots[0].date;S.time=S.slots[0].time}""")

# ------------------------------------------------------------------ submit: both appointments, duplicates send her back to step 3
rep("  var req=call('bookAppointment',{payChoice:S.payChoice,payCustom:S.payCustom,serviceId:S.sel.length?S.sel[0].id:S.service.id,serviceIds:MULTI?S.sel.map(function(x){return x.id}):null,date:S.date,time:S.time,",
    "  if(WIZ)syncSlot();\n  var s0=WIZ?S.slots[0]:{date:S.date,time:S.time},s1=(WIZ&&S.split&&S.service&&S.service.combo)?S.slots[1]:{date:'',time:''};\n  var req=call('bookAppointment',{payChoice:S.payChoice,payCustom:S.payCustom,serviceId:S.sel.length?S.sel[0].id:S.service.id,serviceIds:MULTI?S.sel.map(function(x){return x.id}):null,date:s0.date,time:s0.time,date2:s1.date,time2:s1.time,")
rep("$('r-s').textContent=r.service;$('r-d').textContent=longDate(r.date);$('r-t').textContent=t12(r.time);",
    "$('r-s').textContent=r.service;$('r-d').textContent=longDate(r.date);$('r-t').textContent=t12(r.time);var a2=$('r-ap2row');if(a2){a2.style.display=r.date2?'':'none';if(r.date2)$('r-ap2').textContent=longDate(r.date2)+' · '+t12(r.time2)}")
rep("if(FS)setExisting({id:'',status:'بانتظار التأكيد',service:'',date:'',time:''});", "if(FS){setExisting({id:'',status:'بانتظار التأكيد',service:'',date:'',time:''});if(WIZ)setStep(3)}")

# ------------------------------------------------------------------ wire the new buttons
rep("$('go').onclick=function(){", "$('wz-next').onclick=goNext;$('wz-back').onclick=function(){setStep(S.step-1)};\n$('go').onclick=function(){")

# ------------------------------------------------------------------ fs client: second appointment
def fs_patch(src):
    def r2(a, b):
        nonlocal src
        assert a in src, a[:70]
        src = src.replace(a, b, 1)
    r2("  var svc=parts[0],svc2=parts[1]||null;", """  var svc=parts[0],svc2=parts[1]||null;
  var date2=svc2&&d.date2?String(d.date2):'',time2=svc2&&d.date2?String(d.time2||''):'';
  if(date2&&(!/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(date2)||!/^[0-9]{2}:(00|30)$/.test(time2)))return bad('اختاري موعد الخدمة الثانية.');""")
    r2("service:parts.map(function(p){return p.name}).join(' + '),duration:0,", "service:parts.map(function(p){return p.name}).join(' + '),date2:date2,time2:time2,duration:0,")
    r2("serviceName2:fsStr(svc2?svc2.name:''),date:", "serviceName2:fsStr(svc2?svc2.name:''),date2:fsStr(date2),time2:fsStr(time2),date:")
    return src


s = fs_patch(s)
f = fs_patch(f)
open('fs_customer.js', 'w', encoding='utf8').write(f)
open('Index.src.html', 'w', encoding='utf8').write(s)
print('wizard ok')
