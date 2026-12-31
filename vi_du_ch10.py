#!/usr/bin/env python3
"""Các số tự tính của Chương 10. Chạy: python3 code/vi_du_ch10.py > code/ket-qua/vi_du_ch10.txt"""
from fractions import Fraction as Fr
from collections import Counter
from itertools import combinations, product
from math import comb, log2
q = 8380417
PS = {'44': dict(k=4, l=4, tau=39, g1=2**17, g2=(q-1)//88, beta=78, om=80, d=13),
      '65': dict(k=6, l=5, tau=49, g1=2**19, g2=(q-1)//32, beta=196, om=55, d=13),
      '87': dict(k=8, l=7, tau=60, g1=2**19, g2=(q-1)//32, beta=120, om=75, d=13)}
def lg(x):   # log2 của phân số rất nhỏ
    return (x.numerator.bit_length()-x.denominator.bit_length()) if x < Fr(1, 2**900) else log2(x.numerator)-log2(x.denominator)

print('== A. Chọn có thứ tự và xáo trộn thu nhỏ: n=8, tau=2, B=5')
n, tau = 8, 2; cand = [7, 3, 3, 5, 0]; s = [1, 0]
N, e, a, J = 0, [], [], []
for j in cand:
    if N < tau:
        I = n-tau+N; ok = j <= I
        e.append(I-j if ok else j-I-1); a.append(int(ok))
        if ok: J.append(j); N += 1
    else: a.append(0); e.append(0)
print('ung vien', cand, 'bit chon', a, 'do du e', e, 'byte nhan J', J)
c = [0]*n; tg = [0]*n; O = [(p, 0, 0) for p in range(n-tau)]; W, D = [], []
for g in range(1, tau+1):
    I = n-tau+g-1; j = J[g-1]; sg = 1-2*s[g-1]
    W.append((I, c[j] if j != I else 0, 2*g-1)); 
    if j == I: tg[I] = 2*g-1; c[I] = 0
    D.append((j, c[j], tg[j])); c[I] = c[j]; tg[I] = 2*g-1
    c[j] = sg; tg[j] = 2*g; W.append((j, sg, 2*g))
F = [(p, c[p], tg[p]) for p in range(n)]
print('O', O); print('W', W); print('D', D); print('F', F); print('c =', c, ' O+W == D+F:', Counter(O+W) == Counter(D+F), len(O+W))
# gian lận: khai đọc phiên bản cũ (3,0,0) ở vòng 2
D2 = [D[0], (3, 0, 0)]; W2 = [W[0], W[1], (7, 0, 3), W[3]]; F2 = [(p, 0, 0) for p in (0, 1, 2, 4, 5)]+[(3, 1, 4), (6, 0, 1), (7, 0, 3)]
print('gian lan: ve trai - ve phai', Counter(O+W2)-Counter(D2+F2), '| ve phai - ve trai', Counter(D2+F2)-Counter(O+W2))

print('\n== B. UseHint theo khối và kiểm khoảng hai chi (ML-DSA-44)')
g2 = PS['44']['g2']; m = (q-1)//(2*g2); Lh, Hh, T = 201, 471, 560
print('gamma2', g2, 'm', m, 'Lam*H+T =', Lh*Hh+T, 'gamma2-1 =', g2-1)
for r in (285600, 285800):
    j = (r-1)//g2+1; t = r-g2*(j-1)-1; j2 = (1+2*m*(t+1-r)) % q; H = min(t//Lh, Hh); L = t-Lh*H
    for h in (0, 1):
        w = (j//2-h) % m if j % 2 == 0 else ((j-1)//2+h) % m
        print(f'r={r} j={j} (cong thuc affine {j2}) t={t} H={H} L={L} h={h} -> w={w}')
Z = PS['44']['g1']-PS['44']['beta']-1; print('Z', Z, '2Z', 2*Z, '561*466+560 =', 561*466+560)
for nm, p in PS.items():
    Bc = 213; nk, nl = 256*p['k'], 256*p['l']; print(nm, 'so truy van tra bang', 3*nl+4*nk+Bc+2*p['tau']+1)

print('\n== C. Xác suất thiếu ứng viên')
def fail_sib(B, tau):
    pr = [Fr(0)]*(tau+1); pr[0] = Fr(1)
    for _ in range(B):
        nw = [Fr(0)]*(tau+1); nw[tau] = pr[tau]
        for u in range(tau):
            pa = Fr(256-tau+u+1, 256); nw[u+1] += pr[u]*pa; nw[u] += pr[u]*(1-pa)
        pr = nw
    return 1-pr[tau]
for nm, p in PS.items():
    print('SampleInBall', nm, {B: round(lg(fail_sib(B, p['tau'])), 1) for B in (72, 80, 100, 128, 148, 178, 213, 264)}, 'ky vong so ung vien', round(float(sum(Fr(256, 256-p['tau']+u+1) for u in range(p['tau']))), 1))
bad = Fr(2**23-q, 2**23)
def fail_A(B): return sum(comb(B, i)*bad**i*(1-bad)**(B-i) for i in range(B-255, B+1))
print('ExpandA mot da thuc', {B: round(lg(fail_A(B)), 1) for B in (256, 260, 280, 298)}, 'byte 298 ung vien', 298*3)

print('\n== D. Phân rã bằng chứng bí mật của PR49 (bit)')
W49 = dict(bam_mu=8256, bam_ctilde=62144, bam_sib=8000, sib=2829, hint=2048, dem_hint=295, khoang_z=19456, khoang_f=18432, bien=2048, dem=4, phuong_trinh=38752)
S = sum(W49.values()); print('tong', S)
grp = {'bam': 8256+62144+8000, 'SampleInBall': 2829, 'hint': 2048+295, 'khoang va bien': 19456+18432+2048, 'phuong trinh va dem': 38752+4}
for k, v in grp.items(): print(f'{k}: {v} bit = {100*v/S:.1f}%')
print('bit bang chung moi bit nhan chung', 29563*8/S)

print('\n== E. Đổi đơn vị và tỉ số')
for nm, v in [('GH native ROM', 161.0), ('GH emul ROM', 213.6), ('GH native QROM', 428.2), ('GH emul QROM', 548.5), ('GH87 emul QROM', 604.4), ('Longfellow 386', 386), ('BB 988', 988), ('Longfellow v2 65', 77), ('Longfellow v2 65 khoa an', 366), ('NM i7 833', 833), ('NM an w1', 1343), ('mDL', 448), ('Dragone', 103.6)]:
    print(nm, v, 'KiB =', round(v*1.024, 1), 'KB')
print('i7: LF/GH', 1463/45, 'BB/GH', 1378/45, 'BB26 tren ba may', 815.29, 1761, 1378)
print('Feneuil 86.5 KB: F2', 29.6/86.5, 'Fq', 56.6/86.5, 'khoa an/lo', 51520/16464)
print('LF v2 ML-DSA-65 khoa an/lo: prover', 564/63, 'verifier', 280/42, 'kich thuoc', 366/77)
print('QROM/ROM native', 428.2/161.0, 'emul', 548.5/213.6, 'thoi gian', 241.6/93.1, 141.7/59.1)

print('\n== F. Rò rỉ qua thử thách: ví dụ thu nhỏ n=4, |c|=2, t0=(3,-2,1,2), ngưỡng 5')
def mul(c, t):
    r = [0]*4
    for i, x in enumerate(c):
        for j, y in enumerate(t):
            r[(i+j) % 4] += x*y*(1 if i+j < 4 else -1)
    return r
ball = []
for (i, j) in combinations(range(4), 2):
    for si, sj in product((1, -1), repeat=2):
        c = [0]*4; c[i] = si; c[j] = sj; ball.append(tuple(c))
def show(c): return ' '.join(('+' if x > 0 else '-')+f'X^{i}' for i, x in enumerate(c) if x)
for t0 in ((3, -2, 1, 2), (3, 2, 1, -2)):
    ok = [c for c in ball if max(map(abs, mul(c, t0))) < 5]
    print('t0', t0, 'nhan', len(ok), '/', len(ball), 'bi loai:', [show(c) for c in ball if c not in ok])
    for c in ball:
        if c[0] == 1: print('   ', show(c), mul(c, t0), max(map(abs, mul(c, t0))))
A = [set(c for c in ball if max(map(abs, mul(c, t0))) < 5) for t0 in ((3, -2, 1, 2), (3, 2, 1, -2))]
print('|A1|,|A2|,|A1&A2|', len(A[0]), len(A[1]), len(A[0] & A[1]))
print('tau*2^(d-1):', {k: (p['tau']*2**(p['d']-1), p['g2']) for k, p in PS.items()})
print('chi phi hint: ||ct0||_1 ky vong cho moi he so ~ sqrt(2/pi)*sqrt(tau/3)*2^12 ', {k: round(256*p['k']*(2/3.141592653589793*p['tau']/3)**.5*4096/(2*(p['g2']-p['beta'])), 1) for k, p in PS.items()}, 'omega', {k: p['om'] for k, p in PS.items()})

print('\n== G. Cỡ mẫu 1/eps^2')
for nm, x in [('44 trung vi', 9.06), ('65 trung vi', 10.68), ('87 trung vi', 9.33), ('44 an w1', 8.83), ('65 an w1', 10.73), ('87 an w1', 9.40), ('44 canh', 20.93), ('65 canh', 23.00), ('87 canh', 21.83)]:
    print(nm, f'eps=2^-{x}  1/eps^2 = 2^{2*x:.2f} = {2**(2*x):.3g}')
print('vong 16: loi the', (6.2917-6.25)/100, 'log2', log2((6.2917-6.25)/100), 'z =', (0.062917-0.0625)/((0.0625*0.9375/5e8)**.5))
print('trong A2 ngoai A1:', [show(c) for c in ball if c in A[1]-A[0]], ' xac suat', len(A[1]-A[0])/len(A[1]))
print('\n== H. Phép thử cạnh: xác suất có đa thức đúng hai cạnh')
pc = 8193/q
for nm, p in PS.items():
    p2 = comb(256, 2)*pc**2*(1-pc)**254; print(nm, 'mot he so', pc, '2^', round(log2(pc), 2), 'mot da thuc', round(p2, 5), 'ca khoa', round(1-(1-p2)**p['k'], 4))
print('\n== I. Kiểm phương trình modulo ở số mũ, F_32 = F_2[X]/(X^5+X^2+1), cấp nhóm 31')
def m32(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a <<= 1; b >>= 1
        if a & 32: a ^= 0b100101
    return r
def p32(e):
    r = 1
    for _ in range(e): r = m32(r, 2)
    return r
w, x, Q0, C0 = (3, 5, 6), (1, 0, 1), 7, 2
lhs = 1
for wi, xi in zip(w, x): lhs = m32(lhs, 1 ^ (xi*(p32(wi) ^ 1)))
S0 = sum(a*b for a, b in zip(w, x)); print('S =', S0, 'k =', (S0-C0)//Q0, 'X^3', bin(p32(3)), 'X^6', bin(p32(6)), 'tich', bin(lhs), 'X^9', bin(p32(9)))
print('x=(1,1,0): S = 8, S-C = 6; cac gia tri X^(2+7k):', {k: bin(p32(2+7*k)) for k in range(3)}, 'X^8', bin(p32(8)))
print('\n== K. Chi phí biên của một hoán vị Keccak')
print('edaBitE KB/hoan vi:', 198/7, 109/7, ' ms:', 172/7, 454/7)
print('vole-mole byte/hoan vi: 8000 bit *', 29563*8/S, '/8 =', 8000*29563/S, ' 116 hoan vi:', 116*8000*29563/S/1000, 'KB')
print('SmallWood+ KB/hoan vi:', 29.6/10, 'bien', (78.2-29.6)/130, ' ms bien', (270.9-62.2)/90, ' 116 hoan vi (ms):', 62.2+106*(270.9-62.2)/90, 'xac minh bien', (63.1-16.1)/90)
print('GordieHowe bit cam ket/hoan vi:', 1600*24, ' 10 hoan vi (KB):', 1600*24*10/8/1000)
print('\n== L. Kích thước dữ liệu ma trận A của khóa thiết bị (KB)')
for nm, p in PS.items(): print(nm, 'he so', 256*p['k']*p['l'], 'KB', 256*p['k']*p['l']*23/8/1000)
print('tang gia tri cam ket SmallWood+:', 51520-16464, 'trong do t1', 10240, 'ma tran', 24*16*298-21*16*298+4752+4096)
