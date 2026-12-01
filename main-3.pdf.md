# Đại học Quốc gia thành phố Hồ Chí Minh Trường Đại học Bách Khoa

# Khoa Khoa học và Kỹ thuật Máy tính

# KHO DỮ LIỆU VÀ HỆ HỖ TRỢ QUYẾT ĐỊNH (CO4031)

### BÁO CÁO BÀI TẬP LỚN: Nhóm 06 - Lớp L02

***“Kho dữ liệu và hệ hỗ trợ quyết định phân tích điểm nghẽn giao hàng trễ”***

### GVHD: Đỗ Thanh Thái

### STT Họ và tên MSSV Lớp Khoa

1 Hoàng Quỳnh Phương 2312737 L02 Khoa KH&KT MT 2 Vũ Minh Sang 2312944 L02 Khoa KH&KT MT 3 Nguyễn Tấn Dũng 2310561 L02 Khoa KH&KT MT

**Link mã nguồn:** GitHub Repository **Link slide:** Presentation Slides

**TP. HỒ CHÍ MINH, THÁNG 11/2026**

-- page 1 --

**Trường Đại Học Bách Khoa Tp.Hồ Chí Minh**

## Danh sách thành viên & Phân công

|STT|Họ và tên|Nhiệm vụ|% Hoàn thành|
|---|---|---|---|
|1|Hoàng Quỳnh Phương|ETL + DSS|100%|
|2|Vũ Minh Sang|Hiện thực frontend|100%|
|3|Nguyễn Tấn Dũng|Hiện thực backend|100%|

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang i

-- page 2 --

# Mục lục

1 Tổng quan	1
1.1 Bối cảnh và lý do chọn đề tài	1
1.2 Mục tiêu	1
1.3 Phạm vi	1
1.4 Cấu trúc báo cáo	2
2 Phân tích yêu cầu nghiệp vụ và cơ sở lý thuyết	3
2.1 Phát biểu bài toán	3
2.2 Đối tượng sử dụng và nhu cầu ra quyết định	3
2.3 Cơ sở lý thuyết	4
3 Dữ liệu nguồn và sơ đồ ánh xạ	5
3.1 Bộ dữ liệu Olist Brazilian E-Commerce	5
3.2 Vấn đề chất lượng dữ liệu và quy tắc làm sạch	5
4 Thiết kế kho dữ liệu và quy trình ETL	7
4.1 Quy trình thiết kế	7
4.2 Star schema	7
4.2.1 Bảng sự kiện Fact_Delivery_SLA	9
4.2.2 Các bảng chiều	10
4.2.3 Các quyết định thiết kế đáng chú ý	10
4.3 Thiết kế quy trình ETL	11
5 Thiết kế hệ hỗ trợ quyết định và giao diện	12
5.1 Tổng quan hệ hỗ trợ quyết định..	12
5.2 Khối ưu tiên tuyến (Route Priority)	12
5.3 Khối phân bổ tỷ trọng giai đoạn (Attribution)	13
5.4 Khối mức rút ngắn khả thi (Feasible cut)	14
5.5 Khối hiệu chỉnh ngày cam kết (Promise policy)	14
5.6 Khối phiếu người bán (Seller scorecard)	15
5.6.1 Mẫu nhỏ và Decision Brief	15

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang ii

-- page 3 --

5.6.2 Liên hệ với đánh giá của khách................ .. .. .. 16
5.6.3 Thiết kế giao diện............................. 16
### 6 Hiện thực hệ thống 17

6.1 Kiến trúc và công nghệ sử dụng.................. .. .. ... 17
6.2 Hiện thực quy trình ETL............................. 17
6.3 Cơ sở dữ liệu và API................. .. .. .. .. .. .. .. 17
6.4 Hiện thực giao diện người dùng. .. .............. .. .. .. ... 18
6.4.1 Giao diện đăng nhập........................... 18
6.4.2 BI Dashboard (Giám sát tổng quan)................... 19
6.4.3 OLAP Explorer (Truy vấn đa chiều)................... 20
6.4.4 Hiện thực giao diện: DSS Action Center................. 21
### 7 Đánh giá, hạn chế và hướng phát triển 26

7.1 Đánh giá kết quả................................. 26
7.2 Hạn chế...................................... 27
7.3 Hướng phát triển................................. 27
### Tài liệu tham khảo 28

### A Mã DDL của các bảng đích 29

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang iii

-- page 4 --

# Danh mục hình

4.1 Star schema của hệ thống: bảng fact Fact_Delivery_SLA và bốn bảng chiều.	8
6.1 Giao diện trang đăng nhập của dự án.	19
6.2 Giao diện phân hệ BI Dashboard giám sát tổng quan SLA.	19
6.3 Giao diện OLAP Explorer hỗ trợ truy vấn đa chiều và sinh mã SQL tự động	21
6.4 Tab DSS Action Center: bộ lọc năm, thanh điều hướng sáu khối và hai cửa sổ phụ.	22
6.5 Khối Tuyến ưu tiên: danh sách tuyến, khoảng tin cậy và nhãn mẫu nhỏ	22
6.6 Giai đoạn nghẽn và Mức rút ngắn của tuyến SP→RJ.	23
6.7 Phân tích hỗ trợ: Ngày cam kết	24
6.8 Phân tích hỗ trợ: Người bán.	24
6.9 Decision Brief gồm năm nhóm hành động tách biệt	25
6.10 Cửa sổ “Đã ghi nhận” và nội dung bảng dss_action_log trong PostgreSQL.	25

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang iv

-- page 5 --

|Trường|Đại Học|Bách|Khoa|Tp.Hồ Chí|Minh|
|---|---|---|---|---|---|
|Khoa|Khoa học|và Kỹ|thuật|Máy tính||

## Danh mục bảng

