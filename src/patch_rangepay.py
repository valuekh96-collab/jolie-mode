PAYINFO_JS = r"""function fsPayInfo(parts,on){var gp=fsSum(parts,on,fsNum),gd=fsSum(parts,on,fsDepNum),k=Object.keys(gd);if(k.length!==1)return null;var p=gp[k[0]],q=gd[k[0]];
  var exact=!p.from&&p.hi<=p.lo&&!q.from&&q.hi<=q.lo;return {k:k[0],min:q.lo,tot:exact?p.lo:null}}
"""

OLD_CHOICE = """  var choice='min',payAmount='';
  if(d.pay==='sham'){var ei=fsExact(parts,on);payAmount=dep;
    if(d.payChoice==='full'&&ei&&ei.tot>ei.min){choice='full';payAmount=price}
    else if(d.payChoice==='custom'){var n=Math.round(Number(d.payCustom));
      if(!ei||isNaN(n)||n<ei.min||n>ei.tot)return bad('المبلغ لا يقل عن '+(ei?ei.min:'العربون')+(ei?' ولا يزيد عن '+ei.tot:'')+'.');
      if(n===ei.tot&&ei.tot>ei.min){choice='full';payAmount=price}else if(n>ei.min){choice='custom';payAmount=String(n)+(ei.k==='$'?'$':'')}}}"""

NEW_CHOICE = """  var choice='min',payAmount='';
  if(d.pay==='sham'){var ei=fsPayInfo(parts,on);payAmount=dep;
    if(d.payChoice==='full'&&ei&&ei.tot!=null&&ei.tot>ei.min){choice='full';payAmount=price}
    else if(d.payChoice==='custom'){var n=Math.round(Number(d.payCustom));
      if(!ei||isNaN(n)||n<ei.min||(ei.tot!=null&&n>ei.tot))return bad('المبلغ لا يقل عن '+(ei?ei.min:'العربون')+(ei&&ei.tot!=null?' ولا يزيد عن '+ei.tot:'')+'.');
      if(ei.tot!=null&&n===ei.tot&&ei.tot>ei.min){choice='full';payAmount=price}else if(ei.tot!=null&&n===ei.min){choice='min';payAmount=dep}else{choice='custom';payAmount=String(n)+(ei.k==='$'?'$':'')}}
    else if(ei&&ei.tot==null){choice='custom';payAmount=String(ei.min)+(ei.k==='$'?'$':'')}}   /* خدمة بسعر غير ثابت: العربون هو الحد الأدنى كرقم */"""


def patch_fs(s):
    def rep(a, b):
        nonlocal s
        assert a in s, a[:70]
        s = s.replace(a, b, 1)
    rep("function fsExact(", PAYINFO_JS + "function fsExact(")
    rep(OLD_CHOICE, NEW_CHOICE)
    return s


f = open('fs_customer.js', encoding='utf8').read()
open('fs_customer.before-rangepay.js', 'w', encoding='utf8').write(f)
open('fs_customer.js', 'w', encoding='utf8').write(patch_fs(f))

