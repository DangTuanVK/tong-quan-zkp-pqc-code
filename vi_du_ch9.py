#!/usr/bin/env python3
"""So lieu tu tinh cua Chuong 9. Chay: python3 code/vi_du_ch9.py > code/ket-qua/vi_du_ch9.txt"""
import itertools, math, random
P, D = 17, 4
def cen(x):
    x %= P
    return x - P if x > P // 2 else x
def mulZ(a, b):
    r = [0] * D
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            if i + j < D: r[i + j] += x * y
            else: r[i + j - D] -= x * y
    return r
def mul(a, b): return [x % P for x in mulZ(a, b)]
def add(*v): return [sum(c) % P for c in zip(*v)]
def addZ(*v): return [sum(c) for c in zip(*v)]
def neg(a): return [-x for x in a]
def sca(k, a): return [k * x % P for x in a]
def n2(*v): return sum(x * x for a in v for x in a)

a = [3, 14, 5, 9]
# cua sap R = [[r1, r2], [r1', r2']], A = [a 1], B = AR = [b1 b2]
r1, r1p = [1, 0, -1, 1], [0, 1, 1, -1]
r2, r2p = [0, 1, 0, -1], [1, 0, -1, 0]
b1, b2 = add(mul(a, r1), r1p), add(mul(a, r2), r2p)
u, dm = [6, 1, 13, 4], [2, 15, 7, 10]
print("1. Khoa: b1 =", b1, "(trung t cua Vi du 2.2)  b2 =", b2)
def digits(w):           # w = z0 + 4 z1, he so trong [-2, 2]
    z0, z1 = [], []
    for c in w:
        c = cen(c)
        x, y = min(((x, y) for x in range(-2, 3) for y in range(-2, 3) if x + 4 * y == c), key=lambda t: t[0]**2 + t[1]**2)
        z0.append(x); z1.append(y)
    return z0, z1
def sign(target, tau, p, pp):
    w = sca(pow(tau, -1, P) if False else pow(tau, P - 2, P), add(target, neg(mul(a, p)), neg(pp)))
    z0, z1 = digits(w)
    v1 = addZ(p, mulZ(r1, z0), mulZ(r2, z1))
    v2 = addZ(pp, mulZ(r1p, z0), mulZ(r2p, z1))
    return w, v1, v2, z0, z1
def lhs(tau, v):
    v1, v2, z0, z1 = v
    c0 = add([tau, 0, 0, 0], neg(b1)); c1 = add([4 * tau, 0, 0, 0], neg(b2))
    return add(mul(a, v1), v2, mul(c0, z0), mul(c1, z1))

m = [1, 1, 0, 1]
target = add(u, mul(dm, m))
tau = 3
random.seed(9)
best = min(((n2(*sign(target, tau, p, pp)[1:]), p, pp) for p, pp in
            (([random.randint(-1, 1) for _ in range(4)], [random.randint(-1, 1) for _ in range(4)]) for _ in range(3000))), key=lambda t: t[0])
_, p, pp = best
w, *v = sign(target, tau, p, pp)
print("\n2. Ky m =", m, "nhan tau =", tau, " u + d m =", target)
print(" p =", p, " p' =", pp, " w =", w)
print(" z0 =", v[2], " z1 =", v[3], "\n v1 =", v[0], " v2 =", v[1], " ||v||^2 =", n2(*v), " kiem:", lhs(tau, v) == target)

print("\n3. Cap mu: c = d m + a e + e'")
e, ep = [0, 1, 0, 0], [1, 0, 0, -1]
c = add(mul(dm, m), mul(a, e), ep)
w2, *vs = sign(add(u, c), 5, [1, 0, 0, 0], [0, 0, -1, 0])
vv = [addZ(vs[0], neg(e)), addZ(vs[1], neg(ep)), vs[2], vs[3]]
print(" e =", e, " e' =", ep, " c =", c, " nhan 5, w =", w2)
print(" ben cap gui", vs, "\n vi luu", vv, " ||.||^2 =", n2(*vv), " kiem voi u + d m:", lhs(5, vv) == target)

print("\n4. Khong co nhieu p: v1 = r1 z0 + r2 z1, hai chu ky du de giai R")
mA, mB = [1, 1, 0, 1], [0, 1, 0, 0]
S = [sign(add(u, mul(dm, x)), t, [0]*4, [0]*4) for x, t in ((mA, 3), (mB, 5))]
def inv(f):
    for g in itertools.product(range(P), repeat=4):
        if mul(f, g) == [1, 0, 0, 0]: return list(g)
