import html, importlib, sys, os
sys.path.insert(0, os.path.dirname(__file__))
OUT = os.path.join(os.path.dirname(__file__), '..', 'docs', 'mogi')

CSS = """
:root{--bg:#f6f5f1;--card:#fff;--ink:#1f2328;--sub:#5b6168;--line:#e3e1da;--bar:#555;--accent:#0f6b5c;--accent-bg:#e4f2ee;--warn:#b4441c;--warn-bg:#fbeee8;--mark:#fff1a8}
@media (prefers-color-scheme:dark){:root{--bg:#16181b;--card:#1f2226;--ink:#e8e6e1;--sub:#a3a8ae;--line:#33373c;--bar:#3a3d42;--accent:#5cc4ad;--accent-bg:#183a33;--warn:#f08a64;--warn-bg:#3a2219;--mark:#5a4d12}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:"Noto Sans JP",system-ui,sans-serif;font-size:16px;line-height:1.75;-webkit-text-size-adjust:100%}
header{background:var(--bar);color:#fff;padding:14px 16px 12px}
header .k{font-size:12px;opacity:.8;letter-spacing:.08em}
header h1{margin:2px 0 0;font-size:20px;font-weight:700}
nav{display:flex;gap:8px;padding:10px 16px;position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);z-index:2}
nav a{flex:1;text-align:center;padding:8px 0;border-radius:999px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none;font-size:14px;font-weight:700}
main{max-width:680px;margin:0 auto;padding:8px 16px 48px}
h2{font-size:17px;margin:26px 0 10px;padding-left:10px;border-left:5px solid var(--bar)}
.card,h2{scroll-margin-top:64px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 14px 6px;margin:0 0 14px}
.qh{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px}
.qn{background:var(--bar);color:#fff;border-radius:8px;padding:1px 10px;font-weight:700;font-size:14px}
.pt{font-size:13px;color:var(--accent);background:var(--accent-bg);border-radius:999px;padding:2px 10px;font-weight:700}
.scene{font-size:13px;color:var(--sub);margin:2px 0 6px}
.en{font-family:"Inter","Helvetica Neue",Arial,sans-serif;font-size:18px;line-height:1.6;margin:4px 0}
.en mark{background:linear-gradient(transparent 55%,var(--mark) 55%);color:inherit;font-weight:700;padding:0 1px}
.jp{font-size:14px;color:var(--sub);margin:0 0 8px}
.ans{display:inline-block;font-weight:700;font-size:15px;border:2px solid var(--accent);color:var(--accent);border-radius:8px;padding:0 10px;margin-bottom:8px;letter-spacing:.05em}
details{border-top:1px dashed var(--line);margin:4px -14px 0;padding:0 14px}
summary{cursor:pointer;list-style:none;padding:10px 0;font-weight:700;color:var(--accent);font-size:15px}
summary::-webkit-details-marker{display:none}
summary::after{content:"＋";float:right}
details[open] summary::after{content:"－"}
ol.steps{list-style:none;margin:0;padding:0;counter-reset:s}
ol.steps li{position:relative;padding:0 0 12px 40px;counter-increment:s;font-size:15px}
ol.steps li::before{content:counter(s);position:absolute;left:0;top:2px;width:28px;height:28px;border-radius:50%;background:var(--accent);color:#fff;font-weight:700;text-align:center;line-height:28px;font-size:14px}
ol.steps b{color:var(--ink);background:linear-gradient(transparent 60%,var(--mark) 60%)}
.st{display:block;font-weight:700;font-size:13px;color:var(--sub)}
.altn{font-size:13px;color:var(--sub);margin:-4px 0 8px}
.trap{background:var(--warn-bg);border-radius:10px;padding:8px 12px;font-size:14px;margin:0 0 12px}
.trap .lb{color:var(--warn);font-weight:700;display:block;font-size:13px}
.same{font-size:13px;color:var(--sub);margin:0 0 12px}
.same span{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:1px 10px;margin:4px 4px 0 0;color:var(--ink)}
footer{text-align:center;color:var(--sub);font-size:12px;padding:20px}
"""

def sent(d):
    e = html.escape
    return f'<p class="en">{e(d["pre"])}<mark>{e(d["ans"])}</mark>{e(d["post"])}</p>'

def altnote(d):
    return f'<p class="altn">別解：{html.escape(d["alt"])}</p>' if d.get('alt') else ''

def steps(d):
    li = ''.join(f'<li><span class="st">{t}</span>{body}</li>' for t, body in d['steps'])
    out = f'<details><summary>なぜこの答えになるの？</summary><ol class="steps">{li}</ol>'
    if d.get('trap'): out += f'<div class="trap"><span class="lb">⚠ まちがえやすいポイント</span>{d["trap"]}</div>'
    if d.get('same'): out += '<div class="same">同じ文法の問題：' + ''.join(f'<span>{html.escape(s)}</span>' for s in d['same']) + '</div>'
    return out + '</details>'

def page(ex):
    cards_n = ''.join(f'''<section class="card" id="n{d['q']}">
<div class="qh"><span class="qn">問{d['q']}</span><span class="pt">{html.escape(d['point'])}</span></div>
<p class="scene">場面：{html.escape(d['scene'])}</p>{sent(d)}<p class="jp">{html.escape(d['jp'])}</p>
<span class="ans">答え　{d['order']}</span>{altnote(d)}{steps(d)}</section>''' for d in ex['narabi'])
    cards_t = ''.join(f'''<section class="card" id="t{i}">
<div class="qh"><span class="qn">{d['q']}</span><span class="pt">{html.escape(d['point'])}</span></div>
{sent(d)}<p class="jp">{html.escape(d['jp'])}</p>
<span class="ans">答え　{d['kigo']}　{html.escape(d['ans'])}</span>{steps(d)}</section>''' for i, d in enumerate(ex['tekigo'], 1))
    return f'''<!doctype html><html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow">
<title>{html.escape(ex['title'])}｜英語解説</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700&family=Inter:wght@400;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="k">文殊　英語 並べ替え・適語選択　解説</div><h1>{html.escape(ex['title'])}</h1></header>
<nav><a href="#narabi">並べ替え</a><a href="#tekigo">適語選択</a></nav>
<main><h2 id="narabi">並べ替え</h2>{cards_n}<h2 id="tekigo">適語選択</h2>{cards_t}</main>
<footer>文殊（ファーストプレイス）</footer></body></html>'''

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for modname in sys.argv[1:]:
        ex = importlib.import_module(modname).EXAM
        p = os.path.join(OUT, ex['id'] + '.html')
        open(p, 'w').write(page(ex)); print('wrote', p)
