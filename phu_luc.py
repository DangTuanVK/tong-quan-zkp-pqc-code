#!/usr/bin/env python3
"""Sinh các bảng của Phụ lục A và B từ code/du-lieu/*.tsv, references.bib và các lệnh trích dẫn trong 12 thư mục chapters/ch1 đến ch12.
Chương tổng quan chi tiết (chapters/tq) trích mọi tài liệu nghiên cứu nên không tính vào cột chương của Phụ lục B.

Kiểm trước khi ghi: mọi mục của references.bib có đúng một dòng; mọi khóa, nhãn, khoảng trang hợp lệ.
Kết quả đếm ghi vào code/ket-qua/phu_luc.txt.
"""
import collections, glob, os, re, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
doc = lambda f: open(f, encoding='utf-8', errors='replace').read()
CH = 'bai-toan nen-tang-luoi nen-tang-zkp ham-bam mpc-vole zkp-luoi qrom chung-chi-co-dien chung-chi-luoi chung-minh-mldsa khoang-trong de-xuat'.split()
loi, out = [], []
def ra(*a): out.append(' '.join(map(str, a)))

bib = {k: b for k, b in re.findall(r'^@\w+\{([^,\s]+),(.*?)(?=^@|\Z)', doc('references.bib'), re.M | re.S)}
truong = lambda k, f: (re.search(r'^\s*' + f + r'\s*=\s*\{(.*?)\},?\s*$', bib[k], re.M) or [0, ''])[1]
dem = collections.defaultdict(collections.Counter); nhan = set()
for i in range(1, 13):
    for f in glob.glob(f'chapters/ch{i}/*.tex'):
        t = doc(f); nhan |= set(re.findall(r'\\label\{([^}]*)\}', t))
        for m in re.findall(r'\\cite(?:\[[^\]]*\])*\{([^}]*)\}', t):
            for k in m.split(','): dem[k.strip()][i] += 1

def dong(f): return [l.rstrip('\n').split('\t') for l in open(f, encoding='utf-8') if l.strip()]
def ghi(f, s): open(f, 'w', encoding='utf-8').write('% Sinh bởi code/phu_luc.py, không sửa tay.\n' + s)

# ---------------- Phụ lục B ----------------
nhom, da = [], []
for r in dong('code/du-lieu/bang_tra.tsv'):
    if re.match(r'#G\d', r[0]): nhom.append((r[1], r[2], [])); continue
    if r[0].startswith('#'): continue
    r += [''] * (5 - len(r)); nhom[-1][2].append(r); da.append(r[0])
if sorted(da) != sorted(bib): loi.append(f'bang_tra.tsv lệch references.bib: {set(da) ^ set(bib)}')
def cot_chuong(k, goiy):
    c = dem.get(k)
    if not c: return rf'(\ref{{ch:{CH[int(goiy) - 1]}}})' if goiy else (loi.append(f'{k}: thiếu chương gợi ý') or '--')
    m = max(c.values()); chinh = min(i for i in c if c[i] == m)
    return ', '.join((r'\textbf{\ref{ch:%s}}' if i == chinh else r'\ref{ch:%s}') % CH[i - 1] for i in sorted(c))
khong_nam = []
tk, tong, rq = [], [0, 0, 0], collections.Counter()
for g, (ten, tm, rs) in enumerate(nhom, 1):
    s = [r'\begingroup\footnotesize\setlength{\tabcolsep}{4pt}\setlength{\LTcapwidth}{\textwidth}',
         r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.245\textwidth} >{\raggedright\arraybackslash}p{0.505\textwidth} >{\raggedright\arraybackslash}p{0.085\textwidth} >{\raggedright\arraybackslash}p{0.105\textwidth}@{}}',
         rf'\caption[Kho tài liệu: {ten}]{{Kho tài liệu: {ten} (\texttt{{{tm}/}})}}\label{{tab:apB-{g}}}\\']
    dau = r'\toprule' + '\n' + r'\textbf{Tài liệu} & \textbf{Đóng góp chính} & \textbf{RQ} & \textbf{Chương} \\' + '\n' + r'\midrule'
    s += [dau, r'\endfirsthead', dau, r'\endhead', r'\bottomrule', r'\endfoot']
    for k, lb, dg, q, gy in rs:
        nam = (truong(k, 'year') or truong(k, 'date'))[:4]
        if not nam: khong_nam.append(k)
        for x in q.split(', '): rq[x] += 1
        nn = '' if not nam or re.search(r'20\d\d', lb) else ', ' + nam
        s.append(lb + nn + r'~\cite{' + k + '} & ' + ' & '.join((dg, q, cot_chuong(k, gy))) + r' \\')
    ghi(f'chapters/apB/bang-{g}.tex', '\n'.join(s + [r'\end{longtable}', r'\endgroup']) + '\n')
    ntep = len(glob.glob(f'refs/pdf/{tm}/*.pdf')) if tm != 'web' else len(rs)
    chua = sum(1 for r in rs if r[0] not in dem)
    tk.append(rf'\ref{{tab:apB-{g}}} & {ten} & {ntep} & {len(rs)} & {len(rs) - chua} \\'); tong = [a + b for a, b in zip(tong, (ntep, len(rs), len(rs) - chua))]
