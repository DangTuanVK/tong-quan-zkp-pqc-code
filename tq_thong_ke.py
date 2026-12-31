#!/usr/bin/env python3
"""Thống kê kho tài liệu nghiên cứu cho Chương 11 (thư mục chapters/tq/).

Đọc danh sách bài và mức ở nguon/tq.md, năm và tệp ở references.bib; đếm lệnh trích dẫn trong mười hai
thư mục chapters/ch1 đến chapters/ch12 (không tính phần đầu, kết luận, phụ lục, chapters/tq).
Ghi chapters/tq/bang-thong-ke.tex, chapters/tq/so-lieu.tex và code/ket-qua/tq_thong_ke.txt.
Chạy lại sau khi đổi mức của một bài. Tùy chọn --dem: chỉ in số lần trích của từng khóa.
"""
import collections, glob, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
doc = lambda f: open(f, encoding='utf-8').read()
bib = {k: b for k, b in re.findall(r'^@\w+\{([^,\s]+),(.*?)(?=^@|\Z)', doc('references.bib'), re.M | re.S)}
tr = lambda k, f: (re.search(r'\b' + f + r'\s*=\s*\{([^}]*)\}', bib[k]) or ['', ''])[1]
dem = collections.Counter(k.strip() for i in range(1, 13) for f in glob.glob(f'chapters/ch{i}/*.tex')
                          for m in re.findall(r'\\cite(?:\[[^\]]*\])*\{([^}]*)\}', doc(f)) for k in m.split(','))
def nam(k):
    y = tr(k, 'year') or tr(k, 'date')          # năm trong danh mục; bản trình bày không ghi năm thì lấy từ tên tệp
    return int(y[:4]) if y else int(re.search(r'(\d{4})', os.path.basename(tr(k, 'file')))[1])
nhom = {}
for k in bib:
    m = re.match(r'refs/pdf/([2-8])-', tr(k, 'file'))
    if m: nhom[k] = int(m[1])
if __name__ == '__main__':
    if '--dem' in sys.argv:
        for k in sorted(nhom, key=lambda k: (nhom[k], -dem[k])): print(nhom[k], dem[k], nam(k), k)
        sys.exit()
    ds = {k: (int(g), int(m)) for k, g, m in re.findall(r'^\|\s*([A-Za-z0-9_:-]+)\s*\|\s*([2-8])\s*\|\s*([12])\s*\|', doc('nguon/tq.md'), re.M)}
    loi = [f'lệch danh sách: {set(ds) ^ set(nhom)}'] if set(ds) != set(nhom) else []
    loi += [f'{k}: nhóm {ds[k][0]}, thư mục {nhom[k]}' for k in ds if k in nhom and ds[k][0] != nhom[k]]
    loi += [f'{k}: trích {dem[k]} lần nhưng ở mức 2' for k in ds if dem[k] >= 8 and ds[k][1] == 2]
    TEN = {2: 'Nền tảng lượng tử và lưới', 3: 'Fiat--Shamir và QROM', 4: 'Chứng minh dựa trên lưới', 5: 'Hệ dựa trên hàm băm và SNARK',
           6: 'MPC-in-the-head, VOLE-in-the-head', 7: 'Chứng chỉ ẩn danh, định danh', 8: 'Cài đặt, đo, kênh kề'}
    KY = [(0, 2011), (2012, 2017), (2018, 2020), (2021, 2022), (2023, 2023), (2024, 2024), (2025, 2025), (2026, 2026)]
    o = lambda ks: [sum(a <= nam(k) <= b for k in ks) for a, b in KY]
    hang, out = [], []
    for g in TEN:
        ks = [k for k in ds if ds[k][0] == g]; m1 = sum(ds[k][1] == 1 for k in ks)
        hang.append((g, TEN[g], o(ks), len(ks), m1, len(ks) - m1))
    tong = [sum(h[2][i] for h in hang) for i in range(len(KY))]
    m1 = [k for k in ds if ds[k][1] == 1]; o1 = o(m1)
    d = lambda v: ' & '.join(str(x) if x else '--' for x in v)
    t = '% Sinh bởi code/tq_thong_ke.py, không sửa tay.\n' + ''.join(rf'{g} & {n} & {d(v)} & {s} & {a} & {b} \\' + '\n' for g, n, v, s, a, b in hang)
    t += '\\midrule\n' + rf' & Tổng & {d(tong)} & {len(ds)} & {len(m1)} & {len(ds) - len(m1)} \\' + '\n' + rf' & Trong đó mức 1 & {d(o1)} & {len(m1)} & & \\' + '\n\\bottomrule\n'
    open('chapters/tq/bang-thong-ke.tex', 'w', encoding='utf-8').write(t)
    moi = [k for k in ds if nam(k) >= 2023]; g7 = [k for k in ds if ds[k][0] == 7 and nam(k) == 2026]
    a8 = [k for k in m1 if dem[k] >= 8]
    # \providecommand không cho chữ số trong tên lệnh
    sl = dict(tong=len(ds), motmuc=len(m1), haimuc=len(ds) - len(m1), theodem=len(a8), bosung=len(m1) - len(a8), tuhaiba=len(moi), haisau=tong[-1],
              muc=len(bib), ngoai=len(bib) - len(ds), nhombay=hang[5][3], nhombaymot=hang[5][4], baysau=len(g7))
    open('chapters/tq/so-lieu.tex', 'w', encoding='utf-8').write('% Sinh bởi code/tq_thong_ke.py, không sửa tay.\n' + ''.join(rf'\providecommand{{\tq{a}}}{{{b}}}%' + '\n' for a, b in sl.items()))
    out += [f'{g} {n}: {v} tổng {s}, mức 1: {a}, mức 2: {b}' for g, n, v, s, a, b in hang]
    out += [f'Tổng theo kỳ {KY}: {tong}', f'Mức 1 theo kỳ: {o1}', f'Số liệu: {sl}', 'Mức 1 bổ sung theo tiêu chí hai: ' + ', '.join(f'{k} ({dem[k]})' for k in m1 if dem[k] < 8)]
    out += ['Tỉ lệ từ 2023: %.1f%%' % (100 * len(moi) / len(ds)), 'Tỉ lệ mức 1 từ 2023: %.1f%%' % (100 * sum(nam(k) >= 2023 for k in m1) / len(m1))]
    open('code/ket-qua/tq_thong_ke.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print('\n'.join(out)); print('\n'.join('LỖI: ' + x for x in loi)); sys.exit(bool(loi))
