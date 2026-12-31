"""Số tự tính của Chương 4 (Hệ chứng minh dựa trên hàm băm).

Chạy: python3 code/vi_du_ch4.py > code/ket-qua/vi_du_ch4.txt
"""
import itertools
import math
import random

random.seed(4)
P = 17


def inv(a, p=P):
    return pow(a % p, p - 2, p)


def ev(c, x, p=P):
    r = 0
    for a in reversed(c):
        r = (r * x + a) % p
    return r


def fold(word, D, a, p=P):
    """word: dict x -> f(x) trên D; trả về dict x^2 -> P0 + a P1."""
    out = {}
    for x in D:
        e = (word[x] + word[-x % p]) * inv(2, p)
        o = (word[x] - word[-x % p]) * inv(2 * x, p)
        out[x * x % p] = (e + a * o) % p
    return out


def agree(word, D, k, p=P):
    """Số vị trí trùng nhiều nhất với một đa thức bậc < k."""
    D = list(D)
    best = 0
    for S in itertools.combinations(D, k):
        cnt = 0
        for x in D:
            if x in S:
                cnt += 1
                continue
            v = 0
            for i in S:
                n, d = 1, 1
                for j in S:
                    if j != i:
                        n = n * (x - j) % p
                        d = d * (i - j) % p
                v += word[i] * n * inv(d, p)
            cnt += v % p == word[x] % p
        best = max(best, cnt)
    return best


print("== 1. FRI trên F_17, D0 = <2>, bậc < 4, tỉ lệ 1/2")
D0 = [pow(2, i, P) for i in range(8)]
D1 = [x * x % P for x in D0[:4]]
D2 = [x * x % P for x in D1[:2]]
print("D0", D0, "D1", D1, "D2", D2)
f0 = [3, 5, 2, 1]
w0 = {x: ev(f0, x) for x in D0}
print("f0 = 3+5x+2x^2+x^3:", [w0[x] for x in D0])
a0, a1 = 6, 3
w1 = fold(w0, D0, a0)
w2 = fold(w1, D1, a1)
c1 = [(f0[0] + a0 * f0[1]) % P, (f0[2] + a0 * f0[3]) % P]
print("alpha0 =", a0, "f1 hệ số", c1, "giá trị", [w1[x] for x in D1])
print("alpha1 =", a1, "f2 hằng", (c1[0] + a1 * c1[1]) % P, "giá trị", [w2[x] for x in D2])
x = 2
e = (w0[2] + w0[15]) * inv(2) % P
o = (w0[2] - w0[15]) * inv(4) % P
print("truy vấn x=2: f0(2), f0(15) =", w0[2], w0[15], "P0(4), P1(4) =", e, o, "->", (e + a0 * o) % P, "= f1(4) =", w1[4])
e = (w1[4] + w1[13]) * inv(2) % P
o = (w1[4] - w1[13]) * inv(8) % P
print("  x=4: f1(4), f1(13) =", w1[4], w1[13], "P0(16), P1(16) =", e, o, "->", (e + a1 * o) % P)

print("\n== 2. Bên gian lận: từ mã x^4")
u = {x: pow(x, 4, P) for x in D0}
print("giá trị trên D0:", [u[x] for x in D0], "trùng nhiều nhất:", agree(u, D0, 4), "/8")
u1 = fold(u, D0, a0)
print("sau gập:", [u1[x] for x in D1], "trùng nhiều nhất với bậc<2:", agree(u1, D1, 2), "/4")
u2 = fold(u1, D1, a1)
print("sau gập lần hai:", [u2[x] for x in D2])
# gian lận gửi f2 = hằng 1, giữ f1 đúng cách gập: truy vấn x đạt khi u2(x^4)=1
print("tỉ lệ truy vấn chấp nhận nếu gửi hằng 1:", sum(u2[pow(x, 4, P)] == 1 for x in D0), "/8")
for lam in (20, 128):
    print("số lần lặp để (1/2)^l <= 2^-%d:" % lam, lam)
# Sửa hai vị trí của f0
w = dict(w0)
w[1] = (w[1] + 1) % P
w[2] = (w[2] + 1) % P
cnt = {}
for a in range(P):
    g = agree(fold(w, D0, a), D1, 2)
    cnt[g] = cnt.get(g, 0) + 1
print("f0 sửa tại x=1 và x=2 (cách mã 2/8): phân bố số vị trí trùng sau gập theo 17 giá trị alpha:", cnt)
print("  alpha cho từ mã đúng:", [a for a in range(P) if agree(fold(w, D0, a), D1, 2) == 4],
      " alpha cho 3/4:", [a for a in range(P) if agree(fold(w, D0, a), D1, 2) == 3])

