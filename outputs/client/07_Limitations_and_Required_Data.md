# 07 — Giới hạn và dữ liệu cần bổ sung

> **Package A — tài liệu trả bài.** 9 văn bản nguồn là tài liệu công khai (theo xác nhận của chủ dự án); gói này không kèm PDF nguồn, chỉ dẫn chiếu `[Mã văn bản : trang]` — quyền tái phân phối toàn văn chưa được xác nhận đầy đủ. Số liệu là mô phỏng (`MODEL_OUTPUT`) hoặc đề xuất (`PROPOSAL`), **chưa được kiểm chứng trên thị trường**. ROI thực tế = `UNKNOWN`.

## Giới hạn đã công khai

0. **Phạm vi hưởng của Giám đốc vùng (RD) Chubb chưa xác lập:** văn bản xét EHC/3MAA và FYP theo «nhánh trực tiếp» của RD, phân biệt với toàn nhánh [CHH0DCEB260003V : 4, 6-9, 13-14]. Mô hình coi cả 45 đại lý của khu vực thuộc nhánh trực tiếp và đếm EHC/3MAA bằng số đại lý có doanh số (đại diện trong kịch bản lặp đều, không phải cận áp dụng chung). Độ nhạy (kịch bản High, phí RD được hưởng): mô hình 97,2 triệu/tháng; chỉ đổi số người đạt EHC/3MAA xuống 5, giữ FYP/FYC toàn vùng → 61,9; nếu nhánh trực tiếp thật nhỏ hơn khu vực thì FYP/FYC, FYP đào tạo có trọng số theo cấp báo cáo và cổng duy trì của nhánh đều đổi — phí RD khi đó = `UNKNOWN` cho tới khi có sơ đồ báo cáo. Đây là độ nhạy, không phải số đã xác lập; các số Chubb tầng lãnh đạo và tổng chi phụ thuộc giả định này. Trong kịch bản lặp đều, số đại lý có doanh số được dùng làm đại diện cho EHC/3MAA; tăng trưởng RD giả định FYP đi ngang. Cần sơ đồ báo cáo thật của doanh nghiệp để chốt.
1. **Không xếp hạng** các phương án: phạm vi khoản giữa các hãng chưa tương đương; điểm theo thang chấm thiết kế là `DRAFT — RESEARCH USE ONLY`, tự chấm, chênh lệch nhỏ hơn biên độ nhạy.
2. **Khoản bị loại khỏi so sánh (EXCLUDED):** Chubb phí phát triển SM (CHB-46) và phí RD II.7/II.8 (CHB-61/62); Manulife phí phát triển nhóm mới UM+ (A.IV), thưởng đại lý mới B.I/B.II; AIA gói Exchange/Pro (không có văn bản). Thu nhập quản lý/lãnh đạo các hãng này chỉ gồm phần đã mô phỏng khi đủ điều kiện.
3. **Thời điểm trả:** đã tách cho AIA đại lý [AIAVAD 2604-069 : 12], Chubb quản lý [CHH0DCEB260008V : 7], Manulife thưởng xuất sắc [0046M01_2026 : 5]; Chubb RD chuyển khoản tháng kế tiếp [CHH0DCEB260003V : 14] và AIA PAF+ chốt sổ cuối tháng, chi ngày 08–10 tháng sau [AIAVAD 2601-035 : 5, 14] → với năm giả định tháng 1–12, khoản tháng 12, quý 4 (và phí thâm niên PAF+) trả năm sau; Manulife PSM+/UM+ phí hợp tác dài hạn trả chậm 30/30/40% đã tách [0048M01_2026 : 4-5]. Ngày chi các khoản tháng/quý còn lại của AIA CQL, Manulife PSM+/UM+ chưa đối soát lịch bảng lương → theo tiền được hưởng (`UNKNOWN` về thời điểm). Không có số dư năm trước mang sang. Dòng tiền 3 và 6 tháng đầu = `UNKNOWN`.
4. **Hoa hồng 30% FYP** là giả định chuẩn hóa: trong 9 văn bản chỉ Chubb có biểu hoa hồng theo sản phẩm [CHH0DCEB260007V : 13-19]; AIA/Manulife dẫn sang văn bản khác. Mức 40% (bảo vệ thuần) là kịch bản stress, không đại diện danh mục Chubb.
4b. **Excel và mô hình 1 vùng 12 tỷ** (trang «Phân tích sâu» của HTML) **chưa tách** tiền được hưởng với tiền trả trong năm: vẫn tính thưởng quý 4/thưởng năm AIA, phí quý 4 Chubb AL và toàn bộ phí Chubb RD vào tiền mặt năm 1. Số tổng chi không đổi.
5. **Kịch bản Base/Conservative** là giả định tổng hợp; mốc ~15tr FYP/đại lý hoạt động là phép chia thô, không phải benchmark; tỷ lệ hoạt động thị trường `UNKNOWN`.
6. **Pháp lý** `CONDITIONAL`: toàn văn Điều 51–52 TT 67/2023 (hợp nhất 44/2026) chưa đối chiếu; kiểm Điều 52 trong mô phỏng không phải ý kiến pháp lý.
7. **Mâu thuẫn văn bản chưa giải:** Chubb W1 80% hay 50%; cách làm tròn FY của AIA.
8. Thu nhập đại lý quan sát được, chi phí tự chi, bảo hiểm xã hội = `UNKNOWN`.
9. Khung đánh giá M1–M4 V3: `DRAFT — RESEARCH USE ONLY — NOT APPROVED FOR AUTOMATED PILOT OR DEPLOYMENT DECISIONS`; chỉ dùng làm checklist.

## Dữ liệu cần bổ sung

| Dữ liệu | Dùng để | Nguồn |
|---|---|---|
| VNB / biên đóng góp theo sản phẩm, expense overrun | ROI thật, hòa vốn kinh tế | Actuarial |
| Chi phí phân phối ngoài thu nhập đại lý | Chi phí phân phối / FYP | Finance |
| Năng suất, tỷ lệ hoạt động, case size theo văn phòng/vùng (P10–P90) | Thay kịch bản tổng hợp | Sales Ops |
| Persistency P13/P25 theo phí và theo HĐ | Cổng K2, chất lượng | Actuarial |
| Bảng lương thực trả theo tháng | Dòng tiền đại lý mới, tháng thấp nhất | Payroll |
| Chi phí tuyển, đào tạo, cấp chứng chỉ / đại lý | Kinh tế tuyển dụng | HR / Agency |
| Chính sách hiện hành (BAU) của doanh nghiệp đích | Phản thực tế ROI | TJ / khách hàng |
| Biểu hoa hồng theo sản phẩm của AIA và Manulife, gói AIA Exchange/Pro, văn bản Chubb 260005V/006V/009V, Manulife 0050M01 | Đóng khoản bị loại | Issuer |
| Ý kiến Pháp chế | Cổng pháp lý | Legal |
