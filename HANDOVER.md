# HANDOVER.md — Điểm Bàn giao & Single Source of Truth (Trạng thái Hiện hành)

**Cập nhật lần cuối** 2026-11-29 (tối) — bản khách hàng + đo lượt đọc đang chạy · trước đó 2026-11-28 DEC-23 hoàn thành gói trả bài · DEC-18 sửa AIA · 2026-11-27 (đêm) Giai đoạn 2 + 3

## Trạng thái hiện hành

**2026-11-29 (tối) — ĐANG CHẠY: bản `7a6817b` (TJ duyệt đổi đường dẫn, deploy, push).** Không đổi engine, công thức, số liệu hay kết luận so với `dea1c92`.
- Đóng gói cho khách hàng (C19, Codex C19→C19d = GO WITH DISCLOSED LIMITATIONS cho `cebdfbd`): nhãn phân loại hiển thị tiếng Việt (bảng nhãn chung Python/JS, `tests/test_label_display.py`), bỏ mã vai trò nội bộ khỏi chữ khách hàng đọc, bảng thẻ trên điện thoại, một ngăn bên phải mỗi lúc (PDF hoặc tài liệu). Giới hạn đã công bố: «Song Hành» còn trong trang lưu trữ có nhãn; ca biên ký tự U+11B60 khác nhau giữa Python/Node.
- Tên trang «Phân tích và đề xuất Chính sách thu nhập đại lý» (`vi.json` page_title); đầu trang canh giữa, chấm nhấp nháy. Đường dẫn công khai đã đổi; đường dẫn cũ là trang tự chuyển (giữ `?r=` và `#mục`). Địa chỉ phục vụ chỉ ghi trong hồ sơ triển khai ngoài repo (DEC-35), không ghi vào repo công khai.
- Đo lượt đọc (GA4) `web/report/track.js`: mã đo để trống trong repo, chỉ điền lúc triển khai (`deploy_static.py --ga4 … --ga4-host …`); chỉ chạy trên https đúng host, không chạy khi trình duyệt tự động. Đo: thời gian từng phần và từng khối nội dung, mạch kể chuyện (đúng thứ tự / nhảy cóc / quay lại / đọc hết), thuật ngữ, phần chi tiết, biểu đồ, thử bối cảnh, PDF, tài liệu, chép, điều hướng, độ cuộn. Chỉ gửi mã ngắn, không gửi chữ người xem gõ. Link theo kênh `?r=mã` cùng bộ mã với portfolio (+ instagram, threads), `?r=khNN` = link gửi riêng từng khách hàng, `?r=kênh.bài` = theo bài đăng. Lượt xem của chủ trang loại bằng `?toi_la_chu_trang=1`. Test: `tests/test_report_tracking.py`.
- Báo cáo số liệu: Sheet theo dõi GA4 chung với portfolio, tab «BC · …» (Nhận định, Theo khách, Phần được xem, Khối nội dung, Mạch kể chuyện, Chỗ săm soi, Cách khám phá, Danh bạ mã) do Apps Script tự cập nhật 7–8h; bản lưu mã nằm ở repo portfolio-source W17 `tools/bao_cao_doc.gs`. Danh bạ mã khách hàng chỉ nằm trong Sheet.
- Kiểm: 245 test, quét public PASS; kiểm thật trên đường dẫn mới: mọi link 200, 0 lỗi JS, không tràn ngang 390px, `?r=` ghi đúng nguồn/kênh.
- Việc tiếp: theo dõi Sheet sau khi gửi khách hàng; backlog 07 §4b (diễn đạt cũ); nút 👍/👎 cuối mỗi phần (chờ TJ quyết).

**2026-11-29 — BẢN NỘP BƯỚC 1: `90d7c7e` = GO WITH DISCLOSED LIMITATIONS (Codex C18h, AUDIT_PASS).** Chuỗi kiểm toán: db2502b NO-GO → f22afc1 → 990ebdf → 4621fbb → 915448c → 66fd3b3 → cdedc0c (NO-GO) → 90d7c7e GO WDL. Sáu nhóm giới hạn công bố: cơ sở so sánh; Chubb RD (cả vùng = nhánh trực tiếp, đủ điều kiện); dòng tiền theo lịch giả định; doanh số/chất lượng/VNB/Actual ROI UNKNOWN, pháp lý CONDITIONAL; quyền nguồn; giao diện chỉ kiểm Chromium. TJ duyệt push + deploy (DEC-37). Báo cáo kiểm toán lưu ngoài repo.

**2026-11-29 — Sửa sau kiểm toán Codex C18 (db2502b = NO-GO):** F02 RD Chubb trả tháng kế tiếp → khoản tháng 12/quý 4 sang năm 2 (engine `paid_next_year`); F01 EHC/3MAA (Chubb) và 1mAA (AIA PAF) đếm đại lý có doanh số; phạm vi «nhánh trực tiếp» RD chưa xác lập → công bố khoảng chênh tính bằng engine (Package A 07 mục 0); F03 Cost/FYP không phải mẫu số ROI; F05/F06/F08 câu nguồn theo memo; F07 bảng trích tự cuộn trên điện thoại. Chỉ đổi độ lớn số Chubb (CONS 65,5% → 64,7%), không lật thứ hạng/kết luận. Test hồi quy `tests/test_c18_audit_fixes.py`. Chờ Codex kiểm lại.

**2026-11-29 — C18 (DEC-36, đã duyệt): bản nộp ứng viên.** Ba mục tiêu chuẩn hóa từ một nguồn (`vi.json` obj_sales / obj_quality / obj_roi): Tăng trưởng doanh số · Nâng cao chất lượng kinh doanh · Hiệu quả đầu tư (ROI); Hero mới; khung 3 mục tiêu (đòn bẩy → mô phỏng → đo thật → kết quả thật; ROI tách Cost/FYP · Actual ROI chưa xác định · kế hoạch đo). Trang cuộn liền 5 phần (Trả lời · Các hãng & bài học · Đề xuất · ROI hôm nay · Đo ROI thật) + Tra cứu (6 trang mô hình đời trước gắn nhãn Lưu trữ). Học từ đối thủ, góc nhìn người bán/doanh nghiệp, bẫy hành vi, khuyến nghị theo bối cảnh, 3 hướng chính sách dời về mạch chính (trích nguyên văn Package A). Chống lệch: `tests/test_objective_alignment.py`. Kiểm: 228 test, quét public PASS, probe C18 4/4 (ngoài repo). Chưa push/deploy; chờ kiểm toán độc lập Codex.

**2026-11-29 — Sự cố chuyển nơi phục vụ (C18 RCA):** chép riêng file HTML sang nơi khác làm gãy 2 link PDF Manulife (link tương đối DEC-22). Từ nay chuyển/chép trang phải qua `scripts/deploy_static.py` (chép kèm tài sản, kiểm 0 link gãy, `--verify-base` gọi thật mọi link) — có test tái lập `tests/test_deploy_static.py`. Gốc rễ kiến trúc còn mở: 2 PDF chưa lên R2 (thiếu `CF_W24_TOKEN` trên máy này).

**2026-11-29 — C17 (DEC-34): sửa 5 điểm sau review designer + UI/UX** — một tên cho mỗi phần; 6 thẻ ngay sau đề bài (điện thoại: thẻ đầu ở ~1.370px, trước ~4.500px); Thí điểm trích Package A 06; Cơ chế & chi phí theo nhân quả, bỏ bảng điểm trùng ở phần Đề xuất; vùng chạm ≥ 44px, thanh ✕ một dòng. “chị Nhi” → “khách hàng” trên sản phẩm giao. Bộ kiểm `qa-claude/c17/probe_c17.py` + hồi quy C16 đạt 4/4 tổ hợp; 60/60; 211 test. Public Demo vẫn còn tên khách (chưa dựng lại, chờ TJ). Chưa có kiểm toán độc lập; chưa bàn giao khách.

**2026-11-29 — C16 (DEC-33): bố cục 6 thẻ kiểu Portfolio W17** trên bản chính thức duy nhất (Báo cáo). Trang đầu = câu hỏi & câu trả lời + 6 thẻ; mỗi thẻ mở màn hình riêng có nút ✕. Bộ kiểm chốt trước `qa-claude/c16/probe_c16.py` (ngoài repo) đạt 4/4 tổ hợp; hồi quy 60/60, 36 tổ hợp, 0 lỗi JS. Chưa có kiểm toán độc lập; chưa bàn giao khách.

