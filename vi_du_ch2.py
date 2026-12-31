#!/usr/bin/env python3
"""Số minh họa và số tự tính của Chương 2. Ghi code/ket-qua/vi_du_ch2.txt.

"tr." là trang của tệp PDF trong refs/pdf/1-chuan-va-phap-ly/.
Phần 6 cài ML-DSA.Verify theo FIPS 204 (Thuật toán 3, 8, 21, 29, 30, 32, 36, 40, 41) và chạy trên ba
chứng thư mẫu trong Phụ lục C.3 của RFC 9881 (refs/web/rfc9881-mldsa-x509.txt).
Chạy:  python3 code/vi_du_ch2.py
"""
import base64, hashlib, itertools, os, random, re
from math import exp, comb, log2

GOC = os.path.dirname(os.path.abspath(__file__))
RA = []
def p(*a): RA.append(' '.join(str(x) for x in a))

# ------------------------------------------------------------ vành thu nhỏ Z_17[X]/(X^4+1)
n, q = 4, 17
def cmod(x, m=q):                       # đại diện trong (-m/2, m/2]
    r = x % m
    return r - m if r > m // 2 else r
def nhan(a, b, n=n, q=q):
    c = [0] * n
    for i in range(n):
        for j in range(n):
            s = 1 if i + j < n else -1
            c[(i + j) % n] = (c[(i + j) % n] + s * a[i] * b[j]) % q
    return c
cong = lambda a, b: [(x + y) % q for x, y in zip(a, b)]
tru = lambda a, b: [(x - y) % q for x, y in zip(a, b)]
tam = lambda a: [cmod(x) for x in a]

p('SỐ MINH HỌA CHƯƠNG 2 (tự tính)')
p('\n1. VÀNH THU NHỎ R_17 = Z_17[X]/(X^4+1); đa thức ghi theo hệ số (X^0, X^1, X^2, X^3)')
a, s1, s2 = [3, 14, 5, 9], [1, 0, -1, 1], [0, 1, 1, -1]
t = cong(nhan(a, s1), s2)
p('  a =', a, ' s1 =', s1, ' s2 =', s2)
p('  a*s1 mod 17 =', nhan(a, s1), ' t = a*s1 + s2 =', t)
p('  ma trận nhân với a (cột j là X^j * a):')
cot = [nhan(a, [int(i == j) for i in range(4)]) for j in range(4)]
for i in range(4): p('   ', [cot[j][i] for j in range(4)])
nghiem = [(u, v) for u in itertools.product((-1, 0, 1), repeat=4) for v in itertools.product((-1, 0, 1), repeat=4)
          if cong(nhan(a, u), v) == [x % q for x in t]]
p('  số cặp (s1, s2) hệ số trong {-1,0,1} thỏa a*s1 + s2 = t:', len(nghiem), 'trên', 3 ** 8, 'cặp;', nghiem)

goc = [pow(2, 2 * i + 1, 17) for i in range(4)]
ntt = lambda f: [sum(c * pow(r, i, 17) for i, c in enumerate(f)) % 17 for r in goc]
p('\n2. NTT THU NHỎ: 2 có bậc 8 modulo 17 (2^4 = -1); các nghiệm của X^4+1:', goc)
p('  NTT(a) =', ntt(a), ' NTT(s1) =', ntt(s1))
p('  tích từng điểm =', [x * y % 17 for x, y in zip(ntt(a), ntt(s1))], ' NTT(a*s1) =', ntt(nhan(a, s1)))

# ------------------------------------------------------------ chữ ký thu nhỏ theo Hình 1 của đặc tả Dilithium (tr. 4)
g1, g2, eta, tau = 4, 4, 1, 1
beta = tau * eta
def decompose(r, g2, q):
    rp = r % q
    r0 = rp % (2 * g2)
    if r0 > g2: r0 -= 2 * g2
    if rp - r0 == q - 1: return 0, r0 - 1
    return (rp - r0) // (2 * g2), r0
