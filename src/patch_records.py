s = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-records.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


rep("</style>", r""".tblw{overflow-x:auto;border:1.5px solid var(--line);border-radius:14px;background:#fff}
table.rec{border-collapse:collapse;width:100%;min-width:640px;font-size:14px}
.rec th{position:sticky;top:0;background:#f6ecd9;color:var(--brown2);text-align:start;padding:9px 10px;font:700 13px Cairo,sans-serif;white-space:nowrap}
.rec td{padding:9px 10px;border-top:1px solid var(--line);vertical-align:top}
.rec tr.r{cursor:pointer}.rec tr.r:hover{background:#fffaf0}
.rec td.n{font-weight:700}.rec td.ph{direction:ltr;text-align:right;font-family:Cairo,sans-serif}
.rec .p{font:700 14px Cairo,sans-serif;white-space:nowrap}
.sums{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 12px}
.sum{background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:9px 6px;text-align:center}
.sum b{display:block;font:700 18px/1.2 Cairo,sans-serif}.sum span{display:block;font-size:12.5px;color:var(--muted)}
.chips2{display:flex;gap:6px;overflow-x:auto;margin:0 0 10px}
.chips2 button{flex:none;font:inherit;font-size:14px;background:#fff;border:1.5px solid var(--line);border-radius:99px;padding:5px 13px;cursor:pointer;color:var(--brown)}
.chips2 button[aria-pressed=true]{background:var(--brown);color:#f6dfb8;border-color:var(--brown)}
.logl{margin:10px 0 0;padding:8px 10px;background:#faf5ea;border-radius:10px;font-size:13px;color:var(--brown2);line-height:1.8}
</style>""")

# --- navigation: a third tab for the customers' record ---
rep("  nav.appendChild(b1);nav.appendChild(b2);w.appendChild(nav);",
    "  nav.appendChild(b1);\n  if(FSA){var b3=el('button','','سجل الزبائن');b3.type='button';b3.setAttribute('aria-pressed',A.view==='records');b3.onclick=function(){A.view='records';draw()};nav.appendChild(b3)}\n  nav.appendChild(b2);w.appendChild(nav);")
rep("  if(A.view==='settings')drawSettings(c);else drawFollow(c);", "  if(A.view==='settings')drawSettings(c);else if(A.view==='records'&&FSA)drawRecords(c);else drawFollow(c);")

# --- confirming records the payment that was actually received ---
rep("    act('الوصل مطابق: تثبيت وإرسال التأكيد','ok main',function(x){setStatus(b,'مثبّت',x,true)});", "    act(FSA?'الوصل مطابق: تسجيل الدفعة وتثبيت':'الوصل مطابق: تثبيت وإرسال التأكيد','ok main',function(x){if(FSA)confirmSheet(b);else setStatus(b,'مثبّت',x,true)});")
rep("    act('حضرت ودفعت: تثبيت','ok',function(x){setStatus(b,'مثبّت',x,true)});", "    act(FSA?'حضرت ودفعت: تسجيل الدفعة وتثبيت':'حضرت ودفعت: تثبيت','ok',function(x){if(FSA)confirmSheet(b);else setStatus(b,'مثبّت',x,true)});")
rep("function setStatus(b,st,btn,offerWa){\n  btn.disabled=true;var o=btn.textContent;btn.textContent='جارٍ الحفظ…';\n  call('adminSetStatus',A.token,b.id,st).then(",
    "function setStatus(b,st,btn,offerWa,extra){\n  btn.disabled=true;var o=btn.textContent;btn.textContent='جارٍ الحفظ…';\n  call('adminSetStatus',A.token,b.id,st,extra).then(")