**2026-11-29 — C15 (DEC-32): MỘT bản chính thức = Báo cáo.** Link: `https://teoteo1081.github.io/W24_Life-Insurance-Strategy-Lab/` (chuyển vào `outputs/public/W24_Bao_Cao.html`). C14 đã push ở `67a871d` (DEC-31); C15 mở sẵn nội dung chính, 5 thẻ chương, bỏ ghi lịch sử khi cuộn. Codex C14 bị dừng do máy thiếu RAM — chưa có kết luận kiểm toán độc lập cho C14/C15. Chưa bàn giao khách.

**2026-11-29 — Candidate C14 (DEC-30) — CHƯA commit/push/deploy/gửi khách; bàn giao tính sau.** Bộ tiêu chí nghiệm thu cuối DEC-30 (P1 chỉ khi vi phạm đề bài nguyên văn, toàn vẹn số liệu, guardrail, lộ dữ liệu hoặc tác vụ cốt lõi; kết luận PASS / PASS WITH DISCLOSED LIMITATIONS / FAIL); bộ giao khách = Package A + bản Báo cáo + bản Strategy Lab. Cơ chế lịch sử mới dùng chung 2 bản (`NAV`, `navGo`, `navSnap` trong template): mỗi mục lịch sử lưu {tab, y}; Back/Forward/bấm lại mục đang mở/ngăn kéo đều khôi phục đúng tab + vị trí. Số liệu, Package A, Public Demo không đổi.

**2026-11-29 — Candidate C13 (DEC-29, chỉ điều hướng bản final) — CHƯA commit/push/deploy/gửi khách.** Nút điều hướng luôn tạo mục lịch sử (kể cả khi URL đã là mục đó) nên Back luôn về đúng chỗ đọc; mục lục đánh dấu lại đúng mục sau Back; bản B không để thanh dính che tiêu đề sau “Đóng tài liệu”. One-pager nội bộ (`outputs/interview/`) KHÔNG thuộc bộ giao khách — câu chữ còn lại chuyển Product Backlog. Public Demo, Package A, số liệu không đổi so với C12.

**2026-11-29 — Candidate C12 (DEC-28, chỉ bản final) — CHƯA commit/push/deploy/gửi khách.** Sửa: mục tiêu ② và từ điển Rubric không ghép ROI với chỉ số chi phí; mô tả “Tiết kiệm tối đa” đúng theo từng tầng (kiểm K2 50–95); one-pager nội bộ bỏ “ROI ở đây là chi phí/FYP” và “khi chất lượng xấu”. iPhone: nút “Đọc theo mạch đề bài” ghi lịch sử, Back về đúng vị trí đọc; Back đóng ngăn kéo Package A; nút thu gọn ở cuối “Chi tiết mô hình” và các bảng dài; bản B có nút đóng tài liệu ở cuối. Public Demo giữ nguyên C11 (không dựng lại). Số công bố không đổi.

**2026-11-29 — Candidate C11 (Final Hotfix + Public Demo, DEC-27) — CHƯA commit/push/deploy/gửi khách, chờ Codex kiểm chứng và TJ nghiệm thu.**

- Hotfix: phạm vi sàn so sánh theo `tierFloor()` (đại lý/quản lý = AIA + Chubb Life; lãnh đạo vùng = 3 hãng); bỏ mọi cách gọi chỉ số chi phí là ROI (Hướng dẫn, nhãn trụ rubric khi hiển thị, ghi chú, bảng Hai góc nhìn) và R1 ghi phần loại trừ; nút Trình bày đồng bộ sau Esc; tooltip Vùng I–IV một mục; tooltip biểu đồ không còn nhãn cũ; Package A 02 bỏ “chi phí cao khi chất lượng xấu”.
- Public Demo: `py -3 scripts/build_demo.py` → `outputs/demo/W24_Demo_A_Bao_Cao.html`, `W24_Demo_B_Strategy_Lab.html` — HTML tính sẵn từ bản nội bộ (36 tổ hợp, 4 vùng × 2 cơ sở…), không engine / thư viện quy tắc / Package A / link PDF / Zalo; build dừng nếu còn dấu vết. Kiểm kê: `LongCycleelease\RELEASE_INVENTORY_C11.md`.
- Internal MVP (`outputs/interactive/*`) giữ đầy đủ công cụ. Số công bố không đổi so với C10. `run_checks.py` PASS.

**2026-11-28 — Candidate C10 (TJ duyệt C10): 6 finding Codex C9 + trải nghiệm người dùng lần đầu + vệ sinh phát hành — CHƯA commit/push/deploy, chờ Codex kiểm toán và TJ nghiệm thu.**

- Sửa ngữ nghĩa (LC3-01, C9-01): mọi câu so sánh ghi phạm vi mẫu đã mô hình hóa; `earned_pct_fyp` thống nhất tên **“Tổng chi thu nhập kênh đại lý (% FYP)”**, ghi rõ chưa gồm chi phí phân phối khác — cả hai bản HTML, Phụ lục, Package A.
- UX (AGY review độc lập + prototype trong `LongCyclegy-c10`, Claude tích hợp có chọn lọc): hướng dẫn 4 bước + ý nghĩa từng lựa chọn (lấy từ dữ liệu) + dòng “Đang dùng” + nhãn “Đổi theo …/Giả định cố định” + làm nổi bật phần vừa đổi; nút Về mặc định (đặt lại cả bộ chọn) và Chế độ trình bày ngay tại khu vực mô phỏng; bộ chọn không cắt ngang trên iPhone; thẻ KPI gọn, tên chỉ tiêu chuyên nghiệp.
- Từ điển một nguồn (`knowledge/sources/glossary.json`, 114 mục, có tên gọi khác): tooltip tại chỗ ở mọi trang (rê/Tab/chạm, đóng khi chạm ra ngoài/Esc), gồm tên đầy đủ · nghĩa · cách dùng trong mô hình · nguồn; nhãn bằng chứng trên huy hiệu cũng giải thích được.
- `vi.json`: build dừng nếu có số gõ tay hoặc `{{bind:…}}` không tồn tại; điều hướng đúng khi đổi thứ tự mục; bảng dài gập giống nhau dù vào từ Phụ lục.
- Phát hành: `check_public_build.py` bắt buộc đủ 2 bản, chặn comment còn sót, mọi đường dẫn ổ đĩa, mọi link Zalo, `SRC-REQ`; bản public bỏ dòng registry nội bộ. Kiểm kê: `LongCycleelease\RELEASE_INVENTORY_C10.md`.
- Số công bố không đổi so với C9 (0 khác biệt số; rubric 3,69 / 3,22 / 3,74 / 3,77). `run_checks.py` 208 test PASS.

**2026-11-28 — Giao diện "Báo cáo" (DEC-26) + sửa 4 finding giao khách + Sàn K2 + làm sạch bản phát hành — CHƯA commit/push/deploy, chờ Codex kiểm toán cuối và TJ nghiệm thu.**

- Hai bản web, CÙNG engine/renderer/dữ liệu: `outputs/interactive/W24_Strategy_Lab.html` (Concept B, giữ nguyên) và `outputs/interactive/W24_Bao_Cao.html` (phương án C: một trang báo cáo + ngăn kéo tài liệu + trang Phụ lục, phong cách W17). Dựng: `py -3 scripts/build_html.py [--public] [--report]`.
- Lớp Editable Content: `web/content/vi.json` (tên mục, thứ tự, ẩn/hiện — mục bắt buộc không ẩn được; ② Mục tiêu / ③ Cách làm dùng chung cho HTML và Package A 01). Số liệu chỉ qua `{{bind:…}}`; đề bài chỉ đọc từ `ANCHOR_SPEC.md` (build dừng nếu lệch). Editor W17 và EN/ZH/ES: sau nghiệm thu MVP tiếng Việt.
- Bản phát hành (`outputs/public/`): `scripts/release_sanitize.py` bỏ thật comment HTML/CSS/JS, nhãn phiên bản nội bộ; `check_public_build.py` chặn dấu vết quy trình nội bộ, link Zalo, đường dẫn cục bộ. Link Zalo chỉ gắn ở bản xem trước cục bộ ngoài repo (chờ TJ duyệt danh sách công khai).
- Đã sửa: Package A 01 có đủ ① ② ③; câu Chubb Life không còn diễn giải K2 thành chất lượng; "hãng trả cao nhất" / "không thấp nhất thị trường" có giới hạn phạm vi; biểu đồ Tổng quan mô hình 1 vùng giữ thứ tự cố định; nút Đóng Package A không bị thanh dính che; thanh chọn không nhảy về đầu; Sàn K2 hiện 60% (lỗi hiển thị, engine dùng đúng %); nhãn DEC-19 trong Từ điển ghi rõ là tên lịch sử.
- Kiểm: `run_checks.py` ALL PASSED (204 test). Hợp đồng test đổi: trần độ dài 01 từ 1600 lên 1800 từ (DEC-26). Số công bố: `client_numbers.json` 0 khác biệt số; `two_lens.json`, `snapshot.json` chỉ đổi chữ.

