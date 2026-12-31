#!/usr/bin/env python3
"""Các số tự tính của Chương 11 (khoảng trống nghiên cứu).

Chạy: python3 code/vi_du_ch11.py > code/ket-qua/vi_du_ch11.txt
Mọi số đầu vào lấy từ tài liệu gốc (trang ghi trong nguon/ch11.md) hoặc từ
code/ket-qua/dem_keccak.txt (Chương 2). Đây là phép ngoại suy thô, không phải số đo.
"""


def n_mu(m_bytes):
    """Số hoán vị Keccak để tính mu = H(tr || M'), ctx rỗng (công thức eq:ch2-n-mu)."""
    return (66 + m_bytes) // 136 + 1


# Mạch cố định của FIPS 204, Phụ lục C (Chương 2): ML-DSA-44
ISSUER_PUBLIC_FIXED = 9      # 10 với thông điệp 32 byte = 9 + N_mu
ISSUER_HIDDEN_FIXED = 115    # 116 = 115 + N_mu (Feneuil và cộng sự, tr. 22)
DEVICE_HIDDEN_FIXED = 116    # khóa thiết bị ẩn, nonce 32 byte
REVOC_MERKLE = (13, 15)      # cây Merkle SHAKE256, 2^20 mục (Chương 8, tính tay)

# Chi phí biên một hoán vị (Bảng tab:ch10-bien, code/vi_du_ch10.py)
SW_BASE_KB, SW_BASE_P = 29.6, 10     # SmallWood+, phần F2 với 10 hoán vị (tr. 38)
SW_MDOC_KB, SW_MDOC_P = 78.2, 140    # phần F2 của mdoc (tr. 40, Bảng 11)
SW_T10, SW_T100 = 62.2, 270.9        # ms, mạch Keccak riêng 10 và 100 hoán vị (tr. 37)
SW_MARG_KB = (SW_MDOC_KB - SW_BASE_KB) / (SW_MDOC_P - SW_BASE_P)
SW_MARG_MS = (SW_T100 - SW_T10) / 90
VM_MARG_KB = 1.46                    # vole-mole: 8000 bit, 1,46 bit bằng chứng mỗi bit
EB_MARG = {"(3,0)": (28.3, 24.6), "(4,2)": (15.6, 64.9)}  # edaBitE: KB, ms mỗi hoán vị


def sw_size(p):
    return SW_BASE_KB + SW_MARG_KB * (p - SW_BASE_P)


def sw_time_ms(p):
    return SW_T10 + SW_MARG_MS * (p - SW_BASE_P)


print("CHƯƠNG 11: SỐ TỰ TÍNH (ngoại suy thô, chỉ phần băm trừ khi ghi khác)")
print()
print(f"Chi phí biên SmallWood+: {SW_MARG_KB:.4f} KB và {SW_MARG_MS:.3f} ms mỗi hoán vị")
print()

# ---------------------------------------------------------------- A
print("A. VÍ DỤ XUYÊN SUỐT: NGÂN SÁCH HOÁN VỊ CỦA MỘT BẢN TRÌNH DIỆN ĐỦ CHỨC NĂNG (ML-DSA-44)")
print("   Bên cấp ký chứng chỉ |M| byte; thiết bị ký nonce 32 byte với khóa ẩn;")
print("   thu hồi bằng cây Merkle SHAKE256 2^20 mục; mạch cố định theo Phụ lục C FIPS 204.")
for m in (32, 500, 1500, 2231):
    print(f"   |M| = {m:5d} byte: N_mu = {n_mu(m)}")
print()
M = 500
rows = []
base = ISSUER_PUBLIC_FIXED + n_mu(M)
rows.append(("Bên cấp lộ khóa", base))
rows.append(("+ chữ ký thiết bị, khóa ẩn", base + DEVICE_HIDDEN_FIXED))
rows.append(("+ thu hồi cây Merkle (13)", base + DEVICE_HIDDEN_FIXED + REVOC_MERKLE[0]))
hid = ISSUER_HIDDEN_FIXED + n_mu(M) + DEVICE_HIDDEN_FIXED + REVOC_MERKLE[0]
rows.append(("+ che giấu bên cấp bằng ExpandA trong mạch", hid))
print(f"   |M| = {M} byte")
print(f"   {'Cấu hình':45s} {'hoán vị':>8s} {'SW+ (KB)':>9s} {'SW+ (s)':>8s} {'v-m (KB)':>9s}")
for name, p in rows:
    print(f"   {name:45s} {p:8d} {sw_size(p):9.1f} {sw_time_ms(p)/1000:8.2f} {VM_MARG_KB*p:9.1f}")
