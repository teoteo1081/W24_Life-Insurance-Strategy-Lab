# Critical Business Remediation — 2026-11-28 (DEC-23)

Baseline trước khi sửa: `1ca9445` (= origin/main, sạch). Thay đổi **chưa commit**. Mỗi bản sửa có: nguồn PDF, cách hiểu nghiệp vụ, expected tính tay độc lập, regression test (`tests/test_business_remediation.py`), và tác động trước/sau đo bằng cách chạy cùng ca trên bản HEAD và bản đã sửa.

## 1. Bản sửa

| Mã | Lỗi (Independent Audit) | Nguồn | Cách hiểu | Sửa | Test (expected tính tay) |
|---|---|---|---|---|---|
| R-01 | W24-06 / CHB-05: đại lý Chubb làm dưới 3 tháng | [CHH0DCEB260007V : 4] | "FYC trong 03 tháng quy đổi = FYC thực đạt trong kỳ × 3 / số Tháng làm việc" | `calc_chubb_ar_12m`: tháng làm việc 1–2 dùng FYC quy đổi | AR mới 8tr/tháng, K2 85%: 8 × 35% × 120% × 12 = **40,32** (cũ 36,72) |
| R-01b | (kèm R-01) | — | **ASSUMPTION, không có nguồn:** với đại lý bắt đầu kỳ ở tháng làm việc 2–12, các tháng trước kỳ giả định bằng FYC tháng đầu kỳ (steady-state, như trước đây đã áp cho tenure ≥ 13). Trước đây code để 0 | `pre_m` | Không bảng nào đang dùng tenure 2–12 |
| R-02 | W24-08: Manulife Pro Bạch Kim mức ≥120tr | [0046M01_2026 : 4-5] | Mức 20tr chỉ cho Bạch Kim đạt đồng thời 2 điều kiện MDRT | Tham số `platinum_mdrt_eligible` (None = UNKNOWN → giữ 16tr, báo cờ) | FYP 120, đủ điều kiện: 20 × 12 = **240**; UNKNOWN: 192; 119,99: 192 |
| R-03 | W24-05: earned vs paid — AIA đại lý | [AIAVAD 2604-069 : 12] | Thưởng/hỗ trợ/phí dịch vụ trả vào Kỳ 1 của tháng/quý/năm tiếp theo | `cash_paid_y1` không gồm thưởng quý 4 và thưởng năm; thêm `paid_next_year` | Quý đều: Q4 = tổng quý/4 + thưởng năm |
| R-04 | W24-05: Chubb quản lý (AL) | [CHH0DCEB260008V : 7] | Phí hỗ trợ khai thác nhóm theo quý trả Kỳ Tháng 1/4/7/10 → Q4 trả tháng 1 năm sau | `cash_paid_y1` = tổng − Q4 quý | Q4 = phí quý/4 |
| R-05 | W24-05: Manulife thưởng xuất sắc | [0046M01_2026 : 5] | Thưởng tháng 11 trả kỳ thu nhập tháng 01 năm sau → tháng 11, 12 sang năm sau | `excellence_paid_next_year` | Vàng FYP 200: 7 × 2 = **14** |
| R-06 | W24-05 (đối xử cùng quy tắc) | — (PROPOSAL) | Đề xuất 2026: 70% thưởng MDRT năm + thưởng nhất quán Q4 chỉ xác định sau kỳ → trả năm sau | `hybrid_agent_12m` (không sửa hàm engine dùng cho Excel/JS) | test_hybrid_scheme cập nhật |
| R-07 | W24-04: phân bổ khi trần 75% kích hoạt | — (thiết kế) | Hoa hồng và phần cố định của **từng vai trò** giữ nguyên; chỉ phần biến đổi co | `build_phase2.org_cost` co theo vai trò; thêm `cap_feasible` | Tổng các phần = tổng; phần đại lý ≥ hoa hồng; ca tổng hợp 70 + 10 > 75 → không khả thi |
| R-08 | Phát hiện mới khi sửa R-07 | — | Khi nhiều kịch bản cùng ra đúng 75%, chọn "xấu nhất" bằng `max()` theo sai số dấu phẩy động → chỉ số "quỹ thưởng còn trả" tùy tiện | Tie-break: chọn kịch bản bị co nhiều nhất | 72,0% (code cũ chọn đúng cũng ra 71,97%) |
| R-09 | Phát hiện khi dựng kịch bản | — | Với phân bổ năng suất, lãnh đạo Manulife PSM luôn được tính đạt 100% chỉ tiêu | % đạt = FYP khu vực / FYP chuẩn Mốc 4 | Số đã công bố không đổi (tổng 1,2 tỷ = 100%) |

**Bị loại khỏi so sánh (EXCLUDED FROM COMPARISON — không tự điền):** Chubb phí phát triển SM (CHB-46) và phí RD II.7/II.8 (CHB-61/62); Manulife A.IV (phí phát triển nhóm mới UM+) và B.I/B.II (thưởng đại lý mới). Lý do: chỉ phát sinh khi có sự kiện thăng cấp/phát triển, mô hình là hồ sơ tĩnh. Thu nhập quản lý/lãnh đạo Chubb và Manulife ghi là cận dưới. Thời điểm trả của AIA CQL/PAF, Chubb RD, Manulife UM/PSM: văn bản không nêu lịch → giữ cơ sở earned.

## 2. Tác động trước/sau (K2 85%, khu vực 45 đại lý)

| Chỉ số | Trước (`1ca9445`) | Sau | Ghi chú |
|---|---:|---:|---|
| Tổng chi / FYP: AIA · Chubb · Manulife · Đề xuất | 58,4 · 88,1 · 50,8 · 61,1% | **không đổi** | Chi phí tính trên tiền được hưởng |
| Tỷ trọng trả trong năm đầu: AIA | 97,4% | 95,1% | R-03 |
| Chubb | 100,0% | 97,3% | R-04 |
| Manulife | 95,8% | 95,8% | Hồ sơ chuẩn không có danh hiệu Pro |
| Đề xuất 2026 | 87,5% | 87,3% | R-06 |
| Hoa hồng 40%, trần kích hoạt — 45 đại lý (tr/năm) | 39.564,8 | 40.577,6 | R-07: hoa hồng không bị co |
| — 6 trưởng nhóm | 5.887,7 | 5.356,1 | |
| — 2 trưởng ban | 3.243,5 | 2.950,6 | |
| — lãnh đạo khu vực | 3.277,7 | 3.089,3 | |
| Rổ Điều 52 ở điểm đó | 17,1% | 18,6% | Trước đây lấy phần đã co trừ hoa hồng đầy đủ |
| "Quỹ thưởng còn trả ở 40% xấu nhất" (02) | 85,8% | **72,0%** | R-08: số cũ tùy tiện |
| Chubb AR mới 8tr FYC/tháng, thưởng HQKD tháng/năm (K2 chưa có) | 30,6 | 33,6 | R-01 |
| Manulife Bạch Kim FYP 120tr, đủ MDRT, thưởng xuất sắc/năm | 192 | 240 | R-02; không đổi số nào đã công bố |
| Mô hình enterprise 1 vùng (Excel parity) | — | **giống hệt** | Excel không cần cập nhật |

Kiểm đột biến: chạy `tests/test_business_remediation.py` trên bản HEAD → 2 FAIL (Chubb), 9 ERROR (thiếu tham số/trường mới), tức test bắt được lỗi cũ.