s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-rangepay.html', 'w', encoding='utf8').write(s)
s = patch_fs(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


rep("function amtOptions(){var e=amtInfo();return !!(e&&e.tot>e.min)}", "function amtOptions(){var e=amtInfo();return !!(e&&(e.tot==null||e.tot>e.min))}")
rep("function amtInfo(){if(!S.service)return null;return fsExact(S.service.combo?S.service.parts:[S.service],S.offerActive)}",
    "function amtInfo(){if(!S.service)return null;return fsPayInfo(S.service.combo?S.service.parts:[S.service],S.offerActive)}")
rep("function customOk(){var e=amtInfo();return !!(e&&S.payCustom>=e.min&&S.payCustom<=e.tot)}", "function customOk(){var e=amtInfo();return !!(e&&S.payCustom>=e.min&&(e.tot==null||S.payCustom<=e.tot))}")
rep("""  if(S.pay==='sham'&&ei){if(S.payChoice==='full'&&ei.tot>ei.min)return unitAmt(ei.tot,ei.k);
    if(S.payChoice==='custom'&&S.payCustom>=ei.min&&S.payCustom<=ei.tot)return unitAmt(S.payCustom,ei.k)}""",
    """  if(S.pay==='sham'&&ei){if(S.payChoice==='full'&&ei.tot!=null&&ei.tot>ei.min)return unitAmt(ei.tot,ei.k);
    if(S.payChoice==='custom'&&customOk())return unitAmt(S.payCustom,ei.k);
    if(ei.tot==null&&S.payChoice==='min')return unitAmt(ei.min,ei.k)}""")
# chooser: no "full" when the final price is not fixed; custom has no ceiling then
rep("""  if(!ei||ei.tot<=ei.min){box.appendChild(el('div','hint','تدفعين دفعة التثبيت المطلوبة، ويُحدَّد الباقي عند حضوركِ.'));return}
  [['min','العربون فقط','والباقي '+unitAmt(ei.tot-ei.min,ei.k)+' تدفعينه عند الحضور',unitAmt(ei.min,ei.k)],['full','المبلغ كاملاً','لا يتبقى عليكِ شيء',unitAmt(ei.tot,ei.k)],['custom','مبلغ آخر','أي مبلغ بين العربون والمبلغ الكامل','']].forEach(function(o){""",
    """  if(!ei||(ei.tot!=null&&ei.tot<=ei.min)){box.appendChild(el('div','hint','تدفعين دفعة التثبيت المطلوبة، ويُحدَّد الباقي عند حضوركِ.'));return}
  var fixed=ei.tot!=null,opts=[['min','العربون فقط',fixed?'والباقي '+unitAmt(ei.tot-ei.min,ei.k)+' تدفعينه عند الحضور':'السعر النهائي يحدّده الصالون، والباقي يُدفع عند الحضور',unitAmt(ei.min,ei.k)]];
  if(fixed)opts.push(['full','المبلغ كاملاً','لا يتبقى عليكِ شيء',unitAmt(ei.tot,ei.k)]);
  opts.push(['custom','مبلغ آخر',fixed?'أي مبلغ بين العربون والمبلغ الكامل':'أي مبلغ لا يقل عن العربون','']);
  opts.forEach(function(o){""")
rep("""  if(S.payChoice==='custom'){var i=el('input','cin');i.type='number';i.inputMode='numeric';i.min=ei.min;i.max=ei.tot;i.placeholder='من '+fmt(ei.min)+' إلى '+fmt(ei.tot);""",
    """  if(S.payChoice==='custom'){var i=el('input','cin');i.type='number';i.inputMode='numeric';i.min=ei.min;if(fixed)i.max=ei.tot;i.placeholder=fixed?('من '+fmt(ei.min)+' إلى '+fmt(ei.tot)):('لا يقل عن '+fmt(ei.min));""")
rep("""box.appendChild(el('div','hint','لا يقل عن '+unitAmt(ei.min,ei.k)+' ولا يزيد عن '+unitAmt(ei.tot,ei.k)+'.'))}}""",
    """box.appendChild(el('div','hint',fixed?('لا يقل عن '+unitAmt(ei.min,ei.k)+' ولا يزيد عن '+unitAmt(ei.tot,ei.k)+'.'):('لا يقل عن '+unitAmt(ei.min,ei.k)+'.')))}}""")
open('Index.src.html', 'w', encoding='utf8').write(s)

# admin: only say "more than the deposit" when it really is
m = open('Admin.src.html', encoding='utf8').read()
open('Admin.src.before-rangepay.html', 'w', encoding='utf8').write(m)
x = "    else if(b.pay==='شام كاش'&&b.payChoice==='custom')l.appendChild(el('small','','أكثر من العربون (الحد الأدنى '+withCur(b.deposit)+')'));"
assert x in m
m = m.replace(x, "    else if(b.pay==='شام كاش'&&b.payChoice==='custom'&&numOf(b.payAmount)>numOf(b.deposit))l.appendChild(el('small','','أكثر من العربون (الحد الأدنى '+withCur(b.deposit)+')'));", 1)
open('Admin.src.html', 'w', encoding='utf8').write(m)
print('ok')