ghi('chapters/apB/thong-ke.tex', '\n'.join(tk) + '\n' + r'\midrule' + '\n' + rf' & Tổng & {tong[0]} & {tong[1]} & {tong[2]} \\' + '\n\\bottomrule\n')
ra('PHỤ LỤC B: tệp, mục, mục đã được trích trong 12 chương:', tong); ra('  số mục theo RQ:', dict(sorted(rq.items())))
ra('  bản trong kho không ghi năm:', ', '.join(khong_nam))
ra('  chưa chương nào trích:', ', '.join(k for k in da if k not in dem))

# ---------------- Phụ lục A ----------------
ND = {'N': ('Mức nhanh', 'nhanh'), 'C': ('Mức chuẩn', 'chuan'), 'Q': ('Mức sâu', 'sau')}
def so_trang(k, tr):
    if tr == 'web': return 0
    n = doc(truong(k, 'file').replace('/pdf/', '/txt/').replace('.pdf', '.txt')).count('\f'); s = 0
    for x in tr.split(', '):
        a, b = map(int, x.split('-')); s += b - a + 1
        if not 1 <= a <= b <= n: loi.append(f'{k}: trang {x} ngoài 1-{n}')
    return s
stt, bang, tt = 0, collections.OrderedDict(), collections.defaultdict(lambda: [0, 0])
for r in dong('code/du-lieu/lo_trinh_doc.tsv'):
    if r[0].startswith('#'): continue
    g, k, lb, tr, ly, hoi, sec = r; stt += 1
    if k not in bib: loi.append(f'{k}: không có trong references.bib')
    if sec not in nhan: loi.append(f'{k}: nhãn {sec} không có')
    n = so_trang(k, tr); tt[g][0] += 1; tt[g][1] += n; tt[g[0]][0] += 1; tt[g[0]][1] += n
    phan = 'toàn văn' if tr == 'web' else 'tr.~' + ', '.join(x.split('-')[0] if x.split('-')[0] == x.split('-')[1] else x.replace('-', '--') for x in tr.split(', '))
    tep = 'Q' + g[1] if g[0] == 'Q' else g[0]
    bang.setdefault(tep, []).append((g, rf'{stt} & {lb}~\cite{{{k}}}, {phan} & {ly} & {hoi} (Mục~\ref{{{sec}}}) \\'))
CAP = {'N': ('Mức nhanh: mười tài liệu trong hai tuần', 'nhanh', 'Tuần'), 'C': ('Mức chuẩn: mười lăm tài liệu trong tám tuần', 'chuan', 'Tuần'),
       'Q1': ('Mức sâu cho RQ1: so sánh các họ chứng minh', 'rq1', ''), 'Q2': ('Mức sâu cho RQ2: biểu diễn ML-DSA.Verify', 'rq2', ''),
       'Q3': ('Mức sâu cho RQ3: giao thức chứng chỉ', 'rq3', ''), 'Q4': ('Mức sâu cho RQ4: thiết bị người dùng', 'rq4', '')}
for tep, rs in bang.items():
    cap, lab, tuan = CAP[tep]
    s = [r'\begingroup\footnotesize\setlength{\tabcolsep}{4pt}\setlength{\LTcapwidth}{\textwidth}',
         r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.03\textwidth} >{\raggedright\arraybackslash}p{0.27\textwidth} >{\raggedright\arraybackslash}p{0.275\textwidth} >{\raggedright\arraybackslash}p{0.355\textwidth}@{}}',
         rf'\caption{{{cap}}}\label{{tab:apA-{lab}}}\\']
    dau = r'\toprule' + '\n' + r'\textbf{\#} & \textbf{Tài liệu, trang PDF} & \textbf{Lý do đọc} & \textbf{Câu hỏi tự kiểm tra} \\' + '\n' + r'\midrule'
    s += [dau, r'\endfirsthead', dau, r'\endhead', r'\bottomrule', r'\endfoot']
    truoc = ''
    for g, d in rs:
        if tuan and g != truoc: s.append(('\\addlinespace\n' if truoc else '') + r'\multicolumn{4}{@{}l}{\emph{Tuần ' + g[1] + r'}} \\*'); truoc = g
        s.append(d)
    ghi(f'chapters/appendix/bang-{lab}.tex', '\n'.join(s + [r'\end{longtable}', r'\endgroup']) + '\n')