2.1 Ba giai đoạn của vòng đời hoàn tất đơn hàng.	3
3.1 Quy mô các bảng nguồn.	5
3.2 Vấn đề chất lượng dữ liệu và quy tắc làm sạch	6
4.1 Từ điển dữ liệu bảng fact	9
4.2 Từ điển dữ liệu các bảng chiều	10
5.1 Các khối DSS và ánh xạ vào giai đoạn ra quyết định (Turban).	12
5.2 Độ nhạy theo ngưỡng; lõi ổn định gồm 6 tuyến tại (2,5; 2,0).	13
5.3 Năm tuyến đầu theo số đơn tránh được (đpt: điểm phần trăm; CI bootstrap 300
lần). Tổng 10 tuyến đầu: 2 878	14
5.4 Các thành phần giao diện DSS và API tương ứng.	16
6.1 Phiên bản phần mềm trong môi trường chạy	17
6.2 Các endpoint của backend.	18
6.3 So sánh hai mức hạt dữ liệu của BI/OLAP và DSS.	20
6.4 Các endpoint /api/dss/* và khối giao diện sử dụng.	21
7.1 Khoảng tin cậy bootstrap của chênh lệch giữa DSS và các mốc so sánh.	26

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang v

-- page 6 --

# 1. Tổng quan

## 1.1 Bối cảnh và lý do chọn đề tài

Thương mại điện tử tại Brazil tăng trưởng mạnh, kéo theo áp lực lớn lên chuỗi hoàn tất đơn hàng: từ khi khách đặt hàng, người bán đóng gói, đơn vị vận chuyển giao hàng cho đến khi khách nhận được hàng. Chỉ cần một khâu chậm, đơn hàng có thể giao trễ so với ngày cam kết; đơn trễ thường đi kèm trải nghiệm kém và các đánh giá thấp (mục 5.6.2). Tuy nhiên, dữ liệu giao nhận thường nằm rải rác trong nhiều bảng giao dịch (đơn hàng, sản phẩm, thanh toán, đánh giá, vị trí địa lý), khiến người quản lý khó trả lời câu hỏi cốt lõi: *“Đơn* *hàng trễ là do ai, ở khâu nào, ở tuyến đường nào?”*. Đây là bài toán phù hợp để xây dựng **Kho** **dữ liệu** làm nền tảng cho một **Hệ hỗ trợ quyết định**.

## 1.2 Mục tiêu

Mục tiêu chung của đề tài là xây dựng một kho dữ liệu đa chiều và một hệ hỗ trợ quyết định (DSS) *kê đơn hành động* cho bài toán giao hàng trễ: xác định tuyến, người bán và chính sách cam kết nào đáng ưu tiên xử lý, kèm ước lượng mức cải thiện và độ tin cậy tương ứng. Hệ thống phân bổ (attribution) tỷ trọng của từng giai đoạn trong các đơn trễ; đây là nhãn phân bổ mô tả, không phải kết luận nhân quả. Cụ thể:

1. Phân tích yêu cầu nghiệp vụ và xác định bài toán (Chương 2).
2. Khảo sát, ánh xạ dữ liệu nguồn Olist và xác định quy tắc làm sạch (Chương 3).
3. Thiết kế kho dữ liệu dạng star schema và quy trình ETL (Chương 4).
4. Thiết kế các khối DSS và giao diện (Chương 5).
5. Hiện thực hệ thống (Chương 6); đánh giá và nêu hạn chế (Chương 7).
## 1.3 Phạm vi

Đề tài dùng bộ dữ liệu Olist (Kaggle, 2016–2018) và tập trung vào quy trình hoàn tất đơn hàng, từ lúc đặt hàng, duyệt thanh toán, người bán giao cho đơn vị vận chuyển đến khi khách nhận hàng. Phạm vi phân tích là các đơn đã giao (96 478 trên tổng 99 441 đơn); 2 963 đơn chưa giao nằm ngoài phạm vi. Hệ thống gồm kho dữ liệu PostgreSQL, quy trình ETL, backend Flask và giao diện web. Học máy dự báo được loại khỏi phạm vi có chủ đích; hệ thống dùng luật và mô phỏng.

Kho dữ liệu và Hệ hỗ trợ Quyết định (CO4031), nhóm 06, HK261, Niên khóa 2026--2027 Trang 1

-- page 7 --

## 1.4 Cấu trúc báo cáo

- Chương 2: Phân tích yêu cầu nghiệp vụ.
- Chương 3: Trình bày dữ liệu nguồn và quy tắc làm sạch.
- Chương 4: Trình bày thiết kế kho dữ liệu và ETL.
- Chương 5: Trình bày các khối DSS.
- Chương 6: Trình bày hiện thực hệ thống.
- Chương 7: Đánh giá và nêu hạn chế.

-- page 8 --

# 2. Phân tích yêu cầu nghiệp vụ và cơ sở lý thuyết

## 2.1 Phát biểu bài toán

Một sàn TMĐT kết nối hàng nghìn người bán với khách hàng trên toàn Brazil. Mỗi đơn hàng đi qua ba giai đoạn độc lập, mỗi giai đoạn do một bên chịu trách nhiệm chính:

**Chỉ số trong Fact**

|Giai đoạn|Khoảng thời gian (từ nguồn)|Bên phụ trách|
|---|---|---|
|Duyệt thanh toán||Hệ thống thanh toán / sàn|
|Người bán||Người bán (Seller)|
|đóng gói|− order_approved_at||
|Vận||Đơn vị vận chuyển|
|chuyển|−|(Carrier)|

order_approved_at *−* approval_time_days order_purchase_timestamp order_delivered_carrier_date seller_prep_time_days

order_delivered_customer_date carrier_transit_time_days

order_delivered_carrier_date

**Bảng 2.1:** Ba giai đoạn của vòng đời hoàn tất đơn hàng.

**Bài toán:** Bóc tách vòng đời đơn hàng thành ba giai đoạn trên, so sánh với ngày giao dự kiến (order_estimated_delivery_date). Một đơn được coi là *trễ* khi delay_days *>* 0 (giao sau ngày dự kiến). Hệ thống cần trả lời bốn quyết định: (i) tuyến nào cần ưu tiên xử lý, (ii) giai đoạn nào chiếm tỷ trọng lớn trong đơn trễ của tuyến đó, (iii) rút ngắn bao nhiêu ngày thì ước tính tránh được bao nhiêu đơn trễ, và (iv) chính sách ngày cam kết có đang phù hợp hay không. Tỷ lệ trễ chung là *L* = 8*,*1556% trên đơn-tuyến đã giao.

## 2.2 Đối tượng sử dụng và nhu cầu ra quyết định

Hệ thống phục vụ bốn nhóm người dùng, mỗi nhóm gắn với một quyết định cụ thể:

**– Quản lý vận hành logistics:** chọn danh sách tuyến ưu tiên theo tuần (khối Route Priority, Feasible cut). **– Bộ phận hỗ trợ người bán (seller success):** xác định người bán cần can thiệp (Seller scorecard). **– Chủ chính sách cam kết giao hàng:** xem xét ngày cam kết theo tuyến và nhóm khối lượng (Promise policy). **– Quản lý đơn vị vận chuyển:** theo dõi tuyến có tỷ trọng giai đoạn vận chuyển cao.

-- page 9 --

## 2.3 Cơ sở lý thuyết

**Kho dữ liệu (Data Warehouse):** Theo Inmon [1], kho dữ liệu là tập dữ liệu hướng chủ đề, tích hợp, có yếu tố thời gian và không bị sửa đổi, dùng để hỗ trợ ra quyết định. Kimball [2] tiếp cận theo mô hình đa chiều: dữ liệu được tổ chức thành bảng sự kiện (fact) chứa các độ đo và các bảng chiều (dimension) mô tả ngữ cảnh. Khi các bảng chiều nối trực tiếp vào bảng fact thì gọi là star schema. Đề tài áp dụng cách tiếp cận này ở Chương 4.

**OLAP:** OLAP là kỹ thuật phân tích đa chiều trên kho dữ liệu. Các thao tác chính gồm *slice* và *dice* (lọc theo một hoặc nhiều chiều), *drill-down* và *roll-up* (đi xuống hoặc lên theo phân cấp của chiều, ví dụ ngày *→* tháng *→* quý *→* năm) và *pivot* (xoay trục để đổi cách nhìn). Các thao tác này được hiện thực trong OLAP Explorer (mục 6.4.3).

**Hệ hỗ trợ quyết định (DSS):** Theo Turban [3], DSS là hệ thống thông tin tương tác giúp người ra quyết định dùng dữ liệu và mô hình để giải quyết bài toán chưa có cấu trúc rõ ràng. Một DSS có ba thành phần: quản lý dữ liệu, quản lý mô hình và giao diện người dùng. Quá trình ra quyết định gồm bốn giai đoạn: Intelligence (nhận diện vấn đề), Design (xây dựng phương án), Choice (chọn phương án) và Implementation (triển khai) [4]. Bảng 5.1 ánh xạ từng khối DSS của đề tài vào các giai đoạn này.

**Vai trò của kho dữ liệu trong DSS:** Kho dữ liệu đóng vai trò thành phần quản lý dữ liệu của DSS: cung cấp dữ liệu đã làm sạch, thống nhất và có cấu trúc đa chiều cho các khối mô hình. Trong đề tài, kho PostgreSQL là nguồn dữ liệu cho các khối ưu tiên tuyến, phân bổ tỷ trọng giai đoạn, mức rút ngắn khả thi, hiệu chỉnh ngày cam kết và phiếu người bán (Chương 5).

-- page 10 --

# 3. Dữ liệu nguồn và sơ đồ ánh xạ

## 3.1 Bộ dữ liệu Olist Brazilian E-Commerce

Nhóm sử dụng bộ dữ liệu công khai *Brazilian E-Commerce Public Dataset by Olist* trên Kaggle [5]. Đây là dữ liệu thực (đã ẩn danh) về các đơn hàng đặt trên nhiều sàn tại Brazil trong giai đoạn từ năm 2016 đến năm 2018, gồm 9 tệp CSV: khách hàng, đơn hàng, chi tiết đơn hàng, thanh toán, đánh giá, sản phẩm, người bán, vị trí địa lý và bảng dịch tên danh mục sang tiếng Anh. Dữ liệu đáp ứng yêu cầu (b) và (c) của quy định bài tập lớn: nguồn mở trên Kaggle, quy mô đủ lớn và có ý nghĩa thực tế.

|Bảng nguồn|Số dòng|Vai trò|
|---|---|---|
|orders|99441|Giao dịch đơn hàng|
|order_items|112650|Giao dịch chi tiết item|
|order_payments|103886|Giao dịch thanh toán|
|order_reviews|99224|Giao dịch đánh giá|
|customers|99441|Tham chiếu khách hàng|
|sellers|3095|Tham chiếu người bán|
|products product_category_name_translation|32951|Tham chiếu sản phẩm 71 Bảng dịch danh mục|
|geolocation|1000163|Toạ độ theo mã bưu chính|

**Bảng 3.1:** Quy mô các bảng nguồn.

## 3.2 Vấn đề chất lượng dữ liệu và quy tắc làm sạch

Từ việc khảo sát cấu trúc, nhóm xác định các vấn đề sau cần xử lý trong ETL. Việc nạp được thực hiện trong một giao dịch duy nhất: xóa dữ liệu cũ (TRUNCATE ... CASCADE), nạp từng bảng bằng COPY, rồi commit một lần; có lỗi thì rollback toàn bộ. Tọa độ của mỗi zip là trung bình mọi dòng geolocation, không có bộ lọc theo biên giới Brazil. Các đơn-tuyến có giai đoạn âm bị loại khi nạp dữ liệu vào DSS, không bị xóa khỏi kho. Phân bố của 1,43% dòng bị loại đã được kiểm tra theo tuyến cho ba tuyến gắn cờ đầu (SP*→*RJ: 92; SP*→*BA: 28; SP*→*ES: 16 đơn-tuyến), chưa kiểm tra theo người bán (Chương 7).

-- page 11 --

**Trường Đại Học** **Bách Khoa Tp.Hồ Chí Minh** **Khoa Khoa học** **và Kỹ thuật Máy tính**

Vấn đề Mã địa điểm mất số 0 đầu Trùng toạ độ theo zip

Tên thành phố không nhất quán Zip không có trong geolocation

Đơn chưa giao

Khoảng thời gian âm

Biểu hiện Zip prefix đọc thành số nên mất số 0 đầu geolocation có nhiều dòng cho cùng một zip_code_prefix Khác biệt dấu, hoa/thường

162 địa điểm không có toạ độ

2 963 đơn (chưa giao, huỷ…) có mốc order_delivered_* rỗng Mốc sau sớm hơn mốc trước: 1 390/96 981 đơn-tuyến (1,4333%); prep *<* 0: 1 361, transit *<* 0: 29 Một đơn có nhiều dòng order_payments

Một đơn có nhiều bản ghi review product_category_name rỗng hoặc không có trong bảng dịch Giá trị rỗng

Quy tắc xử lý Chuẩn hoá chuỗi 5 ký tự (zfill(5))

Gộp theo zip: lấy trung bình lat/lng, lấy city phổ biến nhất

Chuẩn hoá: bỏ dấu, chuyển chữ thường, cắt khoảng trắng Giữ dòng địa điểm, để trống toạ độ; distance_km = NaN (0,49% dòng fact) Chỉ giữ đơn đã giao (96 478 đơn); loại thêm 23 đơn thiếu mốc sau dropna

Loại khỏi phân tích, *không ép về 0* vì sẽ tạo ra dữ liệu không có thật

Nhiều phương thức thanh toán trong một đơn Nhiều đánh giá trong một đơn Danh mục sản phẩm thiếu

Kích thước/khối lượng thiếu

Chọn loại có tổng giá trị lớn nhất; hoà thì lấy payment_sequential nhỏ nhất, rồi theo tên Lấy review mới nhất (theo thời điểm tạo, rồi thời điểm trả lời, rồi id) Gán Unknown (viết hoa); bổ sung ánh xạ cho danh mục thiếu bản dịch

Quy tắc: Điền 0 cho weight_g và volume_cm3 (volume_cm3 = dài *×* cao *×* rộng)

**Bảng 3.2:** Vấn đề chất lượng dữ liệu và quy tắc làm sạch.

-- page 12 --

# 4. Thiết kế kho dữ liệu và quy trình ETL

## 4.1 Quy trình thiết kế

Nhóm áp dụng quy trình bốn bước của Kimball [2]: (1) chọn quy trình nghiệp vụ, (2) khai báo hạt dữ liệu, (3) xác định các chiều, (4) xác định các độ đo.

1. **Quy trình nghiệp vụ:** hoàn tất đơn hàng (order fulfillment) và tuân thủ SLA giao hàng.
2. **Hạt dữ liệu (grain):** *một dòng = một item của một đơn hàng đã giao* (khoá order_id, order_item_id). Hạt mịn nhất cho phép phân tích theo sản phẩm và người bán, đồng thời có thể gộp lên mức đơn hàng.
3. **Các chiều:** Dim_Product, Dim_Time, Dim_Seller và Dim_Location (dùng hai lần với vai trò khách hàng và người bán).
4. **Các độ đo:** giá, phí vận chuyển, điểm đánh giá, ba khoảng thời gian giai đoạn, delay_days, total_lead_days, promise_days, distance_km và cờ khiếu nại logistics.
## 4.2 Star schema

Hình 4.1 trình bày mô hình sao Fact_Delivery_SLA do nhóm thiết kế.

-- page 13 --

**Hình 4.1:** Star schema của hệ thống: bảng fact Fact_Delivery_SLA và bốn bảng chiều.

-- page 14 --

### 4.2.1 Bảng sự kiện Fact_Delivery_SLA

**Cột**

|Loại|Ý nghĩa / Công thức||
|---|---|---|
|PK (kép)|Định danh dòng fact; khoá suy biến (degenerate dimension)||
|FK|Tham chiếu Dim_Product||
|FK|Vị trí khách hàng → Dim_Location||
|FK|Vị trí người bán → Dim_Location||
|FK|Ngày đặt hàng → Dim_Time||
|Độ đo|Phí vận chuyển của item||
|Độ đo Độ đo|Điểm đánh giá 1–5 (review mới nhất của đơn)||
|Độ đo||−|
|Độ đo||−|
|Độ đo|Thời gian trễ (order_delivered_customer_date −||
|||)|
|Thuộc tính|Phương thức thanh toán chính của đơn||
|FK|Tham chiếu Dim_Seller||
|Độ đo|Giá trị của sản phẩm||
|Thuộc tính|Hạn chót người bán phải giao cho đơn vị vận chuyển||
|Độ đo|Tổng thời gian hoàn tất (order_delivered_customer_date −||
|||)|
|Độ đo|Số ngày cam kết (order_estimated_delivery_date − order_purchase_timestamp)||
|Độ đo|Khoảng cách địa lý giữa khách hàng và người bán||
|0/1|1 nếu có khiếu nại liên quan đến vận chuyển (từ nội||

order_id, order_item_id

product_id customer_location_id seller_location_id time_id freight_value review_score approval_time_days order_approved_at *−* order_purchase_timestamp seller_prep_time_days order_delivered_carrier_date order_approved_at carrier_transit_time_days order_delivered_customer_date order_delivered_carrier_date delay_days order_estimated_delivery_date payment_type seller_id price shipping_limit_date total_lead_days

order_purchase_timestamp promise_days

distance_km has_logistics_complaint dung đánh giá)

**Bảng 4.1:** Từ điển dữ liệu bảng fact.

-- page 15 --

### 4.2.2 Các bảng chiều

**Bảng chiều Thuộc tính Nguồn / Quy tắc suy diễn** Dim_Product <u>product_id</u>, products nối category_name_english, product_category_name_translation; weight_g, volume_cm3 volume_cm3 = length *×* height *×* width; weight_g lấy từ product_weight_g Dim_Time time_id, full_date, Sinh tự động từ ngày đặt hàng nhỏ nhất đến lớn month, year, quarter, nhất; time_id dạng yyyymmdd day_of_week Dim_Location location_id, geolocation gộp theo zip; dùng chung cho khách zip_code_prefix, city, và người bán state, latitude, longitude Dim_Seller seller_id, location_id, sellers thông tin người bán; location_id liên city, state kết tới bảng Dim_Location

**Bảng 4.2:** Từ điển dữ liệu các bảng chiều.

### 4.2.3 Các quyết định thiết kế đáng chú ý

**– Chiều đóng nhiều vai trò (role-playing):** Dim_Location được tham chiếu hai lần từ fact qua customer_location_id và seller_location_id, cho phép phân tích tuyến *bang người bán → bang khách hàng* mà không nhân đôi bảng chiều. **– Bảng chiều Dim_Seller:** tách thông tin người bán (liên kết Dim_Location) để phân tích hiệu suất theo từng người bán. **– Độ đo tính sẵn:** delay_days, total_lead_days, promise_days = total_lead_days *−* delay_days và distance_km (công thức haversine) được tính trong ETL để truy vấn nhanh. Một dòng fact được coi là *trễ* khi delay_days *>* 0. **– Fact theo kiểu tích lũy vòng đời (accumulating-snapshot style):** mỗi dòng gom ba khoảng thời gian của cả vòng đời một item. **– Khoá suy biến (degenerate dimension):** order_id, order_item_id, payment_type, shipping_limit_date nằm trực tiếp trong fact. **– Khoá của bảng chiều:** time_id có dạng yyyymmdd; location_id là zip prefix chuẩn hoá 5 ký tự. Cả hai là khoá dẫn xuất từ dữ liệu nguồn, được chọn để đơn giản hoá việc nạp và truy vấn. **– Chiều thay đổi chậm (SCD):** dữ liệu lịch sử 2016–2018 gần như tĩnh nên chọn SCD Type 1 (ghi đè). **– Băng nhóm tính lúc chạy:** weight_band (chia tứ phân vị) và distance_band (chia thập phân vị) được tính ở tầng ứng dụng, không lưu trong DDL, để thay đổi cách chia mà không phải nạp lại kho.

-- page 16 --

**– Tuyến và đơn-tuyến:** route = seller_state *→* customer_state. Một *đơn-tuyến* là cặp (order_id, route): có 95 591 đơn-tuyến trên 95 082 đơn, trong đó 502 đơn đi qua hơn một tuyến. Các tỷ lệ trễ trong báo cáo tính trên đơn-tuyến đã giao (8*,*1556%; theo đơn duy nhất là 8*,*1950%). **– Phân cấp thiết kế cho OLAP:** Time: ngày *→* tháng *→* quý *→* năm; Location: zip *→* city *→* state; Product: sản phẩm *→* danh mục.

## 4.3 Thiết kế quy trình ETL

1. **Extract:** đọc 9 tệp CSV Olist bằng pandas.
2. **Transform** (sinh các bảng chiều và bảng fact): (a) chuẩn hóa mã địa điểm (zfill(5)), gộp geolocation theo zip; (b) giữ đơn đã giao (96 478 đơn), loại thêm 23 đơn thiếu mốc thời gian (còn 96 455 đơn); (c) chọn phương thức thanh toán chính và đánh giá mới nhất cho mỗi đơn; (d) tính ba khoảng thời gian, delay_days, total_lead_days, promise_days, distance_km (haversine); (e) gắn cờ has_logistics_complaint: điểm *≤* 2 và nội dung có từ khóa tiếng Bồ Đào Nha; (f) kiểm tra khóa chính và khóa ngoại (0 khóa ngoại mồ côi, kiểm bằng pytest). Bảng fact có 110 173 dòng (item) thuộc 96 455 đơn.
3. **Load:** nạp các bảng chiều trước, fact sau, trong một giao dịch duy nhất; lỗi thì rollback.
4. **Loại đơn-tuyến không hợp lệ (ở tầng DSS):** khi nạp dữ liệu cho DSS, gộp theo (đơn, tuyến) được 96 981 đơn-tuyến; loại 1 390 đơn-tuyến có giai đoạn âm hoặc NaN (prep *<* 0: 1 361; transit *<* 0: 29), không ép về 0. Còn 95 591 đơn-tuyến trên 95 082 đơn.
Cờ is_late không lưu trong kho; DSS tính lúc chạy: delay_days > 0.

-- page 17 --

# 5. Thiết kế hệ hỗ trợ quyết định và giao diện

## 5.1 Tổng quan hệ hỗ trợ quyết định

Hệ thống được thiết kế như một DSS *kê đơn hành động*: mỗi khối trả lời một quyết định cụ thể, nêu đơn vị phụ trách, con số ước tính, khoảng tin cậy và mức độ chắc chắn. Mô hình dùng luật và mô phỏng; học máy dự báo được loại có chủ đích.

|Khối|Quyết định|Người dùng|Giai đoạn|
|---|---|---|---|
|Route Priority|Tuyến nào ưu tiên|Quản lý vận hành|Intelligence|
|Attribution|Giai đoạn nào chiếm tỷ trọng|Quản lý vận hãng vận chuyển|hành, Intelligence, Design|
|Feasible cut|Rút ngắn bao ngày thì tránh bao nhiêu đơn|nhiêu Quản lý vận hành được|Design, Choice|
|Promise policy|Ngày cam kết có phù hợp|Chủ chính sách cam kết|Choice|
|Seller scorecard|Người bán can thiệp|nào cần Hỗ trợ người bán|Intelligence, Choice|
|Decision Brief|Tổng hợp hành động|5 nhóm Tất cả|Choice, Implementa- tion|

**Bảng 5.1:** Các khối DSS và ánh xạ vào giai đoạn ra quyết định (Turban).

Theo ba thành phần của một DSS: *quản lý dữ liệu* là kho PostgreSQL; *quản lý mô hình* là các khối trên (module etl/dss_*.py); *giao diện* là tab DSS của ứng dụng web. Mọi số liệu đều ở mức đơn-tuyến đã giao.

## 5.2 Khối ưu tiên tuyến (Route Priority)

**Mục đích:** chọn tuyến có tỷ lệ trễ cao một cách đáng tin cậy. Với tuyến *r*: *k<sub>r</sub>* là số đơn-tuyến trễ, *n<sub>r</sub>* là tổng đơn-tuyến, *p*ˆ<sub>r</sub> = *k<sub>r</sub>*/*n<sub>r</sub>*, *L* = 8*,*1556%. Chỉ xét tuyến có *n<sub>r</sub> ≥* 100.

