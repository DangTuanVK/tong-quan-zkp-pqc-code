#!/usr/bin/env python3
"""So lieu tu tinh cua Chuong 6. Chay: python3 code/vi_du_ch6.py > code/ket-qua/vi_du_ch6.txt"""
import math, random
P, D = 17, 4
def cen(x, q=P):
    x %= q
    return x - q if x > q // 2 else x
def mulZ(a, b, d=D):
    r = [0] * d
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if i + j < d: r[i + j] += x * y
            else: r[i + j - d] -= x * y
    return r
def mul(a, b): return [x % P for x in mulZ(a, b)]
def add(a, b): return [(x + y) % P for x, y in zip(a, b)]
def sub(a, b): return [(x - y) % P for x, y in zip(a, b)]
def sca(k, a): return [k * x % P for x in a]
def conj(a): return [a[0]] + [-a[D - i] for i in range(1, D)]   # a(X^-1)
def ev(a, x): return sum(c * pow(x, i, P) for i, c in enumerate(a)) % P
def C(v): return tuple(cen(x) for x in v)

a, s1, s2, t = [3, 14, 5, 9], [1, 0, -1, 1], [0, 1, 1, -1], [11, 2, 11, 14]
print("1. Khoa cua Vi du 2.2 xem nhu cam ket Ajtai [a 1](s1,s2) = t:", add(mul(a, s1), [x % P for x in s2]) == t)

print("\n2. Tich trong la he so hang")
print(" s1(X^-1) =", conj(s1), " s1(X^-1)s1(X) =", mulZ(conj(s1), s1))
print(" s2(X^-1)s2(X) =", mulZ(conj(s2), s2), " tong ||(s1,s2)||^2 =", mulZ(conj(s1), s1)[0] + mulZ(conj(s2), s2)[0])

print("\n3. Tran modulo 17")
for v in ([4, 1, 0, 0], [4, 2, 0, 0]):
    print(" v =", v, " ||v||^2 =", sum(x * x for x in v), " mod 17 =", sum(x * x for x in v) % P)
print(" nhi phan: <x,x-1> voi x=(1,0,1,1):", sum(x * (x - 1) for x in [1, 0, 1, 1]),
      "; voi x=(5,4,2,0):", sum(x * (x - 1) for x in [5, 4, 2, 0]), "mod 17 =", sum(x * (x - 1) for x in [5, 4, 2, 0]) % P)

print("\n4. ||s1||^2 <= 5 qua phan nhi phan: 5 - 3 = 2 = <(1,2,4,0), theta>")
th = [0, 1, 0, 0]
print(" theta =", th, " kiem:", sum(x * x for x in s1) + sum(x * y for x, y in zip([1, 2, 4, 0], th)))

print("\n5. Mat na he so hang")
f = mulZ(conj(s1), s1); f[0] -= 3
g, gam = [0, 5, 11, 2], 6
h = add(sca(gam, f), g)
print(" f =", f, " g =", g, " gamma =", gam, " h = gamma f + g =", h)
f2 = mulZ(conj([4, 2, 0, 0]), [4, 2, 0, 0]); f2[0] -= 5
print(" gian lan voi s=(4,2,0,0), khai bao binh phuong 5: f0 =", f2[0], "mod 17 =", f2[0] % P,
      "; so gamma cho he so hang cua h bang 0 khi g0=0:", sum(1 for k in range(P) if k * f2[0] % P == 0), "tren 17")
print(" so lan lap de 17^-L <= 2^-128:", math.ceil(128 / math.log2(17)), "; q = 2^32-99:", round(128 / math.log2(2**32 - 99), 6))

print("\n6. Mo che: y, c, z")
y1, y2, c = [6, -3, 2, 5], [-4, 7, 1, -6], [0, 1, 0, 0]
w = add(mul(a, y1), [v % P for v in y2])
z1 = [u + v for u, v in zip(mulZ(c, s1), y1)]; z2 = [u + v for u, v in zip(mulZ(c, s2), y2)]
print(" w =", w, " z1 =", z1, " z2 =", z2, " a z1 + z2 - c t =", sub(add(mul(a, z1), [v % P for v in z2]), mul(c, t)))
print(" ||(z1,z2)||^2 =", sum(v * v for v in z1 + z2), " ||(y1,y2)||^2 =", sum(v * v for v in y1 + y2))

print("\n7. Tich theo khe NTT: m co cac khe bang he so cua s1")
roots = [2, 8, 15, 9]; inv4 = pow(4, -1, P)
m = [inv4 * sum((s1[j] % P) * pow(r, -i, P) for j, r in enumerate(roots)) % P for i in range(D)]
print(" m =", m, " dang doi xung:", C(m), " khe:", [cen(ev(m, r)) for r in roots])
one = [1, 0, 0, 0]
print(" m(m-1)(m+1) =", mul(mul(m, sub(m, one)), add(m, one)))

