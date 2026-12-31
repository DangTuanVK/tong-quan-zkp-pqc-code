#!/usr/bin/env python3
"""So lieu tu tinh cua Chuong 7. Chay: python3 code/vi_du_ch7.py > code/ket-qua/vi_du_ch7.txt"""
import math
from math import log2, asin, sqrt, sin
print("1. Grover mot truy van tren 4 cam ket, 1 cam ket thuan loi")
def grover(N, dau, k, do=False):
    v = [1 / sqrt(N)] * N
    for _ in range(k):
        v = [-x if i in dau else x for i, x in enumerate(v)]
        m = sum(v) / N
        v = [2 * m - x for x in v]
    return v
print("  bien do sau 1 truy van:", [round(x, 6) for x in grover(4, {2}, 1)], "-> xac suat", round(grover(4, {2}, 1)[2] ** 2, 6))
print("  co dien, 1 truy van roi doan: 1/4 + 3/4*1/3 =", 1 / 4 + 3 / 4 / 3)
# do thanh ghi truy van truoc khi truy van: trang thai |a0>
p = 0
for a0 in range(4):
    v = [0.0] * 4; v[a0] = -1.0 if a0 == 2 else 1.0
    m = sum(v) / 4; v = [2 * m - x for x in v]
    p += v[2] ** 2 / 4
print("  neu do thanh ghi truy van truoc khi truy van: xac suat con", round(p, 6))

print("\n2. Schnorr do choi, |C| = 11: ti le cam ket thuan loi 1/11")
t = asin(1 / sqrt(11))
for q in range(0, 4):
    print(f"  Q={q}: co dien 1-(10/11)^(Q+1) = {1-(10/11)**(q+1):.3f}; Grover sin^2((2Q+1)theta) = {sin((2*q+1)*t)**2:.3f}")

print("\n3. Do va lap trinh lai")
for q in (1, 3, 10):
    print(f"  Q={q}: moi truy van 2/{2*q+1}, dau ra 1/{2*q+1}, he so 1/{(2*q+1)**2}")
print("\n   Mat mat nhieu vong, log2[(2Q+mu+1)^(2mu)/mu!] voi Q = 2^64")
Q = 2 ** 64
for mu in (1, 2, 3, 4):
    print(f"   mu={mu}: {2*mu*log2(2*Q+mu+1)-log2(math.factorial(mu)):.1f} bit; ROM tong quat Q^mu: {64*mu} bit")
print("   epsilon can co de xac suat sau bien doi <= 2^-64 (Q = 2^64):")
print("   ROM tuyen tinh: 128; QROM Q^2: 192; (2Q+1)^2:", round(2 * log2(2 * Q + 1) + 64, 1))
for mu in (2, 3, 4):
    print(f"   QROM mu={mu}: {2*mu*log2(2*Q+mu+1)-log2(math.factorial(mu))+64:.1f}")
print("   do dai bam: ROM Q^2/2^l ->", 192, "; QROM Q^3/2^l ->", 256)

print("\n4. Lap tuan tu 4 vong, moi vong 1/2^32")
print("   tuong tac: 2^-128; co dien ~ 4*2^32 = 2^34 truy van; Grover: 4*(pi/4)*2^16 = 2^%.2f" % log2(4 * math.pi / 4 * 2 ** 16))

print("\n5. Uoc luong ROM -> QROM cho he bam: rho = 1/4, ban kinh Johnson")
b = -log2(sqrt(1 / 4)); print("   bit moi lan truy van:", b, "; 128 ->", 128 / b, "; 192 ->", 192 / b)
print("   ti so so truy van 1.5, do dai bam 256/192 = %.3f, tich = %.2f" % (256 / 192, 1.5 * 256 / 192))

