#!/usr/bin/env python3
"""Đếm số hoán vị Keccak-f[1600] và số phép nhân khi xác minh chữ ký chuẩn NIST.

  ML-DSA.Verify  theo FIPS 204: ba mức, khóa công khai ẩn hoặc lộ
  SLH-DSA.Verify theo FIPS 205: sáu bộ tham số SHAKE

Số "tr." là trang của tệp PDF trong refs/pdf/1-chuan-va-phap-ly/.
Chạy:  python3 code/dem_keccak.py        (ghi code/ket-qua/dem_keccak.txt)

Mỗi con số được tính bằng công thức, sau đó đối chiếu với một lần chạy có bộ đếm
(cài lại các bước của Verify trên dữ liệu ngẫu nhiên). Hai cách lệch nhau thì dừng.
"""
import hashlib
import os
import random
import re
from fractions import Fraction
from math import log2

GOC = os.path.dirname(os.path.abspath(__file__))
SHAKE128, SHAKE256 = 168, 136        # rate tính bằng byte, FIPS 202 tr. 28-29
AND_MOI_HOAN_VI = 24 * 1600          # bước chi: 1 AND mỗi bit, 24 vòng, FIPS 202 tr. 23
Q = 8380417


def hoan_vi(vao, ra, rate):
    """Số lần gọi Keccak-f khi SHAKE nhận `vao` byte và xuất `ra` byte.

    Đệm 1111 || pad10*1 thêm ít nhất một byte nên số khối hấp thụ là vao // rate + 1.
    Khối vắt đầu tiên không cần hoán vị mới; mỗi khối vắt tiếp theo cần thêm một."""
    return vao // rate + 1 + max(0, (ra + rate - 1) // rate - 1)


# ---------------------------------------------------------------- Keccak tự cài, để kiểm công thức
def _hang_so():
    rc, r = [], 1
    for _ in range(24):
        v = 0
        for j in range(7):
            if r & 1:
                v ^= 1 << ((1 << j) - 1)
            r = (r << 1) ^ (0x171 if r & 0x80 else 0)
        rc.append(v)
    return rc


RC = _hang_so()
M64 = (1 << 64) - 1
SO_LAN = [0]


