# 🤖 HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH

\<p align="center">
&#x20; \<b>ĐỒ ÁN TỐT NGHIỆP\</b>
&#x20; \<br>
&#x20; Nghiên cứu, thiết kế và phát triển robot thu gom bóng Pickleball tự động
\</p>

\<p align="center">
&#x20; \<img src="[https://img.shields.io/badge/Đồ%20án-Tốt%20nghiệp-blue?style=for-the-badge](https://img.shields.io/badge/Đồ%20án-Tốt%20nghiệp-blue?style=for-the-badge)" />
&#x20; \<img src="[https://img.shields.io/badge/Platform-Raspberry%20Pi-red?style=for-the-badge](https://img.shields.io/badge/Platform-Raspberry%20Pi-red?style=for-the-badge)" />
&#x20; \<img src="[https://img.shields.io/badge/AI-YOLO-green?style=for-the-badge](https://img.shields.io/badge/AI-YOLO-green?style=for-the-badge)" />
&#x20; \<img src="[https://img.shields.io/badge/MCU-ESP32-orange?style=for-the-badge](https://img.shields.io/badge/MCU-ESP32-orange?style=for-the-badge)" />
\</p>

---

## 1. Giới thiệu dự án

**Hệ thống máy gom bóng Pickleball tự hành thông minh** là đề tài nghiên cứu và phát triển robot có khả năng phát hiện, nhận diện và thu gom bóng Pickleball trên sân.

Hệ thống kết hợp công nghệ thị giác máy tính (Computer Vision), trí tuệ nhân tạo (AI), hệ thống nhúng và điều khiển động cơ nhằm xây dựng một giải pháp hỗ trợ thu gom bóng tự động, giảm thao tác thủ công và nâng cao hiệu quả sử dụng trong quá trình luyện tập thể thao.

### Các chức năng chính

- Nhận diện bóng Pickleball bằng mô hình YOLO.
- Phát hiện người thông qua xử lý hình ảnh nhằm hỗ trợ đảm bảo an toàn khi robot hoạt động.
- Xử lý hình ảnh và đưa ra quyết định điều khiển thông qua Raspberry Pi.
- Điều khiển động cơ và cơ cấu chấp hành bằng ESP32.
- Xây dựng ứng dụng Flutter phục vụ điều khiển robot ở chế độ thủ công.
- Thiết kế mạch điện tử, PCB và tích hợp các module phần cứng.
- Phát triển thuật toán điều khiển hướng di chuyển và tiếp cận bóng.
- Nghiên cứu và triển khai cơ cấu thu gom bóng tự động.

## 2. Công nghệ và phần cứng sử dụng

| Thành phần            | Công nghệ / Thiết bị |
| --------------------- | -------------------- |
| Bộ xử lý trung tâm    | Raspberry Pi 5       |
| Bộ điều khiển động cơ | ESP32                |
| Nhận diện đối tượng   | YOLO                 |
| Ngôn ngữ lập trình    | Python, C/C++        |
| Ứng dụng điều khiển   | Flutter              |
| Giao tiếp hệ thống    | Wi-Fi, UART          |
| Driver động cơ        | TB6612FNG            |
| Module nguồn          | XL6009, MT3608       |
| Thiết kế mạch điện    | Altium Designer      |
| Thiết kế cơ khí       | AutoCAD              |

## 3. Cấu trúc thư mục dự án

```text
DATN/
├── Altium_Project_DATN/   # Thiết kế sơ đồ nguyên lý và PCB
├── esp32/                 # Chương trình điều khiển ESP32
├── flutter/               # Ứng dụng điều khiển robot
├── raspberry/             # Xử lý hình ảnh và AI trên Raspberry Pi
├── AGENTS.md
├── Autocad.dxf            # Bản vẽ thiết kế cơ khí
├── Autocad.pdf            # Bản vẽ thiết kế dạng PDF
├── Ke Hoach Thuc hien DATN.docx
└── README.md
```

---

# 4. TIẾN ĐỘ PHÁT TRIỂN DỰ ÁN