**2026-11-28 — Client Assignment Completion Sprint (DEC-23) — CHƯA commit/push, chờ Codex nghiệm thu cuối và TJ cho phép commit.**

- Gói trả bài chị Nhi (Package A): `outputs/client/` — tóm tắt điều hành, so sánh đối thủ, khả thi Việt Nam, 3 phương án chiến lược + khuyến nghị theo bối cảnh, tài chính và hòa vốn, thí điểm, giới hạn. Sinh bằng `py -3 scripts/build_client_package.py`.
- Sửa engine có nguồn + test: `qa/business-remediation-2026-11-28.md`. Tổng chi/FYP đã công bố không đổi; tỷ trọng tiền trả năm đầu và phân bổ khi trần kích hoạt đổi; quỹ thưởng còn trả ở hoa hồng 40% sửa 85,8% → 72,0%.
- Không xếp hạng: rubric DEC-19 và M1–M4 V3 = DRAFT — RESEARCH USE ONLY (V3 đóng băng ngoài repo, backlog giữ nguyên findings).
- Kiểm: `run_checks.py` ALL PASSED (192 test, candidate C6 sau Long Cycle 3/3 vòng sửa; Codex C5 = AUDIT_FAIL, các finding LC3 đã sửa ở C6 nhưng CHƯA được kiểm toán độc lập lại); `check_public_build.py` PASS. Snapshot ghi phiên bản `1ca9445-dirty` (chưa commit).
- Việc của TJ: (1) phạm vi gửi tài liệu (DR-01, quyền PDF); (2) cho phép commit; (3) chọn bối cảnh doanh nghiệp đích; (4) ngân sách/hạn mức lỗ/ngưỡng dừng nếu chạy thí điểm.

**2026-11-28 — 9 PDF + công cụ + chữ tách từ PDF lên GitHub (DEC-22, TJ chọn repo công khai).**

**MÁY KHÁC LÀM TIẾP:** `git pull` rồi `py -3 scripts/setup_machine.py` (cài thư viện → tạo lại 135 ảnh trang y hệt từ 9 PDF → chạy kiểm tra). Thấy "Máy đã sẵn sàng" là làm tiếp được.

- Chữ tách theo trang (`qa/source-reading/work/text/`) và kết quả so 2 lượt đọc (`qa/source-reading/diff/`) có trên GitHub; ảnh trang (232 MB) không lưu, sinh lại bằng lệnh trên.
- R2: CHƯA tải được 0046M01/0047M01 — khóa S3 trong `kho.env` bị từ chối với bucket `tj-w24-evidence`, `CF_API_TOKEN` không có quyền R2; token `CF_W24_TOKEN` không có trên máy này. Trên máy có `CF_W24_TOKEN`: `py -3 infra/evidence-worker/deploy_evidence.py`; hoặc có khóa S3 cho bucket đó: `py -3 infra/evidence-worker/upload_missing_s3.py`. Web vẫn mở được 2 file này (link thẳng file trong repo).
- Đọc lại PDF: `py -3 -X utf8 qa/source-reading/extract_pages.py` (ra `qa/source-reading/work/`, không commit). Cả 9 văn bản có link mở trang gốc trên web.

**2026-11-28 — ĐÃ PUSH (TJ: "push").** `origin/main` = `f393c81` (16 commit: DEC-17 → DEC-21). GitHub Pages build `f393c81`: built; trang https://teoteo1081.github.io/W24_Life-Insurance-Strategy-Lab/outputs/interactive/W24_Strategy_Lab.html trùng khít file của commit, có tab 4 "Hai góc nhìn"; PDF 2 trang trả HTTP 200. Quét trang live: không secret, không đường dẫn máy (2 cảnh báo chỉ vì web dùng bản đầy đủ, không phải bản `--public`).

**2026-11-28 — Sửa 3 lỗi AIA cho khớp PDF gốc (DEC-18) + gộp phần kiểm tra đọc nguồn.** (đã push cùng đợt trên)

Danh sách việc (TJ đọc mục này là đủ):
- [x] Xem lại ảnh trang gốc: [AIAVAD 2604-069 : 3] hệ số FY; [AIAVAD 2601-035 : 4] phí tháng; [AIAVAD 2601-035 : 5] phí quý.
- [x] Sửa `model/compensation/compensation_engine.py` (3 chỗ, mỗi ngưỡng ghi trang nguồn) + công thức Excel trong `scripts/build_workbook.py`.
- [x] Test: 4 ca golden cũ tính theo bậc sai → tính tay lại; thêm test khóa đủ bậc FY và điểm gãy phí PAF+ (5 ca hỏng trên code cũ, đạt trên code mới).
- [x] Dựng lại mọi đầu ra (01–03, tóm tắt điều hành, khuyến nghị, HTML đầy đủ + công khai, PDF 2 trang, Excel v1 tính lại bằng Excel: 24/24 golden, 12/12 khớp Python).
- [x] Khoanh vùng nhân quả (xem bảng dưới). Sửa 2 câu chữ: bảng AIA trong `outputs/working/strategic-recommendations-and-schemes.md`; câu "Song Hành không thấp nhất ở K2 75–90%".
- [x] Gộp phần kiểm tra đọc nguồn từ nhánh `claude/fresh-approach` vào `qa/source-reading/` (158 quy tắc đọc 2 lượt độc lập, kiểm dấu biên, đối chiếu lớp chữ PDF; báo cáo `qa/source-reading/READING_AUDIT.md`). Bỏ kế hoạch memo + Excel thứ hai (tránh sản phẩm song song lệch anchor).
- [x] **Sửa rubric 5 trụ cột (DEC-19, TJ đồng ý 2026-11-28):** cổng Điều 52 + trần 75% xét trước; Doanh số / Chất lượng / Chi phí 30% mỗi vế + Đơn giản 10%; Vận hành & Pháp lý chỉ tham khảo. Điểm mới: Đề xuất **3,77** · Manulife 3,74 · AIA 3,69 · Chubb 3,22 (cũ 3,96 / 3,37 / 3,13 / 3,05). Đề xuất **sát nút**, không vượt trội: mạnh ở chất lượng và độ đơn giản; **yếu nhất ở động lực bán thêm** (trợ cấp cố định làm thu nhập tăng chậm khi bán thêm); chi phí cao hơn Manulife và AIA.
- [ ] Chờ TJ: có cải thiện động lực bán thêm của Đề xuất (bậc thưởng lũy tiến) không — sẽ phải kiểm lại trần 75%.
- [x] **Trang 4 · Hai góc nhìn (DEC-20):** `scripts/build_two_lens.py` → `outputs/interview/04_Hai_Goc_Nhin_Nguoi_Ban_Va_Doanh_Nghiep.md` + tab 4 trên HTML (bản công khai tự bỏ cột Manulife). Đại lý năng suất thấp ~3 tr/tháng (dưới lương tối thiểu, cả 4 phương án); đại lý ở giữa 6,3–8,3 tr (dưới bình quân lao động 9,2 tr); thuế 0 ở cả 2 cách hiểu. Thuế và lương là `SOURCE_CLAIM` (chưa mở được văn bản gốc / trang Cục Thống kê).
- [ ] Chờ TJ: đối chiếu toàn văn Điều 7 Luật 109/2025 và NĐ 141/2026 (khi mở được nguồn chính thức) để bỏ nhãn `SOURCE_CLAIM` phần thuế.
- [x] **9 PDF như nhau (DEC-21, TJ 2026-11-28):** bỏ đánh dấu mật của Manulife ở mọi bước dựng; bản công khai giờ có đủ Manulife (0 dòng bị lọc); registry đồng mức với AIA/Chubb.
- [x] Link mở trang gốc cho 0046M01, 0047M01: trỏ thẳng file trong repo (DEC-22), không cần R2.
- [ ] CHƯA sửa (chờ TJ): Chubb thiếu phí phát triển SM, phí RD II.7/II.8, quy đổi FYC đại lý <3 tháng; AIA các mục "thiếu trong code" mức thấp (xem `fresh/sources/READING_AUDIT.md`).
- [ ] Push: chưa. `main` local tách nhánh với `origin/main`; phát hành chỉ qua `public-release` khi TJ yêu cầu.