**–** Đỏ: *p*ˆ<sub>r</sub> *≥* 2*,*0*L* = 16*,*31%; vàng: *p*ˆ<sub>r</sub> *≥* 1*,*5*L* = 12*,*23%. **–** Khoảng tin cậy Wilson 95% (*z* = 1*,*96): √ *z² p*ˆ(1 *− p*ˆ) *z²* *p*ˆ + *± z* + 2*n n* 4*n²* <u>z²</u> 1 + *n*

**–** Cờ low_sample: *n<sub>r</sub> <* 200. Cờ uncertain: cận dưới của CI nằm dưới ngưỡng của lớp đó. Hai cờ độc lập.

-- page 18 --

**Ví dụ SP***→***MA:** *k* = 105, *n* = 480, *p*ˆ = 21*,*9% (*≥* 16*,*31% nên đỏ). Tính tay theo công thức Wilson cho CI xấp xỉ [18*,*4%; 25*,*8%]; cận dưới vẫn trên 16*,*31%. **Kết quả:** 14 tuyến (6 đỏ, 8 vàng). Các tuyến đỏ đều nhỏ (SP*→*MA 105/480, SP*→*AL 66/250, MA*→*SP 31/118, PR*→*BA 24/144, cùng SP*→*PI, SP*→*SE; tổng 320 đơn trễ). SP*→*RJ (1 259/8 016, 15,7%) chỉ ở mức vàng, SP*→*SP (6,29%) không bị gắn cờ. Vì vậy cùng tồn tại hai cách xếp hạng (theo tỷ lệ và theo số đơn) và hệ thống trình bày cả hai.

