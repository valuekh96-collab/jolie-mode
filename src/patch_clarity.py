s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-clarity.html', 'w', encoding='utf8').write(s)
f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-clarity.js', 'w', encoding='utf8').write(f)


def rep(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


# ================================================================ CSS
rep(".cathint{", r"""/* ===== شاشة أولى مختصرة + خطوات الدفع الواضحة ===== */
body.wiz .hero{padding:6px 0 0}
body.wiz .mirror{width:104px;height:104px}
body.wiz .ring{width:104px;height:104px}
body.wiz .hero .logo{width:44px;height:44px;bottom:-20px;border-width:3px}
body.wiz .hero h1{font-size:26px;margin:26px 0 0}
body.wiz .hero p,body.wiz .orn{display:none}
body.wiz .offer{padding:5px 10px}
body.wiz .offer .row{gap:4px 10px;flex-wrap:wrap;justify-content:center}
body.wiz .offer .txt{text-align:center}
body.wiz .offer .tag{display:none!important}
body.wiz .offer .cdw{display:flex;align-items:center;gap:6px}
body.wiz .offer .cdl{display:inline;font-size:11.5px;margin:0}
body.wiz .cd{gap:7px}
body.wiz .cd div,body.wiz .cd.live div:last-child{min-width:0;background:none;border:0;padding:0;display:flex;align-items:baseline;gap:2px;animation:none}
body.wiz .cd b{font-size:14px}
body.wiz .cd small{font-size:11px;color:#e8d3ae}
body.wiz.nobar #bar{display:none}
body.wiz.nobar .wa-fab{bottom:20px}
body.wiz.nobar .wrap{padding-bottom:70px}
.pay .tx small.two{display:block;line-height:1.75;color:var(--brown2);font-size:14px}
.pay .tx small.two span{display:block}
.pay .tx small.two b{font:700 15px Cairo,sans-serif;color:var(--brown)}
.pay[aria-disabled=true]{opacity:.55}
.pstep{display:flex;align-items:center;gap:8px;margin:14px 0 8px;font:700 16px Cairo,Tajawal,sans-serif;color:var(--brown)}
.pstep i{flex:none;width:26px;height:26px;border-radius:50%;display:grid;place-items:center;background:var(--bronze);color:#fff;font:700 14px Cairo,sans-serif;font-style:normal}
.cashnote2{margin:0 0 10px;padding:10px 12px;border:1.5px solid #e3c9a0;border-radius:12px;background:#fff8ea;font-size:13.5px;line-height:1.75;color:var(--brown2)}
.d.prec{position:relative}
.d.prec:after{content:"";position:absolute;bottom:3px;left:50%;width:5px;height:5px;margin-left:-2.5px;border-radius:50%;background:var(--bronze)}
.cathint{""")

# ================================================================ HTML
rep("<b>الدفع بالحضور إلى الصالون</b><small>ادفعي عند زيارتكِ لنا يومي 8 و9 كانون الأول فقط</small>",
    '<b>ادفعي دفعة التثبيت في الصالون</b><small class="two" id="cash-sub">اختاري خدمة وموعداً لتظهر المبالغ</small>')
rep('<div id="cashBox" class="pbox" style="display:none">', '<p class="hint err" id="cash-block" style="display:none"></p>\n      <div id="cashBox" class="pbox" style="display:none">')
rep('<p class="ptitle">ادفعي <em id="amt"></em> عبر شام كاش</p>',
    '<h4 class="pstep"><i>2</i>افتحي شام كاش أو احفظي الرمز</h4><p class="ptitle">افتحي تطبيق شام كاش من هاتفكِ وحوّلي <em id="amt"></em></p>')
rep('<label style="margin-top:16px">ارفعي صورة وصل الدفع <span>(مطلوبة)</span></label>',
    '<h4 class="pstep" style="margin-top:20px"><i>3</i>ارفعي الوصل</h4><label>صورة وصل التحويل <span>(مطلوبة)</span></label>')
rep('<button type="button" id="qrsave">حفظ الرمز في الهاتف</button>', '<button type="button" id="qrsave">احفظي رمز الدفع</button>')
rep('<input id="name" autocomplete="name" maxlength="80" placeholder="اسمكِ الكريم"></div>',
    '<input id="name" autocomplete="name" maxlength="80" placeholder="اسمكِ الكريم"><p class="hint err" id="nmerr" style="display:none">اكتبي اسمكِ (حرفان على الأقل).</p></div>')
rep('<p class="hint err" id="pherr" style="display:none">اكتبي رقماً من 10 أرقام يبدأ بـ 09 (يمكنكِ الكتابة بالأرقام العربية أو الإنجليزية).</p>',
    '<p class="hint err" id="pherr" style="display:none">أكملي رقم واتساب من 10 أرقام، مثل 09XXXXXXXX</p>')
rep('<div id="slotbar" class="slotbar"></div>', '<div id="slotbar" class="slotbar"></div>\n      <div id="cashnote2" class="cashnote2" style="display:none"></div>')

# ================================================================ JS: payment-day rules, wording, bar timing
rep("function amtOptions(){", r"""function payCfg(){return (S.setup&&S.setup.pay)||{}}
function dmTxt(d){var p=parts(d);return p.d+' '+MONTHS[p.m-1]}
function rangeTxt(){var f=payCfg().cashFrom||'',t=payCfg().cashTo||'';
  if(f&&t&&f!==t){var a=parts(f),b=parts(t);if(a.m===b.m&&b.d===a.d+1)return 'يومي '+a.d+' و'+b.d+' '+MONTHS[a.m-1];return 'من '+dmTxt(f)+' إلى '+dmTxt(t)}
  return f?('يوم '+dmTxt(f)):(t?('حتى '+dmTxt(t)):'')}
/* سبب تعذّر دفع التثبيت في الصالون لهذا الحجز (فارغ = ممكن) */
function cashBlock(){
  var f=payCfg().cashFrom||'',t=payCfg().cashTo||'';if(!f&&!t)return '';
  var ds=[S.slots[0]&&S.slots[0].date];if(S.split&&S.service&&S.service.combo)ds.push(S.slots[1]&&S.slots[1].date);
  if(f&&ds.some(function(x){return x&&x<f}))return 'موعدكِ يسبق '+dmTxt(f)+'، وهو أول يوم يمكنكِ فيه تثبيت الحجز في الصالون. اختاري شام كاش أو غيّري الموعد.';
  if(t&&S.setup&&S.setup.today>t)return 'انتهت أيام تثبيت الحجز في الصالون ('+rangeTxt()+'). اختاري شام كاش.';
  return ''}
function renderCashNote2(){
  var b=$('cashnote2');if(!b)return;var f=payCfg().cashFrom||'',t=payCfg().cashTo||'';
  if(!WIZ||(!f&&!t)){b.style.display='none';return}
  b.style.display='';b.innerHTML='';
  b.appendChild(document.createTextNode('دفع دفعة التثبيت في الصالون متاح '+rangeTxt()+' فقط'+(f?('، فيجب أن يكون الموعد في '+dmTxt(f)+' أو بعده'):'')+'. أما الدفع عبر شام كاش فيناسب أي موعد.'));
  if(f){var n=el('div','');n.style.marginTop='4px';n.style.color='#74502a';n.textContent='● الأيام المعلَّمة بنقطة (قبل '+dmTxt(f)+'): شام كاش فقط.';b.appendChild(n)}}
function renderCashOpt(){
  var sm=$('cash-sub');if(!sm)return;var blk=cashBlock(),pc=$('pay-cash');
  pc.setAttribute('aria-disabled',blk?'true':'false');
  var hb=$('cash-block');hb.textContent=blk;hb.style.display=blk?'block':'none';
  if(blk&&S.pay==='cash'){S.pay='';pc.setAttribute('aria-pressed','false');$('cashBox').style.display='none'}
  if(!S.service){sm.textContent='اختاري خدمة وموعداً لتظهر المبالغ';return}
  var ei=amtInfo(),di=depositInfo(S.service),l1=ei?unitAmt(ei.min,ei.k):(di.amt+' '+di.cur);
  sm.innerHTML='';var a=el('span');a.appendChild(el('b','',l1));a.appendChild(document.createTextNode(' لتثبيت الموعد'));sm.appendChild(a);
  var b=el('span');
  if(ei&&ei.tot!=null&&ei.tot>ei.min){b.appendChild(el('b','',unitAmt(ei.tot-ei.min,ei.k)));b.appendChild(document.createTextNode(' يوم الخدمة'))}
  else if(ei&&ei.tot!=null)b.appendChild(document.createTextNode('لا يتبقى شيء يوم الخدمة'));
  else b.appendChild(document.createTextNode('الباقي يُحدَّد يوم الخدمة'));
  sm.appendChild(b)}
function amtOptions(){""")
rep("function selectPay(p){\n  S.pay=p;", "function selectPay(p){\n  if(p==='cash'&&cashBlock()){renderCashOpt();return}\n  S.pay=p;")
rep("  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();renderWallet();",
    "  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();renderWallet();renderCashOpt();")
# bar: hidden on the first screen until a service is chosen; the next button names what comes next
rep("    $('wz-next').style.display=n<4?'':'none';$('wz-next').disabled=!stepOk(n);",
    "    document.body.classList.toggle('nobar',n===1&&!S.service);\n    $('wz-next').textContent=['','اختاري الموعد','أدخلي بياناتكِ','اختاري طريقة الدفع'][n]||'متابعة';\n    $('wz-next').style.display=n<4?'':'none';$('wz-next').disabled=!stepOk(n);")
# step 2 notice + marked days
rep("  if(n===2){renderSlotbar();drawCal();loadTimes()}", "  if(n===2){renderSlotbar();renderCashNote2();drawCal();loadTimes()}")
rep("b=el('button','d'+(k===S.setup.today?' today':''),d);", "b=el('button','d'+(k===S.setup.today?' today':'')+((payCfg().cashFrom&&k<payCfg().cashFrom)?' prec':''),d);")
# step 1 of the payment: choose the amount (numbered like the instructions)
rep("var ei=amtInfo();box.style.display='';box.appendChild(el('label','',(ei&&ei.tot>ei.min)?'كم تريدين أن تدفعي الآن؟ اختاري لتظهر طريقة الدفع':'المبلغ المطلوب'));",
    "var ei=amtInfo();box.style.display='';var hd=el('h4','pstep');hd.appendChild(el('i','','1'));hd.appendChild(document.createTextNode(amtOptions()?'اختاري المبلغ الذي ستدفعينه الآن':'المبلغ المطلوب'));box.appendChild(hd);")
# wallet: payment identifier wording
rep("if(pc.shamAccount)rows.push(['رقم الحساب',pc.shamAccount,pc.shamAccount,'رقم الحساب']);", "if(pc.shamAccount)rows.push(['معرّف الدفع',pc.shamAccount,pc.shamAccount,'معرّف الدفع',null,'نسخ معرّف الدفع']);")
rep("var b=el('button','','نسخ');b.type='button';b.onclick=function(){copyText(r[2],r[3])};", "var b=el('button','',r[5]||'نسخ');b.type='button';b.onclick=function(){copyText(r[2],r[3])};")
# name: correction message under its own field
rep("$('name').onblur=function(){this.value=this.value.replace(/\\s+/g,' ').trim();update()};",
    "$('name').onblur=function(){this.value=this.value.replace(/\\s+/g,' ').trim();$('nmerr').style.display=this.value&&this.value.length<2?'block':(this.value?'none':'block');update()};\n$('name').addEventListener('input',function(){$('nmerr').style.display='none'});")
# the public setup carries the payment-day window
def fs_patch(src, in_html):
    def r2(a, b):
        nonlocal src
        assert a in src, a[:80]
        src = src.replace(a, b, 1)
    r2("shamAccount:p.shamAccount||'',cashNote:p.cashNote||''", "shamAccount:p.shamAccount||'',cashFrom:p.cashFrom||'',cashTo:p.cashTo||'',cashNote:p.cashNote||''")
    r2("  if(date2&&(!/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(date2)||!/^[0-9]{2}:(00|30)$/.test(time2)))return bad('اختاري موعد الخدمة الثانية.');",
       """  if(date2&&(!/^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(date2)||!/^[0-9]{2}:(00|30)$/.test(time2)))return bad('اختاري موعد الخدمة الثانية.');
  var pcf=(S.setup&&S.setup.pay)||{};
  if(d.pay==='cash'){var cf=pcf.cashFrom||'',ct=pcf.cashTo||'';
    if(cf&&(String(d.date)<cf||(date2&&date2<cf)))return bad('موعدكِ يسبق أول يوم لتثبيت الحجز في الصالون. اختاري شام كاش أو موعداً بعد ذلك.');
    if(ct&&S.setup&&S.setup.today>ct)return bad('انتهت أيام تثبيت الحجز في الصالون. اختاري شام كاش.')}""")
    return src


s = fs_patch(s, True)
f = fs_patch(f, False)
open('fs_customer.js', 'w', encoding='utf8').write(f)
open('Index.src.html', 'w', encoding='utf8').write(s)

# ================================================================ admin: dates of the in-salon confirmation window
m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-clarity.html', 'w', encoding='utf8').write(m)
x = "  var dl=field('مهلة التثبيت بالحضور (تُكتب في رسالة التذكير)','text',s.deadline,{hint:'مثال: خلال يومي 8 و 9 كانون الأول'});d.appendChild(dl.w);"
assert x in m
m = m.replace(x, x + """
  var cf=field('أول يوم يمكن فيه تثبيت الحجز في الصالون','date',s.cashFrom||'',{hint:'لا تقبل الصفحة دفع التثبيت في الصالون لموعد يسبق هذا اليوم (شام كاش يبقى متاحاً). اتركيه فارغاً لإلغاء القيد.'});d.appendChild(cf.w);
  var ct=field('آخر يوم يمكن فيه تثبيت الحجز في الصالون','date',s.cashTo||'',{hint:'بعد هذا اليوم لا يُقبل الدفع في الصالون.'});d.appendChild(ct.w);""", 1)
x = "doSave(b,{qr:q.i.value,shamName:nm.i.value,shamAccount:ac.i.value,"
assert x in m
m = m.replace(x, "doSave(b,{qr:q.i.value,shamName:nm.i.value,shamAccount:ac.i.value,cashFrom:cf.i.value,cashTo:ct.i.value,", 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)

a = open('../firebase/admin-adapter.js', encoding='utf8').read()
open('../firebase/admin-adapter.before-clarity.js', 'w', encoding='utf8').write(a)
x = "    if (s.shamAccount != null) pay.shamAccount = txt('shamAccount', 80);"
assert x in a
a = a.replace(x, x + """
    ['cashFrom', 'cashTo'].forEach((k) => { if (s[k] != null) { const v = txt(k, 10); need(v === '' || /^20[0-9]{2}-[0-9]{2}-[0-9]{2}$/.test(v), 'التاريخ غير صالح.'); pay[k] = v; } });
    need(!(pay.cashFrom && pay.cashTo && pay.cashFrom > pay.cashTo), 'آخر يوم يجب أن يكون بعد أول يوم.');""", 1)
x = "return { qr: u, shamName: p.shamName || '', shamAccount: p.shamAccount || '',"
assert x in a
a = a.replace(x, "return { qr: u, shamName: p.shamName || '', shamAccount: p.shamAccount || '', cashFrom: p.cashFrom || '', cashTo: p.cashTo || '',", 1)
open('../firebase/admin-adapter.js', 'w', encoding='utf8').write(a)

# ================================================================ rules + tests
r = open('../firebase/firestore.rules.tpl', encoding='utf8').read()
open('../firebase/firestore.rules.before-clarity.tpl', 'w', encoding='utf8').write(r)
x = "        && d.pay in ['cash', 'sham']\n"
assert x in r
r = r.replace(x, x + """        // الدفع في الصالون: لا موعد يسبق أول يوم للتثبيت، ولا حجز بعد انتهاء أيام التثبيت
        && (d.pay == 'sham' || (
              (c.pay.get('cashFrom', '') == '' || (d.date >= c.pay.get('cashFrom', '') && (d.date2 == '' || d.date2 >= c.pay.get('cashFrom', ''))))
              && (c.pay.get('cashTo', '') == '' || todayStr() <= c.pay.get('cashTo', ''))))
""", 1)
open('../firebase/firestore.rules.tpl', 'w', encoding='utf8').write(r)

t = open('../firebase/tests/rules.test.mjs', encoding='utf8').read()
open('../firebase/tests/rules.test.before-clarity.mjs', 'w', encoding='utf8').write(t)
x = "await t('accepted: today as the date'"
assert x in t
t = t.replace(x, """const payOver = (o) => ({ pay: { qr: '', shamName: '', cashNote: 'x', depPct: 30, ...o } });
await t('cash before the first in-salon day is refused', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertFails(book(anon(), booking({ date: day(3) }))); })());
await t('cash on the first in-salon day is accepted', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertSucceeds(book(anon(), booking({ date: day(5) }))); })());
await t('the second appointment must not precede it either', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertFails(book(anon(), booking({ date: day(5), serviceId2: 'cut', serviceName2: 'قص', date2: day(4), time2: '10:00' }))); })());
await t('shamcash is allowed before that day', (async () => { await reset(payOver({ cashFrom: day(5), cashTo: day(6) })); await assertSucceeds(book(anon(), sham({ date: day(3) }), receipt())); })());
await t('cash after the in-salon days ended is refused', (async () => { await reset(payOver({ cashFrom: day(-3), cashTo: day(-1) })); await assertFails(book(anon(), booking({ date: day(3) }))); })());
await t('shamcash still works after those days', (async () => { await reset(payOver({ cashFrom: day(-3), cashTo: day(-1) })); await assertSucceeds(book(anon(), sham({ date: day(3) }), receipt())); })());
await t('no window configured: cash is unrestricted', (async () => { await reset(); await assertSucceeds(book(anon(), booking({ date: day(1) }))); })());
await t('accepted: today as the date'""", 1)
open('../firebase/tests/rules.test.mjs', 'w', encoding='utf8').write(t)
print('clarity ok')