print("   Đối chiếu: mạch mdoc của SmallWood+ có 140 hoán vị (tr. 40), phần F2 78,2 KB.")
p_full = rows[2][1]
print(f"   Tỉ lệ thiết bị trong cấu hình đủ (lộ bên cấp): {DEVICE_HIDDEN_FIXED/p_full*100:.1f}%")
print(f"   Tỉ lệ thu hồi: {REVOC_MERKLE[0]/p_full*100:.1f}% đến {REVOC_MERKLE[1]/(p_full-13+15)*100:.1f}%")
print(f"   Che giấu bên cấp thêm {hid - p_full} hoán vị, tức {(hid/p_full-1)*100:.1f}%")
print()

# ---------------------------------------------------------------- B
print("B. K2: NGOẠI SUY CHI PHÍ PHẦN BĂM CHO CHỮ KÝ SLH-DSA (bộ SHAKE, theo dem_keccak.txt)")
slh = {"SHAKE-128s": (2154, 3959), "SHAKE-128f": (6290, 11963),
       "SHAKE-192s": (3126, 5748), "SHAKE-256s": (4584, 8577)}
print(f"   {'Bộ':11s} {'tr.bình':>8s} {'cố định':>8s} {'/116':>6s} {'SW+ KB':>8s} {'SW+ s':>7s}"
      f" {'v-m MB':>7s} {'eB(4,2) MB':>11s} {'eB(4,2) s':>10s}")
for k, (avg, fx) in slh.items():
    print(f"   {k:11s} {avg:8d} {fx:8d} {fx/116:6.1f} {sw_size(fx):8.0f} {sw_time_ms(fx)/1000:7.1f}"
          f" {VM_MARG_KB*fx/1000:7.2f} {EB_MARG['(4,2)'][0]*fx/1000:11.1f} {EB_MARG['(4,2)'][1]*fx/1000:10.0f}")
print("   (/116: số lần so với mạch cố định ML-DSA-44 khóa ẩn; v-m: vole-mole; eB: edaBitE)")
print(f"   Tỉ số trung bình 128s / ML-DSA-44 khóa ẩn (99): {2154/99:.1f}")
print("   Loquat (tr. 52) ước lượng 4172 lần gọi hàm băm khi xác minh SPHINCS+-128s;")
print("   mạch cố định của sách: F 3689 + H 231 + T_len 7 + T_k 1 + H_msg 1 =", 3689 + 231 + 7 + 1 + 1)
print()

# ---------------------------------------------------------------- C
print("C. K5: GIÁ QROM ĐÃ ĐO (chỉ GordieHowe) VÀ PHÉP THỬ ÁP SANG HỆ KHÁC")
pairs = {"GH trực tiếp ML-DSA-44 (KiB)": (161.0, 428.2),
         "GH mô phỏng ML-DSA-44 (KiB)": (213.6, 548.5),
         "GH mô phỏng ML-DSA-65 (KiB)": (230.4, 579.1),
         "GH mô phỏng ML-DSA-87 (KiB)": (250.8, 604.4),
         "GH PoP theo Feneuil (KB)": (218.6, 562.4),
         "GH mdoc theo Feneuil (KB)": (458.3, 1043.3)}
fs = []
for k, (a, b) in pairs.items():
    fs.append(b / a)
    print(f"   {k:32s} {a:7.1f} -> {b:7.1f}  hệ số {b/a:.2f}")
print(f"   Khoảng hệ số của mọi cặp: {min(fs):.2f} đến {max(fs):.2f}")
fs44 = sorted(fs[:2])  # hai cặp ML-DSA-44 do Sharp và cộng sự tự đo
lo, hi = fs44
print(f"   Khoảng dùng trong sách (ML-DSA-44, Sharp tr. 28-29): {lo:.2f} đến {hi:.2f}")
for name, v in (("SmallWood+ PoP 86,5 KB", 86.5), ("SmallWood+ mdoc 199,7 KB", 199.7),
                ("vole-mole 29,6 KB", 29.6)):
    print(f"   Nếu {name} chịu cùng hệ số: {v*lo:.0f} đến {v*hi:.0f} KB (giả định, chưa có cơ sở)")
