s = open('Index.src.html', encoding='utf8').read()
open('Index.src.before-clock.html', 'w', encoding='utf8').write(s)
frag = open('clock_frag.js', encoding='utf8').read()

def rep(a, b):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, 1)

# HTML
rep('<div id="times" class="times"></div><p id="thint" class="hint">',
    '<div id="clockbox"></div><details class="alltimes" id="alltimes"><summary>عرض كل الأوقات المتاحة كقائمة</summary><div id="times" class="times"></div></details><p id="thint" class="hint">')
# clear
rep("drawCal();$('times').innerHTML='';if(S.date)loadTimes();",
    "drawCal();$('times').innerHTML='';clockClear();if(S.date)loadTimes();")
# loadTimes: use pickTime + draw clock
old_start = "  list.forEach(function(t){var b=el('button','t',t12(t));b.type='button';b.dataset.t=t;b.setAttribute('aria-pressed',S.time===t);\n    b.onclick=function(){S.time=t;"
i = s.index(old_start)
j = s.index("    box.appendChild(b)});\n}", i) + len("    box.appendChild(b)});\n}")
new = ("  list.forEach(function(t){var b=el('button','t',t12(t));b.type='button';b.dataset.t=t;b.setAttribute('aria-pressed',S.time===t);\n"
       "    b.onclick=function(){pickTime(t,false)};\n    box.appendChild(b)});\n  drawClock(list);\n}\n" + frag)
s = s[:i] + new + s[j:]
rep("if(!list.length){h.textContent='لا أوقات متاحة في هذا اليوم. جرّبي يوماً آخر.';return}",
    "if(!list.length){clockClear();h.textContent='لا أوقات متاحة في هذا اليوم. جرّبي يوماً آخر.';return}")
# CSS
css = """.alltimes{margin-top:10px}.alltimes summary{cursor:pointer;color:var(--bronze-d);font-size:14px;text-align:center;padding:8px;list-style:none}.alltimes summary::-webkit-details-marker{display:none}.alltimes[open] summary{margin-bottom:8px}
.c-wrap{display:flex;flex-direction:column;align-items:center;margin:4px 0 8px}
.c-read{font-size:26px;font-weight:700;color:var(--muted);min-height:42px;line-height:42px;padding:0 22px;border-radius:21px;background:#fff;border:1.5px dashed var(--line);margin-bottom:8px}
.c-read.ok{color:var(--bronze-d);border:1.5px solid var(--bronze);background:#fff8ec}
#c-svg{width:min(80vw,280px);height:auto;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none;outline:none;filter:drop-shadow(0 8px 16px rgba(80,50,30,.18))}
#c-svg:focus-visible{outline:3px solid var(--bronze);outline-offset:4px;border-radius:50%}
#c-svg .face{fill:#fffdf8;stroke:var(--bronze);stroke-width:3}
#c-svg .rim{fill:none;stroke:var(--line);stroke-width:1}
#c-svg .tk{stroke:#bfae94;stroke-width:1}#c-svg .tk.big{stroke:var(--brown2);stroke-width:2}
#c-svg .cn{font:700 17px Cairo,sans-serif;fill:var(--brown)}#c-svg .cn.off{fill:#c9bca8;font-weight:400}
#c-svg .mm{font:600 10px Cairo,sans-serif;fill:var(--bronze-d)}
#c-svg .hand{stroke-linecap:round}#c-svg .hr{stroke:var(--brown);stroke-width:7}#c-svg .mn{stroke:var(--bronze);stroke-width:4}
#c-svg .knob{stroke:#fff;stroke-width:2}#c-svg .hk{fill:var(--brown)}#c-svg .mk{fill:var(--bronze)}
#c-svg .cap{fill:var(--brown);stroke:#fff;stroke-width:2}
#c-svg:not(.on) #c-hr,#c-svg:not(.on) #c-mn{opacity:.4}
#c-svg.nope{animation:cnope .3s}@keyframes cnope{25%{transform:translateX(-5px)}75%{transform:translateX(5px)}}
.c-help{color:var(--muted);font-size:14px;text-align:center;margin:8px 0 2px}
.c-lb{margin:10px 0 5px;font-size:14px}
.c-in{width:min(100%,280px);font:inherit;font-size:18px;text-align:center;padding:12px;border:1.5px solid var(--line);border-radius:12px;background:#fff;color:var(--brown)}
.c-in:focus{outline:2px solid var(--bronze);border-color:var(--bronze)}
.c-msg{min-height:22px;font-size:14px;margin-top:6px;text-align:center}.c-msg.err{color:var(--err)}.c-msg.ok{color:var(--ok)}
"""
rep(".hint{color:var(--muted)", css + ".hint{color:var(--muted)")
open('Index.src.html', 'w', encoding='utf8').write(s)
print('clock ok')
