EXACT_JS = r"""function fsExact(parts,on){var gp=fsSum(parts,on,fsNum),gd=fsSum(parts,on,fsDepNum),k=Object.keys(gd);if(k.length!==1)return null;var p=gp[k[0]],q=gd[k[0]];
  if(p.from||p.hi>p.lo||q.from||q.hi>q.lo)return null;return {k:k[0],tot:p.lo,min:q.lo}}
"""


def patch_fs(s):
    def rep(a, b):
        nonlocal s
        assert a in s, a[:70]
        s = s.replace(a, b, 1)
    rep("function fsCode(){", EXACT_JS + "function fsCode(){")
    rep("var price=fsComboPrice(parts,on),dep=fsComboDep(parts,on),status=d.pay==='sham'?'بانتظار التأكيد':'بانتظار الحضور';",
        """var price=fsComboPrice(parts,on),dep=fsComboDep(parts,on),status=d.pay==='sham'?'بانتظار التأكيد':'بانتظار الحضور';
  /* كم ستحوّل: العربون (الحد الأدنى)، أو كامل المبلغ، أو مبلغ بينهما. لا ينزل عن العربون أبداً */
  var choice='min',payAmount='';
  if(d.pay==='sham'){var ei=fsExact(parts,on);payAmount=dep;
    if(d.payChoice==='full'&&ei&&ei.tot>ei.min){choice='full';payAmount=price}
    else if(d.payChoice==='custom'){var n=Math.round(Number(d.payCustom));
      if(!ei||isNaN(n)||n<ei.min||n>ei.tot)return bad('المبلغ لا يقل عن '+(ei?ei.min:'العربون')+(ei?' ولا يزيد عن '+ei.tot:'')+'.');
      if(n===ei.tot&&ei.tot>ei.min){choice='full';payAmount=price}else if(n>ei.min){choice='custom';payAmount=String(n)+(ei.k==='$'?'$':'')}}}""")
    rep("price:price,deposit:dep,pay:d.pay,status:status};", "price:price,deposit:dep,payAmount:payAmount,payChoice:choice,pay:d.pay,status:status};")
    rep("pay:fsStr(d.pay),txn:fsStr(txn),status:fsStr(status),reg:fsStr(dmStamp(now))};", "pay:fsStr(d.pay),payChoice:fsStr(choice),payAmount:fsStr(payAmount),txn:fsStr(txn),status:fsStr(status),reg:fsStr(dmStamp(now))};")
    return s


f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-payamt.js', 'w', encoding='utf8').write(f)
open('fs_customer.js', 'w', encoding='utf8').write(patch_fs(f))