Quá trình thực hiện đồ án được chia thành các giai đoạn nghiên cứu, thiết kế, phát triển phần mềm, chế tạo phần cứng và tích hợp hệ thống. Nội dung dưới đây ghi nhận quá trình triển khai và kết quả thực hiện theo từng tuần.

## GIAI ĐOẠN 1 – NGHIÊN CỨU AI VÀ MÔ PHỎNG HỆ THỐNG

### Tuần 04 – Kiểm tra Raspberry Pi và huấn luyện mô hình AI

**Nội dung thực hiện:**

- Thiết lập và kiểm tra môi trường hoạt động trên Raspberry Pi.
- Nghiên cứu quy trình xây dựng dữ liệu và huấn luyện mô hình YOLO.
- Huấn luyện mô hình nhận diện bóng Pickleball.
- Kiểm tra khả năng nhận diện và đánh giá kết quả trên dữ liệu thử nghiệm.

**Video thực nghiệm:**

[🎥 Kiểm tra Raspberry Pi và huấn luyện mô hình nhận diện bóng Pickleball](https://github.com/user-attachments/assets/dea8821f-c263-4c26-93fc-3575cc94b2eb)

### Tuần 05–06 – Phát triển chức năng nhận diện người và bóng Pickleball

**Nội dung thực hiện:**

- Triển khai mô hình nhận diện bóng Pickleball trên Raspberry Pi.
- Nghiên cứu và tích hợp chức năng phát hiện người.
- Kiểm tra khả năng nhận diện đồng thời người và bóng trong cùng một khung hình.
- Đánh giá khả năng xử lý hình ảnh và tính ổn định của mô hình trên thiết bị.

**Video thực nghiệm:**

[🎥 Nhận diện người và bóng Pickleball trên Raspberry Pi](https://github.com/user-attachments/assets/49fac109-8aab-4fd2-b3aa-436fa5dca9bb)

### Tuần 07 – Mô phỏng hoạt động của robot

**Nội dung thực hiện:**

- Nghiên cứu nguyên lý hoạt động và cơ cấu di chuyển của robot.
- Xây dựng mô hình mô phỏng chuyển động.
- Kiểm tra phương án bố trí và khả năng vận hành của hệ thống.
- Đánh giá phương án thiết kế trước khi triển khai phần cứng thực tế.

**Video mô phỏng:**

[🎥 Mô phỏng hoạt động của robot](https://github.com/user-attachments/assets/4e8b72dc-ee59-4841-8160-19f2ae6cd726)

---

## GIAI ĐOẠN 2 – NGHIÊN CỨU, THIẾT KẾ MẠCH ĐIỆN VÀ CHẾ TẠO PHẦN CỨNG

### Tuần 08 – Nghiên cứu sơ đồ nguyên lý các linh kiện điện tử

**Mục tiêu:** Tìm hiểu nguyên lý hoạt động, cấu trúc chân, sơ đồ kết nối và phương pháp sử dụng các linh kiện điện tử trong hệ thống.

**1. Module Relay**

Nghiên cứu nguyên lý đóng/ngắt của Relay, cấu trúc mạch điều khiển và phương pháp sử dụng Relay để điều khiển tải.



**2. Module điều khiển động cơ TB6612FNG**

Tìm hiểu nguyên lý điều khiển động cơ DC, chức năng các chân đầu vào, đầu ra và phương pháp giao tiếp với vi điều khiển.



Tài liệu kỹ thuật: [TB6612FNG Datasheet](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)

**3. Module chuyển đổi nguồn XL6009**

Nghiên cứu nguyên lý chuyển đổi điện áp DC-DC, cấu hình mạch và ứng dụng trong hệ thống cấp nguồn.



Tài liệu kỹ thuật: [XL6009 Datasheet](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf)

**4. Module tăng áp MT3608**

Tìm hiểu nguyên lý hoạt động của mạch tăng áp DC-DC, cấu trúc linh kiện và phương án ứng dụng trong hệ thống nguồn.



Tài liệu kỹ thuật: [MT3608 Datasheet](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf)

### Tuần 09 – Xây dựng sơ đồ kết nối và tích hợp các module

**Nội dung thực hiện:**

- Xây dựng sơ đồ kết nối tổng thể giữa các module điện tử.
- Xác định đường cấp nguồn và tín hiệu điều khiển cho từng khối chức năng.
- Xác định phương án kết nối giữa các linh kiện và module.
- Kiểm tra tính tương thích và hoàn thiện sơ đồ nguyên lý tổng thể.

**Sơ đồ kết nối hệ thống:**



### Tuần 10 – Bố trí linh kiện và lắp ráp robot

**1. Bố trí linh kiện**

Tiến hành sắp xếp và xác định vị trí lắp đặt các module trên hệ thống. Quá trình bố trí hướng đến sự hợp lý trong kết nối điện, phân bổ không gian và thuận tiện cho việc lắp ráp, vận hành.



**2. Lắp ráp khung xe**

Triển khai lắp ráp các bộ phận cơ khí, bố trí các thành phần phần cứng và kiểm tra khả năng lắp đặt của các module trên khung xe.





### Tuần 11 – Tối ưu sơ đồ nguyên lý và thử nghiệm điều khiển thủ công

**1. Chỉnh sửa và tối ưu sơ đồ nguyên lý**

- Rà soát các kết nối trong sơ đồ nguyên lý.
- Điều chỉnh cách bố trí linh kiện.
- Kiểm tra các đường cấp nguồn và tín hiệu điều khiển.
- Hoàn thiện sơ đồ phục vụ quá trình thiết kế PCB.



**2. Triển khai chức năng điều khiển thủ công**

Xây dựng và thử nghiệm chức năng điều khiển robot thông qua ứng dụng di động Flutter.

Các thao tác điều khiển bao gồm:

| Chức năng | Mô tả                                    |
| --------- | ---------------------------------------- |
| Tiến      | Điều khiển robot di chuyển về phía trước |
| Lùi       | Điều khiển robot di chuyển về phía sau   |
| Trái      | Điều khiển robot rẽ trái                 |
| Phải      | Điều khiển robot rẽ phải                 |
| Dừng      | Dừng hoạt động của động cơ               |

**Video thử nghiệm:**

[🎥 Thử nghiệm điều khiển robot ở chế độ thủ công](https://github.com/user-attachments/assets/90931f09-73d8-42c9-8ba3-23b202438503)

**Giao diện ứng dụng điều khiển:**



### Tuần 12 – Thiết kế mạch PCB: Đi dây và phủ đồng

**Nội dung thực hiện:**

- Chuyển đổi sơ đồ nguyên lý sang thiết kế mạch in PCB.
- Sắp xếp và bố trí linh kiện trên PCB.
- Tiến hành đi dây kết nối giữa các linh kiện.
- Thiết lập và tối ưu đường mạch theo các nguyên tắc thiết kế PCB.
- Thực hiện phủ đồng (Copper Pour).
- Kiểm tra khoảng cách, kết nối và các lỗi thiết kế.

**Quá trình thiết kế PCB:**







### Tuần 13 – Chỉnh sửa và hoàn thiện thiết kế PCB

**Nội dung thực hiện:**

- Rà soát và điều chỉnh sơ đồ nguyên lý (Schematic).
- Kiểm tra lại kết nối giữa các linh kiện.
- Điều chỉnh vị trí và hướng bố trí linh kiện trên PCB.
- Chỉnh sửa đường mạch nhằm cải thiện khả năng kết nối và bố trí tổng thể.
- Tiếp tục hoàn thiện thiết kế phục vụ quá trình chế tạo và tích hợp phần cứng.

**Sơ đồ nguyên lý (Schematic):**



**Thiết kế mạch in (PCB):**









---

## GIAI ĐOẠN 3 – HOÀN THIỆN CƠ KHÍ VÀ PHÁT TRIỂN THUẬT TOÁN ĐIỀU KHIỂN

### Tuần 14 – Hoàn thiện thiết kế và chuẩn bị tích hợp

Tiếp tục rà soát các hạng mục thiết kế, chuẩn bị phần cứng và hoàn thiện các công việc cần thiết cho quá trình lắp ráp, tích hợp và thử nghiệm robot.

### Tuần 15 – Hoàn thiện khung cơ khí robot

**Nội dung thực hiện:**

- Hoàn thiện kết cấu khung cơ khí của robot.
- Kiểm tra vị trí lắp đặt các module điện tử và cơ cấu chuyển động.
- Rà soát không gian bố trí linh kiện trên khung xe.
- Chuẩn bị nền tảng cơ khí phục vụ quá trình tích hợp và thử nghiệm hệ thống.

**Hình ảnh khung xe:**





### Tuần 16 – Tích hợp camera và xây dựng thuật toán xử lý hình ảnh

**Mục tiêu:** Xây dựng giao diện giám sát và thuật toán xử lý vị trí bóng Pickleball, làm cơ sở để đưa ra các lệnh điều khiển chuyển động cho robot.

**1. Xây dựng giao diện giám sát camera**

Triển khai các thông tin hiển thị trên giao diện camera:

- Hiển thị tốc độ xử lý khung hình (FPS).
- Hiển thị số lượng bóng được phát hiện và số lượng bóng cần thu gom.
- Chia khung hình thành hai khu vực nhận diện:
  - Vùng 1: Khung nhận diện màu xanh.
  - Vùng 2: Khung nhận diện màu vàng.
- Đánh số thứ tự các quả bóng từ dưới lên trên, tương ứng với thứ tự ưu tiên từ gần đến xa.
- Hiển thị tỷ lệ tin cậy (Confidence) của từng đối tượng được nhận diện.
- Xác định duy nhất một tâm điều khiển, được gán cho quả bóng có số thứ tự nhỏ nhất.

**2. Xây dựng điều kiện điều khiển dựa trên vị trí bóng**

Thuật toán xác định hướng di chuyển dựa trên vị trí tâm của quả bóng được ưu tiên.

**Điều kiện 1 – Bóng nằm trong vùng 1 (khung xanh):**

- Điều khiển robot quay trái hoặc phải để đưa tâm bóng về vị trí cột giữa của khung hình.
- Khi bóng đạt vị trí mục tiêu, robot tiến về phía trước để tiếp cận và thu gom bóng.

**Điều kiện 2 – Bóng nằm trong vùng 2 (khung vàng):**

- Điều khiển robot quay trái hoặc phải để đưa tâm bóng về vị trí cột giữa.
- Điều chỉnh hướng di chuyển để đưa bóng từ vùng 2 sang vùng 1.
- Khi bóng đi vào vùng 1, chuyển sang thực hiện Điều kiện 1.

**Hình ảnh giao diện xử lý camera:**



### Tuần 17–18 – Phát triển và tối ưu thuật toán điều khiển di chuyển tự hành

**Mục tiêu:** Xây dựng thuật toán điều khiển robot dựa trên vị trí tương đối của bóng trong khung hình camera, kết hợp điều khiển hướng quay, tốc độ tiến và cơ cấu thu gom.

#### 1. Phân chia vùng nhận diện và xác định đối tượng điều khiển

- Quả bóng có số thứ tự 1 được lựa chọn làm đối tượng điều khiển chính.
- Vùng 1: Khung nhận diện màu xanh.
- Vùng 2: Khung nhận diện màu vàng, được chia thành hai khu vực 2.1 và 2.2.
- Thiết lập hai đường giới hạn dọc lệch ±5° để xác định vùng sai lệch tâm của bóng.
- Tâm của bóng được sử dụng làm cơ sở xác định hướng điều khiển robot.

#### 2. Điều khiển khi bóng nằm trong vùng 1 (khung xanh)

**Lệnh 1 – Điều chỉnh hướng quay**

Khi tâm bóng nằm ngoài hai đường giới hạn:

- Xác định hướng quay trái hoặc phải dựa trên vị trí lệch của tâm bóng.
- Ban đầu, robot quay tại chỗ với tốc độ 50%.
- Nếu quá trình quay liên tục đạt 10 giây, điều chỉnh tốc độ lên 70%.
- Nếu quá trình quay liên tục đạt 15 giây, giảm tốc độ xuống 60%.
- Khi tâm bóng đi vào vùng giới hạn hoặc không còn phát hiện bóng, robot dừng quay.
- Khi bắt đầu một chu kỳ điều chỉnh mới, tốc độ quay được thiết lập lại 50%.

**Lệnh 2 – Điều khiển tiến và lùi**

Khi tâm bóng nằm trong hai đường giới hạn:

1. Dừng robot trong 1 giây.
2. Điều khiển robot tiến với tốc độ 50% trong 2 giây.
3. Điều khiển robot lùi với tốc độ 50% trong 2 giây.
4. Dừng robot sau khi hoàn thành chu trình.

Chu trình chỉ được thực hiện lại khi bóng rời khỏi vùng tâm và sau đó đi vào vùng tâm một lần nữa.

#### 3. Điều khiển khi bóng nằm trong vùng 2 (khung vàng)

Vùng 2 được chia thành hai khu vực 2.1 và 2.2 nhằm điều chỉnh tốc độ di chuyển của robot theo vị trí của bóng.

**Lệnh 1 – Điều chỉnh hướng quay**

- Xác định hướng quay trái hoặc phải dựa trên vị trí tâm bóng.
- Áp dụng nguyên tắc điều chỉnh tốc độ quay tương tự vùng 1.
- Khi bóng được đưa về vị trí phù hợp, chuyển sang điều khiển tiến.

**Lệnh 2 – Điều khiển tốc độ tiến**

| Khu vực             | Điều kiện điều khiển                               |
| ------------------- | -------------------------------------------------- |
| Vùng 2.2            | Robot tiến với tốc độ 70%.                         |
| Vùng 2.1            | Robot tiến với tốc độ 40%.                         |
| Vùng 2.1 sau 8 giây | Tăng tốc lên 50% trong 1 giây, sau đó trở lại 40%. |

**Nguyên tắc chuyển đổi giữa các vùng:**

- Khi bóng di chuyển từ vùng 2.2 sang vùng 2.1 hoặc ngược lại, robot chỉ thay đổi tốc độ tiến tương ứng, không dừng lại để thực hiện lại quá trình căn giữa.
- Nếu bóng di chuyển từ vùng 2 sang vùng 1, robot dừng tiến và chuyển sang thực hiện thuật toán điều khiển tại vùng 1.
- Nếu tâm bóng bị lệch khỏi vùng điều khiển hoặc không còn phát hiện bóng, robot dừng tiến và chuyển sang trạng thái quay tìm bóng hoặc chờ.

**Chu kỳ điều chỉnh tốc độ tại vùng 2.1:**

- Tiến với tốc độ 40% trong 8 giây.
- Tăng tốc lên 50% trong 1 giây.
- Trở lại tốc độ 40%.
- Tiếp tục lặp lại chu kỳ khi bóng vẫn nằm trong vùng 2.1.

#### 4. Quy tắc điều khiển chung của hệ thống

Để đảm bảo quá trình điều khiển được thực hiện thống nhất, hệ thống áp dụng các quy tắc sau:

**Điều khiển chuyển động:**

- Trong chu trình tiến/lùi, lệnh điều khiển được gửi liên tục theo từng khung hình.
- Thời gian tiến và lùi được duy trì theo chu kỳ 2 giây, không thay đổi theo sự dịch chuyển của bóng trong chu trình.
- Khi không phát hiện bóng, robot không tự động thực hiện lệnh quay hoặc tiến.

**Điều khiển cơ cấu thu gom:**

- Bật cơ cấu hút khi phát hiện có bóng.
- Sau khi không còn phát hiện bóng, duy trì trạng thái hút thêm 2 giây.
- Lệnh điều khiển hút được gửi lại theo chu kỳ 0,2 giây.

**Điều khiển Relay:**

- Relay được duy trì ở trạng thái bật trong suốt thời gian robot hoạt động.
- Lệnh điều khiển Relay được gửi lại theo chu kỳ 0,2 giây.

**Video và hình ảnh thử nghiệm:**

[🎥 Thử nghiệm thuật toán điều khiển tự hành – 1](https://github.com/user-attachments/assets/24972a12-b335-46a9-b6ca-4ed26a647962)

[🎥 Thử nghiệm thuật toán điều khiển tự hành – 2](https://github.com/user-attachments/assets/7b9634a9-0f95-4c8d-88c0-339bbbd59201)

### Tuần 19 – Kiểm thử và tối ưu hệ thống

**Nội dung dự kiến cập nhật:**

- Kiểm tra hoạt động tổng thể của các module phần cứng.
- Đánh giá khả năng nhận diện và xử lý hình ảnh.
- Kiểm tra sự phối hợp giữa Raspberry Pi và ESP32.
- Thử nghiệm khả năng điều khiển chuyển động và cơ cấu thu gom.
- Phân tích lỗi và điều chỉnh các thông số vận hành.

*Tiến độ và kết quả thực nghiệm sẽ được cập nhật.*

### Tuần 20 – Đánh giá và hoàn thiện đồ án

**Nội dung dự kiến cập nhật:**

- Hoàn thiện tích hợp phần cứng và phần mềm.
- Kiểm tra các chức năng của hệ thống.
- Đánh giá kết quả hoạt động của robot.
- Tổng hợp kết quả nghiên cứu và thực nghiệm.
- Hoàn thiện tài liệu báo cáo và sản phẩm đồ án tốt nghiệp.

*Tiến độ sẽ được cập nhật.*

---

## 5. Tổng quan tiến độ phát triển

| Hạng mục                                | Trạng thái                     |
| --------------------------------------- | ------------------------------ |
| Thiết lập Raspberry Pi                  | Đã thực hiện                   |
| Huấn luyện mô hình nhận diện bóng YOLO  | Đã triển khai                  |
| Nhận diện người và bóng Pickleball      | Đã triển khai                  |
| Mô phỏng hoạt động robot                | Đã thực hiện                   |
| Nghiên cứu linh kiện và sơ đồ nguyên lý | Đã thực hiện                   |
| Thiết kế sơ đồ kết nối phần cứng        | Đã thực hiện                   |
| Lắp ráp khung cơ khí                    | Đã thực hiện                   |
| Phát triển ứng dụng điều khiển thủ công | Đã triển khai                  |
| Thiết kế và chỉnh sửa PCB               | Đang hoàn thiện                |
| Xây dựng thuật toán điều khiển tự hành  | Đã triển khai, tiếp tục tối ưu |
| Tích hợp và điều khiển cơ cấu thu gom   | Đang phát triển                |
| Kiểm thử và đánh giá toàn hệ thống      | Đang thực hiện                 |

## 6. Tài liệu kỹ thuật tham khảo

| Linh kiện | Tài liệu                                                                                             |
| --------- | ---------------------------------------------------------------------------------------------------- |
| TB6612FNG | [Datasheet](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)                              |
| XL6009    | [Datasheet](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf) |
| MT3608    | [Datasheet](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf)          |

## 7. Kho lưu trữ mã nguồn

**GitHub Repository:** [hoang26724/DATN](https://github.com/hoang26724/DATN)

Mã nguồn, tài liệu thiết kế, chương trình điều khiển và các thành phần của dự án được lưu trữ và cập nhật tại repository này.

---

\<p align="center">   \<b>ĐỒ ÁN TỐT NGHIỆP\</b>   \<br>   \<b>HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH\</b>   \<br>\<br>   Nghiên cứu · Thiết kế · Chế tạo · Lập trình · Tích hợp · Kiểm thử \</p>
