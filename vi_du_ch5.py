"""Số tự tính của Chương 5 (MPC-in-the-head và VOLE-in-the-head).

Chạy: python3 code/vi_du_ch5.py > code/ket-qua/vi_du_ch5.txt
"""
import math
from fractions import Fraction as F
from itertools import product

P = 17


def h(s):
    print("\n== " + s)


h("1. Phân rã ba nhánh (ZKBoo) cho 6*4 = 24 = 7 mod 17")
a = (3, 9, 11)
b = (2, 8, 11)
R = (5, 1, 12)
assert sum(a) % P == 6 and sum(b) % P == 4
c = [(a[i]*b[i] + a[(i+1) % 3]*b[i] + a[i]*b[(i+1) % 3] + R[i] - R[(i+1) % 3]) % P for i in range(3)]
print("phần của a:", a, "của b:", b, "R:", R)
print("phần của c:", c, "tổng", sum(c) % P)
assert sum(c) % P == 7
c2 = list(c)
c2[2] = (c2[2] + 1) % P
print("gian lận c = 8: sửa phần 3 thành", c2, "-> thử thách mở (3,1) phát hiện; (1,2), (2,3) xem phần 3 không tính lại")

h("2. Số lần lặp MPCitH, sai số 2^-128")
for lam in (40, 80, 128, 256):
    print(lam, "bit, 3 bên (2/3):", math.ceil(lam/(math.log2(3)-1)),
          "; n = 16:", math.ceil(lam/4), "; n = 64:", math.ceil(lam/6), "; n = 256:", math.ceil(lam/8))
t = 1
while (1.5)**(t/2) < 2.0**128:
    t += 1
print("Picnic, Grover: (3/2)^(t/2) >= 2^128 -> t =", t)

h("3. VOLE như cam kết trên F_17: q = u*Delta + v")
w1, w2, w3 = 6, 4, 7
v1, v2, v3 = 3, 10, 5
D = 9
q = [(w*D + v) % P for w, v in ((w1, v1), (w2, v2), (w3, v3))]
print("w =", (w1, w2, w3), "v =", (v1, v2, v3), "Delta =", D, "q =", q)
w1p = 8
print("mở w1 = 8 cần v' = v1 + (6-8)*Delta =", (v1 + (w1-w1p)*D) % P)

h("4. QuickSilver: B = q1 q2 - q3 Delta = A0 + A1 Delta + A2 Delta^2")


def coef(w1, w2, w3):
    return (v1*v2 % P, (w1*v2 + w2*v1 - v3) % P, (w1*w2 - w3) % P)


A0, A1, A2 = coef(w1, w2, w3)
B = (q[0]*q[1] - q[2]*D) % P
print("trung thực: A =", (A0, A1, A2), "B =", B, "A0 + A1 D =", (A0 + A1*D) % P)
assert B == (A0 + A1*D) % P and A2 == 0
C0, C1, C2 = coef(w1, w2, 8)
print("gian lận w3 = 8: A =", (C0, C1, C2))
best = 0
hist = {}
for x0, x1 in product(range(P), repeat=2):
    good = [d for d in range(P) if (C0 + C1*d + C2*d*d - x0 - x1*d) % P == 0]
    hist[len(good)] = hist.get(len(good), 0) + 1
    if len(good) == 2 and best == 0:
        best = 1
        print("ví dụ gửi (A0', A1') =", (x0, x1), "qua với Delta =", good)
print("số cặp (A0', A1') theo số Delta qua được:", dict(sorted(hist.items())), "-> tối đa 2/17")

h("5. Che A0, A1 bằng một VOLE ngẫu nhiên (u*, v*)")
us, vs = 12, 2
qs = (us*D + vs) % P
print("A0~ =", (A0+vs) % P, "A1~ =", (A1+us) % P, "B~ =", (B+qs) % P, "kiểm:", ((A0+vs) + (A1+us)*D) % P)

h("6. VOLE từ N = 4 lá, trên F_17, Delta trong {0,1,2,3}")
r = [5, 11, 2, 14]
u = sum(r) % P
v = (-sum(i*x for i, x in enumerate(r))) % P
print("r =", r, "u =", u, "v =", v)
for j in range(4):
    qq = sum((j-i)*r[i] for i in range(4)) % P
    assert qq == (u*j + v) % P
    print("Delta =", j, "bên xác minh dùng r_i, i !=", j, ": q =", qq, " u*Delta+v =", (u*j+v) % P)
w = 6
d = (w - u) % P
print("hiệu chỉnh d = w - u =", d, "; Delta = 2: q + d*Delta =", (sum((2-i)*r[i] for i in range(4)) + 2*d) % P,
      "= w*Delta + v =", (w*2 + v) % P)

h("7. Cây GGM: N lá, mở N-1 lá")
for k in (2, 4, 8, 11):
    print("N = 2^%d: %d hạt giống, %d byte ở lambda = 128; gửi thẳng %d byte" % (k, k, 16*k, 16*(2**k-1)))

h("8. Kích thước FAEST v2, công thức đặc tả tr. 14 (bit)")


