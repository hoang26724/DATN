# 🤖 HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH

### Đồ án tốt nghiệp – Nghiên cứu, thiết kế và phát triển robot thu gom bóng Pickleball tự động

<p align="center">
  <img src="https://img.shields.io/badge/Đồ%20án-Tốt%20nghiệp-blue?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Nền%20tảng-Raspberry%20Pi-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Trí%20tuệ%20nhân%20tạo-YOLO-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Vi%20điều%20khiển-ESP32-orange?style=for-the-badge" />
</p>

## 📌 1. Giới thiệu dự án

**Hệ thống máy gom bóng Pickleball tự hành thông minh** là đề tài nghiên cứu và phát triển robot có khả năng phát hiện, nhận diện và thu gom bóng Pickleball trên sân.

Hệ thống ứng dụng công nghệ thị giác máy tính (Computer Vision), trí tuệ nhân tạo (AI), hệ thống nhúng và điều khiển động cơ nhằm xây dựng một robot hỗ trợ quá trình thu gom bóng tự động.

**Các chức năng và định hướng phát triển chính:**

- Nhận diện bóng Pickleball bằng mô hình YOLO.
- Phát hiện người nhằm đảm bảo an toàn trong quá trình robot hoạt động.
- Xử lý hình ảnh và điều phối hoạt động thông qua Raspberry Pi.
- Điều khiển động cơ và cơ cấu chấp hành bằng ESP32.
- Xây dựng ứng dụng Flutter phục vụ điều khiển robot ở chế độ thủ công.
- Thiết kế mạch điện tử, PCB và tích hợp các module phần cứng.
- Nghiên cứu phương pháp định vị, di chuyển và thu gom bóng tự động.

## 🛠️ 2. Công nghệ và phần cứng sử dụng

| Thành phần | Công nghệ / Thiết bị |
|---|---|
| Bộ xử lý trung tâm | Raspberry Pi 5 |
| Bộ điều khiển động cơ | ESP32 |
| Nhận diện đối tượng | YOLO11N |
| Ngôn ngữ lập trình | Python, C/C++ |
| Ứng dụng di động | Flutter |
| Giao tiếp hệ thống | Wi-Fi,bluetooth, UART(đã bỏ), usb serial |
| Mạch điều khiển động cơ | TB6612FNG |
| Mạch nguồn | XL6009, MT3608(đã bỏ) |
| Thiết kế mạch điện | Altium Designer |
| Thiết kế cơ khí | AutoCAD |

## 📂 3. Cấu trúc thư mục dự án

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

## 📅 4. Tiến độ thực hiện dự án

Quá trình phát triển được chia thành các giai đoạn nghiên cứu, thiết kế, tích hợp và thử nghiệm hệ thống.

### Giai đoạn 1 – Phát triển AI và mô phỏng hệ thống

#### Tuần 04 – Kiểm tra Raspberry Pi và huấn luyện mô hình AI

**Nội dung thực hiện:**

- Kiểm tra và thiết lập môi trường hoạt động trên Raspberry Pi.
- Nghiên cứu và huấn luyện mô hình YOLO nhận diện bóng Pickleball.
- Đánh giá khả năng nhận diện của mô hình trên dữ liệu thử nghiệm.

**Video thử nghiệm:**

