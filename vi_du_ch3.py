#!/usr/bin/env python3
"""Số minh họa và số tự tính của Chương 3. Ghi code/ket-qua/vi_du_ch3.txt.
Chạy:  python3 code/vi_du_ch3.py
"""
import itertools, os
from math import log2
RA = []
def p(*a): RA.append(' '.join(str(x) for x in a))
inv = lambda a, m: pow(a % m, m - 2, m)

p('SỐ MINH HỌA CHƯƠNG 3 (tự tính)')
# ---------------------------------------------------------------- 1. Schnorr
P, Q, g, w = 23, 11, 2, 7
assert pow(g, Q, P) == 1 and g != 1
h = pow(g, w, P)
p('\n1. SCHNORR: p = 23, g = 2 có cấp 11, bằng chứng bí mật w = 7, h = g^w =', h)
p('  lũy thừa của g:', [pow(g, i, P) for i in range(Q)])
r = 4; a = pow(g, r, P)
z = {}
for e in (3, 5):
    z[e] = (r + e * w) % Q
    vt, vp = pow(g, z[e], P), a * pow(h, e, P) % P
    assert vt == vp
    p(f'  r = {r}, a = {a}, e = {e}: h^e = {pow(h, e, P)}, z = {z[e]}, g^z = {vt}, a*h^e = {vp}')
wx = (z[3] - z[5]) * inv(3 - 5, Q) % Q
assert wx == w
p('  trích xuất: (z-z\')/(e-e\') mod 11 =', wx, '; 1/(-2) mod 11 =', inv(-2, Q))
e, zz = 4, 9
am = pow(g, zz, P) * pow(pow(h, e, P), P - 2, P) % P
assert pow(g, zz, P) == am * pow(h, e, P) % P
p(f'  mô phỏng: chọn e = {e}, z = {zz}, tính a = g^z h^(-e) = {am} (g^z = {pow(g, zz, P)}, h^e = {pow(h, e, P)})')

# ---------------------------------------------------------------- 2. FS yếu
p('\n2. FIAT-SHAMIR YẾU với hàm băm đồ chơi H(a) = 3a + 1 mod 11')
H = lambda a: (3 * a + 1) % Q
a2 = pow(g, 5, P); c = H(a2); z2 = 4
X = pow(pow(g, z2, P) * pow(a2, P - 2, P) % P, inv(c, Q), P)
assert pow(g, z2, P) == a2 * pow(X, c, P) % P
p(f'  a = g^5 = {a2}, c = H(a) = {c}, z = {z2}; 1/c mod 11 = {inv(c, Q)}; X = (g^z/a)^(1/c) = {X}; g^z = {pow(g,z2,P)}, a*X^c = {a2*pow(X,c,P)%P}')

# ---------------------------------------------------------------- 3. Trích xuất nới lỏng trên lưới
p('\n3. TRÍCH XUẤT NỚI LỎNG trên Z_17[X]/(X^4+1), khóa của ví dụ Chương 2')
n, q = 4, 17
def nhan(a, b):
    c = [0] * n
    for i in range(n):
        for j in range(n):
            c[(i + j) % n] = (c[(i + j) % n] + (1 if i + j < n else -1) * a[i] * b[j]) % q
    return c