ra('PHỤ LỤC A: tổng số tài liệu', stt)
for g in sorted(tt): ra(f'  {g}: {tt[g][0]} tài liệu, {tt[g][1]} trang')
# ---------------- Phụ lục C ----------------
CC = {'luoi': 'Công cụ cho chứng minh dựa trên lưới và ước lượng tham số', 'bam': 'Công cụ cho chứng minh dựa trên hàm băm', 'vole': 'Công cụ cho MPC-in-the-head và VOLE-in-the-head',
      'cc': 'Cài đặt chứng chỉ ẩn danh và các hệ gắn thiết bị', 'an': 'Công cụ kiểm thử, cài đặt nền và chứng minh hình thức'}
gon = lambda t: re.sub(r'[\s\u00ad-]+', '', t).lower()
cg = collections.OrderedDict((g, []) for g in CC)
for r in dong('code/du-lieu/cong_cu.tsv'):
    if r[0].startswith('#'): continue
    g, ten, k, tr, url, nd, dung = r
    if k not in bib: loi.append(f'{ten}: khóa {k} không có'); continue
    f = truong(k, 'file').replace('/pdf/', '/txt/').replace('.pdf', '.txt'); P = doc(f).split('\f')
    co = [i for i, p in enumerate(P, 1) if gon(url) in gon(p)]
    if tr == 'web':
        if not co: loi.append(f'{ten}: {url} không thấy trong {f}')
        ct = rf'\cite{{{k}}}'
    else:
        if int(tr) not in co: loi.append(f'{ten}: {url} không thấy ở trang {tr} của {k}; thấy ở {co}')
        ct = rf'\cite[tr.~{tr}]{{{k}}}'
    cg[g].append(rf'{ten}~{ct}\newline {{\scriptsize\href{{https://{url}}}{{\nolinkurl{{{url}}}}}}} & {nd} & {dung} \\')
for g, rs in cg.items():
    s = [r'\begingroup\footnotesize\setlength{\tabcolsep}{4pt}\setlength{\LTcapwidth}{\textwidth}',
         r'\begin{longtable}{@{}>{\raggedright\arraybackslash}p{0.335\textwidth} >{\raggedright\arraybackslash}p{0.35\textwidth} >{\raggedright\arraybackslash}p{0.265\textwidth}@{}}',
         rf'\caption{{{CC[g]}}}\label{{tab:apC-{g}}}\\']
    dau = r'\toprule' + '\n' + r'\textbf{Công cụ, nơi nêu địa chỉ} & \textbf{Nội dung} & \textbf{Dùng trong đề tài} \\' + '\n' + r'\midrule'
    s += [dau, r'\endfirsthead', dau, r'\endhead', r'\bottomrule', r'\endfoot'] + [('' if i == 0 else '\\addlinespace\n') + x for i, x in enumerate(rs)]
    ghi(f'chapters/apC/bang-{g}.tex', '\n'.join(s + [r'\end{longtable}', r'\endgroup']) + '\n')
ra('PHỤ LỤC C: số công cụ', {g: len(v) for g, v in cg.items()}, 'tổng', sum(map(len, cg.values())))

ghi('chapters/apB/so-lieu.tex', ''.join(rf'\providecommand{{\apB{a}}}{{{b}}}%' + '\n' for a, b in (
    ('tep', tong[0]), ('muc', tong[1]), ('trich', tong[2]), ('chua', tong[1] - tong[2]), ('rqa', rq['1']), ('rqb', rq['2']), ('rqc', rq['3']), ('rqd', rq['4']), ('nen', rq['nền']))))
ghi('chapters/appendix/so-lieu.tex', ''.join(rf'\providecommand{{\apA{a}}}{{{b}}}%' + '\n' for a, b in (
    ('tong', stt), ('trangN', tt['N'][1]), ('trangC', tt['C'][1]), ('trangQ', tt['Q'][1]), ('mucN', tt['N'][0]), ('mucC', tt['C'][0]), ('mucQ', tt['Q'][0]))))
open('code/ket-qua/phu_luc.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print('\n'.join('LỖI: ' + x for x in loi)); sys.exit(bool(loi))
