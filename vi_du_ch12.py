#!/usr/bin/env python3
"""Chương 12: số tự tính cho sáu đề xuất bài báo và lộ trình 48 tháng.

Mọi số đầu vào lấy từ tài liệu gốc (trang PDF ghi bên cạnh) hoặc từ kết quả
của các chương trước (code/ket-qua/vi_du_ch10.txt, vi_du_ch11.txt).
Kết quả: code/ket-qua/vi_du_ch12.txt
"""
import math, os

out = []
def p(*a): out.append(' '.join(str(x) for x in a))

# ---------------------------------------------------------------------------
# Đầu vào
# SmallWood+ mdoc, ML-DSA-44 (feneuil2026mldsa, tr. 40, Bảng 11)
MDOC_F2, MDOC_FQ, MDOC_CONS, MDOC_TOT = 78.2, 121.2, 0.3, 199.7
MDOC_PERM = 140                  # tr. 40
MDOC_T, MDOC_V = 15.5, 13.6      # s, tr. 40
BIEN_KB, BIEN_MS = 0.3738, 2.319 # chi phí biên SmallWood+ (Bảng tab:ch10-bien, vi_du_ch10)
QROM = (2.57, 2.66)              # hệ số QROM đo trên GordieHowe ở ML-DSA-44 (vi_du_ch11, phần C)
TB = (1.9, 2.8)                  # tỉ số thiết bị/máy tính (vi_du_ch11, phần D)
TB_PI4 = 5.04

# ---------------------------------------------------------------------------
p('CHƯƠNG 12: SỐ TỰ TÍNH (ngoại suy thô, chưa phải số đo)')
p()
p('A. VÍ DỤ XUYÊN SUỐT: NGÂN SÁCH KÍCH THƯỚC CỦA B4 SO VỚI SMALLWOOD+ MDOC (ML-DSA-44, ROM)')
p(f'   SmallWood+ mdoc: F2 {MDOC_F2} + Fq {MDOC_FQ} + nhất quán {MDOC_CONS} = {MDOC_F2+MDOC_FQ+MDOC_CONS:.1f} KB (bài ghi {MDOC_TOT})')
p(f'   Tỉ lệ phần Fq: {MDOC_FQ/MDOC_TOT*100:.1f}%, phần F2: {MDOC_F2/MDOC_TOT*100:.1f}%')
for them_tt, them_th in ((1, 13), (2, 15)):
    perm = MDOC_PERM + them_tt + them_th
    f2 = MDOC_F2 + BIEN_KB * (them_tt + them_th)
    du_fq = MDOC_TOT - MDOC_CONS - f2
    du_fq100 = 100 - MDOC_CONS - f2
    p(f'   Thêm {them_tt} hoán vị thuộc tính + {them_th} hoán vị thu hồi: {perm} hoán vị, F2 ≈ {f2:.1f} KB')
    p(f'      Ngân sách Fq để nhỏ hơn 199,7 KB: {du_fq:.1f} KB (giảm {(1-du_fq/MDOC_FQ)*100:.1f}% so với 121,2)')
    p(f'      Ngân sách Fq để nhỏ hơn 100 KB : {du_fq100:.1f} KB (giảm {(1-du_fq100/MDOC_FQ)*100:.1f}%)')
    p(f'      Thời gian phần F2 thêm: {BIEN_MS*(them_tt+them_th):.0f} ms (chi phí biên đo riêng mạch Keccak)')
an = 106
p(f'   Che giấu bên cấp bằng ExpandA trong mạch (+{an} hoán vị): F2 thêm {BIEN_KB*an:.1f} KB')
p(f'   Áp hệ số QROM {QROM} cho 199,7 KB: {MDOC_TOT*QROM[0]:.0f} đến {MDOC_TOT*QROM[1]:.0f} KB (giả định)')
f2_155 = MDOC_F2 + BIEN_KB * 15
p(f'   Áp hệ số QROM cho riêng F2 ≈ {f2_155:.1f} KB: {f2_155*QROM[0]:.0f} đến {f2_155*QROM[1]:.0f} KB')
p()

