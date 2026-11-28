s = open('Index.src.html', encoding='utf8', newline='').read()
open('Index.src.before-ux2.html', 'w', encoding='utf8', newline='').write(s)


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


# ---- 1) WhatsApp FAB only after confirmation ----
rep('.hint.ok{', """#wa-fab{display:none!important}
body.fin #wa-fab{display:flex!important}
.hint.ok{""")

# ---- 2) finger hint over the hour wheel ----
rep("""<div class="wh"><div class="wt">الساعة</div><div class="wbox"><div class="wl" id="wl-h">'+hours+'</div></div></div>'""",
    """<div class="wh"><div class="wt">الساعة</div><div class="wbox"><div class="wl" id="wl-h">'+hours+'</div><div class="swh" id="swh" aria-hidden="true"><span class="fg">👆</span><span class="sw">اسحبي</span></div></div></div>'""")
rep("wheelBind($('wl-h'),'h');wheelBind($('wl-m'),'m');",
    "wheelBind($('wl-h'),'h');wheelBind($('wl-m'),'m');['touchstart','pointerdown','wheel','mousedown'].forEach(function(ev){box.addEventListener(ev,hideSwh,{passive:true,capture:true})});")
rep("function drawClock(list){", "function hideSwh(){var h=$('swh');if(h)h.style.display='none'}\nfunction drawClock(list){")
rep("function pickTime(t,quiet){", "function pickTime(t,quiet){hideSwh();")
css = """.swh{position:absolute;inset-inline:0;top:34px;height:80px;pointer-events:none;display:flex;flex-direction:column;align-items:center;justify-content:center;z-index:3}
.swh .fg{font-size:38px;line-height:1;filter:drop-shadow(0 6px 8px rgba(80,50,25,.45));animation:swfinger 1.7s ease-in-out infinite}
.swh .sw{margin-top:2px;padding:1px 10px;border-radius:10px;background:var(--bronze);color:#fff;font:700 12px Cairo,sans-serif;animation:swfade 1.7s ease-in-out infinite}
@keyframes swfinger{0%{transform:translateY(34px);opacity:0}15%{opacity:1}50%{transform:translateY(-26px);opacity:1}85%{opacity:1}100%{transform:translateY(34px);opacity:0}}
@keyframes swfade{0%,100%{opacity:.2}50%{opacity:1}}
.wheels{position:relative}
.wbox:before{content:"";position:absolute;inset:0;border-radius:14px;pointer-events:none;box-shadow:inset 0 22px 18px -14px #fff,inset 0 -22px 18px -14px #fff;z-index:2}
"""
rep('#wa-fab{display:none!important}', css + '#wa-fab{display:none!important}')

# ---- 3) confirm WhatsApp number ----
rep('<p class="hint err" id="pherr"',
    '''<label for="phone2">أعيدي كتابة رقم الواتساب للتأكيد <span>(حتى لا يحدث خطأ)</span></label><input id="phone2" type="tel" inputmode="numeric" pattern="[0-9]*" autocomplete="off" dir="ltr" style="text-align:right" placeholder="09XXXXXXXX">
      <p class="hint" id="p2msg" style="display:none"></p><p class="hint err" id="pherr"''')
rep("function stepOk(n){if(n===1)return !!S.service;if(n===2)return slotsOk();if(n===3)return nameOk()&&!!normPhone($('phone').value)&&!S.existing;",
    "function phoneMatch(){var a=normPhone($('phone').value),b=normPhone($('phone2').value);return !!a&&a===b}\nfunction stepOk(n){if(n===1)return !!S.service;if(n===2)return slotsOk();if(n===3)return nameOk()&&!!normPhone($('phone').value)&&(S.existing||phoneMatch())&&!S.existing;")
rep("!normPhone($('phone').value)?'اكتبي رقم واتساب صحيحاً':'بياناتكِ جاهزة ✓'",
    "!normPhone($('phone').value)?'اكتبي رقم واتساب صحيحاً':!phoneMatch()?'أعيدي كتابة الرقم للتأكيد':'بياناتكِ جاهزة ✓'")
rep("function phoneChanged(){", """function phone2Msg(){
  var m=$('p2msg'),v=$('phone2').value;if(!m)return;
  var c=cleanPhone(v);if(c!==v)$('phone2').value=c;
  if(!c){m.style.display='none';return}
  m.style.display='block';
  if(phoneMatch()){m.className='hint ok';m.textContent='✓ الرقمان متطابقان'}
  else if(normPhone(c)||c.replace(/\\D/g,'').length>=10){m.className='hint err';m.textContent='الرقمان غير متطابقين، تأكدي من الكتابة'}
  else{m.className='hint';m.textContent='أكملي كتابة الرقم…'}}
function phoneChanged(){phone2Msg();""")
rep("$('name').oninput=function(){nameHint();update()};", "$('name').oninput=function(){nameHint();update()};$('phone2').oninput=function(){phone2Msg();update()};")

# ---- 4) scroll-down cue ----
rep('<button type="button" id="timepill"', '<button type="button" id="sdcue" class="sdcue" style="display:none" aria-label="تابعي للأسفل"><span>تابعي للأسفل</span><i>⌄</i></button><button type="button" id="timepill"')
rep("function timePill(){", """function sdCue(){
  var c=$('sdcue');if(!c)return;
  var rest=document.documentElement.scrollHeight-(window.scrollY+window.innerHeight);
  var tp=$('timepill'),tpOn=tp&&tp.style.display!=='none';
  var show=WIZ&&!document.body.classList.contains('cat')&&rest>150&&!tpOn;
  c.style.display=show?'':'none'}
window.addEventListener('scroll',function(){sdCue()},{passive:true});window.addEventListener('resize',function(){sdCue()});
setInterval(sdCue,700);
function timePill(){""")
rep("function timePill(){", "function timePill(){sdCue();")
rep("$('timepill').onclick=function(){", "$('sdcue').onclick=function(){window.scrollBy({top:Math.round(window.innerHeight*.6),behavior:'smooth'})};\n$('timepill').onclick=function(){")
css2 = """.sdcue{position:fixed;inset-inline:0;margin:0 auto;width:max-content;bottom:122px;z-index:8;display:flex;flex-direction:column;align-items:center;gap:0;border:0;background:rgba(59,42,34,.92);color:#fff;border-radius:22px;padding:6px 18px 0;font:700 13px Cairo,sans-serif;box-shadow:0 8px 20px rgba(40,25,15,.4);cursor:pointer;animation:sdbob 1.5s ease-in-out infinite}
.sdcue i{font-style:normal;font-size:26px;line-height:.7;margin-top:-2px;color:#ffd9a0}
@keyframes sdbob{50%{transform:translateY(6px)}}
body.fin .sdcue{bottom:24px}
"""
rep('#wa-fab{display:none!important}', css2 + '#wa-fab{display:none!important}')

open('Index.src.html', 'w', encoding='utf8', newline='').write(s)
print('ux2 ok')