<u>Cặp ngưỡng (đỏ, vàng) Số tuyến gắn cờ (min_orders = 100)</u> 6 cặp thử nghiệm 14 14 21 21 10 6

**Bảng 5.2:** Độ nhạy theo ngưỡng; lõi ổn định gồm 6 tuyến tại (2,5; 2,0).

**Hạn chế:** Wilson giả định các đơn độc lập; số tuyến gắn cờ dao động từ 6 đến 21 theo ngưỡng nên danh sách là gợi ý ưu tiên, không phải ranh giới cứng.

## 5.3 Khối phân bổ tỷ trọng giai đoạn (Attribution)

**Mục đích:** cho biết trong các đơn trễ của một tuyến, giai đoạn nào chiếm tỷ trọng bao nhiêu. Đây là nhãn phân bổ mô tả, không phải kết luận nhân quả. **Chuẩn đối chiếu (benchmark).** Với mỗi giai đoạn, mỗi đơn được so với phân vị *q* của nhóm tương đồng: approval theo payment_type, prep theo weight_band, transit theo thập phân vị khoảng cách (toàn cục, xuyên tuyến). Nhóm có *<* 30 đơn hoặc thiếu giá trị thì dùng trung vị toàn cục (chiếm 0,50% với transit, 0,001% với approval). Giai đoạn được chuẩn hoá: *t*˜<sub>s</sub> = min(*t<sub>s</sub>, b<sub>s</sub>*). **Shapley.** Với mỗi đơn trễ, *N* = *{*approval*,*prep*,*transit*}*,

∑ <u>|S|! (|N |−|S|− 1)!</u>[] *ϕ<sub>s</sub>* = *v*(*S ∪{s}*) *− v*(*S*)*,* *|N |*! *S⊆N \{s}*

tính trên 6 hoán vị. Phần chưa giải thích được là residual_promise: đơn vẫn trễ khi cả ba giai đoạn đã chuẩn hoá (liên quan tới ngày cam kết). Tỷ trọng của một giai đoạn là ∑ *ϕ<sub>s</sub>* chia cho số đơn trễ, tức *tỷ trọng trong đơn trễ*. ∑ **Kiểm tra bất biến.** L1 (hiệu quả theo từng đơn): late_actual*−*late_benchmark*− <sub>s</sub> ϕ<sub>s</sub>* = 0, sai số lớn nhất 1*,*11 *×* 10<sup>−16</sup>. L2 (hiệu quả tổng hợp): cùng đẳng thức trên trung bình, sai số 0. L3 (hợp lệ): giá trị hữu hạn, *ϕ ∈* [*−*1*,*1], nhãn trễ thuộc *{*0*,*1*}*, benchmark *≥* 0. Cả ba đều đạt trên 95 591 đơn-tuyến. **Độ ổn định (bootstrap theo tuyến, 500 lần, seed 42,***q* = 0*,*5**):** CI 95% transit [56*,*4; 83*,*5], prep [10*,*6; 19*,*2], promise [4*,*4; 23*,*2], approval [1*,*1; 2*,*0]. Transit đứng đầu ở 500/500 lần lấy mẫu; ở cấp tuyến, transit đứng đầu ở 165/226 tuyến có đơn trễ (73,01%).

-- page 19 --

**Ví dụ theo tuyến.** SP*→*RJ: transit 89,81% (*ϕ* = 14*,*11 điểm phần trăm). SP*→*SP: transit 39,09%, prep 22,48%, promise 36,02% (*q* = 0*,*5) hay 3,11% (*q* = 0*,*25). Tuyến có rất ít đơn trễ thì tỷ trọng kém tin cậy. **Về nhận xét “transit hiển nhiên”:** giá trị của khối này không nằm ở con số *≈* 70% mà ở khác biệt giữa các tuyến (SP*→*SP có tỷ trọng prep và promise đáng kể) và ở số đơn có thể tránh, được ước tính ở khối kế tiếp.

## 5.4 Khối mức rút ngắn khả thi (Feasible cut)

**Mục đích:** ước tính nếu đưa thời gian từng giai đoạn của tuyến về mức nhóm đối chiếu thì tránh được bao nhiêu đơn trễ. Với tuyến có *≥* 100 đơn-tuyến (71/406 tuyến): () cut<sub>s</sub> = max 0*, t<sub>s</sub> − P*25<sub>s</sub>*.*