# ---------------------------------------------------------------------------
p('B. B6: MỨC TĂNG TỐC CẦN CÓ ĐỂ ĐẠT NGƯỠNG TRÊN ĐIỆN THOẠI')
for nguong in (3.0, 5.0):
    for k in TB:
        may = nguong / k
        p(f'   Ngưỡng {nguong:.0f} s trên điện thoại, tỉ số {k}: cần ≤ {may:.2f} s trên Core Ultra 7 255H, tăng tốc {MDOC_T/may:.1f} lần so với 15,5 s')
p(f'   Ngoại suy hiện tại: {MDOC_T*TB[0]:.0f} đến {MDOC_T*TB[1]:.0f} s; Raspberry Pi 4: {MDOC_T*TB_PI4:.0f} s')
p('   Mốc: Longfellow mdoc ECDSA 931 ms Pixel 9, 437 ms iPhone 15+ (frigo2024ecdsa tr. 39)')
p()

# ---------------------------------------------------------------------------
p('C. B1: KÍCH THƯỚC MA TRẬN ĐO')
he = {  # thời gian tạo ML-DSA-44 khóa lộ, ms, một nhân (nguồn ghi bên cạnh)
    'Longfellow nền (Dragone tr.16)': 1463,
    'edaBitE (Dragone tr.16)': 1378,
    'GordieHowe (Dragone tr.16)': 45,
    'SmallWood+ (Feneuil tr.4, máy khác)': 2125,
    'vole-mole (PR 49, máy khác)': 57,
}
n_he, n_bt, n_ts, n_mh, n_may, n_luong = 6, 3, 4, 2, 2, 2
day_du = n_he * n_bt * n_ts * n_mh * n_may * n_luong
p(f'   Đầy đủ: {n_he} hệ x {n_bt} biến thể x {n_ts} bộ tham số x {n_mh} mô hình x {n_may} máy x {n_luong} chế độ luồng = {day_du} cấu hình')
loi = 5 * n_bt * 1 * n_mh * n_may * 1
p(f'   Lõi (5 hệ dựa trên hàm băm, ML-DSA-44, 1 luồng): {loi} cấu hình')
tong = sum(he.values())
p(f'   Tổng thời gian tạo một lượt 5 hệ (ROM, máy tính): {tong} ms')
s_rom = tong * 100 / 1000
s_qrom = s_rom * QROM[1]
s_bt = (s_rom + s_qrom) * n_bt
p(f'   100 lần chạy mỗi cấu hình (như Dragone tr.16): ROM {s_rom:.0f} s, QROM (x{QROM[1]}) {s_qrom:.0f} s; ba biến thể: {s_bt/3600:.2f} giờ')
p(f'   Trên thiết bị (x{TB[1]}): {s_bt*TB[1]/3600:.2f} giờ')
p()

# ---------------------------------------------------------------------------
p('D. LỘ TRÌNH 48 THÁNG: SỐ VIỆC CHẠY ĐỒNG THỜI')
viec = {  # (bắt đầu làm, kết thúc làm, nộp từ, nộp đến)
    'B1': (4, 12, 10, 14),
    'B2': (12, 20, 16, 22),
    'B3': (14, 26, 22, 28),
    'B5': (18, 32, 26, 34),
    'B4': (24, 34, 30, 36),
    'B6': (32, 42, 38, 44),
}
dem = []
for t in range(1, 49):
    dem.append(sum(1 for a, b, _, _ in viec.values() if a <= t <= b))
p('   Tháng : ' + ' '.join(f'{t:2d}' for t in range(1, 49)))
p('   Số bài: ' + ' '.join(f'{d:2d}' for d in dem))
p(f'   Nhiều nhất {max(dem)} bài cùng lúc, ở các tháng {[t+1 for t, d in enumerate(dem) if d == max(dem)]}')
p(f'   Tổng số bài-tháng: {sum(dem)}; số tháng không có bài nào đang làm: {[t+1 for t, d in enumerate(dem) if d == 0]}')
for k, (a, b, c, d) in viec.items():
    p(f'   {k}: làm {a}-{b} ({b-a+1} tháng), nộp {c}-{d}')