print()

# ---------------------------------------------------------------- D
print("D. K6: TỈ SỐ THỜI GIAN GIỮA THIẾT BỊ YẾU VÀ MÁY TÍNH, CÙNG CHƯƠNG TRÌNH")
ratios = [
    ("Longfellow mdoc ECDSA: Pixel 9 / amd64 (tr. 39)", 931, 526),
    ("Longfellow mdoc ECDSA: iPhone 15+ / amd64 (tr. 39)", 437, 526),
    ("rML-DSA tính trước: Galaxy A34 / x86 (tr. 15)", 1.06, 0.56),
    ("rML-DSA trực tuyến: Galaxy A34 / x86 (tr. 15)", 88.5, 43.9),
    ("rML-DSA tính trước: RPi 4 / x86 (tr. 15)", 2.82, 0.56),
    ("GordieHowe ROM 4 luồng: Pi 5 / EPYC (tr. 28)", 70, 25.6),
    ("GordieHowe QROM 4 luồng: Pi 5 / EPYC (tr. 28-29)", 170, 60.1),
    ("Nowhere Man bridged: iPhone 17 / M4 (tr. 13-14)", 516, 562),
]
rs = []
for name, a, b in ratios:
    rs.append(a / b)
    print(f"   {name:52s} {a/b:5.2f}")
print("   Ngoại suy thô cho SmallWood+ mdoc 15,5 s (Core Ultra 7 255H) với hệ số 1,9 đến 2,8:")
print(f"   {15.5*1.9:.0f} đến {15.5*2.8:.0f} s; với hệ số 5,0 (RPi 4): {15.5*5.0:.0f} s")
print()

# ---------------------------------------------------------------- E
print("E. K1: CÁC PHÉP SO SÁNH TRONG KHO, SỐ HỆ ĐƯỢC ĐẶT CÙNG MÁY")
cmp_ = [("Dragone và cộng sự, Hình 9 (i7-11850H, 1 nhân)",
         ["Longfellow nền", "edaBitE", "GordieHowe", "Nowhere Man", "GordieHowe mDL", "rML-DSA+BLNS"]),
        ("Sharp và cộng sự, Hình 6-7 (EPYC 9754)", ["Mirage", "GordieHowe", "Longfellow nền"]),
        ("vole-mole PR 49 (Ryzen 9 9900X)", ["vole-mole", "Longfellow glorious"]),
        ("Feneuil và cộng sự, Bảng 1 (hai máy)", ["SmallWood+", "GordieHowe", "edaBitE"])]
allsys = {"Longfellow nền", "Longfellow glorious", "edaBitE", "GordieHowe", "Nowhere Man",
          "GordieHowe mDL", "rML-DSA+BLNS", "Mirage", "vole-mole", "SmallWood+", "zkDilithium"}
seen = set()
for name, s in cmp_:
    seen |= set(s)
    print(f"   {name:52s} {len(s)} hệ")
print("   Hệ chưa từng được đo cùng máy với hệ khác:", sorted(allsys - seen))
same_machine = set(cmp_[0][1]) | set(cmp_[1][1]) | set(cmp_[2][1])
print("   Hệ chỉ được so khác máy:", sorted(seen - same_machine))
print()

# ---------------------------------------------------------------- F
print("F. K5: BA CÁCH GHI MỨC AN TOÀN, QUY VỀ CÙNG ĐỐI THỦ Q = 2^64 TRUY VẤN")
logQ = 64
cases = [("GordieHowe, tham số ROM, sai số vòng 2^-114, đối thủ cổ điển (Q*eps)", 114, 1),
         ("GordieHowe, tham số ROM, đối thủ lượng tử (Q^2*eps)", 114, 2),
         ("GordieHowe, tham số QROM, sai số vòng 2^-236, đối thủ lượng tử (Q^2*eps)", 236, 2),
         ("SmallWood+, 2^-128 mỗi truy vấn cổ điển (Q*eps)", 128, 1)]
for name, e, k in cases:
    v = k * logQ - e
    print(f"   {name:72s} log2 = {v:+d}" + ("  (vô nghĩa, > 1)" if v > 0 else ""))