def keccak_f(a):
    SO_LAN[0] += 1
    rol = lambda x, n: ((x << n) | (x >> (64 - n))) & M64 if n else x
    for rc in RC:
        c = [a[x] ^ a[x + 5] ^ a[x + 10] ^ a[x + 15] ^ a[x + 20] for x in range(5)]
        d = [c[(x - 1) % 5] ^ rol(c[(x + 1) % 5], 1) for x in range(5)]
        a = [a[i] ^ d[i % 5] for i in range(25)]
        b = [0] * 25
        x, y, t = 1, 0, a[1]
        b[0] = a[0]
        for i in range(24):
            x, y = y, (2 * x + 3 * y) % 5
            b[x + 5 * y], t = rol(t, (i + 1) * (i + 2) // 2 % 64), a[x + 5 * y]
        a = [b[i] ^ (~b[i // 5 * 5 + (i + 1) % 5] & b[i // 5 * 5 + (i + 2) % 5]) for i in range(25)]
        a[0] ^= rc
    return a


def shake(m, ra, rate):
    p = bytearray(m) + b'\x1f'
    p += bytes(-len(p) % rate)
    p[-1] ^= 0x80
    a = [0] * 25
    for i in range(0, len(p), rate):
        for j in range(rate // 8):
            a[j] ^= int.from_bytes(p[i + 8 * j:i + 8 * j + 8], 'little')
        a = keccak_f(a)
    o = b''
    while True:
        o += b''.join(x.to_bytes(8, 'little') for x in a)[:rate]
        if len(o) >= ra:
            return o[:ra]
        a = keccak_f(a)


def kiem_cong_thuc():
    n = 0
    for rate, h in ((SHAKE128, hashlib.shake_128), (SHAKE256, hashlib.shake_256)):
        for vao in (0, 34, rate - 1, rate, rate + 1, 2 * rate - 1, 1312, 2592):
            for ra in (32, rate, rate + 1, 5 * rate):
                m = bytes(random.getrandbits(8) for _ in range(vao))
                SO_LAN[0] = 0
                assert shake(m, ra, rate) == h(m).digest(ra)
                assert SO_LAN[0] == hoan_vi(vao, ra, rate), (vao, ra, rate)
                n += 1
    return n


# ---------------------------------------------------------------- xác suất
def nhi_thuc(n, k):
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def p_expanda_them():
    """P(280 ứng viên của 5 khối SHAKE128 cho dưới 256 hệ số): hơn 24 lần bị loại."""
    p = Fraction(2 ** 23 - Q, 2 ** 23)
    return log2(sum(nhi_thuc(280, i) * p ** i * (1 - p) ** (280 - i) for i in range(25, 281)))


def sample_in_ball(tau, luot=128):
    """(số byte đọc trung bình, log2 xác suất cần khối SHAKE256 thứ hai)."""
    tb = 8 + sum(Fraction(256, i + 1) for i in range(256 - tau, 256))
    con = [1.0] + [0.0] * tau       # con[j]: xác suất đã đặt j vị trí sau `luot` byte (128 = 136 - 8 byte dấu)
    for _ in range(luot):
        moi = [0.0] * (tau + 1)
        moi[tau] = con[tau]
        for j in range(tau):
            nhan = (256 - tau + j + 1) / 256.0
            moi[j + 1] += con[j] * nhan
            moi[j] += con[j] * (1 - nhan)
        con = moi
    return float(tb), log2(sum(con[:tau]))


# ---------------------------------------------------------------- ML-DSA, FIPS 204 Bảng 1 tr. 25, Bảng 2 tr. 26
MLDSA = {  # tên: (k, l, tau, lambda, bit gamma1, 2*gamma2, |pk|)
    'ML-DSA-44': (4, 4, 39, 128, 17, (Q - 1) // 44, 1312),
    'ML-DSA-65': (6, 5, 49, 192, 19, (Q - 1) // 16, 1952),
    'ML-DSA-87': (8, 7, 60, 256, 19, (Q - 1) // 16, 2592),
}


def mldsa(ten, M=32, ctx=0):
    k, l, tau, lam, g1, a2, pk = MLDSA[ten]
    assert pk == 32 + 32 * k * (23 - 13)
    w1 = 32 * k * ((Q - 1) // a2 - 1).bit_length()          # w1Encode, Thuật toán 28 tr. 45
    r = {
        'ExpandA': k * l * hoan_vi(34, 5 * SHAKE128, SHAKE128),   # Thuật toán 30, 32 tr. 47-48
        'tr': hoan_vi(pk, 64, SHAKE256),                          # dòng 6
        'mu': hoan_vi(64 + 2 + ctx + M, 64, SHAKE256),            # dòng 7; M' = 0 || |ctx| || ctx || M
        'SampleInBall': hoan_vi(lam // 4, SHAKE256, SHAKE256),    # dòng 8, Thuật toán 29 tr. 46
        'bam cuoi': hoan_vi(64 + w1, lam // 4, SHAKE256),         # dòng 12
    }
    r['an'] = sum(r.values())
    r['lo'] = r['mu'] + r['SampleInBall'] + r['bam cuoi']
    r.update(w1=w1, ntt=l + 1 + k, intt=k, tich=k * l + k, ntt_lo=l + 1,
             nhan_tich=256 * (k * l + k), nhan_buom=1024 * (l + 1 + 2 * k), nhan_f=256 * k,
             nhan_buom_lo=1024 * (l + 1 + k), chuan=256 * l, hint=256 * k)
    return r


class DemMLDSA:
    """Chạy các bước 5-12 của ML-DSA.Verify_internal (tr. 37) trên khóa và chữ ký ngẫu nhiên."""

    def __init__(s):
        s.f = s.nhan = s.nttn = s.inttn = s.tichn = 0
        br = [int('{:08b}'.format(i)[::-1], 2) for i in range(256)]
        s.z = [pow(1753, b, Q) for b in br]

    def H(s, m, ra, rate=SHAKE256):
        s.f += hoan_vi(len(m), ra, rate)
        return (hashlib.shake_256 if rate == SHAKE256 else hashlib.shake_128)(m).digest(ra)

    def ntt(s, w):
        s.nttn += 1
        w, m, le = list(w), 0, 128
        while le >= 1:
            for st in range(0, 256, 2 * le):
                m += 1
                for j in range(st, st + le):
                    t = s.z[m] * w[j + le] % Q
                    s.nhan += 1
                    w[j + le], w[j] = (w[j] - t) % Q, (w[j] + t) % Q
            le //= 2
        return w

    def intt(s, w):
        s.inttn += 1
        w, m, le = list(w), 256, 1
        while le < 256:
            for st in range(0, 256, 2 * le):
                m -= 1
                for j in range(st, st + le):
                    t = w[j]
                    w[j] = (t + w[j + le]) % Q
                    w[j + le] = -s.z[m] * (t - w[j + le]) % Q
                    s.nhan += 1
            le *= 2
        s.nhan += 256
        return [8347681 * x % Q for x in w]                 # f = 256^-1 mod q, Thuật toán 42 tr. 54

    def tich(s, a, b):
        s.tichn += 1
        s.nhan += 256
        return [x * y % Q for x, y in zip(a, b)]

    def rej(s, seed):
        nb = 5 * SHAKE128
        while True:
            o = hashlib.shake_128(seed).digest(nb)
            v = [o[i] | o[i + 1] << 8 | (o[i + 2] & 127) << 16 for i in range(0, nb, 3)]
            v = [x for x in v if x < Q]
            if len(v) >= 256:
                s.f += hoan_vi(34, nb, SHAKE128)
                return v[:256]
            nb += SHAKE128

    def chay(s, ten, M=32):
        k, l, tau, lam, g1, a2, npk = MLDSA[ten]
        rb = lambda n: bytes(random.getrandbits(8) for _ in range(n))
        pk = rb(npk)
        t1 = [[random.randrange(1024) << 13 for _ in range(256)] for _ in range(k)]
        z = [[random.randrange(-2 ** g1 + 1, 2 ** g1 + 1) for _ in range(256)] for _ in range(l)]
        A = [[s.rej(pk[:32] + bytes([j, i])) for j in range(l)] for i in range(k)]
        mu = s.H(s.H(pk, 64) + bytes(2) + rb(M), 64)
        o, i, c = s.H(rb(lam // 4), SHAKE256), 8, [0] * 256
        dau = int.from_bytes(o[:8], 'little')
        for v in range(256 - tau, 256):
            while o[i] > v:
                i += 1
            c[v] = c[o[i]]
            c[o[i]] = 1 - 2 * (dau >> (v + tau - 256) & 1)
            i += 1
        assert sum(map(abs, c)) == tau
        ch, zh = s.ntt(c), [s.ntt(x) for x in z]
        w1 = 0
        nb = ((Q - 1) // a2 - 1).bit_length()
        for i in range(k):
            t = [0] * 256
            for j in range(l):
                t = [(x + y) % Q for x, y in zip(t, s.tich(A[i][j], zh[j]))]
            u = s.tich(ch, s.ntt(t1[i]))
            w = s.intt([(x - y) % Q for x, y in zip(t, u)])
            for j, x in enumerate(w):                       # Decompose, hint = 0 (không ảnh hưởng số đếm)
                r0 = (x + a2 // 2 - 1) % a2 - (a2 // 2 - 1)
                w1 |= (0 if x - r0 == Q - 1 else (x - r0) // a2) << (nb * (256 * i + j))
        s.H(mu + w1.to_bytes(32 * k * nb, 'little'), lam // 4)
        return s


# ---------------------------------------------------------------- SLH-DSA, FIPS 205 Bảng 2 tr. 53
SLH = {  # tên: (n, h, d, h', a, k, m, |sig|)
    'SHAKE-128s': (16, 63, 7, 9, 12, 14, 30, 7856), 'SHAKE-128f': (16, 66, 22, 3, 6, 33, 34, 17088),
    'SHAKE-192s': (24, 63, 7, 9, 14, 17, 39, 16224), 'SHAKE-192f': (24, 66, 22, 3, 8, 33, 42, 35664),
    'SHAKE-256s': (32, 64, 8, 8, 14, 22, 47, 29792), 'SHAKE-256f': (32, 68, 17, 4, 9, 35, 49, 49856),
}


def wots(n):
    """(ít nhất, trung bình, nhiều nhất) số lần gọi F trong wots_pkFromSig, Thuật toán 8 tr. 31.

    Số bước của 2n chuỗi thông điệp cộng lại đúng bằng tổng kiểm csum; ba chuỗi còn lại
    tốn 45 trừ tổng ba chữ số hệ 16 của csum. Trung bình lấy theo thông điệp phân bố đều."""
    pb = [1]
    for _ in range(2 * n):
        moi = [0] * (len(pb) + 15)
        for i, x in enumerate(pb):
            for j in range(16):
                moi[i + j] += x
        pb = moi
    buoc = [c + 45 - (c >> 8) - (c >> 4 & 15) - (c & 15) for c in range(len(pb))]
    return min(buoc), float(Fraction(sum(p * b for p, b in zip(pb, buoc)), 16 ** (2 * n))), max(buoc)


def slh(ten, M=32, ctx=0):
    n, h, d, hp, a, k, m, sig = SLH[ten]
    le = 2 * n + 3                                          # tr. 27
    assert h == hp * d and sig == (1 + k * (1 + a) + h + d * le) * n
    keo = lambda x, ra=n: hoan_vi(n + 32 + x, ra, SHAKE256)  # PK.seed || ADRS || x, tr. 54
    assert keo(n) == keo(2 * n) == 1                        # F và H: một hoán vị
    lo, tb, hi = wots(n)
    r = dict(H=k * a + h, Tlen=d, cTlen=keo(le * n), cTk=keo(k * n),
             cHmsg=hoan_vi(3 * n + 2 + ctx + M, m, SHAKE256), wots=(lo, tb, hi), len=le)
    nen = r['H'] + d * r['cTlen'] + r['cTk'] + r['cHmsg']   # phần không phụ thuộc thông điệp
    for t, w in (('min', lo), ('tb', tb), ('max', hi), ('codinh', 15 * le)):
        r['F_' + t] = k + d * w
        r['p_' + t] = nen + k + d * w
    r['goi_tb'] = r['F_tb'] + r['H'] + d + 2
    return r


def slh_chay(ten):
    """Chạy fors_pkFromSig và ht_verify trên chữ ký ngẫu nhiên, trả về số hoán vị."""
    n, h, d, hp, a, k, m, _ = SLH[ten]
    dem = [0]
    seed = os.urandom(n)

    def T(x, ra=n):                                         # địa chỉ ngẫu nhiên thay ADRS, không đổi độ dài
        v = seed + os.urandom(32) + x
        dem[0] += hoan_vi(len(v), ra, SHAKE256)
        return hashlib.shake_256(v).digest(ra)

    v = os.urandom(3 * n + 2 + 32)
    dem[0] += hoan_vi(len(v), m, SHAKE256)
    goc = b''
    for _ in range(k):
        x = T(os.urandom(n))
        for _ in range(a):
            x = T(x + os.urandom(n))
        goc += x
    x = T(goc)
    for _ in range(d):
        so = [y for b in x for y in (b >> 4, b & 15)]
        c = sum(15 - y for y in so)
        pk = b''
        for y in so + [c >> 8, c >> 4 & 15, c & 15]:
            t = os.urandom(n)
            for _ in range(15 - y):
                t = T(t)
            pk += t
        x = T(pk)
        for _ in range(hp):
            x = T(x + os.urandom(n))
    return dem[0]


# ---------------------------------------------------------------- in kết quả
def bang(dau, hang, rong=11):
    w0 = max(len(str(h[0])) for h in hang + [dau]) + 2
    f = lambda h: str(h[0]).ljust(w0) + ''.join(str(x).rjust(max(rong, len(str(d)) + 2)) for x, d in zip(h[1:], dau[1:]))
    return '\n'.join([f(dau), '-' * len(f(dau))] + [f(h) for h in hang])


def main():
    random.seed(20261231)
    o = []
    P = o.append
    n = kiem_cong_thuc()
    P('SỐ HOÁN VỊ KECCAK-F[1600] VÀ SỐ PHÉP NHÂN KHI XÁC MINH ML-DSA VÀ SLH-DSA')
    P('Tính theo FIPS 204 và FIPS 205 bằng code/dem_keccak.py. Hai chuẩn không nêu các số này.')
    P('"tr." là trang của tệp PDF trong refs/pdf/1-chuan-va-phap-ly/.\n')
    P('1. CÁCH ĐẾM')
    P(f'''- SHAKE nhận x byte, xuất y byte: số hoán vị = floor(x/rate) + 1 + (ceil(y/rate) - 1),
  rate = 168 byte với SHAKE128 và 136 byte với SHAKE256 (FIPS 202 tr. 28-29).
  Đã đối chiếu công thức với một bản Keccak tự cài có bộ đếm và với hashlib ở {n} cặp độ dài.
- Thông điệp 32 byte, ctx rỗng, trừ mục 4. M' = 0x00 || |ctx| || ctx || M (FIPS 204 tr. 28, FIPS 205 tr. 51).
- Khóa ẩn: người xác minh không biết khóa công khai của bên cấp, nên ExpandA(rho) và tr = H(pk)
  phải nằm trong quan hệ cần chứng minh. Khóa lộ: hai phần này được tính bên ngoài.
- Đổi ra cổng AND: {AND_MOI_HOAN_VI} cổng mỗi hoán vị (bước chi, 1600 bit, 24 vòng; FIPS 202 tr. 23).\n''')
    R = {t: mldsa(t) for t in MLDSA}
    P('2. ML-DSA.VERIFY: SỐ HOÁN VỊ KECCAK-F (Thuật toán 8, tr. 37)')
    dau = ['Thành phần'] + list(MLDSA)
    P(bang(dau, [[nhan] + [R[t][x] for t in MLDSA] for nhan, x in (
        ('ExpandA: k*l lần SHAKE128, mỗi lần 5 khối', 'ExpandA'), ('tr = H(pk, 64)', 'tr'),
        ('mu = H(tr || M\', 64)', 'mu'), ('SampleInBall', 'SampleInBall'),
        ('Băm cuối H(mu || w1Encode(w1\'), lambda/4)', 'bam cuoi'),
        ('TỔNG, khóa ẩn', 'an'), ('TỔNG, khóa lộ', 'lo'))]
        + [['Cổng AND, khóa ẩn'] + [R[t]['an'] * AND_MOI_HOAN_VI for t in MLDSA],
           ['Cổng AND, khóa lộ'] + [R[t]['lo'] * AND_MOI_HOAN_VI for t in MLDSA],
           ['Tỉ phần ExpandA khi khóa ẩn (%)'] + ['%.1f' % (100 * R[t]['ExpandA'] / R[t]['an']) for t in MLDSA],
           ['Độ dài w1Encode (byte)'] + [R[t]['w1'] for t in MLDSA]]))
    P('''\nGiải thích:
- ExpandA cần 256 hệ số, mỗi hệ số 3 byte, tức ít nhất 768 byte: 4 khối (672 byte) không đủ, 5 khối
  cho 280 ứng viên. Xác suất một đa thức cần khối thứ sáu là 2^%.1f.''' % p_expanda_them())
    for t in MLDSA:
        tb, p2 = sample_in_ball(MLDSA[t][2])
        P('- SampleInBall của %s đọc trung bình %.1f byte; xác suất vượt một khối 136 byte là 2^%.1f.' % (t, tb, p2))
    assert sample_in_ball(60, 221 - 8)[1] < -256
    P('  Kiểm lại: cùng phép đệ quy cho giới hạn 221 byte ở Phụ lục C (tr. 62-63), nơi chuẩn yêu cầu xác suất')
    P('  dưới 2^-256 với tau = 60. Ghi chú đọc 08 ghi 2^-206/-143/-90 cho cột một khối; dùng số ở tệp này.')
    P('\n3. ML-DSA.VERIFY: PHÉP NHÂN MODULO q = 8380417 (dòng 9, tr. 37; NTT tr. 53-54; tích điểm tr. 55-56)')
    P(bang(dau, [[nhan] + [R[t][x] for t in MLDSA] for nhan, x in (
        ('NTT thuận, khóa ẩn: l (z) + 1 (c) + k (t1)', 'ntt'), ('NTT thuận, khóa lộ: l + 1', 'ntt_lo'),
        ('NTT ngược: k', 'intt'), ('Tích điểm đa thức: k*l + k', 'tich'),
        ('Phép nhân hệ số trong tích điểm (x 256)', 'nhan_tich'),
        ('Phép nhân bướm, khóa ẩn (1024 mỗi NTT)', 'nhan_buom'),
        ('Phép nhân bướm, khóa lộ', 'nhan_buom_lo'), ('Phép nhân với 256^-1 trong NTT ngược', 'nhan_f'))]
        + [['TỔNG phép nhân, khóa ẩn'] + [R[t]['nhan_tich'] + R[t]['nhan_buom'] + R[t]['nhan_f'] for t in MLDSA],
           ['TỔNG phép nhân, khóa lộ'] + [R[t]['nhan_tich'] + R[t]['nhan_buom_lo'] + R[t]['nhan_f'] for t in MLDSA],
           ['Phép nhân hai biến ẩn, khóa ẩn'] + [R[t]['nhan_tich'] for t in MLDSA],
           ['Phép nhân hai biến ẩn, khóa lộ'] + [0] * 3,
           ['Hệ số của z phải kiểm chuẩn (256 l)'] + [R[t]['chuan'] for t in MLDSA],
           ['Hệ số qua UseHint (256 k)'] + [R[t]['hint'] for t in MLDSA]]))
    P('''\nGiải thích: phép nhân trong NTT luôn có một thừa số là hằng số, nên là phép tuyến tính đối với hệ
chứng minh. Khi khóa lộ, ma trận A và t1 cũng là hằng số nên dòng 9 hoàn toàn tuyến tính theo z và c;
phần phi tuyến còn lại là Keccak, SampleInBall, kiểm chuẩn và UseHint.\n''')
    P('4. ML-DSA.VERIFY: ẢNH HƯỞNG CỦA ĐỘ DÀI THÔNG ĐIỆP (số hoán vị, ctx rỗng)')
    P(bang(['|M| (byte)', 'riêng mu'] + [t[7:] + ' ' + x for t in MLDSA for x in ('ẩn', 'lộ')],
           [[M, mldsa('ML-DSA-44', M)['mu']] + [mldsa(t, M)[x] for t in MLDSA for x in ('an', 'lo')]
            for M in (32, 69, 70, 500, 1000, 1500, 2000, 4000)], 8))
    P('\n5. SLH-DSA.VERIFY, CÁC BỘ SHAKE: SỐ LẦN GỌI HÀM BĂM (Thuật toán 20 tr. 46, 17 tr. 42, 13 tr. 38, 11 tr. 35, 8 tr. 31)')
    Z = {t: slh(t) for t in SLH}
    g = lambda x: '%.1f' % x
    P(bang(['Bộ', 'F ít nhất', 'F tr.bình', 'F nhiều nhất', 'F cố định', 'H', 'T_len', 'T_k', 'H_msg', 'Tổng tr.bình'],
           [[t, r['F_min'], g(r['F_tb']), r['F_max'], r['F_codinh'], r['H'], r['Tlen'], 1, 1, g(r['goi_tb'])] for t, r in Z.items()], 8))
    P('\n6. SLH-DSA.VERIFY, CÁC BỘ SHAKE: SỐ HOÁN VỊ KECCAK-F')
    P(bang(['Bộ', 'mỗi T_len', 'T_k', 'H_msg', 'ít nhất', 'tr.bình', 'nhiều nhất', 'cố định', 'AND tr.bình (triệu)'],
           [[t, r['cTlen'], r['cTk'], r['cHmsg'], r['p_min'], g(r['p_tb']), r['p_max'], r['p_codinh'],
             g(r['p_tb'] * AND_MOI_HOAN_VI / 1e6)] for t, r in Z.items()], 8))
    P('''\nGiải thích:
- F = k + tổng số bước của các chuỗi WOTS+; H = k*a + h; T_len gọi d lần; T_k và H_msg một lần.
  Mỗi lần gọi F hoặc H tốn một hoán vị vì đầu vào dài nhất là 32 + 32 + 64 = 128 byte.
- Số bước WOTS+ phụ thuộc giá trị được ký: %s cho n = 16, 24, 32
  (ít nhất / trung bình / nhiều nhất mỗi chữ ký WOTS+). Trung bình tính chính xác với giá trị phân bố đều.
- "Cố định": mạch luôn chạy đủ 15 bước cho cả len = 2n + 3 chuỗi để số bước không để lộ giá trị được ký.''' %
      '; '.join('%d / %.1f / %d' % wots(x) for x in (16, 24, 32)))
    P('- So sánh: SHAKE-128s trung bình gấp %.1f lần ML-DSA-44 khóa ẩn và %.1f lần khóa lộ.\n' %
      (Z['SHAKE-128s']['p_tb'] / R['ML-DSA-44']['an'], Z['SHAKE-128s']['p_tb'] / R['ML-DSA-44']['lo']))

    P('7. ĐỐI CHIẾU')
    for t in MLDSA:
        s, r = DemMLDSA().chay(t), R[t]
        assert (s.f, s.nttn, s.inttn, s.tichn) == (r['an'], r['ntt'], r['intt'], r['tich'])
        assert s.nhan == r['nhan_tich'] + r['nhan_buom'] + r['nhan_f']
        P(f'- Chạy có bộ đếm {t}: {s.f} hoán vị, {s.nttn} NTT, {s.inttn} NTT ngược, {s.nhan} phép nhân: khớp công thức.')
    for t, lan in (('SHAKE-128s', 200), ('SHAKE-128f', 100), ('SHAKE-192s', 50), ('SHAKE-192f', 50), ('SHAKE-256s', 50), ('SHAKE-256f', 50)):
        x = [slh_chay(t) for _ in range(lan)]
        assert Z[t]['p_min'] <= min(x) and max(x) <= Z[t]['p_max'] and abs(sum(x) / lan / Z[t]['p_tb'] - 1) < .02
        P(f'- Chạy {t} trên {lan} chữ ký ngẫu nhiên: trung bình {sum(x) / lan:.1f} hoán vị, công thức {Z[t]["p_tb"]:.1f}.')
    e = open(os.path.join(GOC, '../refs/web/eip8051.md'), encoding='utf-8').read()
    lay = lambda mau: tuple(map(int, re.search(r'\|' + mau + r'[^|]*\|(\d+)\|(\d+)\|', e).groups()))
    for nhan, mau, f in (
            ('NTT thuận', 'NTTs', lambda r: r['ntt']), ('NTT ngược', 'Inverse NTTs', lambda r: r['intt']),
            ('tích điểm', 'Pointwise', lambda r: r['tich']),
            ('Keccak-f của ExpandA', r'Calls to `Keccak_f` for the expansion', lambda r: r['ExpandA']),
            ('Keccak-f của tr, mu, c và băm cuối', r'Calls to `Keccak_f` for `tr`', lambda r: r['an'] - r['ExpandA'])):
        ta = tuple(f(R[t]) for t in ('ML-DSA-65', 'ML-DSA-87'))
        P(f'- EIP-8051 (refs/web/eip8051.md, mục "Precompiled contract gas usage"), {nhan}, mức 65/87: {lay(mau)}; ở đây {ta}: '
          + ('khớp.' if lay(mau) == ta else 'LỆCH.'))
    P('- EIP-8051 không xét ML-DSA-44 nên mức này chỉ được kiểm bằng lần chạy có bộ đếm.')
    P('- Ghi chú đọc 08 (ghi-chu/08-chuan-nen-tang-cai-dat.md): 99/174/311 (khóa ẩn), 9/9/11 (khóa lộ) và')
    P('  2154, 6290, 3126, 9181, 4584, 9318 (SLH-DSA trung bình, theo thứ tự các bộ ở mục 6).')
    gc = {'SHAKE-128s': 2154, 'SHAKE-128f': 6290, 'SHAKE-192s': 3126, 'SHAKE-192f': 9181, 'SHAKE-256s': 4584, 'SHAKE-256f': 9318}
    lech = [t for t in gc if abs(Z[t]['p_tb'] - gc[t]) > 1]
    lech += [t for t, a, b in zip(MLDSA, (99, 174, 311), (9, 9, 11)) if (R[t]['an'], R[t]['lo']) != (a, b)]
    P('  Kết quả: ' + ('khớp (sai khác dưới 1 do làm tròn).' if not lech else 'LỆCH ở ' + ', '.join(lech)))
    kq = '\n'.join(o) + '\n'
    os.makedirs(os.path.join(GOC, 'ket-qua'), exist_ok=True)
    open(os.path.join(GOC, 'ket-qua/dem_keccak.txt'), 'w', encoding='utf-8').write(kq)
    print(kq)


if __name__ == '__main__':
    main()
