s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-dock2.html', 'w', encoding='utf8').write(s)


def rep(a, b):
    global s
    assert a in s, a[:60]
    s = s.replace(a, b, 1)


rep('<div class="offer" id="offer"><div class="in">', '<div id="topdock"><div class="offer" id="offer"><div class="in">')
rep('<div class="bulbs" id="obulbs" aria-hidden="true"></div>\n</div></div>\n<div class="wrap">',
    '<div class="bulbs" id="obulbs" aria-hidden="true"></div>\n</div></div>\n<div class="stepstrip" id="stepstrip"><div class="in"><div class="steps" id="steps"></div></div></div></div>\n<div class="wrap">')
rep('<div class="bar" id="bar"><div class="in"><div class="steps" id="steps"></div><p class="sum"', '<div class="bar" id="bar"><div class="in"><p class="sum"')
rep('id="wz-back" style="display:none" aria-label="رجوع">رجوع</button>', 'id="wz-back" style="display:none" aria-label="رجوع">→ رجوع</button>')

css = """/* ===== تصميم هادئ: خط مراحل رفيع في الأعلى + شريط إجراء نحيف في الأسفل ===== */
#topdock{position:sticky;top:0;z-index:9}
#topdock .offer{position:static}
.stepstrip{background:rgba(255,253,248,.97);border-bottom:1px solid var(--line);padding:7px 16px 6px;display:none}
body.wiz .stepstrip{display:block}
.stepstrip .in{max-width:640px;margin:0 auto}
.stepstrip .steps{display:flex;gap:6px;margin:0}
.stepstrip .steps .st{flex:1;display:flex;flex-direction:column;align-items:stretch;gap:3px;padding:0;color:#8a7a68;font-size:11.5px;text-align:center;background:none;border:0;font:inherit;font-size:11.5px;cursor:default}
.stepstrip .steps .st i{display:none}
.stepstrip .steps .st:before{content:"";display:block;height:3px;border-radius:2px;background:#e6dac6;box-shadow:none}
.stepstrip .steps .st:after{content:none!important}
.stepstrip .steps .st.ok:before{background:var(--bronze)}
.stepstrip .steps .st.on:before{background:linear-gradient(90deg,#e8c48a,var(--bronze));box-shadow:none}
.stepstrip .steps .st.ok span:before{content:"✓ ";color:var(--bronze-d)}
.stepstrip .steps .st.on{color:var(--brown);font-weight:700}
.stepstrip .steps .st.go{cursor:pointer}
.bar{left:0!important;right:0!important;inset-inline:0!important;bottom:0!important;border-radius:0!important;border:0!important;border-top:1px solid var(--line)!important;background:rgba(255,253,248,.97)!important;color:var(--brown)!important;box-shadow:0 -6px 18px rgba(80,55,35,.08)!important;padding:7px 14px calc(9px + env(safe-area-inset-bottom))!important;backdrop-filter:blur(8px)!important}
.bar .sum{margin:0 0 6px;font-size:12.5px;color:var(--muted);text-align:center;line-height:1.3}
.bar .sum b{color:var(--bronze-d)}
.bar .sum .lnk,.bar .sum a,.bar .sum button{color:var(--bronze-d)}
.bar .brow{gap:12px;align-items:center}
.bar .back{min-width:0;padding:8px 4px;border:0!important;background:none!important;color:var(--muted)!important;font-size:14px;border-radius:8px}
.bar .brow .go,.bar #wz-next{height:48px;border-radius:14px;font-size:17px;color:#fff;background:linear-gradient(180deg,#b88a5a,#8f6638);box-shadow:0 4px 12px rgba(120,80,40,.3)}
.bar .brow .go:after,.bar #wz-next:after{content:"  ←"}
.bar #wz-next:not(:disabled){animation:none}
.bar .brow .go:disabled,.bar #wz-next:disabled{color:#fff;background:#cdbfae;box-shadow:none}
body.wiz .wrap{padding-bottom:120px}
"""
rep(".hint.ok{", css + ".hint.ok{")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('dock2 ok')