s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-payamt.html', 'w', encoding='utf8').write(s)
s = patch_fs(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep(".cathint{", """.payamt{margin:0 0 14px}
.payamt .po{display:flex;align-items:center;justify-content:space-between;gap:10px;width:100%;text-align:start;font:inherit;background:#fff;border:1.5px solid var(--line);border-radius:14px;padding:11px 14px;margin-top:8px;cursor:pointer;color:var(--brown)}
.payamt .po b{display:block;font-size:15.5px}.payamt .po small{display:block;color:var(--muted);font-size:13px}
.payamt .po em{font:700 16px Cairo,sans-serif;font-style:normal;white-space:nowrap}
.payamt .po[aria-pressed=true]{border-color:var(--bronze);background:#fbf3e6;box-shadow:0 0 0 3px rgba(168,123,79,.16)}
.payamt .cin{display:block;width:100%;margin-top:8px;font:inherit;font-size:17px;padding:10px 12px;border:1.5px solid var(--line);border-radius:12px;direction:ltr;text-align:right}
.cathint{""")
rep('<div id="shamBox" class="pbox" style="display:none">\n        <p class="ptitle">', '<div id="shamBox" class="pbox" style="display:none">\n        <div id="payamt" class="payamt" style="display:none"></div>\n        <p class="ptitle">')
rep('<div><span>دفعة التثبيت</span><b id="r-dp"></b></div>', '<div><span id="r-dpl">دفعة التثبيت</span><b id="r-dp"></b></div>')
# state + helpers (before update())
rep("function update(){\n  var ph=normPhone($('phone').value);", r"""S.payChoice='min';S.payCustom=0;
function amtInfo(){if(!S.service)return null;return fsExact(S.service.combo?S.service.parts:[S.service],S.offerActive)}
function unitAmt(n,k){return fmt(n)+' '+(k==='$'?'$':'ل.س')}
function payChosenLabel(){
  var di=depositInfo(S.service),ei=amtInfo();
  if(S.pay==='sham'&&ei){if(S.payChoice==='full'&&ei.tot>ei.min)return unitAmt(ei.tot,ei.k);
    if(S.payChoice==='custom'&&S.payCustom>=ei.min&&S.payCustom<=ei.tot)return unitAmt(S.payCustom,ei.k)}
  return di.amt+' '+di.cur}
function customOk(){var e=amtInfo();return !!(e&&S.payCustom>=e.min&&S.payCustom<=e.tot)}
function renderPayAmt(){
  var box=$('payamt');if(!box)return;var sig=S.pay+'|'+(S.service&&S.service.id)+'|'+S.payChoice+'|'+S.offerActive;if(box._sig===sig)return;box._sig=sig;
  box.innerHTML='';if(S.pay!=='sham'||!S.service){box.style.display='none';return}
  var ei=amtInfo();box.style.display='';box.appendChild(el('label','','كم تريدين أن تدفعي الآن؟'));
  if(!ei||ei.tot<=ei.min){box.appendChild(el('div','hint','تدفعين دفعة التثبيت المطلوبة، ويُحدَّد الباقي عند حضوركِ.'));return}
  [['min','العربون فقط','والباقي '+unitAmt(ei.tot-ei.min,ei.k)+' تدفعينه عند الحضور',unitAmt(ei.min,ei.k)],['full','المبلغ كاملاً','لا يتبقى عليكِ شيء',unitAmt(ei.tot,ei.k)],['custom','مبلغ آخر','أي مبلغ بين العربون والمبلغ الكامل','']].forEach(function(o){
    var b=el('button','po');b.type='button';b.setAttribute('aria-pressed',S.payChoice===o[0]);var l=el('div');l.appendChild(el('b','',o[1]));l.appendChild(el('small','',o[2]));b.appendChild(l);if(o[3])b.appendChild(el('em','',o[3]));
    b.onclick=function(){S.payChoice=o[0];if(o[0]!=='custom')S.payCustom=0;box._sig='';renderPayAmt();update()};box.appendChild(b)});
  if(S.payChoice==='custom'){var i=el('input','cin');i.type='number';i.inputMode='numeric';i.min=ei.min;i.max=ei.tot;i.placeholder='من '+fmt(ei.min)+' إلى '+fmt(ei.tot);if(S.payCustom)i.value=S.payCustom;
    i.oninput=function(){S.payCustom=Math.round(Number(i.value))||0;update()};box.appendChild(i);box.appendChild(el('div','hint','لا يقل عن '+unitAmt(ei.min,ei.k)+' ولا يزيد عن '+unitAmt(ei.tot,ei.k)+'.'))}}
function update(){
  var ph=normPhone($('phone').value);""")
rep("  var ok=S.service&&S.date&&S.time&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2;",
    "  var ok=S.service&&S.date&&S.time&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2&&(S.pay!=='sham'||S.payChoice!=='custom'||customOk());")
rep("  $('amt').textContent=S.service?depositInfo(S.service).amt+' '+depositInfo(S.service).cur:'';renderDep();",
    "  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();")
# reset the choice whenever the selected services change
rep("    S.service=S.sel.length?makeCombo(S.sel):null;S.time='';renderServices();renderSelbar();scheduleSave();",
    "    S.service=S.sel.length?makeCombo(S.sel):null;S.time='';S.payChoice='min';S.payCustom=0;renderServices();renderSelbar();scheduleSave();")
rep("  var req=call('bookAppointment',{serviceId:", "  var req=call('bookAppointment',{payChoice:S.payChoice,payCustom:S.payCustom,serviceId:")
rep("$('r-dp').textContent=withCur(r.deposit||r.price);", "$('r-dp').textContent=withCur(r.payAmount||r.deposit||r.price);$('r-dpl').textContent=r.payAmount?'المبلغ المحوَّل':'دفعة التثبيت';")
open('Index.src.html', 'w', encoding='utf8').write(s)

# admin adapter
a = open('../firebase/admin-adapter.js', encoding='utf8').read()
x = "deposit: d.deposit || '',\n  };"
assert x in a
a = a.replace(x, "deposit: d.deposit || '', payChoice: d.payChoice || 'min', payAmount: d.payAmount || '',\n  };", 1)
open('../firebase/admin-adapter.js', 'w', encoding='utf8').write(a)

# admin UI: the amount that must match the receipt
m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-payamt.html', 'w', encoding='utf8').write(m)
x = "  if(b.deposit&&b.status!=='ملغي'){var dp=el('div','dep');var l=el('div');l.appendChild(el('small','',pend?'المبلغ الواجب أن يطابق الوصل':'دفعة التثبيت المطلوبة'));dp.appendChild(l);dp.appendChild(el('b','',withCur(b.deposit)));d.appendChild(dp)}"
assert x in m
y = """  if(b.deposit&&b.status!=='ملغي'){var dp=el('div','dep');var l=el('div');var amt=(b.pay==='شام كاش'&&b.payAmount)?b.payAmount:b.deposit;
    l.appendChild(el('small','',pend?'المبلغ الواجب أن يطابق الوصل':(b.pay==='شام كاش'&&b.payAmount?'المبلغ المحوَّل':'دفعة التثبيت المطلوبة')));
    if(b.pay==='شام كاش'&&b.payChoice==='full')l.appendChild(el('small','','دفعت المبلغ كاملاً ✓'));
    else if(b.pay==='شام كاش'&&b.payChoice==='custom')l.appendChild(el('small','','أكثر من العربون (الحد الأدنى '+withCur(b.deposit)+')'));
    dp.appendChild(l);dp.appendChild(el('b','',withCur(amt)));d.appendChild(dp)}"""
m = m.replace(x, y, 1)
x = "if(b.deposit&&b.status!=='ملغي')r.appendChild(el('b','ra',withCur(b.deposit)));"
assert x in m
m = m.replace(x, "if(b.deposit&&b.status!=='ملغي')r.appendChild(el('b','ra',withCur((b.pay==='شام كاش'&&b.payAmount)?b.payAmount:b.deposit)));", 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)

# rules
r = open('../firebase/firestore.rules.tpl', encoding='utf8').read()
x = "'serviceId2', 'serviceName2'];"
assert x in r
r = r.replace(x, "'serviceId2', 'serviceName2', 'payChoice', 'payAmount'];", 1)
x = "        && d.pay in ['cash', 'sham']\n"
assert x in r
r = r.replace(x, x + """        && d.payChoice in ['min', 'full', 'custom']
        && d.payAmount is string && d.payAmount.size() <= 80
        // الحد الأدنى دائماً العربون: الحضور بلا مبلغ، وشام كاش إمّا العربون أو الكامل أو مبلغ أعلى
        && (d.pay == 'cash' ? (d.payChoice == 'min' && d.payAmount == '') : d.payAmount.size() >= 1)
        && (d.pay == 'sham' && d.payChoice == 'min' ? d.payAmount == d.deposit : true)
        && (d.payChoice == 'full' ? d.payAmount == d.price : true)
""", 1)
open('../firebase/firestore.rules.tpl', 'w', encoding='utf8').write(r)

# tests
t = open('../firebase/tests/rules.test.mjs', encoding='utf8').read()
x = "pay: 'cash', txn: '', status: 'بانتظار الحضور',"
assert x in t
t = t.replace(x, "pay: 'cash', payChoice: 'min', payAmount: '', txn: '', status: 'بانتظار الحضور',", 1)
x = "const sham = (over = {}) => booking({ pay: 'sham', status: 'بانتظار التأكيد', txn: '884211', ...over });"
assert x in t
t = t.replace(x, "const sham = (over = {}) => booking({ pay: 'sham', status: 'بانتظار التأكيد', txn: '884211', payChoice: 'min', payAmount: '600', ...over });", 1)
extra = """  'cash with a pay amount': () => book(anon(), booking({ payAmount: '600' })),
  'cash with choice full': () => book(anon(), booking({ payChoice: 'full', payAmount: '2000' })),
  'sham min with the wrong amount': () => book(anon(), sham({ payAmount: '100' }), receipt()),
  'sham full with the wrong amount': () => book(anon(), sham({ payChoice: 'full', payAmount: '1999' }), receipt()),
  'invalid pay choice': () => book(anon(), sham({ payChoice: 'half' }), receipt()),
  'sham with an empty pay amount': () => book(anon(), sham({ payChoice: 'custom', payAmount: '' }), receipt()),
"""
t = t.replace("  'code malformed':", extra + "  'code malformed':", 1)
t = t.replace("await t('accepted: today as the date'", """await t('accepted: sham paying the full amount', (async () => { await reset(); await assertSucceeds(book(anon(), sham({ payChoice: 'full', payAmount: '2000' }), receipt())); })());
await t('accepted: sham paying a custom amount above the deposit', (async () => { await reset(); await assertSucceeds(book(anon(), sham({ payChoice: 'custom', payAmount: '1200' }), receipt())); })());
await t('accepted: today as the date'""", 1)
open('../firebase/tests/rules.test.mjs', 'w', encoding='utf8').write(t)
print('ok')
