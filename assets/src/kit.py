"""Small HTML helpers shared by build_html.py (bar figures, terminal, flow)."""
import json, html

HEAD = '<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>{css}</style></head><body>'

def bar_fig(title, sub, items, w, h, color, unit="", note=""):
    """items: [(label, value, shown_text, optional colour)] -> horizontal bar chart page."""
    top = max(v for _, v, *_ in items) or 1
    rows = "".join(
        f'<div class="r"><div class="l">{html.escape(l)}</div><div class="t"><div class="b" style="width:{max(v / top * 100, 1.2):.1f}%;background:{(c[0] if c else color)}"></div></div>'
        f'<div class="v">{html.escape(s)}</div></div>' for l, v, s, *c in items)
    css = (f".frame{{width:{w}px;height:{h}px;padding:34px 40px}}h2{{font:700 26px/1.2 Inter;letter-spacing:-.02em}}"
           ".s{font:400 15px/1.4 Inter;color:var(--text-secondary);margin:6px 0 20px}.r{display:grid;grid-template-columns:230px 1fr 96px;gap:14px;align-items:center;margin:11px 0}"
           ".l{font:500 14px 'JetBrains Mono';color:var(--text-secondary);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}"
           ".t{height:20px;background:var(--surface-2);border-radius:5px}.b{height:100%;border-radius:5px}.v{font:600 15px 'JetBrains Mono';text-align:right}"
           ".n{position:absolute;left:40px;bottom:18px;font:400 13px 'JetBrains Mono';color:var(--text-tertiary)}")
    return (HEAD.format(css=css) + f'<div class="frame"><h2>{html.escape(title)}</h2><div class="s">{html.escape(sub)}</div>{rows}'
            f'<div class="n">{html.escape(note)}</div></div></body></html>')

def terminal(steps, accent="var(--haiku)", title="~ - bash"):
    """steps: [{cmd, out}] real captured output -> typed-terminal page with render(t)."""
    data = json.dumps([[("cmd", s["cmd"]), ("out", html.escape(s["out"]))] for s in steps]).replace("</", "<\\/")
    css = (f".frame{{width:960px;height:600px;padding:28px}}.win{{height:100%;display:flex;flex-direction:column;overflow:hidden}}"
           ".bar{height:38px;display:flex;align-items:center;gap:8px;padding:0 14px;border-bottom:1px solid var(--line)}.bar i{width:12px;height:12px;border-radius:50%;background:#3a3a3a}"
           ".bar span{margin-left:10px;font:500 12px 'JetBrains Mono';color:var(--text-tertiary)}"
           "pre{flex:1;padding:16px 18px;font:400 12.5px/1.55 'JetBrains Mono';color:#cfcfcf;white-space:pre;overflow:hidden}"
           f".p{{color:{accent}}}.c{{color:var(--text-primary)}}.cur{{display:inline-block;width:8px;height:15px;background:#cfcfcf;vertical-align:-3px}}")
    js = """
const S=%s;const CPS=42;const plan=[];let t0=0.6;
for(const [c,o] of S){const d=c[1].length/CPS;plan.push([c[1],o[1],t0,t0+d]);t0+=d+0.4+0.5+Math.min(o[1].split("\\n").length*0.18,2.4);}
function esc(x){return x.replace(/&/g,"&amp;").replace(/</g,"&lt;")}
function render(t){let h="",typing=false;
 for(const [c,o,a,b] of plan){if(t<a)break;const n=Math.min(c.length,Math.floor((t-a)*CPS));
  h+=`<span class='p'>$</span> <span class='c'>${esc(c.slice(0,n))}</span>`;if(n<c.length){typing=true;break;}h+="\\n";
  if(t>=b+0.4)h+=o+"\\n";else {typing=true;break;}}
 if(!typing)h+=`<span class='p'>$</span> `;
 h+=`<span class="cur" style="opacity:${typing||Math.floor(t*2)%%2==0?1:0}"></span>`;document.getElementById('t').innerHTML=h;}
render(0);""" % data
    return (HEAD.format(css=css) + f'<div class="frame"><div class="card win"><div class="bar"><i></i><i></i><i></i><span>{title}</span></div><pre id="t"></pre></div></div><script>{js}</script></body></html>')

def flow(nodes, accent, w=960, h=540, dur=9.0, head=""):
    """nodes: [(title, detail, big_number_text)] shown left to right; each lights up in turn, arrow dots flow between."""
    data = json.dumps(nodes)
    css = (f".frame{{width:{w}px;height:{h}px;padding:36px 40px}}h2{{font:700 24px Inter;letter-spacing:-.02em}}"
           ".s{font:400 15px Inter;color:var(--text-secondary);margin:6px 0}#row{position:absolute;left:40px;right:40px;top:150px;display:flex;gap:26px}"
           ".nd{flex:1;padding:22px 16px;text-align:center;opacity:.25;transition:none;position:relative}.nd .k{font:500 13px 'JetBrains Mono';color:var(--text-secondary)}"
           ".nd .g{font:700 52px/1 'JetBrains Mono';margin:16px 0 12px;letter-spacing:-.04em}.nd .d{font:400 14px/1.4 Inter;color:var(--text-secondary)}"
           f".nd.on{{opacity:1;border-color:{accent}}}.nd.on .g{{color:{accent}}}#dots{{position:absolute;left:40px;right:40px;top:385px;height:14px}}"
           f".dot2{{position:absolute;width:10px;height:10px;border-radius:50%;background:{accent}}}#cap{{position:absolute;left:40px;right:40px;bottom:36px;font:500 16px 'JetBrains Mono';color:var(--text-secondary)}}")
    js = """const N=%s;const row=document.getElementById('row'),dots=document.getElementById('dots');
N.forEach(n=>{row.insertAdjacentHTML('beforeend',`<div class="card nd"><div class="k">${n[0]}</div><div class="g">${n[2]}</div><div class="d">${n[1]}</div></div>`)});
const nd=[...document.querySelectorAll('.nd')];for(let i=0;i<14;i++)dots.insertAdjacentHTML('beforeend','<div class="dot2"></div>');
const dd=[...document.querySelectorAll('.dot2')];
function render(t){const step=Math.min(N.length,Math.floor((t-0.4)/1.5)+1);nd.forEach((e,i)=>e.classList.toggle('on',i<step));
 const W=dots.clientWidth;dd.forEach((d,i)=>{const p=((t*0.35+i/dd.length)%%1);d.style.left=(p*W)+'px';d.style.top='2px';d.style.opacity=step>=N.length?0.9:0.15});
 document.getElementById('cap').textContent=step>=N.length?%s:'';}
render(0);""" % (data, json.dumps(head))
    return (HEAD.format(css=css) + '<div class="frame"><h2 id="h"></h2><div id="row"></div><div id="dots"></div><div id="cap"></div></div><script>'
            + js + '</script></body></html>')