Khoanh vùng nhân quả — sửa ở đâu → đổi gì:

| Lỗi | Chạm tới | Số đổi | Số KHÔNG đổi (vì sao) |
|---|---|---|---|
| Hệ số FY 2026/2027 | Thưởng quý/ngoại hạng/năm của đại lý AIA → chi phí AIA ở mọi K2 có FY nằm giữa các bậc | AIA chi trả giảm khi K2 85→65%: 14,2% → **12,7%**; chi phí/phí duy trì K2 65%: 77,0% → **78,4%**; chi phí/FYP K2 65%: 50,1% → 51,0%; điểm hành vi AIA 2,82 → 2,75; điểm tổng AIA 3,15 → **3,13**; mô hình 1 vùng: AIA K2 72% 62,25% → 63,18% (2026), 61,79% → 63,18% (2027); AIA 2027 K2 82% 72,98% → 73,44% | Mọi số ở K2 85% (FY 85% → 120% ở cả bảng cũ và bảng đúng); Chubb, Manulife, Đề xuất 2026 (3,96), điểm hòa vốn, trần 75% |
| Phí PAF+ tháng/quý | Thu nhập lãnh đạo AIA khi % đạt chỉ tiêu nằm ở 50–54%, 90–99%, 110–129% | Không số công bố nào đổi (các kịch bản đang dùng không rơi vào khoảng lệch); Excel sheet 09 đổi công thức | — |
| Song Hành (hệ quả gián tiếp) | Câu "không tầng nào thấp nhất ở K2 75–90%" | Kiểm lại: câu này **đã sai một phần ngay trên code cũ** (lãnh đạo K2 75–79%, đại lý FYC 15tr K2 80–88%). Viết lại: đúng ở K2 82% (điểm hiệu chỉnh); thấp hơn tối đa ~2% ở vài điểm 75–90% | Tham số Song Hành giữ nguyên |


**2026-11-27 — ĐÃ PHÁT HÀNH bản Public lần 2 (TJ yêu cầu "commit và push").**
- Local `main`: `90a6195` (thay đổi dưới đây) + `cb59670` (golden.json chỉ đổi thứ tự khóa). KHÔNG push `main`.
- `public-release` `0687e34` = `fa6aef7` + 1 commit chỉ thay `outputs/interactive/W24_Strategy_Lab.html` bằng bản `--public` dựng từ `cb59670`; scanner PASS trước khi push; `git push origin public-release:main` → `origin/main` = `0687e34`.
- Sửa thêm trước khi phát hành: nút phương án/K2 chỉ hiện ở trang thật sự dùng chúng (đã thử từng trang; trước đó Học từ đối thủ, Bằng chứng không phản ứng, Tự chỉnh thông số chỉ dùng K2).

**2026-11-27 — Sửa UI theo góp ý TJ (`web/template.html`), đã build lại cả 2 bản.**
- Thanh bên: kéo mép phải để đổi độ rộng (180–440px, nhấp đúp về 232px, phím ←/→), nút ghim kiểu W02 (bỏ ghim = tự ẩn, rê mép trái để mở); lưu `localStorage` `w24.side`. Chỉ áp dụng màn hình >980px.
- Nội dung bám trái, tối đa 1560px (trước đây căn giữa 1240px → thừa trắng hai bên).
- Trang 1–3 và Phụ lục không dùng K2/phương án (số cố định K2 85%) → ẩn bộ chọn phương án + thanh K2 ở các trang đó, tránh hiện "K2 82%" cạnh bảng K2 85%.
- Nhóm "Tham khảo (bản trước)" → "Phân tích sâu · chỉnh K2 & phương án"; "Chấm điểm (bản trước)" → "Chấm điểm 5 phương án".
- Trang 1 trên điện thoại (≤760px): bảng 4 mốc + ma trận quyền lợi thành thẻ xếp dọc, mỗi ô có nhãn công ty; nút "Xem 6 dòng quyền lợi" thay mũi tên ▸.
- Lỗi "7 tài liệu": bảng Bằng chứng lọc `sources` có `url` → 2 văn bản mật 0046M01/0047M01 (không có url theo DEC-14) bị rơi, tiêu đề ghi cứng "7 tài liệu, 116 trang". Nay đếm từ `DATA.pdfs` (bản đầy đủ: 9 tài liệu/135 trang; bản public: 7 + ghi chú lược 2 văn bản mật); 2 văn bản này hiện "—" ở cột quy tắc vì thư viện 112 quy tắc chỉ trích từ 7 văn bản đầu (116 trang) — chưa trích quy tắc từ 0046M01/0047M01. Nhãn "9 PDF" ở tab/nút/thẻ cũng đếm động. Trang Bằng chứng vẽ lại khi Supabase nạp xong.
- `outputs/interview/W24_Executive_Recommendation_Step1.md`: cơ sở bằng chứng ghi 9 văn bản/135 trang, nói rõ nội dung bản khuyến nghị phân tích trên 7 văn bản đầu; bỏ "chưa có Đại lý/Quản lý cấp trung Manulife" khỏi giới hạn và khỏi yêu cầu bổ sung. Không đưa số liệu hay mã văn bản mật vào file (repo PUBLIC).
- TJ duyệt (2026-11-27): **bản khuyến nghị đầy đủ có số liệu Manulife Đại lý/UM+** lưu NGOÀI repo (thư mục làm việc riêng của TJ, không phải Git), chỉ gửi trực tiếp chị Nhi. Các phần thêm đánh dấu "[BẢN ĐẦY ĐỦ]", trích trang 0046M01/0047M01.
- **Phát hiện cần TJ quyết (chưa sửa):** trên mô hình Giai đoạn 2, khi tính đủ 3 tầng Manulife thì đề xuất KHÔNG còn rẻ nhất ở K2 tốt, chỉ rẻ nhất khi K2 xấu (số cụ thể chỉ ghi trong bản đầy đủ ngoài repo). Tiêu đề trang web bản đầy đủ "trả ngang thị trường, chi phí thấp hơn" và trang 1 bản khuyến nghị công khai đang mâu thuẫn với bảng ở trang 2 web.
- TJ giao tự quyết (bài đánh giá freelance, không hỏi lại chị Nhi). Đã làm: tiêu đề web → "chi phí co giãn theo chất lượng"; khung "giả định thay cho ngân sách/chỉ tiêu/quy mô" ở đầu web + 2 bản khuyến nghị; bản public có dòng báo trang 2 không có Manulife; trang Chấm điểm 5 phương án có đoạn giải thích khác trang 2 và ẩn khi bật Chế độ trình bày; +21 quy tắc MNL-AG-001..014 / MNL-MG-001..007 (0046M01/0047M01) → catalog 133 dòng (bản public tự lọc còn 112).
- Quyết định: CHƯA mở rộng Excel cho Manulife Đại lý/UM+ và Chính sách Lai — ghi giới hạn trong 2 bản khuyến nghị. Python engine + test là nguồn tính cho phần này.
- Sửa thêm: bảng "Chấm điểm 5 phương án" phình 2.456px (ô điểm `white-space:nowrap` + ghi chú định tính dài) → chỉ thấy cột AIA; nay cho xuống dòng, vừa khung.
- Kiểm: `run_checks.py` ALL PASSED; `check_public_build.py` PASS (79 dòng restricted lọc); Chrome 1584px + khung 390px (không cuộn ngang).

