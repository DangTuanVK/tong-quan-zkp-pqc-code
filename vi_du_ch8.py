#!/usr/bin/env python3
"""Số tự tính của Chương 8 (chứng chỉ ẩn danh cổ điển). Chạy: python3 code/vi_du_ch8.py > code/ket-qua/vi_du_ch8.txt
Kiểm lại các ví dụ số tính tay trong chapters/ch8 bằng Python; mỗi dòng in kết quả và so với số in trong sách."""
from math import ceil, log2

def kiem(ten, tinh, sach):
    print(f"  {ten}: tính được {tinh}, sách ghi {sach} -> {'KHỚP' if tinh == sach else 'LỆCH'}")

p, l = 23, 11          # nhóm cấp 11 sinh bởi 2 trong Z_23^* (Ví dụ ex:ch3-schnorr)
print("1. VÍ DỤ BBS TRÊN NHÓM CẤP 11 (ch8/nen-tang.tex, Ví dụ ex:ch8-bbs)")
kiem("2 có cấp 11 mod 23", pow(2, 11, p), 1)
g1, h0, h1, h2, x = 3, 2, 6, 12, 3
kiem("g1 = 2^8", pow(2, 8, p), g1); kiem("h1 = 2^9", pow(2, 9, p), h1); kiem("h2 = 2^10", pow(2, 10, p), h2)
skD = 7; pkD = pow(h0, skD, p); kiem("pk_D = h0^7", pkD, 13)
m1, m2 = 1, 5
C = g1 * pkD * pow(h1, m1, p) * pow(h2, m2, p) % p; kiem("C = g1 pk_D h1^m1 h2^m2", C, 3)
kiem("số mũ 8+7+9+50 mod 11", (8 + 7 + 9 + 50) % l, 8)
e = 4; inv = pow(x + e, -1, l); kiem("(x+e)^-1 mod 11", inv, 8)
A = pow(C, inv, p); kiem("A = C^(1/(x+e))", A, 6); kiem("A^(x+e) = C", pow(A, x + e, p), C)
for r, A_s, B_s in ((2, 13, 12), (5, 2, 8)):
    Ab = pow(A, r, p); Bb = pow(C * pow(A, -e, p) % p, r, p)
    kiem(f"r={r}: Ā = A^r", Ab, A_s); kiem(f"r={r}: B̄ = (C·A^-e)^r", Bb, B_s); kiem(f"r={r}: Ā^x = B̄", pow(Ab, x, p), Bb)

print("\n2. GẮN THIẾT BỊ (ch8/hien-trang.tex, tiếp Ví dụ ex:ch8-bbs)")
rho = 5; pkb = pkD * pow(2, rho, p) % p; kiem("pk̄ = 13·2^5 mod 23", pkb, 2); kiem("13·2^5 (chưa rút gọn)", 13 * 2 ** 5, 416)
w = 4; R = pow(2, w, p); kiem("R = 2^ω", R, 16)
c = 3; s = (w + c * skD) % l; kiem("s = ω + c·sk_D mod 11", s, 3)
kiem("phép kiểm 2^s = R·pk_D^c", pow(2, s, p), R * pow(pkD, c, p) % p)
print("  Ghi chú: phép kiểm trên dùng pk_D; khi trình diện với pk̄ = pk_D·h0^ρ, khóa bí mật tương ứng là sk_D + ρ.")
kiem("2^(ω + c(sk_D+ρ)) = R·pk̄^c", pow(2, (w + c * (skD + rho)) % l, p), R * pow(pkb, c, p) % p)

print("\n3. BỘ TÍCH LŨY RSA n = 1081 (ch8/hien-trang.tex)")
n = 23 * 47; kiem("n = 23·47", n, 1081)
o = next(k for k in range(1, 2000) if pow(4, k, n) == 1); kiem("cấp của 4 mod 1081", o, 253)
V = pow(4, 3 * 5 * 7, n); kiem("V = 4^105", V, 807)
W = pow(4, 3 * 7, n); kiem("W = 4^21 (số 5)", W, 144); kiem("W^5 = V", pow(W, 5, n), V)
inv7 = pow(7, -1, 253); kiem("7^-1 mod 253", inv7, 217)
V2 = pow(V, inv7, n); kiem("V' = 807^217", V2, 739); kiem("V' = 4^15", pow(4, 15, n), V2)
a, b = 3, -2; kiem("3·5 − 2·7", a * 5 + b * 7, 1)
W2 = pow(W, b, n) * pow(V2, a, n) % n; kiem("W' = 144^-2 · 739^3", W2, 64); kiem("W'^5 = V'", pow(W2, 5, n), V2)

print("\n4. THU HỒI BẰNG CÂY MERKLE SHAKE256 (2^20 mục)")
N = 2 ** 20; la = N // 256; sau = int(log2(la)); kiem("số lá (256 bit trạng thái mỗi lá)", la, 2 ** 12)
kiem("hoán vị = 1 (lá) + độ sâu", 1 + sau, 13)
cap = round(0.01 * N); kiem("số cặp liền kề khi 1% bị thu hồi", cap, 10486)
d = ceil(log2(cap)); kiem("độ sâu cây cặp", d, 14); kiem("hoán vị = 1 + độ sâu", 1 + d, 15)
print("  Giả định của sách: băm hai nút 32 byte (64 byte < rate 136 byte của SHAKE256) tốn đúng một hoán vị.")

print("\n5. BĂM MSO 2231 BYTE")
L = 2231
kiem("số khối SHA-256 (đệm 1 byte 0x80 + 8 byte độ dài)", ceil((L + 9) / 64), 35)
# FIPS 204: mu = H(tr || M', 64), tr 64 byte; M' = 0 || |ctx| || ctx || M, ctx rỗng -> 2 byte tiền tố
du = 64 + 2 + L; k = du // 136 + 1   # đệm SHAKE luôn thêm ít nhất 1 byte
kiem("hoán vị SHAKE256 hấp thụ tr||M' (rate 136)", k, 17)
print(f"  ({du} byte, đệm tới bội của 136; không tính lượt vắt 64 byte đầu ra vì nằm trong khối cuối)")
