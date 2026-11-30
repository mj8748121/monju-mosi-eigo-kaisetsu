"""全50回の解説ページを docs/mogi/ に生成する。
使い方: python3 build_all.py            （全回を生成。解説が未登録の回があれば一覧を出して止まる）
        python3 build_all.py --partial   （解説が揃っている回だけ生成）
データ: ../data/data.json（問題データ）＋ kai/y20XX.py（回ごとの解説文）。
2025 県模試7月だけは試作（kaisetsu_2025ken07.py）をそのまま使う。
"""
import json, os, re, sys, importlib, pkgutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_site
from kai.common import K
import kai
for m in pkgutil.iter_modules(kai.__path__):
    if m.name.startswith('y'): importlib.import_module('kai.' + m.name)

KIGO = "アイウエオカ"
CIRC = "①②③④⑤"
SUF = {"県模試7月":"ken07","県模試8月":"ken08","県模試12月":"ken12","県模試1月":"ken01","県模試2月":"ken02",
       "プレ1":"pre1","プレ2":"pre2","プレ3":"pre3","プレファイナル":"prefinal"}
TITLE = {"県模試":"県模試　","プレ1":"プレ入試　第1回","プレ2":"プレ入試　第2回","プレ3":"プレ入試　第3回","プレファイナル":"プレ入試　ファイナル"}

def split_src(src):
    y, rest = src.split(' ', 1); return y, rest
def exam_id(src):
    y, rest = split_src(src); return f"{y}-{SUF[rest]}"
def exam_title(src):
    y, rest = split_src(src)
    t = rest.replace("県模試", "県模試　") if rest.startswith("県模試") else TITLE[rest]
    return f"{y}年度　{t}"
def strip_sp(s): return re.sub(r'^[A-Za-z]+:\s*', '', s)
def norm(s): return re.sub(r"[^a-z0-9']", '', s.lower())

def main(partial=False):
    d = json.load(open(os.path.join(HERE, '..', 'data', 'data.json')))
    srcs = list(dict.fromkeys([x['src'] for x in d['narabi']]))
    proto = importlib.import_module('kaisetsu_2025ken07').EXAM
    missing, problems, made = [], [], []
    for src in srcs:
        eid = exam_id(src)
        if eid == proto['id']:
            ex = proto
        else:
            ex = {"id": eid, "title": exam_title(src), "narabi": [], "tekigo": []}
            for x in [x for x in d['narabi'] if x['src'] == src]:
                k = K.get((src, 'N', x['q']))
                if not k: missing.append((src, '並べ替え', x['q'])); continue
                # データ検算：選択肢を正解順に並べた語列＝完成文の下線部か
                order = [KIGO.index(c) for c in x['ans'].split('→')]
                if norm(''.join(x['choices'][i] for i in order)) != norm(x['full'][1]):
                    problems.append((src, '並べ替え', x['q'], 'データの正解順と完成文が一致しません'))
                ex['narabi'].append(dict(q=x['q'], scene=k['scene'], pre=strip_sp(x['full'][0]), ans=x['full'][1],
                    post=x['full'][2], jp=k['jp'], order=x['ans'], point=x['point'], alt=x.get('alt',''), steps=k['steps'], trap=k['trap']))
            n = 0
            for x in [x for x in d['tekigo'] if x['src'] == src]:
                its = x['items'] if x['kind'] == 'B' else [x]
                for it in its:
                    n += 1
                    k = K.get((src, 'T', n))
                    if not k: missing.append((src, '適語選択', n)); continue
                    if x['kind'] == 'A' and x['choices'][KIGO.index(it['ans'])] != it['word']:
                        problems.append((src, '適語選択', n, '記号と語が一致しません'))
                    if x['kind'] == 'B' and x['choices'][KIGO.index(it['ans'])] != it['word']:
                        problems.append((src, '適語選択', n, '記号と語が一致しません'))
                    f = it['full']
                    ex['tekigo'].append(dict(q=CIRC[n-1], pre=strip_sp(f[0]), ans=f[1], post=f[2], jp=k['jp'],
                        kigo=it['ans'], point=it['point'], steps=k['steps'], trap=k['trap']))
        if any(m[0] == src for m in missing) and eid != proto['id']:
            continue
        out = os.path.join(build_site.OUT, eid + '.html'); os.makedirs(build_site.OUT, exist_ok=True)
        open(out, 'w').write(build_site.page(ex)); made.append(eid)
    print(f"生成: {len(made)}回 / 全{len(srcs)}回")
    for p in problems: print('要確認', *p)
    if missing:
        print(f"解説が未登録: {len(missing)}問（{len({m[0] for m in missing})}回）")
        if not partial: sys.exit(1)

if __name__ == '__main__':
    main('--partial' in sys.argv)