det = add(mul(S[0][3], S[1][4]), neg(mul(S[0][4], S[1][3])))
di = inv(det)
print(" z cua hai chu ky:", S[0][3:], S[1][3:], " dinh thuc", det, "kha nghich:", di is not None)
if di:
    x = mul(di, add(mul(S[0][1], S[1][4]), neg(mul(S[1][1], S[0][4]))))
    print(" r1 khoi phuc =", [cen(t) for t in x], " dung:", [cen(t) for t in x] == r1)

print("\n5. f(x) = b*bin(x) co tinh cong: bin(5)+bin(2)=bin(7)")
bb = [2, 15, 7, 10]
def bits(x): return [(x >> i) & 1 for i in range(4)]
def pre(t):              # nghiem ngan nhat cua a s1 + s2 = t bang duyet
    best = None
    for s in itertools.product(range(-4, 5), repeat=4):
        r = [cen(k) for k in add(t, neg(mul(a, s)))]
        k = n2(s, r)
        if best is None or k < best[0]: best = (k, list(s), r)
    return best
f = lambda x: mul(bb, bits(x))
A5, A2, A7 = pre(f(5)), pre(f(2)), pre(f(7))
s = (addZ(A5[1], A2[1]), addZ(A5[2], A2[2]))
print(" f(5) =", f(5), A5, "\n f(2) =", f(2), A2, "\n tong:", s, "chuan^2", n2(*s), " la nghich anh cua f(7) =", f(7), ":", add(mul(a, s[0]), s[1]) == f(7), "; ngan nhat cua f(7):", A7)
cnt = sum(1 for x in range(16) for y in range(16) if x & y == 0)
print(" so cap (x,y) 4 bit khong nho:", cnt, "/256 =", cnt / 256, "= (3/4)^4 =", .75**4)
for l in (32, 64, 512): print(" (3/4)^%d = 2^%.1f" % (l, l * math.log2(.75)))
# can beta^2 = max nghich anh; dem so x mà tong hai nghich anh vuot can
allp = {x: pre(f(x)) for x in range(1, 16)}
mx = max(v[0] for v in allp.values())
print(" binh phuong chuan ngan nhat cua 15 nghich anh:", {x: v[0] for x, v in allp.items()}, "max", mx)

print("\n6. Doi cua sap tung phan (Argo): d=4, k=5")
d, k = 4, 5
print(" 2(d+kd) =", 2 * (d + k * d), " 2d+k(d+1) =", 2 * d + k * (d + 1), " ti le", round((2*d+k*(d+1)) / (2*(d+k*d)), 3))
print(" do dai s la 33 da thuc bac 256 =", 33 * 256, "he so")

print("\n7. Do doc theo |SRL| (Jeudy-Sanders, Bang 6.1)")
T = {10: 171.51, 100: 649.29, 500: 2774.74, 1000: 5432.95, 10**4: 53327.72, 10**5: 532869.96}
K = sorted(T)
for x, y in zip(K, K[1:]): print("  %d -> %d: %.3f KB/muc" % (x, y, (T[y] - T[x]) / (y - x)))
sl = (T[1000] - T[10]) / 990
print("  phan co dinh ~ %.1f KB; muc de bang phan co dinh: %.1f" % (T[10] - 10 * sl, (T[10] - 10 * sl) / sl))
print("  x 5000 muc: %.1f MB (10^3 KB)" % ((T[10] - 10 * sl + 5000 * sl) / 1000))

print("\n8. Ti so")
for n, x, y in (("Argo cu / JRS23 724", 724, 79.58), ("BLNS 243/79.58", 243, 79.58), ("62/79.58", 62, 79.58), ("BLNS 473/243 cap/trinh dien", 473, 243),
                ("chung chi Argo / chu ky", 79.58, 6.81), ("BBF 5432.95/171.51", 5432.95, 171.51)):
    print("  %s: %.2f" % (n, x / y))
print("  14.72 MB nhan chung / 50 KB = %.0f" % (14720 / 50))
print("  Margaria: tong cap", round(28.85 + 629.56 + 114.26 + .74, 2), "; trinh dien", round(543.91 + 155.29, 2))
print("  Argo: tong cap", round(221.33 + 100.94 + 56.84, 2), "; trinh dien", round(354.59 + 147.14, 2))
print("  Argo du phong 128+38 =", 128 + 38, ", 128+41 =", 128 + 41)
