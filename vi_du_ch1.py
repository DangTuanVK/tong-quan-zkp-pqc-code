#!/usr/bin/env python3
"""Các con số minh họa của Chương 1. Chạy: python3 code/vi_du_ch1.py > code/ket-qua/vi_du_ch1.txt"""
import hashlib
print("SỐ MINH HỌA CHƯƠNG 1 (tự tính, giả định ghi kèm)")
print("\n1. VỊ TỪ ĐỦ 18 TUỔI: ngày mã hóa số nguyên NNNNTTNN, kiểm d + 180000 <= t")
t = 20261231
for d in (20070315, 20081231, 20090102):
    print(f"  d={d} d+180000={d+180000} t={t} ->", d + 180000 <= t)
print("\n2. BĂM CÓ MUỐI: h_i = SHA-256(r_i || a_i), muối 16 byte")
a = ["Nguyễn Văn A", "20070315", "VN", "000000000000"]
for i, x in enumerate(a, 1):
    r = bytes([i]) * 16
    print(f"  h_{i} =", hashlib.sha256(r + x.encode()).hexdigest()[:16], "... (muối minh họa cố định)")
print("  Băm không muối của ngày sinh: số ngày trong 100 năm =", int(365.25 * 100))
print("\n3. TẬP ẨN DANH: N người phân bố đều, lộ ngày sinh (100 năm), giới tính, một trong G đơn vị cư trú")
N = 10**8
for G in (1, 1000):
    print(f"  N={N} G={G}: trung bình {N/(36525*2*G):.1f} người mỗi tổ hợp")
print("\n4. CẤP LÔ: mỗi lần trình diện dùng một chứng chỉ; chữ ký ML-DSA-44 2420 byte, khóa thiết bị 1312 byte (FIPS 204 tr. 26)")
for tuan in (3, 10):
    k = tuan * 52
    print(f"  {tuan} lần/tuần: {k} chứng chỉ/năm; chữ ký {k*2420} byte; chữ ký + khóa thiết bị {k*(2420+1312)} byte")
print("\n5. BẤT ĐẲNG THỨC MOSCA x + y > z (năm, giả định minh họa)")
for ten, x, y in (("TLS chở hồ sơ y tế", 20, 5), ("chữ ký trên chứng chỉ hạn 1 năm", 1, 9), ("bản trình diện chứa thuộc tính", 30, 9)):
    print(f"  {ten}: x={x} y={y} x+y={x+y};", ", ".join(f"z={z}: {'có vấn đề' if x+y>z else 'chưa'}" for z in (8, 12, 20)))
print("\n6. TỈ SỐ KÍCH THƯỚC so với chữ ký ML-DSA-44 2420 byte (1 KB = 1000 byte)")
for ten, kb in (("PoK 86,5 KB", 86.5), ("mdoc 199,7 KB", 199.7)):
    print(f"  {ten}: {kb*1000/2420:.1f} lần")
