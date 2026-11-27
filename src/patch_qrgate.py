s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-qrgate.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)


# wrap everything after the amount chooser (QR, receipt, transaction number) in a gate
rep('        <p class="ptitle">ادفعي <em id="amt"></em> عبر شام كاش</p>', '        <div id="shamPay" style="display:none">\n        <p class="ptitle">ادفعي <em id="amt"></em> عبر شام كاش</p>')
rep('placeholder="رقم الحوالة أو العملية">\n      </div>', 'placeholder="رقم الحوالة أو العملية">\n        </div>\n      </div>')
# no amount is pre-selected: she must choose one first
rep("S.payChoice='min';S.payCustom=0;\nfunction amtInfo(){", """S.payChoice='';S.payCustom=0;
function amtOptions(){var e=amtInfo();return !!(e&&e.tot>e.min)}
/* طريقة الدفع (الرمز والوصل) لا تظهر حتى تحدّد الزبونة المبلغ: العربون، أو الكامل، أو مبلغاً ضمن الحدّين */
function payChosen(){if(S.pay!=='sham'||!S.service)return false;if(!amtOptions())return true;return S.payChoice==='min'||S.payChoice==='full'||(S.payChoice==='custom'&&customOk())}
function amtInfo(){""")
rep("  box.innerHTML='';if(S.pay!=='sham'||!S.service){box.style.display='none';return}\n  var ei=amtInfo();box.style.display='';box.appendChild(el('label','','كم تريدين أن تدفعي الآن؟'));",
    "  box.innerHTML='';if(S.pay!=='sham'||!S.service){box.style.display='none';return}\n  var ei=amtInfo();box.style.display='';box.appendChild(el('label','','كم تريدين أن تدفعي الآن؟ اختاري لتظهر طريقة الدفع'));")
rep("  var ok=S.service&&S.date&&S.time&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2&&(S.pay!=='sham'||S.payChoice!=='custom'||customOk());",
    "  var ok=S.service&&S.date&&S.time&&ph&&payOk&&!S.existing&&$('name').value.trim().length>=2&&(S.pay!=='sham'||payChosen());")
rep("  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();",
    """  $('amt').textContent=S.service?payChosenLabel():'';renderDep();renderPayAmt();
  var gate=$('shamPay'),open=payChosen();if(gate){var was=gate.style.display!=='none';gate.style.display=open?'':'none';
    if(open&&!was&&gate.dataset.seen!=='1'){gate.dataset.seen='1';setTimeout(function(){gate.scrollIntoView({behavior:'smooth',block:'start'})},120)}if(!open)gate.dataset.seen=''}""")
# choice resets to "none" when the services change
rep("S.time='';S.payChoice='min';S.payCustom=0;renderServices();renderSelbar();scheduleSave();", "S.time='';S.payChoice='';S.payCustom=0;renderServices();renderSelbar();scheduleSave();")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('ok')