Mô phỏng từng đơn: delay *←* delay *−* min(cut<sub>s</sub>*, t<sub>s</sub>*); đơn còn trễ nếu delay *>* 0. CI lấy bằng bootstrap 300 lần. Giả định 1 ngày rút ngắn = 1 ngày giao sớm hơn. Cột P50 chỉ để tham khảo.

|Tuyến|Cut (duyệt + chuẩn bị + vận chuyển)|Đơn tránh được|CI 95% (đơn)|Thay đổi tỷ lệ trễ|
|---|---|---|---|---|
|SP → SP|0, 25 + 1, 89 + 2, 27 = 4|, 41 ngày|1 023 962–1 089|− 3, 39 đpt (CI 3, 19–3, 61)|
|SP → RJ|0, 26 + 2, 15 + 7, 67 = 10|, 08 ngày|659 603–708|− 8, 22 đpt|
|SP → MG|0, 27 + 1, 99 + 3, 79 = 6|, 05 ngày|261 224–292|− 3, 58 đpt|
|SP → BA|0, 35 + 1, 96 + 8, 05 = 10|, 36 ngày|231 199–256|− 10, 19 đpt|
|SP → SC|0, 29 + 2, 00 + 6, 87 = 9|, 16 ngày|178 149–205|− 7, 83 đpt|

**Bảng 5.3:** Năm tuyến đầu theo số đơn tránh được (đpt: điểm phần trăm; CI bootstrap 300 lần). Tổng 10 tuyến đầu: 2 878.

Chỉ riêng transit ở SP*→*SP: rút 1 ngày tránh 480 đơn, 2 ngày 715, 2,27 ngày 727; chỉ riêng prep: 1 ngày 423, 1,89 ngày 596. Ở SP*→*RJ, rút 1 ngày: approval 28, prep 97, transit 111. **Hạn chế:** CI hẹp chỉ phản ánh nhiễu lấy mẫu, *không* chứng tỏ mục tiêu khả thi; mục tiêu P25 khá tham vọng (SP*→*RJ cần 7,67 ngày ở vận chuyển). CI chứa 0 thì kết luận là *chưa* *đủ bằng chứng*.

## 5.5 Khối hiệu chỉnh ngày cam kết (Promise policy)

**Mục đích:** kiểm tra ngày cam kết theo ô (tuyến *×* weight_band). Xét các ô có *≥* 100 đơn-tuyến (130/1 157 ô, bao phủ 83 104/95 591 đơn-tuyến): ⌈ ⌉ needed_days = *Q₉₅*(total_lead_days)*.*

-- page 20 --

Ô là *tight*, *ok* hoặc *loose* theo chênh lệch giữa trung vị ngày cam kết và needed_days (ngưỡng *±*1 ngày): 89/11/30 ô. Việc nhiều ô tight là hệ quả của việc dùng *Q₉₅* khi tỷ lệ trễ *>* 5%. Nếu đổi định nghĩa trễ theo needed_days: 3 751 đơn từ trễ sang đúng hạn (gộp), trừ 884 đơn trễ mới do các ô loose bị siết, còn **2 867 đơn ròng** (6 720*→*3 853 đơn trễ). Bảng mức dịch vụ 85/90/95% (ngày cam kết tương ứng; tỷ lệ trễ): SP*→*SP 13/15/19 ngày (13,4/8,9/4,6%); SP*→*RJ 26/32/41 ngày; SP*→*BA 29/33/38 ngày. Đây là *đổi định nghĩa trễ, không rút ngắn thời gian giao*, và chỉ là bảng mức dịch vụ, không phải khuyến nghị (cam kết 40 ngày không thực tế). Số 2 867 khác với tỷ trọng promise của khối Attribution.

## 5.6 Khối phiếu người bán (Seller scorecard)

**Mục đích:** chọn người bán cần can thiệp. Chỉ xét đơn có một người bán (94 580/95 082 đơn) vì Olist chỉ có một mốc giao hãng vận chuyển cho mỗi đơn; có 2 948 người bán, 609 người có *≥* 30 đơn. Phân loại bằng khoảng Wilson:

**– Ưu tiên:** 252 người, 4 117 đơn trễ (52,86%); **– Ổn định:** 357 người, 2 332 đơn trễ (29,94%); **– Cần thêm dữ liệu:** 2 339 người, 1 339 đơn trễ (17,19%).

Cần ít nhất 102 người bán để phủ 50% đơn trễ (3 902/7 788 = 50*,*10%); 10 người đầu chiếm 15,36% đơn trễ và 9,79% GMV. Tỷ lệ đánh giá thấp chỉ là tương quan. Kết quả chưa hiệu chỉnh theo cơ cấu tuyến của từng người bán, và “vượt tỷ lệ hệ thống” của người bán khác với số đơn tránh được theo tuyến.

### 5.6.1 Mẫu nhỏ và Decision Brief

Có 357/406 tuyến dưới 200 đơn-tuyến; 89 tuyến có tín hiệu tạm thời (382/670 đơn trễ). MA*→*SP (118 đơn, cần thêm 82), PR*→*BA (144 đơn, cần thêm 56) và SP*→*TO (195 đơn, cần thêm 5) cũng thuộc 14 tuyến gắn cờ nhưng được xếp vào nhóm “cần thêm dữ liệu”, không tính như hành động ưu tiên chính. Decision Brief gồm 5 nhóm tách biệt, mỗi nhóm có đơn vị phụ trách, số ước tính, khoảng tin cậy, trạng thái và câu “nếu …thì ước tính”:

**– Tuyến** (5 tuyến đầu, peer P25): tổng 2 352 đơn-tuyến ước tính tránh được. **– Thanh toán** (chỉ cắt approval): tổng 114 đơn: boleto 92 và credit_card 20 ở mức ước lượng ổn định; debit_card 2 và voucher 0 ở mức chưa đủ bằng chứng. **– Chính sách cam kết** (5 ô đầu, chỉ dùng số ròng): 1 069 đơn-tuyến được phân loại lại là đúng hạn.

-- page 21 --

**– Người bán** (5 người đầu, chỉ là liên hệ): ước tính 220 đơn trễ vượt mức hệ thống; đây không phải số đơn tránh được. **– Cần thêm dữ liệu** (5 tuyến mẫu nhỏ): thu thập thêm đơn rồi đánh giá lại.

**Không cộng số giữa các nhóm**: các nhóm chồng lấn trên cùng các đơn trễ, và mỗi tổng chỉ áp dụng cho đúng top-*N* của nhóm đó, khác với 2 878 (Feasible cut, 10 tuyến đầu) hay 2 867 (Promise, toàn bộ 130 ô đủ mẫu). Mọi con số tránh được là mô phỏng theo luật, không phải phản thực tế.

### 5.6.2 Liên hệ với đánh giá của khách

Đơn trễ có đánh giá *≤* 2 chiếm 54,16%, so với 9,44% ở đơn đúng hạn (chênh +44*,*72 điểm phần trăm). Đây chỉ là tương quan.

### 5.6.3 Thiết kế giao diện

Giao diện là một trang web duy nhất; phần thuộc phạm vi đề tài là tab **DSS Action Center**, gọi API thật và có bộ lọc năm (tất cả, 2017, 2018).

