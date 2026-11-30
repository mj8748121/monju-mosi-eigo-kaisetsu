# 解説文の登録用ヘルパー。回ごとのファイル（y2025.py など）から使う。
# N(出典, 問番号, 場面, 和訳, 手順[(見出し, 本文)...], まちがえやすい点)  … 並べ替え
# T(出典, 問番号(①=1), 和訳, 手順, まちがえやすい点)                     … 適語選択
K = {}
def N(src, q, scene, jp, steps, trap=""):
    assert (src, 'N', q) not in K, (src, q)
    K[(src, 'N', q)] = dict(scene=scene, jp=jp, steps=steps, trap=trap)
def T(src, q, jp, steps, trap=""):
    assert (src, 'T', q) not in K, (src, q)
    K[(src, 'T', q)] = dict(jp=jp, steps=steps, trap=trap)
