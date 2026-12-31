#!/usr/bin/env python3
"""Ma trận công trình và tiêu chí, cùng các phép quy đổi số liệu của Mục Đánh giá, Chương 11 (thư mục chapters/tq/).

Đầu vào: code/du-lieu/tq_ma_tran.tsv ('+' có, '(+)' một phần, '-' không thấy trong bài; cột nguồn ghi trang PDF).
Đầu ra: chapters/tq/ma-tran.tex (phần tabularx của Bảng tab:tq-ma-tran), code/ket-qua/tq_ma_tran.txt.
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
H = [d.rstrip('\n').split('\t') for d in open('code/du-lieu/tq_ma_tran.tsv', encoding='utf-8') if d.strip() and d[0] != '#']
C = ['khoa', 'nhan', 'hlt', 'zk', 'mh', 'ck', 'ma', 'tg', 'bn', 'dt', 'nguon']
M = [dict(zip(C, h)) for h in H]; assert all(len(h) == len(C) for h in H)
nhom = {'beullens2023labrador': 'Nhóm 4: chứng minh dựa trên lưới', 'ames2017ligero': 'Nhóm 5: chứng minh dựa trên hàm băm',
        'giacomelli2016zkboo': 'Nhóm 6: MPC và VOLE-in-the-Head', 'rosenberg2023zkcreds': 'Nhóm 7: hạ tầng sẵn có và chữ ký ML-DSA',
        'bootle2023blns': 'Nhóm 7: chứng chỉ từ lưới và thu hồi'}
ky = lambda x: {'-': '--', '+': '$+$', '(+)': '$(+)$'}.get(x, '\\acrshort{%s}' % x.lower())
r = ['% Sinh bởi code/tq_ma_tran.py, không sửa tay.', '\\begin{tabularx}{\\textwidth}{@{}>{\\raggedright\\arraybackslash}X c c c c c c c c@{}}', '\\toprule',
     ' & '.join('\\textbf{%s}' % x for x in ['Công trình', 'HLT', 'ZK', 'Mô hình', 'CKC', 'Mã', 'Thời gian', 'Bộ nhớ', 'ĐT']) + ' \\\\', '\\midrule']
for m in M:
    if m['khoa'] in nhom: r.append(('' if m is M[0] else '\\addlinespace\n') + '\\multicolumn{9}{@{}l}{\\emph{%s}} \\\\' % nhom[m['khoa']])
    r.append(f"{m['nhan']}~\\cite{{{m['khoa']}}} & " + ' & '.join(ky(m[c]) for c in C[2:10]) + ' \\\\')
r += ['\\bottomrule', '\\end{tabularx}']
open('chapters/tq/ma-tran.tex', 'w', encoding='utf-8').write('\n'.join(r) + '\n')

o = [f'A. MA TRẬN: {len(M)} công trình']
co = lambda m, c: m[c] == '+' if c != 'mh' else m[c] == 'QROM'
for c, t in [('hlt', 'hậu lượng tử'), ('zk', 'ZK'), ('ck', 'chữ ký chuẩn'), ('ma', 'mã nguồn'), ('tg', 'thời gian'), ('bn', 'bộ nhớ'), ('dt', 'điện thoại')]:
    o.append(f"   {t}: + {sum(m[c] == '+' for m in M)}, (+) {sum(m[c] == '(+)' for m in M)}, - {sum(m[c] == '-' for m in M)}")
o.append('   mô hình: ' + ', '.join(f"{x} {sum(m['mh'] == x for m in M)}" for x in ['ROM', 'QROM', '-']))
def giao(*cs): return [m['nhan'] for m in M if all(co(m, c) for c in cs)]
for cs in [('hlt', 'zk', 'ck'), ('hlt', 'zk', 'ck', 'tg'), ('hlt', 'zk', 'ck', 'mh'), ('hlt', 'zk', 'ck', 'dt'), ('hlt', 'zk', 'ck', 'bn'), ('hlt', 'zk', 'ck', 'ma'), ('hlt', 'zk', 'bn')]:
    g = giao(*cs); o.append(f"   giao {' & '.join(cs)}: {len(g)}: {', '.join(g)}")

o += ['', 'B. HỆ SỐ GIỮA HAI MÁY, TỪ CÁC HỆ ĐƯỢC ĐO Ở CẢ HAI (thời gian trên i7-11850H chia thời gian trên máy kia, ms)']
CAP = [('GordieHowe tạo, EPYC (Feneuil tr. 4)', 62.0, 45), ('GordieHowe xác minh, EPYC (Feneuil tr. 4)', 31.9, 21),
       ('edaBitE tạo, EPYC (Feneuil tr. 4)', 1761.0, 1378), ('edaBitE xác minh, EPYC (Feneuil tr. 4)', 897.9, 747),
       ('edaBitE tạo, M3 Pro (edaBitE tr. 27)', 815.29, 1378), ('edaBitE xác minh, M3 Pro (edaBitE tr. 27)', 504.04, 747),
       ('Nowhere Man nguyên khối tạo, M4 (Nowhere Man tr. 13)', 485, 1012),
       ('Nowhere Man nguyên khối xác minh, M4 (Nowhere Man tr. 13)', 289, 610)]
for t, a, b in CAP: o.append(f'   {t}: {b}/{a} = {b/a:.2f}')
f = [45/62.0, 21/31.9, 1378/1761.0, 747/897.9]
o.append(f'   EPYC sang i7: {min(f):.2f} đến {max(f):.2f}')
a, b = 45/62.0, 1378/1761.0
o.append(f'   GordieHowe trực tiếp ROM, tạo 93,1 ms trên EPYC -> i7 khoảng {93.1*a:.0f} đến {93.1*b:.0f} ms')
o.append(f'   Khoảng rộng 0,5 đến 0,8 của Dragone tr. 15: {93.1*.5:.0f} đến {93.1*.8:.0f} ms')
o.append(f'   GordieHowe mô phỏng QROM, tạo 141,7 ms trên EPYC -> {141.7*a:.0f} đến {141.7*b:.0f} ms')

o += ['', 'C. CHUỖI QUY ĐỔI KÍCH THƯỚC']
o.append(f'   213,6 KiB = {213.6*1.024:.1f} KB; SmallWood+ 86,5 KB = {86.5/1.024:.1f} KiB; tỉ số {213.6*1.024/86.5:.2f}; nếu quên đổi đơn vị {213.6/86.5:.2f}')
o.append(f'   GordieHowe QROM / ROM: {548.5/213.6:.2f}; rML-DSA 103,6 KiB = {103.6*1.024:.1f} KB')
o.append(f'   mdoc: GordieHowe 458,3 KB, SmallWood+ 199,7 KB, tỉ số {458.3/199.7:.2f}; thời gian tạo 473,7 và 15472 ms, tỉ số {15472/473.7:.1f}')
o.append(f'   sở hữu: thời gian tạo 62,0 và 2125 ms, tỉ số {2125/62.0:.1f}')
o += ['', 'D. NGƯỠNG KẾT LUẬN KHI KHÁC MÁY VÀ KHÔNG CÓ HỆ CHUNG']
h = [1378/815.29, 1761/815.29, 1012/485, 1/min(f)]
o.append('   hệ số máy lớn nhất đã gặp: ' + ', '.join(f'{x:.2f}' for x in h) + f'; lớn nhất {max(h):.2f}')
o.append(f'   GordieHowe (EPYC) so với SmallWood+ (Core Ultra 7): 2125/59,1 = {2125/59.1:.0f} lần, vượt ngưỡng 3 lần')
o.append(f'   edaBitE (M3 Pro) so với SmallWood+: 2125/815,29 = {2125/815.29:.2f} lần, dưới ngưỡng 3 lần')
open('code/ket-qua/tq_ma_tran.txt', 'w', encoding='utf-8').write('\n'.join(o) + '\n'); print('\n'.join(o))