print("\n6. Ti so QROM/ROM tu so do da cong bo")
for ten, r, q in [("[SG26] kich thuoc", 218.6, 562.4), ("[SG26] thoi gian chung minh", 62.0, 146.8), ("[SG26] xac minh", 31.9, 72.1),
                  ("mdoc kich thuoc", 458.3, 1043.3), ("mdoc chung minh", 473.7, 921.7), ("mdoc xac minh", 247.0, 486.3),
                  ("GordieHowe 44 ban dia KiB", 161.0, 428.2), ("44 mo phong", 213.6, 548.5),
                  ("65 ban dia", 166.2, 439.6), ("65 mo phong", 230.4, 579.1), ("87 ban dia", 176.8, 457.7), ("87 mo phong", 250.8, 604.4)]:
    print(f"   {ten}: {r} -> {q}, x{q/r:.2f}")
print("   213.6 KiB = %.1f KB; 548.5 KiB = %.1f KB (1 KB = 1000 byte)" % (213.6 * 1.024, 548.5 * 1.024))

print("\n7. Biet danh khong duoc bam (nhom cap 11 trong Z_23^*)")
P, g, u, w, h = 23, 2, 3, 7, 13
inv = lambda x, m: pow(x, m - 2, m)
print("   biet danh dung N = 3^7 =", pow(u, w, P))
r, r2, e = 4, 2, 3
a1, a2, z = pow(g, r, P), pow(u, r2, P), (r + e * w) % 11
w2 = (w + (r - r2) * inv(e, 11)) % 11; N = pow(u, w2, P)
print("   a1 =", a1, " a2 =", a2, " z =", z, " w' =", w2, " N' =", N)
print("   kiem 1: 2^z =", pow(g, z, P), "; a1 h^e =", a1 * pow(h, e, P) % P)
print("   kiem 2: 3^z =", pow(u, z, P), "; a2 N'^e =", a2 * pow(N, e, P) % P)
print("   so biet danh hop le khi r' chay 0..10:", len({pow(u, (w + (r - k) * inv(e, 11)) % 11, P) for k in range(11)}))

print("\n8. Tua lai: xac suat thanh cong eps -> eps^2 (co dien), eps^3 (luong tu); FAEST va SDitH")
for x in (10, 20, 40): print(f"   eps=2^-{x}: 2^-{2*x}, 2^-{3*x}")
print("   can Don 2022: 34 l q/2^(n/2) + 2365 q^3/2^n, l = 2^10, q = 2^64")
for n in (256, 384, 512):
    print(f"   n={n}: 2^{log2(34)+10+64-n/2:.1f}, 2^{log2(2365)+192-n:.1f}")
print("   Jackson eps^2/(64 Q^4), eps=1, Q=2^64: 2^-%d" % (6 + 256))
print("\n9. Nghiem bai tap")
q=5; print("   Q=5: 2/11, 1/11, 1/121; (2Q+mu+1)^(2mu)/mu! mu=2,Q=5:", 13**4/2)
r2=6; w2=(w+(r-r2)*inv(e,11))%11; print("   r'=6: a2 =",pow(u,6,P),"w' =",w2,"N' =",pow(u,w2,P), pow(u,z,P)==pow(u,6,P)*pow(pow(u,w2,P),e,P)%P)
print("\n10. Doc muc an toan cua [SG26]")
print("   ROM 2^-114: Q ~ 2^114; QROM 2^-236: Q ~ 2^118; tham so ROM truoc doi thu luong tu: 2^57")
print("   Barbosa Hinh 8, chenh ROM -> QROM (bit):", 206-58, 257-113, 847-360, 1260-538)
print("   Bai tap 1b: 8 cam ket, Grover 1 va 2 truy van:", [round(sin((2*k+1)*asin(1/sqrt(8)))**2, 4) for k in (1, 2)])
print("   ROM tong quat Q^mu, dich 2^-64: mu=2,3,4 ->", [64*m+64 for m in (2, 3, 4)])
print("\n11. Dieu kien 2 gamma eta n (m+k) < q/32 cua Jackson (tr. 4) voi ML-DSA-44, lay can duoi eta = 1")
v = 2 * 350209 * 1 * 256 * 9; print("   ve trai =", v, " floor(q/32) =", 8380417 // 32, " thoa:", v < 8380417 // 32)