print("\n8. Nang tu mod 17 len so nguyen: a s1 + s2 - t = 17 r")
L = [u + v - x for u, v, x in zip(mulZ(a, s1), s2, t)]
print(" ve trai =", L, " r =", [x // 17 for x in L], all(x % 17 == 0 for x in L))
ac = [cen(x) for x in a]; tc = [cen(x) for x in t]
L = [u + v - x for u, v, x in zip(mulZ(ac, s1), s2, tc)]
print(" he so doi xung: a =", ac, " t =", tc, " ve trai =", L, " r =", [x // 17 for x in L])

print("\n9. Chieu ngau nhien 256 hang, phan tu 0 (1/2), +-1 (1/4)")
random.seed(6)
s = [random.choice((-1, 0, 1)) for _ in range(1024)]; n2 = sum(x * x for x in s)
POS = sum(1 << i for i, x in enumerate(s) if x == 1); NEG = sum(1 << i for i, x in enumerate(s) if x == -1)
def pc(v): return bin(v).count("1")
R = []
for _ in range(300):
    tot = 0
    for _ in range(256):
        A = random.getrandbits(1024); B = random.getrandbits(1024)   # hang = bit A - bit B
        acc = pc(A & POS) - pc(A & NEG) - pc(B & POS) + pc(B & NEG)
        tot += acc * acc
    R.append(tot / n2)
print(" ||s||^2 =", n2, "; 300 lan: ||Pi s||^2/||s||^2 nho nhat %.1f, trung binh %.1f, lon nhat %.1f" % (min(R), sum(R) / 300, max(R)))
print(" nguong 30; he so noi sqrt(128/30) = %.3f; ty le lan <= 128: %.2f" % (math.sqrt(128 / 30), sum(x <= 128 for x in R) / 300))

print("\n10. Do dai LNP22 theo cong thuc tr.49 voi tham so tr.51 (vi du As+e=u)")
def lnp(n, d, logq, Dr, ell, lam, kap, m1, ue, m2, nu, g1, g2, ge, eta, alpha, be, bo_z22=True):
    S1 = g1 * eta * math.sqrt(alpha**2 + ue * d); S2 = g2 * eta * nu * math.sqrt(m2 * d); Se = ge * math.sqrt(337) * be
    up = math.ceil; it = {}
    it["t_A va goi y"] = n * d * (logq - Dr) + 2.25 * n * d
    it["phan tu day du cua R_q"] = (ell + 256 // d + 1 + lam + 1) * d * logq
    it["c"] = up(math.log2(2 * kap + 1)) * d
    it["z1"] = (m1 + ue) * d * (2.57 + up(math.log2(S1)))
    it["z2"] = (m2 - (n if bo_z22 else 0)) * d * (2.57 + up(math.log2(S2)))
    it["z cua phep chieu"] = 256 * (2.57 + up(math.log2(Se)))
    return it, S1, S2, Se
for bo in (True, False):
    it, S1, S2, Se = lnp(9, 128, 32, 9, 0, 4, 2, 8, 1, 25, 1, 19, 1, 6, 59, 32, math.sqrt(2048), bo)
    print(" bo phan z2,2:", bo, {k: round(v / 8192, 2) for k, v in it.items()}, " tong %.2f KB" % (sum(it.values()) / 8192),
          " s1=%.0f s2=%.0f se=%.0f" % (S1, S2, Se))

print("\n11. Kiem khoang z cua ML-DSA bang phan bit, theo cong thuc z1 cua tr.49")
for ten, l, g1, be in (("ML-DSA-44", 4, 2**17, 78), ("ML-DSA-65", 5, 2**19, 196), ("ML-DSA-87", 7, 2**19, 120)):
    M = 2 * (g1 - be - 1); bits = M.bit_length(); N = 256 * l * bits
    S1 = 19 * 59 * math.sqrt(N)
    print(" %s: [0, %d], %d bit moi he so, %d bit tat ca, z1 = %.1f KB (log2 s1 = %.2f)" % (ten, M, bits, N, N * (2.57 + math.ceil(math.log2(S1))) / 8192, math.log2(S1)))
M = 2 * (2**17 - 79); print(" trong so ML-DSA-44: 2^0..2^16 va", M - (2**17 - 1))
b2 = math.sqrt(1024) * (2**17 - 79)
print(" ||z||_2 toi da = %.0f; mot he so co the bang gia tri nay, gap %.0f lan nguong" % (b2, b2 / (2**17 - 79)))

print("\n12. Rang buoc Keccak tren F_2, 38400 AND moi hoan vi")
for ten, H in (("44 khoa lo", 10), ("44 khoa an", 116), ("65 khoa an", 205), ("87 khoa an", 368)):
    print(" %s: H=%d, %d AND = 2^%.2f" % (ten, H, H * 38400, math.log2(H * 38400)))

N = 384000
print(" LNP22 cam ket %d bit: z1 = %.0f KB" % (N, N * (2.57 + math.ceil(math.log2(19 * 59 * math.sqrt(N)))) / 8192))

print("\n13. Bang 3 cua LaBRADOR, 2^25 rang buoc")
w = [32768, 5107.27, 712.99, 196.10, 85.49, 55.84, 41.20]; o = [0.5, 3.98, 3.99, 3.52, 3.37, 3.34, 4.22, 30.91]
print(" ti so co nhan chung:", [round(w[i] / w[i + 1], 2) for i in range(6)], " tong dau ra %.2f KB; lop cuoi %.0f%%" % (sum(o), 100 * o[-1] / sum(o)))

print("\n14. Gap tren luoi: B = 16, b = 2, k = 4")
v = 13; ds = [(v >> i) & 1 for i in range(4)]
print(" 13 =", ds, "; gap truc tiep n lan voi he so <= 2 va he so no 2d = 128: chuan <= B * (2*128)^n")
print(" LatticeFold tr.54: 2 k c (b-1) =", 2 * 16 * 128, "< 2^16 =", 2**16)

print("\n15. Gop chu ky Falcon-512: kB moi chu ky (N, khong muoi / co muoi)")
for N, x, y in ((500, 73, 93), (1000, 80, 120), (2000, 85, 165), (8192, 89, 417)):
    print(" N=%d: %.0f / %.0f byte" % (N, 1000 * x / N, 1000 * y / N))