[🎥 Kiểm tra Raspberry Pi và huấn luyện mô hình nhận diện bóng Pickleball](https://github.com/user-attachments/assets/dea8821f-c263-4c26-93fc-3575cc94b2eb)

#### Tuần 05–06 – Nhận diện người và bóng Pickleball trên Raspberry Pi

**Nội dung thực hiện:**

- Triển khai mô hình nhận diện bóng Pickleball trên Raspberry Pi.
- Nghiên cứu và tích hợp chức năng phát hiện người.
- Kiểm tra khả năng xử lý hình ảnh và nhận diện nhiều đối tượng trong cùng một khung hình.

**Video thử nghiệm:**

[🎥 Nhận diện người và bóng Pickleball trên Raspberry Pi](https://github.com/user-attachments/assets/49fac109-8aab-4fd2-b3aa-436fa5dca9bb)

#### Tuần 07 – Mô phỏng hoạt động của robot

**Nội dung thực hiện:**

- Nghiên cứu nguyên lý hoạt động và cơ cấu di chuyển của robot.
- Mô phỏng chuyển động và kiểm tra phương án bố trí hệ thống.
- Đánh giá phương án thiết kế trước khi triển khai phần cứng thực tế.

**Video mô phỏng:**

[🎥 Mô phỏng hoạt động của robot](https://github.com/user-attachments/assets/4e8b72dc-ee59-4841-8160-19f2ae6cd726)

### Giai đoạn 2 – Thiết kế mạch điện và tích hợp phần cứng

#### Tuần 08 – Nghiên cứu sơ đồ nguyên lý các linh kiện điện tử

**Nội dung thực hiện:**

Nghiên cứu nguyên lý hoạt động, cấu trúc chân, sơ đồ nguyên lý và phương pháp kết nối của các linh kiện điện tử được sử dụng trong hệ thống.

**1. Mạch Relay**

Nghiên cứu mạch điều khiển Relay, nguyên lý đóng/ngắt và phương pháp điều khiển tải.

![Relay Module Schematic](https://github.com/user-attachments/assets/ada42aae-169e-4cab-aecb-1c96b9dceb07)

**2. Mạch điều khiển động cơ TB6612FNG**

Nghiên cứu nguyên lý điều khiển động cơ DC, chức năng các chân điều khiển và phương pháp kết nối với vi điều khiển.

![TB6612FNG Schematic](https://github.com/user-attachments/assets/8562d278-cb81-40d6-8397-d42fb92a4006)

Tài liệu tham khảo: [Datasheet TB6612FNG](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)

**3. Mạch chuyển đổi nguồn XL6009**

Tìm hiểu nguyên lý chuyển đổi điện áp, cấu hình mạch và ứng dụng trong hệ thống cấp nguồn.

![XL6009 Schematic](https://github.com/user-attachments/assets/9d662dd4-d9d7-4fa9-a1d5-04341955d2eb)

Tài liệu tham khảo: [Datasheet XL6009](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf)

**4. Mạch tăng áp MT3608**

Nghiên cứu nguyên lý hoạt động của module tăng áp DC-DC và phương án sử dụng trong hệ thống nguồn.

![MT3608 Schematic](https://github.com/user-attachments/assets/59aa173f-4521-4b4d-9a8a-d29d945d15ea)

Tài liệu tham khảo: [Datasheet MT3608](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf)

#### Tuần 09 – Kết nối và tích hợp các module phần cứng

**Nội dung thực hiện:**

- Xây dựng sơ đồ kết nối tổng thể giữa các module điện tử.
- Xác định đường cấp nguồn và tín hiệu điều khiển.
- Kiểm tra tính tương thích giữa các linh kiện.
- Hoàn thiện phương án kết nối các khối chức năng của hệ thống.

**Sơ đồ kết nối các module:**

![Hardware Module Integration](https://github.com/user-attachments/assets/25025c7c-839e-40c9-b697-a9c1152d3fa9)

#### Tuần 10 – Bố trí linh kiện và lắp ráp robot

**1. Bố trí linh kiện**

Tiến hành sắp xếp và xác định vị trí lắp đặt các module trên hệ thống, đảm bảo sự thuận tiện trong quá trình kết nối, vận hành và bảo trì.

![Component Arrangement](https://github.com/user-attachments/assets/3676f88a-8b22-472e-9013-917030f6fa7e)

**2. Lắp ráp khung xe**

Tiến hành lắp ráp các bộ phận cơ khí và tích hợp các thành phần phần cứng lên khung xe.

![Robot Assembly 1](https://github.com/user-attachments/assets/8b9141c9-c374-442d-9d91-ac0a5a73fb21)

![Robot Assembly 2](https://github.com/user-attachments/assets/b894ea78-e3ec-43f9-9399-640d5b2b9d9d)

#### Tuần 11 – Chỉnh sửa sơ đồ nguyên lý và thử nghiệm điều khiển thủ công

**1. Chỉnh sửa và tối ưu sơ đồ nguyên lý**

Rà soát và điều chỉnh sơ đồ nguyên lý nhằm cải thiện kết nối, bố trí linh kiện và hoàn thiện thiết kế mạch điện.

![Optimized Schematic](https://github.com/user-attachments/assets/8104a355-f3aa-4de2-8f71-a2d47278202d)

**2. Thử nghiệm điều khiển robot ở chế độ thủ công**

Triển khai và thử nghiệm chức năng điều khiển thủ công, cho phép người dùng điều khiển hướng di chuyển của robot thông qua ứng dụng di động.

Các thao tác điều khiển bao gồm:

- Tiến về phía trước.
- Lùi về phía sau.
- Rẽ trái.
- Rẽ phải.
- Dừng robot.

**Video thử nghiệm:**

[🎥 Thử nghiệm điều khiển robot ở chế độ thủ công](https://github.com/user-attachments/assets/90931f09-73d8-42c9-8ba3-23b202438503)

**Giao diện ứng dụng điều khiển:**

![Flutter Control Application](https://github.com/user-attachments/assets/8f58f09b-1d87-4a23-8bbd-aeeef55fbcc2)

#### Tuần 12 – Đi dây mạch PCB và phủ đồng

**Nội dung thực hiện:**

- Tiến hành đi dây kết nối các linh kiện trên PCB.
- Thiết lập và tối ưu đường mạch theo các nguyên tắc thiết kế PCB.
- Thực hiện phủ đồng (Copper Pour).
- Kiểm tra khoảng cách, kết nối và các lỗi thiết kế.

**Quá trình thiết kế PCB:**

![PCB Routing 1](https://github.com/user-attachments/assets/7aa2c45c-7415-4070-8c66-615be670fd44)

![PCB Routing 2](https://github.com/user-attachments/assets/560cc3cf-2b17-48b2-93ae-ac1287035070)

![PCB Copper Pour](https://github.com/user-attachments/assets/a920e766-cedc-461e-9155-b443fec4dd4a)

#### Tuần 13 – Chỉnh sửa và hoàn thiện thiết kế PCB

Tiến hành rà soát và điều chỉnh thiết kế sơ đồ nguyên lý (Schematic) và mạch in (PCB) nhằm cải thiện cách bố trí linh kiện, đường dẫn tín hiệu và khả năng tích hợp phần cứng.

**Sơ đồ nguyên lý (Schematic):**

![Schematic Revision](https://github.com/user-attachments/assets/3ee55a95-d232-4a8e-a4a0-9d0757863ce8)

**Thiết kế mạch in (PCB):**

![PCB Layout 1](https://github.com/user-attachments/assets/0a391704-f2ac-4748-bf5f-f6ade093fec8)

![PCB Layout 2](https://github.com/user-attachments/assets/3f910754-ab9c-45d0-8e24-b173694e13d4)

![PCB Layout 3](https://github.com/user-attachments/assets/00b1318c-7f13-4291-b336-57ca8ba10125)

![PCB Layout 4](https://github.com/user-attachments/assets/7e5bb46c-2917-4b7b-8441-4481026b5fc5)

### Giai đoạn 3 – Hoàn thiện cơ khí và tích hợp hệ thống

#### Tuần 14 + Tuần 15 – Hoàn thiện khung cơ khí robot

**Nội dung thực hiện:**

- Hoàn thiện khung cơ khí của robot.
- Kiểm tra vị trí lắp đặt các module và cơ cấu chuyển động.
- Chuẩn bị cho quá trình tích hợp phần cứng và thử nghiệm thực tế.

**Hình ảnh khung xe sau khi hoàn thiện:**

![Robot Chassis 1](https://github.com/user-attachments/assets/c9efab96-890d-4fc6-ad98-cc532236b336)

![Robot Chassis 2](https://github.com/user-attachments/assets/661d5175-8770-4813-90b2-65b7cf8b480d)

#### Tuần 16 – Tích hợp các thành phần của hệ thống

**Nội dung thực hiện:**

Thiết lập camera: 
-	Hiển thị tốc độ khung hình và số lượng bóng cần để hút,
-	Chia màn hình thành 2 phần “màn hình 1 và màn hình 2” khi banh nằm ở màn hình 1 thì khung của trái banh sẽ là màu xanh và banh nằm ở màn hình 2 thì khung trái banh sẽ là màu vàng.
-	Đánh số trái banh từ dưới lên trên tương đương đánh số trái banh từ xa đến gần, đông thời hiển thị tỉ lệ nhận diện banh.
-	Chỉ có duy nhất 1 tâm và gán tâm cho trái banh có số nhỏ nhất.
Điều kiện 1: Khi tâm của bóng nằm ở màn hình số 1 => xe sẽ điều khiển trái phải sao cho tâm bóng hướng vào cột ở giữa => tiến lên hút bóng.
Điều kiện 2: Khi tâm của bóng nằm ở màn hình số 2 => xe sẽ điều khiển trái phải sao cho tâm bóng hướng vào cột ở giữa => tiến đến sao cho bóng nằm ở màn hình số 1 => áp dụng điều kiện 1.

**Hình ảnh khung xe sau khi hoàn thiện:**

<img width="953" height="719" alt="image" src="https://github.com/user-attachments/assets/0e68aaac-9786-4f45-8ca3-df920b1e7eb1" />




#### Tuần 17 + Tuần 18 – Phát triển chức năng di chuyển tự hành
**Nội dung thực hiện:**
- Quy ước vùng/canh giữa: bóng số 1 quyết định điều khiển; vùng 1 (khung xanh), vùng 2 (khung vàng) gồm 2.1 và 2.2; 2 vạch dọc ±5°.
- Điều kiện 1 (khung xanh – vùng 1):
  - Lệnh 1: tâm bóng ngoài 2 đường song song → quay trái/phải tại chỗ 50%; quay liên tục 10 s → 70%, 15 s → 60%; vào tâm/mất bóng → dừng quay, lần sau trở lại 50%.
  - Lệnh 2: tâm bóng trong 2 đường → dừng xe 1,0 s → tiến 50% trong 2 s → lùi 50% trong 2 s → dừng xe; chỉ lặp lại sau khi bóng ra khỏi tâm rồi vào lại.
- Điều kiện 2 (khung vàng – vùng 2.1/2.2):
  - Lệnh 1: quay tìm bóng trái/phải như trên.
  - Lệnh 2: vùng 2.2 tiến 70%; vùng 2.1 tiến 40%; tại 2.1 sau 8 s liên tục chưa sang khung xanh → 50% trong 1 s rồi trả ngay về 40%, lặp chu kỳ 40% 8 s → 50% 1 s; chuyển 2.2 ↔ 2.1 chỉ đổi tốc độ, không dừng/canh giữa lại; sang vùng 1 → dừng tiến rồi chuyển sang Điều kiện 1; lệch tâm/mất bóng → dừng tiến rồi quay hoặc chờ.
- Quy tắc thực thi chung: nhịp tiến/lùi 2 s gửi lệnh liên tục mỗi khung hình và không đổi theo bóng; khi rảnh không có bóng thì không quay/tiến; hút bật khi có bóng, giữ 2 s sau khi mất bóng, gửi lại mỗi 0,2 s; relay bật suốt thời gian chạy, gửi lại mỗi 0,2 s.

**Hình ảnh sau khi thực thiện:**


https://github.com/user-attachments/assets/24972a12-b335-46a9-b6ca-4ed26a647962



https://github.com/user-attachments/assets/7b9634a9-0f95-4c8d-88c0-339bbbd59201






#### Tuần 19 – Kiểm thử và tối ưu hệ thống

**Nội dung thực hiện:**
- Quy ước vùng / căn giữa: bóng số 1, vùng 1 (khung xanh), vùng 2 (khung vàng) gồm 2.1 và 2.2, 2 vạch ±5°.
- + Điều kiện 1: (khung bóng màu xanh)
  - Lệnh 1: tâm bóng ngoài 2 đường song song → quay trái/phải tìm bóng; ghi rõ vòng lặp (50% trong 5 s -> 60% trong 5 s -> 70% trong 5 s ->lặp lại từ 50%); vào giữa/mất bóng thì dừng và lần sau quay lại từ 50%.
  - Lệnh 2: tâm bóng trong 2 đường → dừng 1,0 s → tiến 50% trong 2 s → lùi 50% trong 2 s → dừng; chỉ lặp lại sau khi bóng ra khỏi tâm rồi vào lại.
- + Điều kiện 2: (khung bóng màu vàng - vùng 2.1/2.2)
  - Lệnh 1: quay tìm bóng với cùng vòng lặp 50% 5 s → 60% 5 s → 70% 5 s, dùng chung cho cả 2 vùng và điều kiện 1.
  - Lệnh 2: dừng 0,5 s; vùng 2.2 tiến 70% liên tục; vùng 2.1 tiến 40% với vòng lặp (40% trong 4 s -> 50% trong 2 s -> trả ngay về 40% -> lặp lại); chuyển 2.2 ↔ 2.1 chỉ đổi tốc độ, không dừng; sang vùng 1 dừng tiến và chuyển điều kiện 1; lệch tâm/mất bóng dừng tiến rồi quay tìm bóng.
- Thứ tự xử lý / quy tắc chung: quy trình mỗi khung hình, gửi lại lệnh tiến/lùi mỗi khung hình, trạng thái rảnh, hút bóng G1 mỗi 0,2 s và giữ 2,0 s sau khi mất bóng rồi G0, không bật relay GPIO 32 (Y1/Y0), giao thức USB serial, quy tắc overlay (màu vàng, 2 dòng hiện tại + kế tiếp, mũi tên 2 chiều khi lặp, ẩn khi delay, không hiện FPS, ví dụ hiển thị cụ thể).

**Hình ảnh sau khi thực thiện:**


https://github.com/user-attachments/assets/295e7272-6eaa-4b6d-b0b2-4d18cfe439ca



#### Tuần 20 – Đánh giá và hoàn thiện đồ án

*Tiến độ sẽ được cập nhật.*

---

## 📈 5. Tổng quan tiến độ phát triển

| Hạng mục | Trạng thái |
|---|---|
| Thiết lập Raspberry Pi và huấn luyện mô hình AI | Đã triển khai / Đang hoàn thiện |
| Nhận diện người và bóng Pickleball | Đã triển khai / Đang hoàn thiện |
| Mô phỏng hoạt động robot | Đã thực hiện |
| Nghiên cứu linh kiện và mạch điện tử | Đã thực hiện |
| Kết nối và tích hợp phần cứng | Đang thực hiện |
| Lắp ráp robot | Đang thực hiện |
| Ứng dụng điều khiển thủ công | Đã triển khai |
| Thiết kế mạch PCB | Đang hoàn thiện |
| Phát triển chức năng di chuyển tự hành | Dự kiến thực hiện |
| Phát triển cơ cấu thu gom bóng | Dự kiến thực hiện |
| Kiểm thử và đánh giá toàn hệ thống | Dự kiến thực hiện |

## 📚 6. Tài liệu tham khảo

- [Datasheet TB6612FNG](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)
- [Datasheet XL6009](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf)
- [Datasheet MT3608](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf)

## 🔗 7. Kho lưu trữ dự án

**GitHub:** [hoang26724/DATN](https://github.com/hoang26724/DATN)

---

<p align="center">
  <b>ĐỒ ÁN TỐT NGHIỆP – HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH</b>
  <br>
  <i>Nghiên cứu · Thiết kế · Phát triển · Tích hợp · Kiểm thử</i>
</p>