cm = lambda v: [x % q - q if x % q > q // 2 else x % q for x in v]
A, s1, s2, t = [3, 14, 5, 9], [1, 0, -1, 1], [0, 1, 1, -1], [11, 2, 11, 14]
cc = [-1, 1, 0, 0]                      # X - 1
b1, b2 = cm(nhan(cc, s1)), cm(nhan(cc, s2))
assert [(x + y) % q for x, y in zip(nhan(A, b1), b2)] == nhan(cc, t)
p('  c - c\' = X - 1; s1* =', b1, ' s2* =', b2, ' (X-1)t =', nhan(cc, t))
iv = [8, 8, 8, 8]
assert nhan(cc, iv) == [1, 0, 0, 0]
p('  nghịch đảo của X - 1 modulo 17 là', iv, ': nhân với phần tử ngắn (1,0,0,0) cho', cm(nhan(iv, [1, 0, 0, 0])))

# ---------------------------------------------------------------- 4. R1CS, CCS, AIR
p('\n4. KIỂM KHOẢNG 4 BIT trên F_17, v = 13')
v = 13; b = [(v >> i) & 1 for i in range(4)]
zv = b + [1, v]
I = lambda j: [int(k == j) for k in range(6)]
MA = [I(0), I(1), I(2), I(3), [1, 2, 4, 8, 0, 0]]
MB = [I(0), I(1), I(2), I(3), I(4)]
MC = [I(0), I(1), I(2), I(3), I(5)]
nv = lambda M, z: [sum(x * y for x, y in zip(r, z)) % q for r in M]
p('  z = (b0..b3, 1, v) =', zv, ' Az =', nv(MA, zv), ' Bz =', nv(MB, zv), ' Cz =', nv(MC, zv))
assert all((x * y - k) % q == 0 for x, y, k in zip(nv(MA, zv), nv(MB, zv), nv(MC, zv)))
s = [0]
for i in range(4): s.append(2 * s[-1] + b[3 - i])
p('  AIR: bit từ cao tới thấp', b[::-1], ' cột s =', s)
kep = [x for x in range(17) if x + 17 < 32]
p('  với 5 bit, các v có hai biểu diễn (v và v+17):', kep)
QD = 8380417
p('  ML-DSA: 2^23 - q =', 2**23 - QD, '; (q-1)/2^13 =', (QD - 1) / 2**13, ' (q-1 = 2^13*1023)')

# ---------------------------------------------------------------- 5. Tra bảng
p('\n5. TRA BẢNG trên F_17: v = u0 + 4 u1, T = {0,1,2,3}')
T = [0, 1, 2, 3]
f = [13 % 4, 13 // 4, 5 % 4, 5 // 4]
m = [f.count(x) for x in T]
p('  v = 13, 5: f =', f, ' m =', m)
al = 5
trai = [inv(al + x, q) for x in f]; phai = [mm * inv(al + x, q) % q for mm, x in zip(m, T)]
p(f'  X = {al}: vế trái', trai, '->', sum(trai) % q, '; vế phải', phai, '->', sum(phai) % q)
assert sum(trai) % q == sum(phai) % q
sx = sorted(f + T); cap = sorted(zip(sx, sx[1:]))
assert cap == sorted([(x, x) for x in f] + list(zip(T, T[1:])))
p('  Plookup: s =', sx, ' các cặp kề:', cap)
fg = [0, 4, 1, 1]
tot = [X for X in range(q) if all((X + x) % q for x in fg + T)]
def dem(m):
    return [X for X in tot if sum(inv(X + x, q) for x in fg) % q == sum(mm * inv(X + x, q) for mm, x in zip(m, T)) % q]
kq = {mm: dem(mm) for mm in itertools.product(range(q), repeat=4)}
xau = max(kq.values(), key=len)
p('  gian lận v = 16 = 0 + 4*4: f =', fg, '; số X hợp lệ (không chia cho 0):', len(tot))
p('  với m = (1,2,1,0): X thỏa', kq[(1, 2, 1, 0)], '; nhiều nhất trên mọi m:', len(xau), 'giá trị', xau, 'chẳng hạn m =', [k for k, x in kq.items() if x == xau][0])
p('  phần tử ngoài bảng lặp 17 lần: 17/(X+4) = 0 trong F_17')

# ---------------------------------------------------------------- 6. Pedersen
p('\n6. PEDERSEN khi biết log rời rạc: C = g^m h^r, h = g^7')
m0, r0, m1 = 2, 3, 5
C = pow(g, m0, P) * pow(h, r0, P) % P
r1 = (m0 + w * r0 - m1) * inv(w, Q) % Q
assert C == pow(g, m1, P) * pow(h, r1, P) % P
p(f'  m = {m0}, r = {r0}: C = {C}; mở thành m\' = {m1} với r\' = {r1}')

# ---------------------------------------------------------------- 7. Fiat-Shamir: số bit
p('\n7. SỐ BIT SAU FIAT-SHAMIR (bỏ hằng số), Q = 2^64')
for k in (128, 192, 256):
    p(f'  sai số tương tác 2^-{k}: Q*eps = 2^{64-k}; Q^2*eps = 2^{128-k}')
p('  lặp 128 lần Sigma thử thách 1 bit: song song 2^128 lần thử; tuần tự trung bình 128*2 = 256 lần băm')

# ---------------------------------------------------------------- 8. Keccak, kiểm khoảng
p('\n8. SỐ RÀNG BUỘC (cách mã hóa thẳng)')
theta = 320 * 4 + 320 + 1600; chi = 1600 + 1600
hv = 24 * (theta + chi); a2_ = 24 * 1600
p(f'  mỗi vòng: theta {theta} XOR, chi 1600 AND + 1600 XOR; mỗi hoán vị {hv} ràng buộc trên trường nguyên tố, {a2_} AND trên F_2, tỉ số {hv/a2_}')
for k in (99, 116): p(f'  x{k}: {hv*k} và {a2_*k}')
p('  Sharp tr.31, 10 hoán vị: 222k (tra bảng), 1478k (Circom): mỗi hoán vị 22,2k và 147,8k, tỉ số', round(1478/222, 2))
g1, be, sl = 2**17, 78, 1024
B = g1 - be
gt = 2 * B - 1
p(f'  z của ML-DSA-44: |z| < {B}, {gt} giá trị, log2 = {log2(gt):.4f}; {sl} hệ số')
p(f'  phân rã bit: 2 x 18 x {sl} = {36*sl} ràng buộc nhị phân, thêm {2*sl} ràng buộc ghép lại')
p(f'  tra bảng 512 phần tử (2 chữ số 9 bit): {4*sl} lần tra, {4*sl+512} ràng buộc theo công thức k(N+A), k = 1, thêm {2*sl} ràng buộc ghép lại')
p(f'  tổng {38*sl} và {4*sl+512+2*sl}, tỉ số {38*sl/(6*sl+512):.1f}')
d = 20261231 - 20070315 - 180000
p(f'  hiệu ngày sinh: {d}, cần {d.bit_length()} bit; hiệu lớn nhất 99991231 cần {(99991231).bit_length()} bit')
txt = '\n'.join(RA) + '\n'
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ket-qua', 'vi_du_ch3.txt'), 'w', encoding='utf-8').write(txt)
print(txt)