**2026-11-27 (khuya) — ĐÃ PHÁT HÀNH bản Public (TJ duyệt).**
- `git push origin public-release:main` → `origin/main` = `fa6aef7`: 1 commit trên `1e36986`, chỉ thay `outputs/interactive/W24_Strategy_Lab.html` bằng bản `--public`.
- GitHub Pages build `fa6aef7`: built. Link `https://teoteo1081.github.io/W24_Life-Insurance-Strategy-Lab/outputs/interactive/W24_Strategy_Lab.html` trả HTTP 200, trùng blob `fa6aef7`; scanner trên bản live PASS; Chrome dựng trang, tự kiểm 60/60.
- Repo giữ PUBLIC (TJ quyết). Local `main` giờ TÁCH nhánh với `origin/main` — KHÔNG push / force-push `main`; lần phát hành sau lặp lại quy trình nhánh `public-release` từ `origin/main`.

**2026-11-27 (khuya) — Bản build công khai an toàn (DEC-14) — CHƯA push, chờ TJ duyệt danh sách file.**
- Lệnh: `python scripts/build_html.py --public` sinh `outputs/public/W24_Strategy_Lab.html`; bản đầy đủ `outputs/interactive/W24_Strategy_Lab.html` giữ nguyên để gửi trực tiếp.
- Bản public lọc **79 dòng restricted** (không phải 54: GĐ2 thêm 24 dòng Manulife, từ điển thêm 1), bỏ mọi phần tử dữ liệu nhúng có nhắc 0046M01/0047M01 (role MNL-R06/R07, 2 PDF trong mục lục), bỏ `meta.confidential_files` và điểm Manulife. Từ điển lấy từ dòng public đã làm sạch.
- Lỗi có sẵn được phát hiện khi quét và đã sửa: `sync_to_supabase.py` nhận diện văn bản mật theo mã gốc (trước đây cần hậu tố `_2026`, nên ghi chú "biểu phí 0047M01" của thuật ngữ UM+ nằm ở dòng PUBLIC — nếu đã sync thật thì anon đọc được). Mọi trường chữ của dòng public giờ được làm sạch.
- `scripts/check_public_build.py`: quét dấu vết văn bản mật, secret (sb_secret_, JWT service_role, SUPABASE_SERVICE_KEY), đường dẫn cục bộ, `%PDF-`, email, dòng không public, file lạ trong thư mục phát hành → PASS. `tests/test_public_build.py` (5 test, gồm 5 kiểu rò rỉ gài vào đều bị bắt).
- **Rủi ro chính:** repo GitHub đang **PUBLIC** (không phải Private) và Pages phục vụ từ `main`. Local `main` có 11+ commit chứa số liệu mật → **tuyệt đối không push `main`**. Phát hành bằng nhánh `public-release`, tách từ `origin/main`, có 1 commit duy nhất thay file HTML công khai.

**2026-11-27 (khuya) — Đóng 1 P1 + 2 P2 của Codex trên `9dea455` — commit LOCAL, không push.**
- P1 (V3 đạt đúng quota 20,25tr từng vượt trần: 76,2%):
  - Trợ cấp Full-time nay = 3tr × hệ số vùng (V2 2,48tr · V3 2,03tr) — **thay đổi thiết kế, cần TJ xác nhận**.
  - Kiểm trần thêm "mọi ĐL đạt đúng quota vùng" cho V1/V2/V3 (69,4 / 70,3 / 71,4%) và lưới quét 195 điểm gãy (3 vùng × năng suất quanh quota, các bậc thưởng, nhất quán, MDRT × K2 80/85/95%): 0 điểm vượt.
  - Điểm cao nhất 73,1% (V3, 123,75tr FYP/ĐL) → khoảng dư chỉ 1,9 điểm %. Test quét dày FYP 5–600tr bước 2,5 (K2 80–95) xác nhận không vượt.
- P2 đơn vị đếm: một quy tắc cho cả 4 phương án (1 khoản = 1 mục chi trả có công thức riêng; các đời gián tiếp cùng công thức gộp 1 như [AIAVAD 2601-034 : 4]; phần giữ lại của cùng khoản không tính riêng). Lai = 5 khoản → điểm Lai **3,91** (AIA 3,15 · Chubb 3,05 · Manulife 3,37). Trụ cột Vận hành & Pháp lý vẫn là JUDGEMENT.
- P2 phân vùng: thêm vào `ProposalParams` 3 tham số `agent_q_consistency_min_fyc` (4) / `agent_mdrt_fyc_threshold` (400) / `agent_onboarding_min_fyc` (8). Mặc định giữ hành vi cũ, nên Song Hành và parity 240 ca không đổi. Chính sách Lai giãn cả 3 ngưỡng theo vùng (V3: 2,7 / 270 / 5,4).
- Test: `tests/test_hybrid_scheme.py` 18 test, đột biến 3/3 bị bắt.
- agy (audit `9dea455`, Desktop & offline PASS): sửa 3 điểm mobile — `scroll-margin-top:165px` + nút 📖 trừ chiều cao thanh dính khi cuộn; `code` tự xuống dòng (tab 2/3 hết tràn ngang); ô `#rq` rộng như ô tìm từ điển.

**2026-11-27 (khuya) — Sửa theo tự kiểm toán `41bec2d` (AGY tự kiểm, KHÔNG phải kiểm toán độc lập) — commit LOCAL, không push.**
- Trần 75% giờ kiểm ở kịch bản XẤU NHẤT: Mốc 4 chuẩn (26,7tr/ĐL) thấp hơn quota 30tr nên trợ cấp Full-time không bật. Kết quả Lai: chuẩn 59,9% · mọi ĐL đạt quota 69,4% · V2/V3 năng suất ngang V1 71,2% → vẫn ĐẠT, nhưng chỉ dư 3,8 điểm %.
- Rubric: đếm khoản phí Lai cùng quy tắc tuyến quản lý (7 khoản, trước đây tự đếm 5); An toàn tài chính chấm theo kịch bản xấu nhất → điểm Lai **3,80** (trước 4,01). AIA 3,15 · Chubb 3,05 · Manulife 3,37 không đổi. Ghi rõ thiên lệch: bậc đệm K2 và trần đội phẳng được thêm sau khi đo bằng rubric.
- Thêm bẫy hành vi cho Lai: vách đá K2 80→79% của đại lý Full-time (−23,6%), vách đá quota 30→29,9tr. 03 thêm rủi ro lách vùng kèm 3 lựa chọn kiểm soát (TJ chọn); đổi "Chống" thành "Giảm (chưa xóa)" bẫy đội phẳng.
- Snapshot và HTML dựng lại sau commit code, nên `model_version` trỏ đúng SHA, không còn `-dirty`.

**2026-11-27 (đêm) — Giai đoạn 2 + 3 trên baseline `90e7d10` (Codex PASS) — commit LOCAL, KHÔNG push (DEC-14); chờ agy kiểm trực quan, Codex kiểm toán.**
- Giai đoạn 2 — `scripts/build_phase2.py` (engine đã kiểm toán KHÔNG sửa) sinh:
  - `02_Phan_Tich_MAPA_TradeOff_Va_ROI.md` (rubric 99,1): khu vực Mốc 4 dùng chung (45 ĐL, 1,2 tỷ FYP/tháng). Tổng chi / FYP ở K2 85%: AIA 58,4% · Chubb 88,1% · Manulife 50,8% · Lai 59,9%. Chi trả giảm khi K2 sập 85→65%: 14,2 / 21,3 / 6,7 / 26,7%. Có 18 bẫy hành vi (tự bán vs quản lý, đội phẳng, vách đá K2 80→79, định phí, cổng tuyển mới; MBA Pro Vàng = HYPOTHESIS). Negative Proof quét 9/9 PDF cho 0050M01 và Chubb 260005V/006V/009V. "ROI" = chi phí/FYP, KHÔNG phải ROI thực tế.
  - Rubric 5 trụ cột (25/25/20/15/15; 3 trụ cột đầu tính bằng công thức công khai, "Vận hành & Pháp lý" là đánh giá): AIA 3,15 · Chubb 3,05 · Manulife 3,37 · Lai 4,01 (tự chấm, chưa kiểm toán độc lập).
  - `03_De_Xuat_Chinh_Sach_Lai_VN2026.md` (rubric 97,3, `PROPOSAL`): `model/compensation/hybrid_scheme.py`. Gồm 2 đường ray Full-time (trợ cấp 3tr khi đạt quota vùng, ≥2 HĐ, K2 ≥80%) / Part-time (thưởng 70%, thuần biến phí). Phần trả chậm nhận đủ khi K2 ≥80%, 50% khi 75–<80%, 0 khi dưới 75%; bậc đệm này được thêm sau khi bản đầu đo ra vách đá −37,5%. Override đội phẳng vượt 60tr FYC chỉ hưởng 50%. Trần 75% FYP: ĐẠT. Hệ số vùng V1 100% · V2 82,5% · V3 67,5%, giữ nguyên CC và K2. Khác biệt Bắc–Trung–Nam = HYPOTHESIS.