HB = lambda w: [decompose(x, g2, q)[0] for x in w]
LB = lambda w: [decompose(x, g2, q)[1] for x in w]
def bam(M, w1):                         # băm vào B_1: một hệ số +-1 trong bốn vị trí
    b = hashlib.shake_256(M + bytes(w1)).digest(1)[0]
    c = [0] * 4; c[b & 3] = -1 if b & 4 else 1
    return c
p('\n3. CHỮ KÝ THU NHỎ: gamma1 = 4, gamma2 = 4, eta = 1, tau = 1, beta = 1; m = (q-1)/(2 gamma2) =', (q - 1) // (2 * g2))
M = b'M'
rng = random.Random(2)
lan = 0; mau = []
while True:
    lan += 1
    y = [rng.randint(-3, 3) for _ in range(4)]
    w = nhan(a, y); w1 = HB(w); c = bam(M, w1)
    cs1 = tam(nhan(c, s1)); cs2 = tam(nhan(c, s2))
    z = [u + v for u, v in zip(y, cs1)]
    r0 = LB(tru(w, cs2))
    ok = max(map(abs, z)) < g1 - beta, max(map(abs, r0)) < g2 - beta
    mau.append((y, w, w1, c, cs1, z, r0, ok))
    if all(ok): break
p('  số lần thử tới khi nhận:', lan)
for m in (mau[0], mau[-1]):
    p('  y=%s w=%s w1=%s c=%s cs1=%s z=%s r0=%s (z đạt, r0 đạt)=%s' % m)
w2 = tru(nhan(a, z), nhan(c, t))
p('  xác minh: a*z - c*t =', w2, ' HighBits =', HB(w2), ' băm lại =', bam(M, HB(w2)), ' khớp c:', bam(M, HB(w2)) == c)
# phân bố sau loại bỏ
dem = {}
for y in itertools.product(range(-3, 4), repeat=4):
    z = tuple(u + v for u, v in zip(y, cs1))
    if max(map(abs, z)) < 3: dem[z] = dem.get(z, 0) + 1
p('  duyệt mọi y (7^4 = %d): %d giá trị y qua phép thử z; số z khác nhau %d; mỗi z xuất hiện %s lần' % (7 ** 4, sum(dem.values()), len(dem), set(dem.values())))
p('  tỉ lệ nhận của phép thử z = (5/7)^4 = %.4f; phép thử r0 (giả định đều) (5/8)^4 = %.4f; số vòng kỳ vọng %.1f' % ((5 / 7) ** 4, (5 / 8) ** 4, 1 / ((5 / 7) ** 4 * (5 / 8) ** 4)))

# ------------------------------------------------------------ tham số thật
Q = 8380417
BO = {44: dict(k=4, l=4, tau=39, lam=128, g1=2 ** 17, g2=(Q - 1) // 88, eta=2, om=80),
      65: dict(k=6, l=5, tau=49, lam=192, g1=2 ** 19, g2=(Q - 1) // 32, eta=4, om=55),
      87: dict(k=8, l=7, tau=60, lam=256, g1=2 ** 19, g2=(Q - 1) // 32, eta=2, om=75)}
p('\n4. ĐẠI LƯỢNG DẪN XUẤT CỦA ML-DSA (từ Bảng 1 FIPS 204 tr. 25)')
for m, b in BO.items():
    be = b['tau'] * b['eta']; bz = 1 + (b['g1'] - 1).bit_length(); w = (Q - 1) // (2 * b['g2'])
    pz = exp(-256 * be * b['l'] / b['g1']); pr = exp(-256 * be * b['k'] / b['g2'])
    ct, zz, h = b['lam'] // 4, 32 * b['l'] * bz, b['om'] + b['k']
    p(f'  {m}: beta={be} gamma1={b["g1"]} gamma2={b["g2"]} gamma1-beta={b["g1"]-be} 2gamma2={2*b["g2"]} m={w}'
      f' | c~={ct} z={zz} h={h} tổng={ct+zz+h} byte, z chiếm {100*zz/(ct+zz+h):.1f}%'
      f' | khóa = 32 + {320*b["k"]} = {32+320*b["k"]}; A mở rộng {b["k"]*b["l"]*256*23//8} byte'
      f' | P(z qua)={pz:.3f} P(r0 qua)={pr:.3f} vòng={1/(pz*pr):.2f}'
      f' | log2|B_tau|={log2(comb(256, b["tau"]))+b["tau"]:.1f}')
p('  t đủ 23 bit: khóa ML-DSA-44 sẽ dài', 32 + 4 * 736, 'byte; bỏ 13 bit còn 10 bit mỗi hệ số')

def usehint(h, r, g2):
    m = (Q - 1) // (2 * g2); r1, r0 = decompose(r, g2, Q)
    if h: return (r1 + 1) % m if r0 > 0 else (r1 - 1) % m
    return r1
p('\n5. DECOMPOSE VÀ USEHINT, ML-DSA-44 (2 gamma2 = 190464, m = 44)')
for r in (285600, 285800, 8380000):
    p(f'  r={r}: (r1, r0)={decompose(r, 95232, Q)}, UseHint(0)={usehint(0, r, 95232)}, UseHint(1)={usehint(1, r, 95232)}')
p('  cặp r=285600 và r+300=285900: phần cao', decompose(285600, 95232, Q)[0], decompose(285900, 95232, Q)[0])

# ------------------------------------------------------------ ML-DSA.Verify trên chứng thư thật
ZETA = 1753
br = lambda x: int(f'{x:08b}'[::-1], 2)
Z = [pow(ZETA, br(i), Q) for i in range(256)]
def NTT(w):
    w = list(w); m = 0; ln = 128
    while ln >= 1:
        s = 0
        while s < 256:
            m += 1
            for j in range(s, s + ln):
                u = Z[m] * w[j + ln] % Q
                w[j + ln] = (w[j] - u) % Q; w[j] = (w[j] + u) % Q
            s += 2 * ln
        ln //= 2
    return w
def INTT(w):
    w = list(w); m = 256; ln = 1
    while ln < 256:
        s = 0
        while s < 256:
            m -= 1
            for j in range(s, s + ln):
                u = w[j]; w[j] = (u + w[j + ln]) % Q; w[j + ln] = (-Z[m]) * (u - w[j + ln]) % Q
            s += 2 * ln
        ln *= 2
    f = pow(256, -1, Q)
    return [x * f % Q for x in w]
def tach(bs, bit):
    v = int.from_bytes(bs, 'little'); return [(v >> (bit * i)) & ((1 << bit) - 1) for i in range(len(bs) * 8 // bit)]
kh = lambda vao, ra, rate: vao // rate + 1 + max(0, -(-ra // rate) - 1)
def verify(pk, M, sig, muc):
    b = BO[muc]; k, l, g1, g2, om = b['k'], b['l'], b['g1'], b['g2'], b['om']; be = b['tau'] * b['eta']; tk = {}
    assert len(pk) == 32 + 320 * k
    rho, t1 = pk[:32], [tach(pk[32 + 320 * i:352 + 320 * i], 10) for i in range(k)]
    ct = sig[:b['lam'] // 4]; bz = 1 + (g1 - 1).bit_length(); o = len(ct)
    z = [[g1 - x for x in tach(sig[o + 32 * bz * i:o + 32 * bz * (i + 1)], bz)] for i in range(l)]
    yh = sig[o + 32 * bz * l:]; assert len(yh) == om + k
    h = [[0] * 256 for _ in range(k)]; idx = 0
    for i in range(k):
        if yh[om + i] < idx or yh[om + i] > om: return False, tk
        f = idx
        while idx < yh[om + i]:
            if idx > f and yh[idx - 1] >= yh[idx]: return False, tk
            h[i][yh[idx]] = 1; idx += 1
    if any(yh[idx:om]): return False, tk
    A = []; ung = 0; kA = 0
    for r in range(k):
        hang = []
        for s in range(l):
            d = hashlib.shake_128(rho + bytes([s, r])).digest(894); e = []; i = 0
            while len(e) < 256:
                v = d[i] | d[i + 1] << 8 | (d[i + 2] & 127) << 16; i += 3
                if v < Q: e.append(v)
            ung = max(ung, i); kA += kh(34, i, 168); hang.append(e)
        A.append(hang)
    H = lambda x, r: hashlib.shake_256(x).digest(r)
    tr = H(pk, 64); Mp = b'\0\0' + M; mu = H(tr + Mp, 64)
    d = H(ct, 221); hs = int.from_bytes(d[:8], 'little'); i8 = 8; c = [0] * 256
    for i in range(256 - b['tau'], 256):
        j = d[i8]; i8 += 1
        while j > i: j = d[i8]; i8 += 1
        c[i] = c[j]; c[j] = -1 if hs >> (i + b['tau'] - 256) & 1 else 1
    zh = [NTT(x) for x in z]; ch = NTT(c); w1 = []; wa = []
    for r in range(k):
        th = NTT([x << 13 for x in t1[r]])
        w = INTT([(sum(A[r][s][i] * zh[s][i] for s in range(l)) - ch[i] * th[i]) % Q for i in range(256)])
        wa.append(w); w1.append([usehint(h[r][i], w[i], g2) for i in range(256)])
    bw = 6 if muc == 44 else 4; e = b''
    for x in w1: e += sum(v << (bw * i) for i, v in enumerate(x)).to_bytes(32 * bw, 'little')
    c2 = H(mu + e, len(ct)); zmax = max(abs(v) for x in z for v in x)
    tk = dict(M=len(M), hint=idx, omega=om, zmax=zmax, nguong=g1 - be, byte_c=i8, byte_A=ung,
              keccak=dict(A=kA, tr=kh(len(pk), 64, 136), mu=kh(66 + len(M), 64, 136), c=kh(len(ct), i8, 136), cuoi=kh(64 + len(e), len(ct), 136)))
    return zmax < g1 - be and c2 == ct, tk

def der(b, i):                          # trả (đầu nội dung, cuối)
    ln = b[i + 1]; o = i + 2
    if ln & 128: nb = ln & 127; ln = int.from_bytes(b[o:o + nb], 'big'); o += nb
    return o, o + ln
p('\n6. CHỨNG THƯ MẪU CỦA RFC 9881 (Phụ lục C.3): chạy ML-DSA.Verify đầy đủ trên TBSCertificate')
van = open(os.path.join(GOC, '..', 'refs', 'web', 'rfc9881-mldsa-x509.txt'), encoding='utf-8').read()
van = re.sub(r'\n+\S[^\n]*\[Page \d+\]\n\f?\S[^\n]*\n+', '\n', van)
for pem, muc in zip(re.findall(r'-----BEGIN CERTIFICATE-----(.*?)-----END CERTIFICATE-----', van, re.S), (44, 65, 87)):
    b = base64.b64decode(re.sub(r'\s', '', pem)); o, het = der(b, 0); assert het == len(b)
    to, tc = der(b, o); tbs = b[o:tc]
    ao, ac = der(b, tc); so, sc = der(b, ac); sig = b[so + 1:sc]
    dai = 32 + 320 * BO[muc]['k']
    i = to; pk = None                   # tìm BIT STRING dài đúng bằng khóa trong SubjectPublicKeyInfo
    vt = tbs.find(b'\x03\x82' + (dai + 1).to_bytes(2, 'big') + b'\0'); pk = tbs[vt + 5:vt + 5 + dai]
    ok, tk = verify(pk, tbs, sig, muc)
    sai = verify(pk, tbs[:-1] + bytes([tbs[-1] ^ 1]), sig, muc)[0]
    kk = tk['keccak']; an = sum(kk.values()); lo = kk['mu'] + kk['c'] + kk['cuoi']
    p(f'  ML-DSA-{muc}: chứng thư {len(b)} byte, TBSCertificate {len(tbs)} byte (khóa {dai}, phần còn lại {len(tbs)-dai}), chữ ký {len(sig)} byte; hợp lệ={ok}; sửa 1 bit thông điệp: {sai}')
    p(f'     số bit 1 của hint {tk["hint"]}/{tk["omega"]}; max|z| = {tk["zmax"]} < {tk["nguong"]}; SampleInBall đọc {tk["byte_c"]} byte; ExpandA đọc nhiều nhất {tk["byte_A"]} byte mỗi đa thức')
    p(f'     Keccak: {kk}; khóa ẩn {an}, khóa lộ {lo}')

p('\n7. MẠCH KÍCH THƯỚC CỐ ĐỊNH THEO GIỚI HẠN VÒNG LẶP Ở PHỤ LỤC C CỦA FIPS 204 (tr. 62): 894 byte mỗi đa thức, 221 byte SampleInBall; |M| = 32')
for m, b in BO.items():
    kl = b['k'] * b['l']; A5, A6 = kl * kh(34, 840, 168), kl * kh(34, 894, 168); s2k = kh(b['lam'] // 4, 221, 136)
    tr = kh(32 + 320 * b['k'], 64, 136); cu = kh(64 + 32 * b['k'] * (6 if m == 44 else 4), b['lam'] // 4, 136)
    p(f'  {m}: mỗi đa thức {A6//kl} khối, ExpandA {A6}; SampleInBall {s2k}; tổng khóa ẩn {A6+tr+1+s2k+cu} (đường chạy thường {A5+tr+1+1+cu}); khóa lộ {1+s2k+cu} (thường {2+cu})')
p('  Mã hóa bên cấp công khai, thông điệp TBS và thiết bị ký nonce 32 byte bằng ML-DSA-44 có khóa ẩn:')
for L in (500, 1500, 4000):
    x = 8 + kh(66 + L, 64, 136)
    p(f'    |M| = {L}: chữ ký bên cấp {x}, chữ ký thiết bị 99, tổng {x+99}, phần thiết bị {100*99/(x+99):.0f}%')

p('\n8. WOTS+ VỚI w = 16: ví dụ hai chữ số')
d = [7, 12]; cs = sum(15 - x for x in d)
p('  chữ số', d, 'số bước khi xác minh', [15 - x for x in d], 'tổng kiểm', cs)
p('  nếu tăng chữ số 7 lên 9 thì tổng kiểm giảm từ', cs, 'xuống', cs - 2)
for ten, nn, h, dd, a_, k in (('128s', 16, 63, 7, 12, 14), ('128f', 16, 66, 22, 6, 33)):
    ln = 2 * nn + 3
    p(f'  SLH-DSA-{ten}: len={ln}; chữ ký = (1 + {k*(1+a_)} + {h} + {dd*ln})*{nn} = {(1+k*(1+a_)+h+dd*ln)*nn} byte; phần FORS {k*(1+a_)*nn}, siêu cây {(h+dd*ln)*nn}')
    f_wots = dd * (267.1 if nn == 16 else 0)
    tl, tk_ = (5, 3) if ten == '128s' else (5, 5)
    tong = k + k * a_ + tk_ + 1 + f_wots + h + dd * tl
    p(f'     hoán vị trung bình: FORS {k + k*a_ + tk_}, H_msg 1, WOTS+ {f_wots:.0f}, đường dẫn cây {h}, nén khóa WOTS+ {dd*tl}; tổng {tong:.0f}; WOTS+ chiếm {100*f_wots/tong:.0f}%')
    p(f'     mạch cố định 15 bước: {15*ln*dd} lần F của WOTS+')
van_ra = '\n'.join(RA) + '\n'
open(os.path.join(GOC, 'ket-qua', 'vi_du_ch2.txt'), 'w', encoding='utf-8').write(van_ra); print(van_ra)