p()

# ---------------------------------------------------------------------------
p('E. B2: KHẤU HAO CHỨNG MINH SLH-DSA MỘT LẦN TRONG CHỨNG CHỈ PHÁI SINH')
slh_kb, slh_s = 1506, 9.2     # vi_du_ch11 phần B, SmallWood+, SLH-DSA-SHAKE-128s
tr_kb = 29.6 + BIEN_KB * (143 - 10)   # vi_du_ch11 phần A
tr_s = 0.37
p(f'   Một lần: {slh_kb} KB, {slh_s} s; mỗi lần trình diện (143 hoán vị): {tr_kb:.1f} KB, {tr_s} s')
nk = math.ceil(slh_kb / (0.1 * tr_kb)); nt = math.ceil(slh_s / (0.1 * tr_s))
p(f'   Số lần trình diện để phần một lần dưới 10% chi phí trung bình mỗi lần: {nk} (kích thước), {nt} (thời gian)')
p()

# ---------------------------------------------------------------------------
p('F. ĐỐI CHIẾU KẾ HOẠCH CÔNG BỐ: ĐỀ CƯƠNG (4 BÀI) VÀ SÁCH (6 BÀI)')
de_cuong = {'Benchmark': (12, 16), 'Arithmetization': (22, 28), 'Giao thức chứng chỉ': (32, 38), 'Thiết bị': (40, 44)}
sach = {'B1': (10, 14), 'B3': (22, 28), 'B4': (30, 36), 'B6': (38, 44)}
for (k1, v1), (k2, v2) in zip(de_cuong.items(), sach.items()):
    p(f'   {k1:22s} {v1[0]}-{v1[1]}  ->  {k2} {v2[0]}-{v2[1]}  (dời {v2[0]-v1[0]:+d} / {v2[1]-v1[1]:+d} tháng)')
p('   Thêm mới: B2 16-22, B5 26-34')

# ---------------------------------------------------------------------------
p()
p('G. B3: PHẦN ĐẠI SỐ CỦA CHỮ KÝ THIẾT BỊ TRONG SMALLWOOD+ MDOC (ước lượng tỉ lệ)')
an, lo = 51520, 16464   # feneuil2026mldsa tr. 36, Bảng 7: giá trị cam kết bởi C^(q), khóa ẩn / khóa lộ
ti = an / (an + lo)
p(f'   Giá trị cam kết: khóa ẩn {an}, khóa lộ {lo}; tỉ lệ của chữ ký thiết bị {ti*100:.1f}%')
p(f'   Nếu kích thước Fq tỉ lệ thuận với số giá trị cam kết: thiết bị ≈ {ti*MDOC_FQ:.1f} KB, bên cấp ≈ {(1-ti)*MDOC_FQ:.1f} KB')
p('   (giả định thô: SmallWood+ dưới tuyến tính, nên tỉ lệ thật khác)')
z = 46   # Chương 6, eq:ch6-uoc-luong: phần z1 của LNP22 cho kiểm khoảng z ML-DSA-44
p(f'   Kiểm khoảng z bằng LNP22 (Chương 6): {z} KB, tức {z/(ti*MDOC_FQ)*100:.0f}% phần thiết bị ước lượng')
for muc in (114.8, 15.1):
    du = muc - (1-ti)*MDOC_FQ
    p(f'   Ngân sách Fq {muc} KB -> phần lưới của thiết bị phải ≤ {du:.1f} KB (giữ phần bên cấp như SmallWood+)')

os.makedirs(os.path.join(os.path.dirname(__file__), 'ket-qua'), exist_ok=True)
open(os.path.join(os.path.dirname(__file__), 'ket-qua', 'vi_du_ch12.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