- Giai đoạn 3:
  - `web/template.html` được kế thừa, không viết lại. Thêm 3 tab đầu: (1) Soi tiền & Quyền lợi — bảng 4 mốc, bấm để bung ma trận 6 dòng có trích dẫn; (2) MAPA, Trade-off & ROI; (3) Chính sách Lai & Vùng — bộ chọn Vùng 1/2/3 và cơ sở năng suất. 9 trang cũ chuyển xuống nhóm "Tham khảo (bản trước)". Deep link `#t1/#t2/#t3`.
  - Đã sửa 3 lỗi UX agy báo: glossify lại sau khi lọc tab Bằng chứng; bỏ chữ "K2 " lặp trên thanh dính mobile; `.tag` nowrap, ô tìm rộng hơn, nút 📖 trên mobile cuộn tới `#p-glossary`.
  - Từ điển: 70 thuật ngữ (+6 thuộc nhóm "Đề xuất W24").
  - Supabase contract v2: thêm 4 bảng `roi_analysis` (48 dòng), `rubric_scores` (20), `behavior_traps` (18), `hybrid_regional` (30), RLS phủ đủ 8 bảng. Không có `.env` nên sync chạy `--dry-run` → snapshot.
  - Dòng restricted: 54 dòng của GĐ1 + 22 dòng Manulife của GĐ2. Phải lọc bỏ hết trước khi bất kỳ bản nào được Public.
- Kiểm: run_checks PASS; pytest 110 passed; `tests/test_hybrid_scheme.py` (14 test) — 8/8 đột biến bị bắt. Chrome headless đã render đủ 3 tab. Khổ 390px vẫn bị tràn ngang ở ảnh headless (hiện tượng đã ghi nhận từ trước).
- TJ cần quyết: (1) hệ số vùng và danh sách tỉnh từng vùng; (2) mức trợ cấp Full-time 3tr và quota; (3) có dùng điểm Lai 4,01 làm kết luận trước khi Codex kiểm toán độc lập hay không.

**2026-11-27 (tối) — Đóng 2 P2 của Codex trên `2543e02` (commit local, không push).**
- P2 #1: thêm `TestAiaStarRecruitBoundaries` — ranh giới người mới 3 sao (≥1 mọi quý) và 4–5 sao (≥1 Q1, ≥2 từ Q2) [AIAVAD 2601-034 : 4-5]. Thử đột biến: đổi 3 sao thành ≥2 → 3 test đỏ; bỏ yêu cầu 2 người từ Q2 → 2 test đỏ.
- P2 #2: `calc_manulife_agent_12m` không còn cộng M-Star năm vào `cash_paid_y1` (trả tháng 2 năm sau [0046M01_2026 : 8]); thêm `paid_next_years`. Test tái lập ca M-Star năm 20tr; đột biến bị bắt. Không đổi số nào đang trình bày (snapshot khác 0 dòng ngoài mốc thời gian).
- run_checks PASS; pytest 96 passed. Excel không bị ảnh hưởng (sheet 15 dùng thưởng, không dùng tiền thực trả) — chưa chạy lại COM.

**2026-11-27 (tối) — Kiến trúc tách lớp Supabase (khung, chưa nối project thật, chưa commit).**
- Data contract `supabase/schema.sql`: 4 bảng (`benchmark_results`, `role_benefit_matrix`, `glossary_terms`, `pdf_bookmarks`), RLS chỉ SELECT; dòng dựa trên 0046M01/0047M01 = `restricted`, chỉ user trong allowlist `w24_readers` đọc được (DEC-14). `region` hiện chỉ `ALL` — V1–V3 chưa có tham số (UNKNOWN).
- `scripts/sync_to_supabase.py`: dựng payload từ cùng hàm của báo cáo 00/01 (15 + 84 + 64 + 131 dòng, 54 restricted); `--dry-run` ghi `web/data/snapshot.json`; upsert qua REST (urllib, không thêm gói), `--prune` xóa dòng cũ; khóa đọc từ `.env` (gitignore).
- `web/data-loader.js`: đọc Supabase bằng anon key (meta), merge với snapshot nhúng; offline/không key → snapshot. `build_html.py` từ chối nhúng service key.
- Kiểm: Chrome headless — offline dùng snapshot; mock PostgREST → tooltip K2 cập nhật theo server. `tests/test_supabase_contract.py` (9 test). Hướng dẫn: `supabase/README.md`.

**2026-11-27 (tối) — Từ điển thuật ngữ & tooltip (chưa commit, chờ TJ xem).**
- Nguồn duy nhất `knowledge/sources/glossary.json` (64 thuật ngữ, 6 trường + nhóm/công ty/trích dẫn), sinh bởi `python scripts/build_glossary.py`; trang xuất hiện đầu tiên tự tìm trên text 9 PDF, test `tests/test_glossary.py` kiểm trang trích có chứa thuật ngữ.
- Sửa theo văn bản: PAF = "Quyền Sáng lập khối" (2601-035 tr.3), 3MAA = đại lý đạt EHC ≥1 lần trong 3 tháng (0003V tr.14); BM, VNB, MAPA, ROI không có trong 9 PDF. Tên tiếng Anh không có trong văn bản gắn nhãn "diễn giải".
- HTML: bỏ bảng GLOSSARY gõ tay; tooltip đọc từ `DATA.glossary`, bọc mọi lần xuất hiện (371 chỗ trên 8 trang), dạng "English — Tiếng Việt", hiện khi rê chuột / chạm / Tab; nút 📖 trên header + trang "Phụ lục: Từ điển & 9 PDF" (tìm, lọc công ty/nhóm, mục lục 9 PDF), link `#glossary`. Trích dẫn 0046M01/0047M01 không mở được (không lên kho bằng chứng, DEC-14).
- Kiểm: run_checks PASS; pytest 82 passed; Chrome headless dựng DOM đúng (64 dòng, tự kiểm 60/60).

**2026-11-27 (chiều) — Giai đoạn 1 khóa dữ liệu 9/9 PDF — TJ ĐÃ DUYỆT (DEC-14), commit LOCAL, KHÔNG push; chờ Codex kiểm toán độc lập trước Giai đoạn 2.**
- Nguồn: 9/9 PDF trong `private/sources/` (gitignore) khớp SHA-256 registry; thêm `SRC-POL-MNL-002` (0046M01 Đại Lý, 11 tr.) và `SRC-POL-MNL-003` (0047M01 UM+, 8 tr.), bổ sung lúc 11:47–11:50. `SRC-GAP-002` thu hẹp: còn thiếu biểu hoa hồng theo sản phẩm, 0013M04/2024 (chức danh), 0050M01/2026 (MBA Pro), 0011M04/2024 (Manulife Pro).
- Engine: `calc_manulife_agent_12m` (0046M01 B.III–B.VIII), `calc_manulife_um_12m` (0047M01 A.I–A.V), `manulife_agent_k2_factor`; test `tests/test_manulife_agent_um.py`. 3 P2 Codex đã sửa (MISSING_INPUT 3MAA, `K2_NO_K2_YET` ≠ UNKNOWN, câu 3 sao ≥1 / 4–5 sao ≥2).
- Báo cáo: `00_Role_Mapping_Audit.md` (100/100), `00_Role_And_Benefit_Matrix.md` (4 mốc × 3 hãng × 6 dòng, 100/100), `01_Bang_So_Sanh_Thu_Nhap_Va_Evidence.md` (98,9/100); mục lục 9 PDF `knowledge/sources/pdf-bookmarks.json` (131 mục, PDF không có bookmark gắn sẵn).
- Kết quả 4 mốc (tr/tháng; Mốc 2–4 = phí quản lý thuần, không gồm tự bán): AIA SA 18,1 / SUM 17,6 / SDM 25,7 / PAF 136,3 · Chubb AR 22,5 / UM 54,2 / DM 86,6 / **RD 186,6** (Mốc 4 chính; DM 134,6 phụ; BD ❓) · Manulife Đại Lý 17,8 / UM+ 11,0 / 18,2 / **PSM/SM 105,1** (Mốc 4 chính; UM+ 28,9 phụ).
- Excel: sheet mới `15_Manulife_Agent_UMplus`; Excel COM 12.0: 15 sheet, 940 công thức, 0 lỗi, 24/24 golden, 12/12 parity, `overall_pass=True`; `v1.xlsx` đã thay. `run_checks.py` PASS; `pytest` 78 passed (đã cài pytest theo yêu cầu TJ).
- Lưu ý quyền: 0046M01 (D.3) và 0047M01 (B.4) ghi "thông tin mật, không được tiết lộ". Bảng tỷ lệ trích từ 2 file này nằm trong output; cần TJ quyết trước khi push lên repo PUBLIC.
- Đã quyết (DEC-14): phạm vi 9 PDF; base case Manulife không MBA Pro (độ nhạy ở GĐ2); Mốc 4 chính PAF · RD · PSM/SM; chỉ commit local, không push. Bước tiếp: Codex kiểm toán commit Giai đoạn 1.

