#!/usr/bin/env python3
"""Đếm trích dẫn nội bộ kho cho Chương 11: với mỗi công trình nghiên cứu, bao nhiêu công trình khác trong kho nhắc tên bài.

Cách đếm: chuẩn hóa tên bài và toàn văn (chữ thường, chỉ giữ a-z0-9), tìm tên bài trong văn bản của bài khác.
Hạn chế: bản quét hoặc txt lỗi mã hóa làm sót; tên bài đổi giữa các phiên bản được bổ sung ở TEN_KHAC.
Kết quả: code/ket-qua/tq_dan_cheo.txt
"""
import os, re, sys, unicodedata
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(G)
TEN_KHAC = {
 'baum2023faest': ['publicly verifiable zero-knowledge and post-quantum signatures from vole-in-the-head'],
 'chase2017picnic': ['post-quantum zero-knowledge and signatures from symmetric-key primitives'],
 'ducas2018dilithium': ['crystals-dilithium: a lattice-based digital signature scheme', 'crystals – dilithium: digital signatures from module lattices'],
 'thaler2022proofs': ['proofs, arguments, and zero-knowledge'],
 'gabizon2019plonk': ['permutations over lagrange-bases for oecumenical'],
 'bensasson2018stark': ['scalable, transparent, and post-quantum secure computational integrity', 'scalable zero knowledge with no trusted setup'],
 'ben2018fast': ['fast reed-solomon interactive oracle proofs of proximity'],
 'ames2017ligero': ['ligero: lightweight sublinear arguments without a trusted setup'],
 'frigo2024ecdsa': ['anonymous credentials from ecdsa'],
 'beullens2023labrador': ['labrador: compact proofs for r1cs from module-sis'],
 'lyubashevsky2022lnp': ['lattice-based zero-knowledge proofs and applications: shorter, simpler, and more general'],
 'bootle2023blns': ['a framework for practical anonymous credentials from lattices'],
 'bensasson2020proximity': ['proximity gaps for reed-solomon codes'],
}
def chuan(s):
    s = unicodedata.normalize('NFKD', s)
    return re.sub(r'[^a-z0-9]', '', s.lower())
bib = open('references.bib', encoding='utf-8').read(); B = {}
for k, b in re.findall(r'^@\w+\{([^,\s]+),(.*?)(?=^@|\Z)', bib, re.M | re.S):
    t = re.search(r'^\s*title\s*=\s*[{"]+(.*?)[}"]+,\s*$', b, re.M); f = re.search(r'\bfile\s*=\s*\{([^}]*)\}', b)
    B[k] = (re.sub(r'\\[a-zA-Z]+|[{}$]', '', t[1]) if t else '', f[1].replace('refs/pdf', 'refs/txt').replace('.pdf', '.txt') if f else '')
ds = {m[0]: (int(m[1]), int(m[2])) for m in re.findall(r'^\|\s*([A-Za-z0-9_:-]+)\s*\|\s*([2-8])\s*\|\s*([12])\s*\|', open('nguon/tq.md', encoding='utf-8').read(), re.M)}
V = {k: chuan(open(B[k][1], encoding='utf-8', errors='replace').read()) for k in ds if os.path.exists(B[k][1])}
kq = {}
for k in ds:
    ten = [chuan(x) for x in [B[k][0]] + TEN_KHAC.get(k, [])]; ten = [x for x in ten if len(x) >= 14]
    kq[k] = sorted(j for j in V if j != k and any(x in V[j] for x in ten))
r = [f'Số công trình: {len(ds)}; có bản txt: {len(V)}', '', 'Công trình | nhóm | mức | số bài trong kho nhắc tới | trong đó năm 2026']
nam = {k: int(re.search(r'\d{4}', k)[0]) if re.search(r'\d{4}', k) else 0 for k in ds}
for m in re.finditer(r'^@\w+\{([^,\s]+),(.*?)(?=^@|\Z)', bib, re.M | re.S):
    y = re.search(r'year\s*=\s*[{"]?(\d{4})', m[2])
    if m[1] in nam and y: nam[m[1]] = int(y[1])
for k in sorted(ds, key=lambda k: (-len(kq[k]), k)):
    r.append(f'{k} | {ds[k][0]} | {ds[k][1]} | {len(kq[k])} | {sum(nam[j] == 2026 for j in kq[k])}')
r += ['', 'Danh sách bài nhắc tới']
r += [f'{k}: ' + ', '.join(kq[k]) for k in sorted(ds, key=lambda k: (-len(kq[k]), k)) if kq[k]]
open('code/ket-qua/tq_dan_cheo.txt', 'w', encoding='utf-8').write('\n'.join(r) + '\n'); print('\n'.join(r[:60]))