rep("function upd(it){", r"""/* ---------- تسجيل الدفعة ---------- */
function numOf(label){var t=String(label==null?'':label).replace(/[٠-٩]/g,function(c){return '٠١٢٣٤٥٦٧٨٩'.indexOf(c)}).replace(/,/g,''),m=t.match(/[0-9]+(\.[0-9]+)?/);return m?Number(m[0]):0}
function unitOf(label){return /\$/.test(String(label||''))?'$':''}
function isMixed(b){return /\+/.test(String(b.deposit||'')+String(b.price||''))}
function minDeposit(b){return numOf(b.deposit)}
function expectedPaid(b){return (b.pay==='شام كاش'&&b.payAmount)?b.payAmount:b.deposit}
function paidSheet(b,after){
  sheet(function(s,close){
    var mixed=isMixed(b),u=unitOf(b.deposit),isNew=!b.paidAmount;
    s.appendChild(el('h3','',isNew?'تسجيل الدفعة وتثبيت الحجز':'تعديل المبلغ المدفوع'));
    s.appendChild(el('div','hint','العربون المطلوب: '+withCur(b.deposit)+(b.pay==='شام كاش'&&b.payAmount&&b.payAmount!==b.deposit?' · اختارت الزبونة أن تدفع: '+withCur(b.payAmount):'')));
    var lb=el('label','ofield');lb.style.marginTop='10px';lb.appendChild(el('span','',mixed?'المبلغ المدفوع (اكتبيه مع العملة)':'المبلغ المدفوع فعلاً ('+(u==='$'?'دولار':'ل.س')+')'));
    var inp=el('input','oin');inp.type=mixed?'text':'number';if(!mixed){inp.inputMode='numeric';inp.min='0'}
    var pre=b.paidAmount||expectedPaid(b);inp.value=mixed?pre:String(numOf(pre)||'');lb.appendChild(inp);s.appendChild(lb);
    s.appendChild(el('div','hint','اكتبي ما استلمتِه فعلاً. قد يكون أكثر من العربون، أو المبلغ كاملاً.'));
    var go=el('button','btn ok full',isNew?'تسجيل وتثبيت':'حفظ المبلغ');go.type='button';
    go.onclick=function(){
      var v=mixed?String(inp.value).trim():(Number(inp.value)>0?String(Math.round(Number(inp.value)))+u:'');
      if(!v){alert('اكتبي المبلغ المدفوع.');return}
      if(!mixed&&Number(inp.value)<minDeposit(b)&&!confirm('المبلغ أقل من العربون المطلوب ('+withCur(b.deposit)+'). هل تريدين تسجيله هكذا؟'))return;
      go.disabled=true;go.textContent='جارٍ الحفظ…';
      var req=isNew?call('adminSetStatus',A.token,b.id,'مثبّت',{paidAmount:v}):call('adminSetPaid',A.token,b.id,v);
      req.then(function(it){close();upd(it);if(isNew)waSheet(it)}).catch(function(e){alert(e.message);go.disabled=false;go.textContent=isNew?'تسجيل وتثبيت':'حفظ المبلغ'})};
    s.appendChild(go);var n=el('button','btn ghost full','إلغاء');n.type='button';n.onclick=close;s.appendChild(n)})}
function confirmSheet(b){paidSheet(b)}

function upd(it){""")
# remember that a booking was paid: the box shows the recorded amount and offers an edit
rep("    dp.appendChild(l);dp.appendChild(el('b','',withCur(amt)));d.appendChild(dp)}",
    """    if(FSA&&b.paidAmount){l.innerHTML='';l.appendChild(el('small','','المبلغ المدفوع ✓ (سُجّل '+(b.paidAt||'')+')'));amt=b.paidAmount;
      if(minDeposit(b)&&numOf(b.paidAmount)>minDeposit(b)&&!isMixed(b))l.appendChild(el('small','','أكثر من العربون (الحد الأدنى '+withCur(b.deposit)+')'))}
    dp.appendChild(l);dp.appendChild(el('b','',withCur(amt)));d.appendChild(dp)}""")
rep("  if(b.note)d.appendChild(el('div','nt',b.note));\n  if(b.hasReceipt){", "  if(b.note)d.appendChild(el('div','nt',b.note));\n  if(FSA&&b.log&&b.log.length){var lg=el('div','logl');lg.appendChild(el('b','','سجل العمليات'));b.log.forEach(function(x){lg.appendChild(el('div','',x))});d.appendChild(lg)}\n  if(b.hasReceipt){")
rep("    act('تراجع عن التثبيت','ghost',", "    if(FSA)act(b.paidAmount?'تعديل المبلغ المدفوع':'تسجيل المبلغ المدفوع','ghost',function(){paidSheet(b)});\n    act('تراجع عن التثبيت','ghost',")
rep("if(b.deposit&&b.status!=='ملغي')r.appendChild(el('b','ra',withCur((b.pay==='شام كاش'&&b.payAmount)?b.payAmount:b.deposit)));",
    "if(b.deposit&&b.status!=='ملغي')r.appendChild(el('b','ra',withCur((FSA&&b.paidAmount)?b.paidAmount:((b.pay==='شام كاش'&&b.payAmount)?b.payAmount:b.deposit))));")