**Sản phẩm trình bày cho chị Nhi:** `outputs/interactive/W24_Strategy_Lab.html` (1 file, mở trực tiếp hoặc qua localhost; dựng lại bằng `py -3 scripts/build_html.py`).
- Slicer phương án (Song Hành ⭐ / Cân bằng / Thưởng Theo Chất / Tự chỉnh), thanh K2 50–95%, 9 tab: Tổng quan, Thu nhập theo tầng, Chi phí & ROI, Chấm điểm, Tự chỉnh thông số, So sánh cơ chế, Cách tính, Bằng chứng, Giả định & giới hạn.
- Phương án đề xuất tính trực tiếp bằng `web/engine.js`; `tests/test_web_parity.py` so 240 ca với Python (đạt, lệch < 0,02tr do làm tròn). Trang tự kiểm 60 ca mẫu khi mở.
- Bằng chứng: 9 PDF — 7 trên R2 qua Worker chỉ-đọc `tj-w24-evidence` (DEC-11), 0046M01/0047M01 link tương đối vào repo (DEC-22, chỉ chạy khi trang phục vụ từ repo), link mở đúng trang `#page=N`. Kiểm mẫu độc lập 14/112 quy tắc: 14/14 khớp (`qa/spot-check-14-rules.md`).

**Mô hình (PROPOSAL / MODEL_OUTPUT, không phải ROI thực tế):**
- Thu nhập đại lý 3 năm có tái tục (`scripts/agent_income_multiyear.py`, giả định chung 20%/10%). Phương án Cân bằng cũ trả thấp nhất thị trường ở mọi tầng.
- Song Hành (`scripts/calibrate_song_hanh.py`): Cân bằng + thưởng tái tục 50% + trả chậm nhiều hơn, rồi nâng tối thiểu để không tầng nào thấp nhất thị trường ở K2 82%. Kết quả K2 82%: chi phí 66,6% FYP (AIA 73,4%, Chubb 99,2%). Giới hạn: mức "không thấp nhất" chỉ giữ ở K2 ~75–90%.
- Rubric v2 (14 tiêu chí, tính trực tiếp): ở K2 82% Thưởng Theo Chất dẫn 3/4 góc nhìn (3,57 so với Song Hành 3,45), Chubb dẫn góc "Ưu tiên tuyển dụng". Phép thử tách nguyên nhân: phần dẫn đến từ sàn K2 65% (vách đá); với sàn 60% Song Hành dẫn cả 4. Đã thêm Q3 (sốc thu nhập khi K2 giảm) theo căn cứ có từ trước; không chỉnh thêm.

**TJ cần quyết (sáng 2026-11-27):**
1. Khuyến nghị chính: Song Hành (không vách đá, an toàn cho lực lượng) hay Thưởng Theo Chất (điểm rubric cao hơn nhưng có vách đá 65%)?
2. Push 4 commit local lên GitHub (PUBLIC) — cần TJ xác nhận.
3. Token Cloudflare `CF_W24_TOKEN` hết hạn 2026-12-26.

## Bản vá F-01–F-05 (trước đó cùng ngày)

- **F-01/F-02** — Đồng bộ cách diễn đạt pháp lý thành `CONDITIONAL` / `SOURCE_NOT_VERIFIED`, sửa thông tin chế độ PUBLIC của repo và dẫn chiếu chính sách quyền tài liệu.
- **F-03/F-04** — Kiểm tra đầu vào tùy chọn và thứ tự ngưỡng. Python và workbook áp trần hiệu dụng Direct Override 36% của phương án W24. Validator kiểm SHA-256, PDF thiếu hoặc chưa đăng ký, Source_ID, trạng thái rule và hygiene của file chưa stage. Validator chạy được trên bản xuất thiếu metadata Git.
- **F-05** — Sửa truy vết nguồn, chú thích SAF và phạm vi đối chiếu workbook. Record `AIA-CV-023` ghi rõ engine nhận FY đã tính sẵn và hỗ trợ các chế độ làm tròn. Công thức FY 14 tháng từ phí và chuyển giao chưa được triển khai.
- **`SELF_VERIFIED`** — 35/35 unittest và quality gates đạt. Workbook dựng lại có 14 sheet và 915 công thức. COM 12.0 trả 0 lỗi công thức, 20/20 Golden, 12/12 enterprise parity và 2/2 perturbations. Ca AIA CQL âm M04 khớp ở −54 triệu VND trong cả hai mô hình theo giả định FYC có dấu đã dùng trong Python.
- **Level 2 vẫn `PARTIAL`** — Cần kiểm chứng độc lập bản vá và chạy lại trên Microsoft Excel 16.0. Phạm vi đã xác minh pháp lý và quyết định làm tròn FY giữ trạng thái hiện có. Bản vá lưu cục bộ.

---

## Kết quả kiểm toán snapshot `a308f0f` — Lịch sử (2026-11-26)

- **VERIFIED FACT:** Codex kiểm chứng độc lập snapshot `a308f0f` bằng Microsoft Excel **16.0**, đối chiếu executable Office16 trong phiên tương tác: full recalculation, lưu và đọc lại thành công; **0** lỗi công thức, **20/20** Golden, **12/12** Python/Excel parity, **2/2** perturbations đạt. Workbook dựng lại có **14 sheets / 915 công thức**.
- **Phạm vi equivalence:** cùng tên sheet, 20 Golden values và 12 enterprise scenario outputs so với `v1.xlsx`; không khẳng định tương đương mọi ô hoặc mọi miền đầu vào.
- **VERIFIED FACT:** Đã khôi phục F-01…F-05; các findings vẫn **OPEN**. Codex tái lập các lỗi trọng yếu về optional-input `NaN/Inf`, thresholds đảo thứ tự và validator. Tổng thể Level 2 tại snapshot là **PARTIAL**.
- **COM:** Đăng ký theo người dùng trỏ WPS, cấp máy trỏ Microsoft Excel. Khởi động trực tiếp Office16 và giữ cùng COM instance đã cho phép kiểm chứng Microsoft Excel 16.0. Nguyên nhân chính xác của lỗi `80080005` trước đây vẫn **UNKNOWN**; chưa chứng minh do sandbox. Bằng chứng AGY COM 12.0 trước đây giữ trạng thái `SELF_VERIFIED`, không dùng thay cho lượt Codex 16.0.
- **Bằng chứng:** Báo cáo `Codex_Targeted_Level2_Closure_a308f0f.md`, `codex-ms-excel-results.json`, transcript COM và probes được giữ ngoài repository PUBLIC; không đưa bằng chứng chi tiết vào commit.
- **Tiếp theo:** TJ duyệt riêng việc vá F-01…F-05 bởi AGY, sau đó kiểm chứng độc lập; Level 3 chưa được triển khai. Phê duyệt commit/push tài liệu hiện tại được ghi tại **DEC-10**.

Các mục dưới lưu kết quả bàn giao theo từng giai đoạn trước bản vá.

---

