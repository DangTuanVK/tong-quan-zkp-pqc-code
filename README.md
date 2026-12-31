# Mã nguồn của tài liệu tổng quan "Chứng minh không tiết lộ tri thức hậu lượng tử cho chữ ký số và định danh ẩn danh"

Mã đi kèm tài liệu tổng quan cho nghiên cứu sinh (TS. Đặng Minh Tuấn). Các con số tự tính
trong sách (số hoán vị Keccak khi xác minh ML-DSA và SLH-DSA, kích thước, tỉ số, ví dụ số nhỏ)
do các script ở đây sinh ra; đầu ra gốc lưu ở `ket-qua/`. Trong sách, đường dẫn `code/...`
tính từ thư mục gốc của kho này.

## Cấu trúc

```
dem_keccak.py       đếm hoán vị Keccak-f[1600] và phép nhân khi xác minh ML-DSA (FIPS 204), SLH-DSA (FIPS 205)
vi_du_chNN.py       số minh họa và số tự tính của Chương NN
vi_du_ch8.py        Chương 8: ví dụ BBS nhóm cấp 11, gắn thiết bị (rho = 5), bộ tích lũy n = 1081,
                    cây Merkle 13 và 15 hoán vị, số khối SHA-256 và SHAKE256; in KHỚP khi trùng số trong sách
tq_thong_ke.py      thống kê kho tài liệu cho Chương 11, sinh bảng và các số đếm
tq_dan_cheo.py      đếm trích dẫn nội bộ kho theo tên bài (cần bản văn bản của kho, không kèm ở đây)
tq_ma_tran.py       ma trận công trình và tiêu chí của Chương 11, hệ số quy đổi thời gian giữa các máy
phu_luc.py          sinh bảng của Phụ lục A và B từ du-lieu/*.tsv, references.bib và các chương
du-lieu/            bảng tra tài liệu, lộ trình đọc, danh sách công cụ (TSV)
ket-qua/            đầu ra của từng script, đúng như in trong sách
```

## Chạy

Cần Python 3.6 trở lên, chỉ dùng thư viện chuẩn. Chạy từ thư mục gốc của bản thảo sách
(thư mục chứa `code/`), ví dụ:

```bash
python3 code/vi_du_ch1.py > code/ket-qua/vi_du_ch1.txt
python3 code/dem_keccak.py
```

Một số script đọc tệp chuẩn trong `refs/web/` (EIP-8051, RFC 9881) hoặc đếm tệp trong `refs/pdf/`
của kho tài liệu tham khảo; kho này không phân phối kèm vì chứa tài liệu của bên thứ ba.

Các số "tự tính" là phép tính của sách theo đặc tả, không phải số đo trên phần cứng; các ngoại suy
được ghi rõ như vậy trong sách.

## Giấy phép

MIT, xem `LICENSE`.
