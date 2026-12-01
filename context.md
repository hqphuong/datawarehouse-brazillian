**CO4031 - Kho dữ liệu và hệ hỗ trợ ra quyết định**

Kho dữ liệu và hệ hỗ trợ quyết định phân tích điểm nghẽn giao hàng trễ

## Nhóm 6 - L02

Hoàng Quỳnh Phương - 2312737 Vũ Minh Sang - 2312944 Nguyễn Tấn Dũng- 2310561 GHVD: Đỗ Thanh Thái

-- page 1 --

# BBốốii ccảảnnhh vvàà bbààii ttooáánn

## Đơn hàng bị trễ là do ai, ở khâu nào và trên tuyến đường nào?

-- page 2 --

# BBốốii ccảảnnhh vvàà bbààii ttooáánn

Xác định tuyến giao hàng có tỷ lệ trễ cao.

Xác định giai đoạn đóng góp nhiều vào tình trạng trễ.

Ước lượng khả năng cải thiện nếu rút ngắn thời gian xử lý.

-- page 3 --

DDữữ lliiệệuu ssửử ddụụnngg vvàà pphhạạmm vvii

**9 2016–2018 96.478 8.16%** Tệp dữ liệu Thời gian Đơn hàng Tỷ lệ đơn trễ

Nguồn: Brazilian E-Commerce Public Dataset by Olist – Kaggle. Dữ liệu gồm: đơn hàng, sản phẩm, thanh toán, đánh giá, người bán, khách hàng và vị trí địa lý. Phạm vi phân tích: đơn hàng đã giao. Loại khỏi phạm vi: 2.963 đơn chưa giao.

-- page 4 --

# TThhiiếếtt kkếế kkhhoo ddữữ lliiệệuu

-- page 5 --

# TThhiiếếtt kkếế kkhhoo ddữữ lliiệệuu

-- page 6 --

# HHiiệệnn tthhựựcc hhệệ tthhốốnngg

#### Backend ETL + DSS

#### Kho dữ liệu Frontend

## Flask Python

## PostgreSQL React

-- page 7 --

# QQuuyy ttrrììnnhh EETTLL

BƯỚC 1 BƯỚC 2 BƯỚC 3

## EExxttrraacctt TTrraannssffoorrmm LLooaadd

##### Đọc 9 tệp CSV của Chuẩn hóa mã zip, Dim trước, Fact sau

##### Olist bằng Pandas gộp tọa độ Một giao dịch lỗi thì Giữ 96.478 đơn đã rollback

##### giao; loại thêm 23 110.173 dòng fact đơn thiếu mốc.

##### Tính 3 giai đoạn, ngày trễ, khoảng

##### cách

-- page 8 --

# HHệệ hhỗỗ ttrrợợ qquuyyếếtt đđịịnnhh DDSSSS

|Khối|Quyết định|
|---|---|
|Route Priority|Tuyến nào cần ưu tiên?|
|Attribution|Giai đoạn nào chiếm tỷ trọng lớn?|
|Feasibile cut|Rút gọn bao nhiêu ngày thì tránh được bao nhiêu đơn?|
|Promise policy|Ngày cam kết có phù hợp không?|
|Seller scorecard|Người bán nào cần can thiệp?|

-- page 9 --

RRoouuttee PPrriioorriittyy **Đỏ**: tỷ lệ trễ từ 2 x 8.16% = 16.31%

## 14

**Vàng:** tỷ lệ trễ từ 1.5 x 8.16% = 12.23% Chỉ xét tuyến từ 100 đơn trở lên. Tuyến bị gắn cờ Dùng khoảng tin cậy Wilson 95%.

Ví dụ tuyến SP MA, từ bang São Paulo đến bang →

###### 6 đỏ - 8 vàngMaranhão: 105 trên 480 đơn bị trễ, tức 21,9%, và cận dưới

của khoảng tin cậy vẫn cao hơn 16,31%, nên xếp đỏ.

-- page 10 --

AAttttrriibbuuttiioonn:: ggiiaaii đđooạạnn nnààoo ggââyy ttrrễễ??

###### Tỷ trọng của từng giai đoạn trong đơn trễ (khoảng tin cậy 95%)

Vận chuyển **56–84%** Người bán chuẩn bị **11–19%** Ngày cam kết **4–23%** Duyệt thanh toán **1–2%** 0% 25% 50% 75% 100%

###### Vận chuyển đứng đầu ở 500/500 lần lấy mẫu. Giá trị thật là khác biệt giữa các tuyến (SP→RJ ~90% do vận chuyển;

###### SP→SP có phần chuẩn bị và ngày cam kết đáng kể). Đây là nhãn mô tả, không phải nhân quả.

-- page 11 --

FFeeaassiibbllee ccuutt

Mức rút của giai đoạn = thời gian trung bình của tuyến

##### P25

mức đối chiếu − P25 của nhóm đối chiếu. (nhóm tương đồng) Chỉ xét tuyến từ 100 đơn trở lên. Mô phỏng từng đơn: ngày trễ − mức rút (không vượt quá thời gian thực của giai đoạn). Đơn hết trễ khi tổng mức rút lớn hơn ngày trễ đếm

###### Mô phỏng →

số đơn tránh được.

###### từng đơn

Khoảng tin cậy: bootstrap 300 lần.

-- page 12 --

PPrroommiissee && SSeelllleerr **Promise policy Seller scorecard** Chia theo ô: tuyến × nhóm khối lượng Chỉ xét đơn có một người bán. (chỉ ô đủ mẫu). Phân loại bằng khoảng Wilson: ưu tiên, Ngày cần cam kết = phân vị 95 thời gian ổn định, cần thêm dữ liệu. giao. Xếp theo mức đóng góp vào số đơn trễ. So ngày cam kết hiện tại với mức cần: Chỉ là liên hệ, chưa hiệu chỉnh theo chặt, hợp lý hay rộng. tuyến. Đổi định nghĩa trễ, không rút ngắn thời gian giao.

-- page 13 --

DDeecciissiioonn BBrriieeff

**Tuyến (5 tuyến đầu)** 2.352 đơn-tuyến ước tính tránh được **Thanh toán (cắt duyệt)** 114 đơn tránh được **Chính sách cam kết** 1.069 đơn-tuyến được phân loại lại là đúng hạn **Người bán (5 người đầu)** ~220 đơn trễ vượt mức hệ thống (chỉ là liên hệ) **Cần thêm dữ liệu** 5 tuyến mẫu nhỏ: cần thu thập thêm đơn

###### Không cộng số giữa các nhóm: các nhóm chồng lấn trên cùng các đơn trễ.

-- page 14 --

# DDEEMMOO

-- page 15 --

## ĐĐáánnhh ggiiáá vvàà hhạạnn cchhếế

# 16/19

#### Backtest 19 kỳ: nhóm gắn cờ trễ cao hơn ở 16/19 kỳ. kỳ nhóm gắn cờ trễ cao

#### So với mốc “through”: khoảng tin cậy [−0,50; +2,52] chứa 0, hơn chưa đủ bằng chứng DSS vượt trội.

#### Chỉ là tương quan: không có suy luận nhân quả, chi phí hay ROI.

#### Mục tiêu P25 tham vọng; số tuyến gắn cờ dao động 6–21 theo ngưỡng.

# +8,28

#### điểm % chênh lệch trễ (backtest)

-- page 16 --

# THANK YOU FOR LISTENING

-- page 18 --