def faest(ell, lam, tau, B, T, nl):
    parts = [("hiệu chỉnh VOLE và bằng chứng bí mật", tau*ell), ("mặt nạ bậc 3", tau*2*lam), ("kiểm nhất quán", tau*(lam+B)),
             ("mở cây", T*lam), ("cam kết lá", nl*lam*tau), ("phần còn lại", lam+128+32)]
    return parts


for name, ar, ref in (("FAEST-128s", (1280, 128, 11, 16, 102, 3), 4506),
                      ("FAEST-128f", (1280, 128, 16, 16, 110, 3), 5924),
                      ("FAEST-EM-128s", (960, 128, 11, 16, 103, 2), 3906),
                      ("FAEST-EM-128f", (960, 128, 16, 16, 112, 2), 5060)):
    pr = faest(*ar)
    tot = sum(x for _, x in pr)
    print(name, "tổng", tot/8, "byte; đặc tả", ref)
    if name == "FAEST-128s":
        for n, x in pr:
            print("   %-32s %6.0f byte %5.1f%%" % (n, x/8, 100*x/tot))

h("9. Phần Keccak trong VOLEitH: byte bằng chứng bí mật/hoán vị x tau")
cases = [("ML-DSA-44, khóa lộ (cố định)", 10), ("ML-DSA-44, khóa ẩn (cố định)", 116),
         ("SLH-DSA-SHAKE-128s, trung bình", 2154), ("SLH-DSA-SHAKE-128s, cố định", 3959)]
for nm, n in cases:
    print("%-34s n=%4d | bậc 2 (4800 B) tau=16: %9.1f KB | bậc 16 (800 B) tau=16: %8.1f KB, tau=11: %8.1f KB | 1000 B, 1 bit/bit: %7.1f KB"
          % (nm, n, n*4800*16/1e3, n*800*16/1e3, n*800*11/1e3, n*1000/1e3))

h("10. Nâng bit lên số mũ: x = 13 = 1101b trong F_32 = F_2[X]/(X^5+X^2+1)")


def mul(a, b, m=0b100101, k=5):
    r = 0
    while b:
        if b & 1:
            r ^= a
        b >>= 1
        a <<= 1
        if a >> k:
            a ^= m
    return r


def pw(e):
    r = 1
    for _ in range(e):
        r = mul(r, 2)
    return r


bits = [1, 0, 1, 1]
prod_ = 1
fac = []
for j, bj in enumerate(bits):
    f = 1 ^ mul(pw(2**j) ^ 1, bj)
    fac.append(bin(f))
    prod_ = mul(prod_, f)
print("thừa số:", fac, "tích:", bin(prod_), "X^13 =", bin(pw(13)))
assert prod_ == pw(13)
assert len({pw(e) for e in range(31)}) == 31
print("hai cặp trên F_17: x = (13, 6), bit cho (13, 6); chi = (2, 5): E =", 2*13+5*6, "mod 17 =", (2*13+5*6) % 17)
print("X có cấp 31, E = 56 > 30 nên F_32 quá nhỏ cho hai cặp; chi = (1,2): E =", 13+12, "mod 17 =", 25 % 17)
print("sai x2 = 7: vế F_17 =", (13+14) % 17, " khác ", 25 % 17)
bad = [c for c in range(17) if (c*(6-7)) % 17 == 0]
print("sai một cặp: số chi_2 lọt =", len(bad), "/17")
kap = math.ceil(math.log2(366*2**23)) + 23
print("số lần lặp ML-DSA ceil(128/log2 q) =", math.ceil(128/math.log2(8380417)))

h("11. So kích thước")
print("SHA-256 ZKB++/ZKBoo: 401/835.91 =", 401/835.91)
print("Picnic/Fish 10-38:", 195458/118525)
print("KKW 64 / Fish-10-38 (KB):", 38.5, 118.525)
print("FAEST v1 128s 5559... v2 4506: tỉ số", 4506/5559, "EM", 3906/5559)
print("SmallWood/VOLEitH 2^12 cổng, 64 bit:", 364.5/56.2, 364.5/40.8, "256 bit:", 1450.7/134.7, 1450.7/86.6)
print("edaBitE/Mystique 512 cặp:", 679.8/68.2)
print("edaBitE 1011.9 so PR49 29.563:", 1011.9/29.563, " SmallWood 86.5:", 1011.9/86.5)
print("PR49: bằng chứng bí mật 162264 bit =", 162264/8, "byte; Keccak 62144+8256+8000 =", (62144+8256+8000)/162264)
print("cam kết từng bit thay cho PRG, tau=16:", 162264*16/8/1e3, "KB")
print("RainHash 448*11 =", 448*11/1e3, "KB; Keccak 800*11 =", 800*11/1e3)
print("Loquat/CAPSS Anemoi-3:", 57e3/9504, 148825/24671, "; so SPHINCS+s", 458920/24671)
print("MPCitH gate: 2^20 cổng, VOLEitH 16 bit/cổng =", 2**20*16/8/1e6, "MB; Limbo 42 =", 2**20*42/8/1e6, "MB")