## 1. Trạng thái Trưởng thành & Kiểm chứng Hiện tại (Trung thực — Không Thổi phồng)

- **Audited Baseline (`5cb7a21` — Codex):** **Level 1 (Organized)** với năng lực Level 2 giới hạn trong Python; `Repository Reproducibility = FAIL`, `Architecture Extensibility = FAIL`, `Public Portfolio Readiness = FAIL`.
- **Sau Sprint Hardening (Local Commit — `SELF_VERIFIED`, CHƯA phải `INDEPENDENTLY_VERIFIED`):**
  - **Level 2 Technical Reproducibility (Windows / Python 3.12 + openpyxl + MS Excel 12.0 COM):** Đã triển khai và tự kiểm chứng đầy đủ (`unittest discover`, `NaN/±Inf/UNKNOWN` validation, reproducible workbook build + Excel COM perturbation, automated quality gates, clean-clone verification).
  - **Tổng thể Repository:** **`Level 2 PARTIALLY DEMONSTRATED (SELF_VERIFIED)`** vì: (1) chưa có Codex Independent Audit đợt 3, (2) 7 PDF bên thứ ba trên repo `PUBLIC` tuy đã được Business Owner (TJ) chấp nhận giữ công khai kèm phân loại quyền (`DEC-08` Option C) nhưng vẫn mang trạng thái `RESTRICTED_INTERNAL` / `PERMISSION_UNKNOWN` về mặt quyền tái phân phối bên thứ ba, và (3) chưa kiểm chứng trên hệ điều hành thứ hai (Linux/macOS).
  - **Level 3 (Configurable) & Level 4 (Extensible):** **CHƯA ĐẠT** (xem bản đồ phụ thuộc & lộ trình đề xuất tại `docs/architecture/level3-level4-architecture-advisory.md`).

---

## 2. Kết quả Kiểm thử & Kiểm chứng Mới nhất (`SELF_VERIFIED`)

| Lệnh / Kiểm chứng | Kết quả Thực tế | Bằng chứng / Ghi chú |
|---|---|---|
| `python scripts/run_checks.py` | **PASS** (exit `0`) | 1 lệnh chạy tuần tự: Quality Gates + `unittest discover` + Example Scenario (từ chối PASS nếu 0 test). |
| `scripts/validate_repo.py` | **PASS** (`0` errors) | Kiểm 17 nguồn (`Redistribution_Rights_Status` + 7 PDF SHA-256), 112 rules (0 broken `Rule_ID`, valid enums), 3 lookups (`1,300` PAF+ 0 sai lệch tổng, `113` Chubb, `10` HSBH), 36 roles, 44 rewards, JSON schema, và 0 hygiene/path/secret leaks. |
| `python -m unittest discover -s tests -v` | **`31` test cases PASS** (`0` fail, `0` error) | Gồm `18` Golden `TestCase` methods (`test_compensation_golden.py`, `GT-16` dùng hằng số độc lập), `9` NaN/Inf/Validation/Negative/Lookup Regression methods (`test_validation_and_regression.py`), `4` Quality Gate & Seeded-Defect methods (`test_quality_gates.py`). |
| `scripts/build_workbook.py` + `scripts/verify_workbook_excel.py` | **PASS** (`overall_pass: true`) | Dựng lại 14 sheets (`915` công thức, không ghi đè `v1.xlsx`); Microsoft Excel 12.0 COM recalculation: `0` lỗi, `20/20` Excel Golden PASS, `12/12` Parity PASS; **2 live input perturbations PASS** (`C19: 0.16→0.20` → `60.91%/7.39%`; `C5: Table_80→Example_50` → `1.00`); khớp tên sheet, 20 Golden values và 12 enterprise outputs trong phép đối chiếu với `v1.xlsx`. Bằng chứng: `qa/excel-reproducibility-evidence.json`. |
| Clean Environment `git clone` Test (Windows) | **PASS** *(xem báo cáo Checkpoint)* | Chạy độc lập từ bản clone sạch ngoài repo (0 file scratch/session AI): `run_checks.py` + `build_workbook.py` + `verify_workbook_excel.py` đều PASS. *Cross-OS chưa kiểm thử.* |
| Confidentiality & Document Rights Review | **Lưu ngoài repo PUBLIC** | `0` secrets, `0` protected skill leaks, đã xóa sạch 10 đường dẫn cục bộ. Chi tiết quyền từng PDF lưu tại `%LOCALAPPDATA%\W24\Hardening-Private\W24_Confidentiality_And_Rights_Review_5cb7a21.md`. |

---

## 3. Khôi phục & Làm rõ Ranh giới Nghiệp vụ / Pháp lý / ROI

- **Modeled Thresholds ≠ Actual ROI:** Toàn bộ kết quả trong Gói A (`outputs/interview/W24_Executive_Recommendation_Step1.md`) và Gói B là **Modeled Payout / Modeled Distribution Cost / Modeled Break-Even Gross Margin** trên kịch bản 1 Vùng `12 tỷ FYP` (`OpEx 15–25%` giả định), **KHÔNG phải ROI thực tế hay tăng trưởng đã chứng minh** (`VNB Margin`, `OpEx` thực & cohort mix là `UNKNOWN`).
- **Pháp lý (`CONDITIONAL / SOURCE_NOT_VERIFIED`):** Đã cập nhật metadata Cổng TTĐT Chính phủ cho `TT 67/2023`, `NĐ 97/2026` (`31/03/2026`), `TT 96/2026` (`02/07/2026`) và Văn bản hợp nhất `44/2026/VBHN-TT-BTC` (`29/09/2026` — `SRC-LAW-005`). Không suy diễn ngày hiệu lực từng điều khoản từ metadata văn bản; giữ cổng pháp lý `CONDITIONAL` chờ Pháp chế rà soát toàn văn (`DEC-03`).

---

## 4. Trạng thái Git & Quyết định Mở Cần TJ (`docs/decisions/decision-register.md`)

- **Repository GitHub:** `https://github.com/teoteo1081/W24_Life-Insurance-Strategy-Lab` (`PUBLIC` theo `DEC-07` & `DEC-08` Option C).
- **Nhánh & Sync:** Nhánh `main` đã đồng bộ lên `origin/main` theo phê duyệt tường minh của TJ (`DEC-09` Option B: giữ nguyên nội dung kỹ thuật `eda2564`, chỉ bổ sung commit ghi nhận `DEC-08`/`DEC-09` và push công khai ngay; 5 điểm tự kiểm toán nhỏ `[F-01..F-05]` được chủ động giữ để gom xử lý sau Codex Independent Audit Đợt 3).
- **6 Quyết định Mở Còn lại (`DEC-01..06`):**
  - **`DEC-03` (P0 trước ban hành):** Đối chiếu toàn văn Văn bản hợp nhất `44/2026/VBHN-TT-BTC` & `NĐ 97/2026` với Pháp chế/Kế toán.
  - **`DEC-01` & `DEC-02`:** Phân xử 2 xung đột nguồn gốc (`ERR-DOC-01` Chubb `W1`, `ERR-DOC-02` AIA làm tròn).
  - **`DEC-04`, `DEC-05`, `DEC-06`:** Thu thập tài liệu thiếu (Manulife FA/UM, AIA Exchange/HH, Chubb `260005V`/BD), chốt trọng số/biến thể, và nạp VNB/OpEx nội bộ cho Bước 2.
- **3 Quyết định Đã Đóng:** `DEC-07` (`CLOSED — OPTION D`), `DEC-08` (`CLOSED — OPTION C: PUBLIC WITH DISCLOSURE`), `DEC-09` (`CLOSED — OPTION B: PUSH NOW`).

---

## 5. Hành động Tiếp theo (Sau khi Đồng bộ `origin/main`)

1. Mời Independent Auditor (**Codex**) kiểm toán **Đợt 3** trên nhánh `main` đã đồng bộ (`origin/main`) để xác nhận độc lập các năng lực Level 2.
2. Sau báo cáo Codex Đợt 3, gom xử lý 1 lần các phát hiện mới (nếu có) cùng 5 điểm tự kiểm toán đã ghi nhận (`[F-01..F-05]`).
3. Chỉ sau khi TJ duyệt: triển khai **Level 3 Vertical Slice** theo `docs/architecture/level3-level4-architecture-advisory.md`.