# --- the customers' record: every booking ever made, with what was paid, exportable ---
rep("/* ---------- الإعدادات ---------- */", r"""/* ---------- سجل الزبائن ---------- */
var NL=String.fromCharCode(10),RF='all';
function paidSums(list){var t={'':0,'$':0};list.forEach(function(b){if(!b.paidAmount)return;String(b.paidAmount).split('+').forEach(function(p){t[unitOf(p)]+=numOf(p)})});return t}
function csvCell(v){v=String(v==null?'':v);if(/^[=+\-@]/.test(v))v="'"+v;return '"'+v.replace(/"/g,'""')+'"'}
function exportCsv(){
  var head=['رقم الحجز','الاسم','الهاتف','الخدمة','التاريخ','الوقت','السعر','العربون المطلوب','طريقة الدفع','المبلغ المدفوع','وقت تسجيل الدفعة','الحالة','وقت الحجز','وقت التثبيت','رقم الحوالة','ملاحظات الزبونة','سجل العمليات'];
  var rows=A.items.slice().sort(function(a,b){return (b.date+b.time)<(a.date+a.time)?-1:1}).map(function(b){
    return [b.id,b.name,'="'+String(b.phone).replace(/[^0-9]/g,'')+'"',b.service,b.date,b.time,b.price,b.deposit,b.pay,b.paidAmount,b.paidAt,b.status,b.reg,b.confirmedAt,b.txn,b.note,(b.log||[]).join(' | ')].map(function(x,i){return i===2?x:csvCell(x)}).join(',')});
  var csv='﻿'+head.map(csvCell).join(',')+NL+rows.join(NL);
  var a=el('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download='jolie-mode-bookings-'+(A.today||'')+'.csv';document.body.appendChild(a);a.click();setTimeout(function(){a.remove()},500);
  lstore('jm_last_export',new Date().toISOString().slice(0,16).replace('T',' '))}
function drawRecords(c){
  var all=A.items,t=paidSums(all);
  var sm=el('div','sums');
  [[all.length,'كل الحجوزات'],[all.filter(function(x){return x.status==='مثبّت'}).length,'المثبّتة'],[(t['']?fmt0(t[''])+' ل.س':'')+(t['']&&t.$?' + ':'')+(t.$?fmt0(t.$)+' $':'')||'0','مجموع المدفوع']].forEach(function(x){var d=el('div','sum');d.appendChild(el('b','',x[0]));d.appendChild(el('span','',x[1]));sm.appendChild(d)});c.appendChild(sm);
  var bar=el('div','acts');bar.style.marginTop='0';var ex=el('button','btn ok','تصدير كل البيانات (Excel / CSV)');ex.type='button';ex.onclick=exportCsv;bar.appendChild(ex);c.appendChild(bar);
  var le=lstore('jm_last_export');c.appendChild(el('div','hint',(le?'آخر تصدير: '+le+'. ':'لم تُصدَّر نسخة بعد. ')+'احتفظي بنسخة دورية (مرة في الأسبوع على الأقل): الخطة المجانية من Firebase لا تحفظ نسخاً احتياطية تلقائية.'));
  var ch=el('div','chips2');ch.style.marginTop='10px';[['all','الكل'],['بانتظار التأكيد','بانتظار التأكيد'],['بانتظار الحضور','بالحضور'],['مثبّت','مثبّتة'],['ملغي','ملغاة']].forEach(function(f){var b=el('button','',f[1]);b.type='button';b.setAttribute('aria-pressed',RF===f[0]);b.onclick=function(){RF=f[0];draw()};ch.appendChild(b)});c.appendChild(ch);
  var s=el('input','srch');s.type='search';s.placeholder='ابحثي بالاسم أو الرقم أو رقم الحجز أو الخدمة';s.value=A.rq||'';c.appendChild(s);
  var wrap=el('div','tblw');c.appendChild(wrap);
  function fillT(){var q=(A.rq||'').trim().toLowerCase();wrap.innerHTML='';
    var rows=all.filter(function(x){return (RF==='all'||x.status===RF)&&(!q||(x.name+' '+x.phone+' '+x.id+' '+x.service).toLowerCase().indexOf(q)>=0)}).sort(function(a,b){return (b.date+b.time)<(a.date+a.time)?-1:1});
    if(!rows.length){wrap.appendChild(el('div','empty','لا سجلات مطابقة.'));return}
    var tb=el('table','rec'),th=el('thead'),tr=el('tr');['الاسم','الهاتف','الموعد','الخدمة','المدفوع','الحالة'].forEach(function(h){tr.appendChild(el('th','',h))});th.appendChild(tr);tb.appendChild(th);
    var bd=el('tbody');rows.forEach(function(b){var r=el('tr','r');r.appendChild(el('td','n',b.name));r.appendChild(el('td','ph',b.phone));r.appendChild(el('td','',longDate(b.date)+' · '+t12(b.time)));r.appendChild(el('td','',b.service));
      r.appendChild(el('td','p',b.paidAmount?withCur(b.paidAmount):'—'));var st=el('td');st.appendChild(el('span','pill '+({'بانتظار التأكيد':'s0','بانتظار الحضور':'s1','مثبّت':'s2','ملغي':'s3'}[b.status]||'s1'),b.status));r.appendChild(st);
      r.onclick=function(){detailSheet(b)};bd.appendChild(r)});tb.appendChild(bd);wrap.appendChild(tb);
    var ft=el('div','hint','عدد السجلات: '+rows.length);ft.style.padding='8px 10px';wrap.appendChild(ft)}
  s.oninput=function(){A.rq=s.value;fillT()};fillT()}
function fmt0(n){return Number(n).toLocaleString('en-US')}

/* ---------- الإعدادات ---------- */""")
open('Admin.src.html', 'w', encoding='utf8').write(s)
print('admin ui ok')