|Thành phần|API|Chức năng|
|---|---|---|
|Route Priority|/routes|Xếp hạng tuyến theo tỷ lệ trễ, cờ low_sample, uncertain|
|Thẻ Nguyên nhân|/attribution 0, 5 và 0, 25)|( q = Tỷ trọng giai đoạn trong đơn trễ của tuyến|
|Scenario|/scenario|Ba thanh trượt rút ngắn → tỷ lệ trễ ước|
|||tính|
|Decision Brief|/brief|Các nhóm hành động của Decision|
|||Brief|
|Seller Scorecard|/sellers|Phiếu người bán (liên hệ, không nhân quả)|
|Promise Policy|/promise-policy /promise|, Mức phục vụ 85/90/95; số ngày gia hạn theo mục tiêu tỷ lệ trễ|
|Ghi nhận khuyến nghị|/actions (POST)|Chỉ ghi log, không thực thi hành động|

**Bảng 5.4:** Các thành phần giao diện DSS và API tương ứng.

Trong Scenario, mức rút ngắn của từng giai đoạn bị chặn bởi thời gian thực tế của giai đoạn đó, và đơn chỉ hết trễ khi tổng mức rút ngắn lớn hơn delay_days. Nút “Ghi nhận khuyến nghị” chỉ ghi nhận, không tác động lên hệ thống vận hành.

-- page 22 --

# 6. Hiện thực hệ thống

## 6.1 Kiến trúc và công nghệ sử dụng

Hệ thống gồm bốn lớp: (1) kho dữ liệu PostgreSQL; (2) quy trình ETL và các mô-đun DSS bằng Python (etl/); (3) backend Flask (backend/) cung cấp 25 endpoint dưới api/;

(4) giao diện web hiện thực bằng React. Môi trường chạy được đo ngày 13/11/2026:

|Thành phần|Phiên bản|
|---|---|
|Python|3.13.0|
|Flask (môi trường ảo của backend)|3.1.3|
|pandas / numpy / scipy|3.1.0 / 2.5.4 / 1.18.1|
|Máy khách PostgreSQL (psql)|18.3|

**Bảng 6.1:** Phiên bản phần mềm trong môi trường chạy.

Tệp requirements.txt khai báo phiên bản tối thiểu của các thư viện được sử dụng bởi các lớp hiện thực bằng Python. Backend mặc định cho phép CORS đối với host localhost.

## 6.2 Hiện thực quy trình ETL

Quy trình nằm ở etl/main.py và chạy tuần tự: dim_time, dim_location, dim_product, dim_seller, fact_delivery_sla; thêm tham số --load để nạp vào PostgreSQL bằng load_data.py. Chạy không có --load chỉ sinh các tệp CSV trong data/processed. Các quy tắc làm sạch dùng chung nằm ở transform_rules.py. Nhật ký của ETL chỉ in ra màn hình; backend ghi nhật ký JSON theo ngày vào backend/logs/. Kích thước đầu ra: Dim_Time 612, Dim_Location 15 078, Dim_Product 32 951, Dim_Seller 3 095 và Fact 110 173 dòng.

## 6.3 Cơ sở dữ liệu và API

Bốn bảng chiều và bảng fact tạo bằng sql/create_tables.sql (Phụ lục A).

-- page 23 --

Endpoint GET /api/health GET /api/customer-states GET /api/seller-states GET /api/dashboard/kpis GET /api/analytics/late-trend GET /api/analytics/sla-breakdown GET /api/analytics/regions GET /api/analytics/sellers GET /api/orders GET /api/alerts GET /api/olap/metadata GET /api/dashboard/overview GET /api/auth/me POST /api/auth/login POST /api/auth/logout POST /api/olap/query GET /api/dss/routes GET /api/dss/scenario GET /api/dss/promise GET, POST /api/dss/actions GET /api/dss/brief GET /api/dss/attribution GET /api/dss/promise-policy GET /api/dss/sellers GET /api/dss/portfolio

**Bảng 6.2:**

Nội dung Kiểm tra tình trạng backend Lấy danh sách bang khách hàng Lấy danh sách bang người bán Lấy các chỉ số KPI Lấy các chỉ số liên quan đến đơn trễ Tính thời gian trung bình của mỗi khâu Lấy kết quả bán hàng theo vùng Lấy kết quả bán hàng theo người bán Lấy thông tin các đơn hàng, có phân trang Lấy thông tin các cảnh báo Lấy metadata cho OLAP Lấy thông tin tổng quan cho dashboard Kiểm tra tình trạng đăng nhập Đăng nhập Đăng xuất Thực hiện truy vấn OLAP Lấy danh sách các tuyến giao hàng Phân tích kịch bản thay đổi thời gian xử lý theo tuyến Phân tích thời hạn giao hàng theo mục tiêu SLA Liệt kê và ghi nhận các hành động đề xuất Lấy báo cáo tổng hợp phục vụ ra quyết định Phân tích mức độ đóng góp của các yếu tố gây trễ Lấy chính sách cam kết thời gian giao hàng Phân tích hiệu suất người bán Phân tích tổng thể danh mục tuyến giao hàng

Các endpoint của backend.

## 6.4 Hiện thực giao diện người dùng

Giao diện ứng dụng web được tái cấu trúc và phân chia rõ ràng theo mô hình mô-đun gồm các thành phần giao diện dùng chung (components/), các custom hooks xử lý bất đồng bộ (hooks/), và ba phân hệ nghiệp vụ độc lập (views/) đáp ứng toàn diện nhu cầu từ giám sát tổng quan đến ra quyết định chuyên sâu:

### 6.4.1 Giao diện đăng nhập

Trang đăng nhập là cổng vào các phân hệ của ứng dụng, giúp giới hạn việc sử dụng Dashboard, OLAP Explorer và DSS cho người dùng đã xác thực và bảo đảm về bảo mật dữ liệu. Giao diện cung cấp biểu mẫu để người dùng nhập thông tin tài khoản và gửi yêu cầu đăng nhập tới backend thông qua POST /api/auth/login. Frontend căn cứ vào kết quả phản hồi để thông báo trạng thái đăng nhập và chuyển người dùng vào giao diện chính khi xác thực thành công; trường hợp thông tin không hợp lệ, người dùng được yêu cầu kiểm tra và nhập lại.

-- page 24 --

Khi ứng dụng cần kiểm tra trạng thái xác thực hiện tại, frontend gọi GET /api/auth/me. Khi người dùng đăng xuất, frontend gửi POST /api/auth/logout để kết thúc phiên làm việc theo cơ chế do backend quản lý. Như vậy, giao diện đăng nhập phối hợp với các API xác thực thay vì tự xử lý thông tin tài khoản ở phía trình duyệt. Cơ chế lưu trữ thông tin xác thực và bảo vệ dữ liệu được thực hiện ở backend, không suy ra chỉ từ giao diện.

**Hình 6.1:** Giao diện trang đăng nhập của dự án.

### 6.4.2 BI Dashboard (Giám sát tổng quan)

Đưa ra những góc nhìn vĩ mô về tình hình giao hàng và chỉ số SLA toàn hệ thống. Giao diện hiển thị cụm thẻ KPI cốt lõi (tổng số dòng item đã giao, tỷ lệ trễ, thời gian trung bình từng giai đoạn và trong cả quá trình), biểu đồ đường trực quan hóa xu hướng tỷ lệ trễ biến động theo từng tháng, kết hợp bảng thống kê các tuyến hoặc bang seller có tỷ lệ trễ cao nhất đi kèm nút chuyển hướng nhanh chóng sang phân hệ DSS.

**Hình 6.2:** Giao diện phân hệ BI Dashboard giám sát tổng quan SLA.

-- page 25 --

**Hai mức hạt dữ liệu.** Số liệu của BI Dashboard/OLAP và của DSS được tính ở hai mức hạt khác nhau nên xem (Bảng 6.3). BI/OLAP truy vấn trực tiếp bảng Fact_Delivery_SLA, trong đó một dòng là một *item*; tổng 110 173 ở thẻ KPI là số dòng item, không phải số đơn. DSS gộp theo cặp (order_id, tuyến) thành *đơn-tuyến* và loại các đơn-tuyến có giai đoạn âm hoặc NaN, nên tỷ lệ trễ chung là *L* = 8*,*1556%, trong khi thẻ KPI của Dashboard là 7*,*9% (8 713/110 173). Hai con số không mâu thuẫn: khác nhau ở đơn vị đếm (một đơn nhiều item được đếm nhiều lần ở mức item), ở các dòng bị loại, và ở cách tính một đơn đi qua nhiều tuyến. Mọi kết luận ra quyết định trong báo cáo dùng mức đơn-tuyến; Dashboard chỉ dùng để giám sát xu hướng.

|Tiêu chí|Mức item (BI, OLAP)|Mức đơn-tuyến (DSS)|
|---|---|---|
|Đơn vị đếm|Một dòng Fact = một item|Một cặp (order_id, tuyến)|
|Quy mô|110 173 dòng thuộc 96 455 đơn|95 591 đơn-tuyến thuộc 95 082 đơn|
|Dòng bị loại|Đơn chưa giao; 23 đơn thiếu mốc thời gian|Thêm 1 390 đơn-tuyến có giai đoạn âm hoặc NaN|
|Tỷ lệ trễ|7,9%|8,1556% (8,1950% theo đơn duy nhất)|
|Dùng cho|Giám sát, khám phá|Ra quyết định (Chương 5)|

**Bảng 6.3:** So sánh hai mức hạt dữ liệu của BI/OLAP và DSS.

### 6.4.3 OLAP Explorer (Truy vấn đa chiều)

Hiện thực hóa các thao tác phân tích dữ liệu linh hoạt gồm *slice / dice* (lọc theo khoảng thời gian năm/quý/tháng, bang seller, bang khách hàng, danh mục sản phẩm, trạng thái trễ) và khả năng *drill-down / roll-up* trực tiếp trên phân cấp thời gian. Giao diện hỗ trợ ba chế độ hiển thị trực quan (Bảng số liệu dạng Pivot, Heatmap tô màu theo mật độ phân phối, và Biểu đồ cột), tính năng xuất dữ liệu tệp CSV, cùng cơ chế tự động sinh câu truy vấn SQL tương ứng dựa trên cấu trúc sao của kho dữ liệu.

-- page 26 --

**Hình 6.3:** Giao diện OLAP Explorer hỗ trợ truy vấn đa chiều và sinh mã SQL tự động.

### 6.4.4 Hiện thực giao diện: DSS Action Center

Giao diện DSS Action Center gọi trực tiếp các endpoint /api/dss/* của backend Flask (Bảng 6.4) và hiển thị kết quả do các mô-đun etl/dss_*.py tính từ kho dữ liệu. Phần này mô tả luồng sử dụng và cách từng khối của giao diện ánh xạ vào API.

**Kết nối với backend.** Backend chia ba tầng. backend/dss/api.py là Blueprint /api/dss gồm 9 route (Bảng 6.4); tầng này chỉ kiểm tra tham số và trả JSON, lỗi tham số trả mã 400 dạng {"error": "..."}. backend/dss/service.py chứa phần kết nối không có công thức: lọc theo năm, chuẩn hóa NaN/Infinity thành null, đọc ngưỡng từ chữ ký hàm decision_brief để chỉ có một nguồn cho các ngưỡng, và lưu đệm kết quả phân bổ theo cặp (năm, *q*). Toàn bộ công thức nằm trong etl/dss_models.py, dss_attrib.py và dss_brief.py. Tập đơn-tuyến được nạp một lần khi tiến trình khởi động.

|Endpoint|Phương thức|Tham số|Dùng ở khối|
|---|---|---|---|
|/routes|GET|year, top|1|
|/attribution|GET|year, q ∈{ 0, 25; 0, 5 }|1, 2|
|/scenario|GET|route, year, approval, prep, transit|3|
|/promise|GET|route, year, target|∈ [0, 1] 4|
|/promise-policy|GET|year|4|
|/sellers|GET|year|5|
|/portfolio|GET|year|5|
|/brief|GET|year|6|
|/actions|GET, POST|(POST: nội dung JSON)|6|

**Bảng 6.4:** Các endpoint /api/dss/* và khối giao diện sử dụng.

-- page 27 --

**Bố cục chung.** Đầu tab có huy hiệu nguồn dữ liệu, bộ lọc năm (Tất cả, 2017, 2018) và hai cửa sổ nhỏ: “Cách đọc số liệu” (các quy ước diễn giải) và “Đã ghi nhận” (nhật ký khuyến nghị). Bên dưới là thanh điều hướng sáu khối đánh số theo luồng ra quyết định: Tuyến ưu tiên, Giai đoạn nghẽn, Mức rút ngắn, Ngày cam kết, Người bán và Tổng hợp hành động (Hình 6.4). Khi đổi năm, tuyến đang chọn và các bộ lọc tuyến được đặt lại; ngưỡng đỏ/vàng vẫn tính theo tỷ lệ trễ của toàn giai đoạn nên không đổi theo năm.

**Hình 6.4:** Tab DSS Action Center: bộ lọc năm, thanh điều hướng sáu khối và hai cửa sổ phụ.

**Khối 1: Tuyến ưu tiên.** Bảng tuyến (Hình 6.5) liệt kê các tuyến có ít nhất 100 đơn-tuyến, kèm số đơn trễ, tỷ lệ trễ, trạng thái Đỏ/Vàng và nhãn “Mẫu nhỏ” cho tuyến dưới 200 đơn-tuyến. Khoảng tin cậy Wilson chỉ có ở tuyến bị gắn cờ; tuyến còn lại hiển thị “—”. Người dùng đổi cách xếp giữa “Xếp theo tỷ lệ trễ” và “Xếp theo số đơn trễ”, lọc theo điểm đi/điểm đến, và mặc định xem 10 tuyến đầu. Dòng tóm tắt nêu số tuyến đỏ, vàng trong tổng số tuyến đủ mẫu; ở bộ lọc *Tất cả* là 6 đỏ và 8 vàng (Mục 5.2). Dữ liệu lấy từ /routes (tuyến gắn cờ) và /attribution (danh sách tuyến xếp hạng); chọn một dòng sẽ cập nhật các khối 2, 3 và 4.

**Hình 6.5:** Khối Tuyến ưu tiên: danh sách tuyến, khoảng tin cậy và nhãn mẫu nhỏ.

-- page 28 --

**Khối 2 và 3: Giai đoạn nghẽn và Mức rút ngắn.** Hình 6.6 minh họa hai khối với tuyến SP*→*RJ. Khối Giai đoạn nghẽn vẽ bốn thanh tỷ trọng có dấu: duyệt thanh toán, người bán chuẩn bị, vận chuyển và phần chưa giải thích được (liên quan ngày cam kết). Thanh vẽ từ mốc 0 nên giá trị âm được hiển thị về bên trái, không bị cắt về 0. Với SP*→*RJ ở *q* = 0*,*5, vận chuyển chiếm 89,81%. Nút “Trung vị” / “Tốt (P25)” trong “Tùy chọn phân tích” đổi *q* giữa 0,5 và 0,25. Khối Mức rút ngắn có ba thanh trượt (bước 0,5 ngày, tối đa 5 ngày) cho ba giai đoạn. Với mỗi cấu hình, /scenario trả số đơn trễ ước tính tránh được, tỷ lệ trễ trước và sau, giai đoạn nghẽn kèm đơn vị phụ trách, và đường độ nhạy khi cắt riêng giai đoạn nghẽn từ 0 đến 5 ngày. Mức cắt của từng giai đoạn bị chặn bởi thời gian thực tế, và một đơn chỉ hết trễ khi tổng mức cắt lớn hơn delay_days. Khối này không tính khoảng tin cậy; ước tính theo P25 kèm khoảng tin cậy bootstrap nằm ở Decision Brief. Khi có ít nhất một thanh trượt khác 0, nút “Ghi nhận kịch bản” xuất hiện.

**Hình 6.6:** Giai đoạn nghẽn và Mức rút ngắn của tuyến SP*→*RJ.

**Khối 4 và 5: Ngày cam kết và Người bán.** Hai khối này nằm trong mục thu gọn “Phân tích hỗ trợ” (Hình 6.7 và Hình 6.8). Khối Ngày cam kết cho chọn mục tiêu tỷ lệ trễ 5% () hoặc 10%. API /promise tính số ngày cần kéo dài là max 0*, ⌈Q<sub>1−</sub>*target(delay_days)*⌉* của tuyến đang chọn và tỷ lệ trễ còn lại. Bảng bên cạnh (/promise-policy) hiển thị mức phục vụ 85/90/95%, số ngày cam kết cần, số đơn tránh được, số đơn trễ mới và chênh ròng; dòng ghi chú nhắc rằng đổi ngày cam kết chỉ đổi định nghĩa “trễ”. Khối Người bán (/portfolio, /sellers) hiển thị số người bán cần để phủ 50% đơn trễ, ba thẻ nhóm (Ưu tiên, Ổn định, Cần thêm dữ liệu) và danh sách tối đa 10 người bán đầu của nhóm đang chọn, gồm số đơn, số đơn trễ, tỷ lệ trễ và tỷ lệ đánh giá *≤* 2 sao. Mã người bán được rút gọn và có nút “Chép”.

-- page 29 --

**Hình 6.7:** Phân tích hỗ trợ: Ngày cam kết.

**Hình 6.8:** Phân tích hỗ trợ: Người bán.

**Khối 6: Tổng hợp hành động (Decision Brief).** Khối này (Hình 6.9) chia thành năm nhóm: Tuyến cần hành động, Thanh toán, Chính sách cam kết, Người bán và Cần thêm dữ liệu. Mỗi nhóm nêu đơn vị phụ trách, liên kết về khối nguồn và các dòng hành động; bấm vào một dòng để nhảy tới khối chi tiết tương ứng. Nhóm Tuyến dùng mức cắt khả thi theo P25; chẳng hạn SP*→*SP: “approval 0,25 + prep 1,89 + transit 2,27 = 4,41 ngày thì ước tính tránh 1 023 đơn trễ (kèm khoảng tin cậy)”. Dòng chú thích cuối khối nhắc không cộng số giữa các nhóm và nêu các ngưỡng lấy từ /brief (min_orders=100, low_sample*<*200, seller_min=30).

-- page 30 --

**Hình 6.9:** Decision Brief gồm năm nhóm hành động tách biệt.

**Ghi nhận khuyến nghị.** Mỗi dòng của Decision Brief có nút “Ghi nhận khuyến nghị”; khối Mức rút ngắn có nút “Ghi nhận kịch bản”. Cả hai gửi POST tới /api/dss/actions với action = "recommendation", mã tuyến (tối đa 20 ký tự), mức (tối đa 10 ký tự) và nội dung khuyến nghị. Hàm insert_action trong backend/dss/db.py ghi một dòng vào bảng dss_action_log gồm created_at (UTC), action, route, level và detail (toàn bộ nội dung yêu cầu dạng JSON). Sau khi ghi, nút đổi thành “Đã ghi nhận (không thực thi)”, và cửa sổ “Đã ghi nhận” liệt kê 50 bản ghi mới nhất qua GET /api/dss/actions (Hình 6.10). Chức năng này chỉ lưu vết, không tác động hệ thống vận hành.

**Hình 6.10:** Cửa sổ “Đã ghi nhận” và nội dung bảng dss_action_log trong PostgreSQL.

-- page 31 --

# 7. Đánh giá, hạn chế và hướng phát triển

## 7.1 Đánh giá kết quả

**Backtest** (tuyến gắn cờ ở kỳ *t*, so tỷ lệ trễ của nhóm gắn cờ với phần còn lại ở kỳ *t* + 1; min_orders=30, 19 kỳ từ 2017, trọng số là số đơn kỳ *t* + 1): nhóm gắn cờ có tỷ lệ trễ cao hơn ở 16/19 kỳ, chênh lệch gia quyền +8*,*28 điểm phần trăm. Hai đường cơ sở chọn cùng số tuyến: *prior* (xếp theo lịch sử trước kỳ *t*, +5*,*23 đpt) và *through* (lịch sử đến hết kỳ *t*, cùng lượng thông tin với DSS, +7*,*37 đpt). Through là so sánh chính. Phản ví dụ: 201807*→*201808, nhóm gắn cờ (162 đơn-tuyến) trễ 1,23% so với 10,63% ở phần còn lại (*−*9*,*40 đpt); cả hai đường cơ sở cũng âm. **Kiểm định dấu chính xác** (bỏ các kỳ hòa): so với 0: +16/*−*3, *p₁* = 0*,*0022, *p₂* = 0*,*0044; so với prior: +12/ *−* 5, *p₂* = 0*,*143; so với through: +12/ *−* 4 (*n* = 16), *p₂* = 0*,*077. **Bootstrap** (10 000 lần, seed 42), khoảng tin cậy 95% của chênh lệch (đpt): Khoảng so với

|So với|Bootstrap theo kỳ|Bootstrap khối 3 tháng|
|---|---|---|
|0|[+3, 77; +12|, 55] [+2, 08; +13, 46]|
|prior|[+0, 52; +5|, 92] [+0, 69; +6, 29]|
|through (chính)|[ − 0, 50; +2|, 52] [ − 0, 30; +2, 35]|

**Bảng 7.1:** Khoảng tin cậy bootstrap của chênh lệch giữa DSS và các mốc so sánh.

through chứa 0 ở cả hai cách nên *chưa đủ bằng chứng* rằng DSS vượt through. Kiểm định dấu giả định các tháng độc lập nên *p* có thể lạc quan; bootstrap khối tính tự tương quan giữa các tháng gần nhau. **Độ nhạy theo min_orders:** 50 đơn-tuyến cho 17 kỳ, 15 kỳ cao hơn, +8*,*04 đpt; 100 cho 13 kỳ, 12 kỳ cao hơn, +10*,*11 đpt (6 kỳ không có tuyến gắn cờ nên bị bỏ). Backtest chỉ là so sánh hồi cứu, cho thấy tương quan, không chứng minh DSS làm giảm đơn trễ. **Độ ổn định của phân bổ.** Bootstrap theo tuyến (500 lần, seed 42, *q* = 0*,*5): transit đứng đầu ở 500/500 lần; ở cấp tuyến, transit đứng đầu ở 165/226 tuyến có đơn trễ (73,01%). Ba bất biến L1–L3 đều đạt. **Liên hệ với đánh giá:** đơn trễ có đánh giá *≤* 2 chiếm 54,16%, so với 9,44% ở đơn đúng hạn (chênh +44*,*72 điểm phần trăm); đây chỉ là tương quan. **Kiểm thử phần mềm:** 159 pytest pass, parity 9/9 endpoint DSS.

-- page 32 --

## 7.2 Hạn chế

**–** Giai đoạn vận chuyển chiếm tỷ trọng lớn là điều dễ đoán; giá trị của hệ thống nằm ở chênh lệch giữa các tuyến và số đơn ước tính tránh được, không phải ở con số 70%. **–** Có hai cách xếp hạng tuyến (theo tỷ lệ và theo số lượng): tuyến đỏ đều nhỏ (tổng 320 đơn trễ), còn SP*→*RJ (1 259/8 016) chỉ ở mức vàng. **–** Không có suy luận nhân quả, chi phí hay ROI; GMV chỉ để tham khảo. **–** CI hẹp không đồng nghĩa khả thi; mục tiêu P25 khá tham vọng. **–** Tỷ trọng promise nhạy với *q* (1–13%); bootstrap theo tuyến chỉ chạy ở *q* = 0*,*5. **–** Số tuyến gắn cờ dao động từ 6 đến 21 theo ngưỡng; Wilson giả định các đơn độc lập. **–** Scenario giả định 1 ngày rút ngắn là 1 ngày giao sớm hơn; nút áp dụng chỉ ghi log. **–** Đổi ngày cam kết là đổi định nghĩa trễ, không rút ngắn thời gian giao; chỉ dùng số ròng (NET). **–** 1,43% đơn-tuyến bị loại mới được kiểm tra phân bố theo ba tuyến gắn cờ đầu, chưa theo người bán. **–** Phiếu người bán tính theo đơn, loại 502 đơn có nhiều người bán (0,5280% số đơn), và chưa hiệu chỉnh theo cơ cấu tuyến. **–** Tọa độ zip là trung bình, không lọc theo biên giới; 0,49% dòng fact thiếu distance_km. **–** Dữ liệu tĩnh 2016–2018; chỉ một mốc giao hãng vận chuyển cho mỗi đơn.

## 7.3 Hướng phát triển

Các hướng phát triển dưới đây xuất phát trực tiếp từ những hạn chế đã nêu ở mục 7.2:

**– Kiểm tra kỹ hơn dữ liệu bị loại:** kiểm tra phân bố 1,43% đơn-tuyến bị loại theo người bán, để chắc rằng việc loại bỏ không làm lệch phiếu người bán. **– Hiệu chỉnh phiếu người bán theo tuyến:** so sánh mỗi người bán với mức trễ kỳ vọng của đúng các tuyến họ phục vụ, thay vì chỉ so với tỷ lệ trễ chung của hệ thống. **– Bổ sung chi phí để ước lượng ROI:** gắn chi phí rút ngắn từng giai đoạn vào khối Feasible cut, để so sánh số đơn tránh được với chi phí bỏ ra. **– Cải thiện dữ liệu địa lý:** lọc tọa độ theo biên giới Brazil và bổ sung tọa độ cho các mã bưu chính còn thiếu, nhằm giảm tỷ lệ dòng thiếu distance_km. **– Thử mô hình dự báo:** đánh giá mô hình học máy dự báo đơn trễ như một nhánh bổ sung cho các khối dùng luật và mô phỏng (đã lưu ở nhánh backup-co-ml).

-- page 33 --

# Tài liệu tham khảo

[1] W. H. Inmon, *Building the Data Warehouse*, 4th ed. Wiley, 2005. [2] R. Kimball, M. Ross, *The Data Warehouse Toolkit*, 3rd ed. Wiley, 2013. [3] E. Turban, J. E. Aronson, T.-P. Liang, *Decision Support Systems and Intelligent Systems*, 7th ed. Prentice-Hall, 2005. [4] R. Sharda, D. Delen, E. Turban, *Analytics, Data Science, & Artificial Intelligence:* *Systems for Decision Support*, 7th ed. Pearson, 2020. [5] Olist, *Brazilian E-Commerce Public Dataset by Olist*, Kaggle. [https://www](https://www). kaggle.com/datasets/olistbr/brazilian-ecommerce

-- page 34 --

# A. Mã DDL của các bảng đích

||CREATE|TABLE|Dim_Time|(|||||||||
|---|---|---|---|---|---|---|---|---|---|---|---|---|
||month|time_id INT|INT, year|PRIMARY INT,|KEY, quarter|full_date INT|,|DATE|NOT day_of_week|NULL,|VARCHAR|(15));|
||CREATE city|TABLE location_id latitude|VARCHAR DOUBLE|Dim_Location VARCHAR (5) (100),|( state PRECISION,|PRIMARY VARCHAR|KEY, (5), longitude||zip_code_prefix DOUBLE||VARCHAR PRECISION);|(5),|
||CREATE|TABLE product_id weight_g|VARCHAR DOUBLE|Dim_Product (50)|( PRECISION,|PRIMARY|KEY, volume_cm3||DOUBLE|category_name_english|PRECISION);|VARCHAR (100),|
||CREATE city|TABLE seller_id CONSTRAINT FOREIGN|VARCHAR VARCHAR KEY|Dim_Seller (50) (100),|( PRIMARY state fk_seller_dim_location (location_id)|VARCHAR|KEY, (5), REFERENCES||location_id||VARCHAR Dim_Location(location_id));|(5),|
||CREATE price|TABLE order_id product_id time_id delay_days promise_days review_score PRIMARY CONSTRAINT CONSTRAINT CONSTRAINT CONSTRAINT CONSTRAINT|VARCHAR VARCHAR customer_location_id INT, DOUBLE shipping_limit_date approval_time_days seller_prep_time_days carrier_transit_time_days DOUBLE INT KEY product_id), seller_id), REFERENCES fk_time|Fact_Delivery_SLA (50), (50), payment_type PRECISION, DOUBLE, (order_id, fk_product fk_seller fk_seller_location Dim_Location(location_id),|VARCHAR TIMESTAMP DOUBLE DOUBLE PRECISION, PRECISION, FOREIGN FOREIGN fk_customer_location FOREIGN|( order_item_id seller_id (5), VARCHAR freight_value, DOUBLE has_logistics_complaint order_item_id), KEY Dim_Location(location_id), KEY|PRECISION, PRECISION, KEY FOREIGN|INT VARCHAR (50), PRECISION, total_lead_days distance_km (seller_id) FOREIGN (time_id)|, (50), seller_location_id DOUBLE (product_id) KEY KEY|DOUBLE DOUBLE BOOLEAN, REFERENCES|PRECISION, REFERENCES REFERENCES (seller_location_id)|VARCHAR (5), PRECISION, PRECISION, Dim_Product( Dim_Seller( (customer_location_id) REFERENCES Dim_Time(time_id));|

-- page 35 --