print("\n== 3. Đường thẳng u0 + a u1 và mã RS độ dài 8, bậc < 4 (khoảng cách tối thiểu 5)")


def subgroup8(p):
    for g in range(2, p):
        h = pow(g, (p - 1) // 8, p)
        if pow(h, 4, p) != 1:
            return [pow(h, i, p) for i in range(8)]


def good_alphas(u0, u1, D, k, t, p):
    """Tập a sao cho u0 + a u1 trùng một đa thức bậc<k trên ít nhất t vị trí."""
    good = set()
    # hệ số kiểm: với tập T kích thước k+1, sai phân chia bậc k phải bằng 0
    dd = {}
    for T in itertools.combinations(range(len(D)), k + 1):
        s0 = s1 = 0
        for i in T:
            d = 1
            for j in T:
                if j != i:
                    d = d * (D[i] - D[j]) % p
            iv = inv(d, p)
            s0 += u0[i] * iv
            s1 += u1[i] * iv
        dd[T] = (s0 % p, s1 % p)
    for T5 in itertools.combinations(range(len(D)), t):
        sol = None
        ok = True
        for T in itertools.combinations(T5, k + 1):
            s0, s1 = dd[T]
            if s1 == 0:
                if s0 != 0:
                    ok = False
                    break
                continue
            a = -s0 * inv(s1, p) % p
            if sol is None:
                sol = a
            elif sol != a:
                ok = False
                break
        if ok and sol is not None:
            good.add(sol)
    return good


for p in (17, 97, 257, 7681):
    D = subgroup8(p)
    s3 = s2 = 0
    m3 = m2 = 0
    N = 200
    for _ in range(N):
        a = [random.randrange(p) for _ in D]
        b = [random.randrange(p) for _ in D]
        g3 = len(good_alphas(a, b, D, 4, 5, p))
        g2 = len(good_alphas(a, b, D, 4, 6, p))
        s3 += g3
        s2 += g2
        m3 = max(m3, g3)
        m2 = max(m2, g2)
    print("p=%5d: TB số alpha tốt, sai <=3/8: %.1f (max %d, tỉ lệ TB %.4f); sai <=2/8: %.2f (max %d)" % (p, s3 / N, m3, s3 / N / p, s2 / N, m2))
print("C(8,5) =", math.comb(8, 5))

print("\n== 4. Ba bán kính và số truy vấn cho lambda = 128 (và 100)")
for lam in (128, 100):
    for R in (1, 2, 3, 4):
        rho = 2.0 ** -R
        ud = (1 - rho) / 2
        jb = 1 - math.sqrt(rho)
        cb = 1 - rho
        q = [math.ceil(lam / -math.log2(1 - d) - 1e-9) for d in (ud, jb, cb)]
        print("lambda=%d rho=1/%d: UD %.4f J %.4f C %.4f | truy vấn %s | J/C = %.2f UD/C = %.2f" % (lam, 2 ** R, ud, jb, cb, q, q[1] / q[2], q[0] / q[2]))

print("\n== 5. Khoảng lùi 1/log2(q)")
for name, l in (("31 bit", 31), ("64 bit", 64), ("128 bit", 128), ("q ML-DSA", math.log2(8380417))):
    print(name, "1/log2 q = %.4f" % (1 / l))


def Hq(d, q):
    return d * math.log(q - 1, q) - d * math.log(d, q) - (1 - d) * math.log(1 - d, q)


for l in (31, 64, 128, 192):
    q = 2.0 ** l
    for rho in (0.5, 1 / 16):
        lo, hi = 0.0001, 1 - 1e-9
        hi = 1 - rho
        for _ in range(200):
            m = (lo + hi) / 2
            if Hq(m, q) < 1 - rho:
                lo = m
            else:
                hi = m
        n1 = math.ceil(128 / -math.log2(1 - lo) - 1e-9)
        print("q=2^%d rho=%.4f: bán kính với H_q(delta)=1-rho: %.4f (capacity %.4f), truy vấn 128 bit: %d" % (l, rho, lo, 1 - rho, n1))

print("\n== 6. WHIR, Bảng 5 (KiB; UD, JB, CB)")
T = {
    "1/2": [(399, 228, 120), (481, 252, 133), (541, 274, 144), (621, 299, 156), (689, 317, 165), (770, 339, 177), (848, 358, 187)],
    "1/4": [(345, 151, 80), (419, 168, 89), (475, 184, 97), (548, 200, 106), (612, 215, 114), (692, 230, 123), (766, 244, 128)],
    "1/8": [(336, 120, 65), (408, 134, 71), (462, 150, 79), (534, 162, 86), (600, 174, 91), (675, 187, 99)],
    "1/16": [(337, 104, 56), (407, 117, 62), (465, 128, 69), (535, 140, 74), (603, 150, 82), (677, 163, 87)],
}
al, au = [], []
for r, rows in T.items():
    j = [b / c for _, b, c in rows]
    u_ = [a / c for a, _, c in rows]
    al += j
    au += u_
    print("rho=%s: JB/CB %.2f-%.2f; UD/CB %.2f-%.2f" % (r, min(j), max(j), min(u_), max(u_)))
print("tất cả: JB/CB %.2f-%.2f, TB %.2f; UD/CB %.2f-%.2f" % (min(al), max(al), sum(al) / len(al), min(au), max(au)))

print("\n== 7. Cỡ trường cho pha cam kết (BCIKS Định lý 1.2), k+1 = rho*n")
for n in (16, 20, 24):
    for R in (1, 4):
        rho = 2.0 ** -R
        k = rho * 2 ** n
        eta = math.sqrt(rho) / 20
        lj = 2 * math.log2(k) - 7 * math.log2(2 * eta)
        print("n=2^%d rho=1/%d: log2 tử số UD = %d, J = %.1f; trường cần cho 2^-128: %d và %d bit; bậc mở rộng của q ML-DSA: %d và %d" % (
            n, 2 ** R, n, lj, n + 128, math.ceil(lj + 128),
            math.ceil((n + 128) / math.log2(8380417)), math.ceil((lj + 128) / math.log2(8380417))))

print("\n== 8. Bậc 2-adic của q ML-DSA trong trường mở rộng")
q = 8380417
for d in (1, 2, 4, 6, 8):
    v = q ** d - 1
    c = 0
    while v % 2 == 0:
        v //= 2
        c += 1
    print("q^%d - 1 chia hết cho 2^%d" % (d, c))

print("\n== 9. Kiểm tổng trên F_17: tổng w(x) b(x) = 13")


def g(x1, x2):
    return (1 + x1) * (1 + 3 * x2) * (1 - x1 + x1 * x2) % P


print("bảng g(0,0), g(1,0), g(0,1), g(1,1):", g(0, 0), g(1, 0), g(0, 1), g(1, 1), "tổng", sum(g(a, b) for a in (0, 1) for b in (0, 1)) % P)


def interp(vals):
    """hệ số bậc 2 từ giá trị tại 0,1,2"""
    y0, y1, y2 = vals
    c2 = (y2 - 2 * y1 + y0) * inv(2) % P
    return [y0 % P, (y1 - y0 - c2) % P, c2]


g1 = interp([sum(g(X, b) for b in (0, 1)) for X in (0, 1, 2)])
print("g1(X) hệ số", g1, "g1(0), g1(1) =", ev(g1, 0), ev(g1, 1))
r1 = 5
g2 = interp([g(r1, X) for X in (0, 1, 2)])
print("r1 = 5: g1(5) =", ev(g1, r1), "g2(X) hệ số", g2, "g2(0), g2(1) =", ev(g2, 0), ev(g2, 1))
r2 = 7
print("r2 = 7: g2(7) =", ev(g2, r2), "w =", (1 + r1) * (1 + 3 * r2) % P, "b~ =", (1 - r1 + r1 * r2) % P, "tích", g(r1, r2))
print("sai số tối đa 2 vòng bậc 2: 4/17 = %.3f" % (4 / 17))

print("\n== 10. Chi phí khác")
print("Binius 8192 Keccak: %.2f ms/hoán vị (đa luồng), Plonky3 %.2f ms" % (5.90 / 8192 * 1000, 13.8 / 8192 * 1000))
print("Binius đơn luồng: %.2f ms; Plonky3 %.2f ms" % (65.3 / 8192 * 1000, 71.2 / 8192 * 1000))
print("SmallWood+ 100 so với 1 Keccak: %.1f lần" % (63 / 18))
print("Aurora 1603/130 = %.1f" % (1603 / 130))
print("Ligero gốc / Ligero-128 ở 2^20: %.0f; Aurora/Ligero-128: %.1f" % (19828 / 602, 1603 / 602))
print("GordieHowe QROM/ROM (bài FPR): %.2f" % (562.4 / 218.6))
print("Giá trị băm 32 byte, cây 2^20 lá: đường xác thực %d byte; 256 truy vấn: %.0f KB, 128: %.0f KB (không gộp nút chung)" % (20 * 32, 256 * 640 / 1000, 128 * 640 / 1000))
print("FRI 2^24 lá, tổng độ dài đường qua các tầng (24+23+...+5):", sum(range(5, 25)))

print("\n== 11. Số phần tử 128 bit khi cam kết một bit cho mỗi cổng AND của Keccak-f (1600 x 24 = 38400)")
for h in (10, 12, 116, 205, 368):
    e = h * 38400 / 128
    print("%d hoán vị: %d phần tử = 2^%.1f" % (h, e, math.log2(e)))
