# 🤖 HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH

**Đồ án tốt nghiệp – Nghiên cứu, thiết kế và phát triển robot thu gom bóng Pickleball tự động**

<p align="center">
  <img src="https://img.shields.io/badge/Project-Graduation%20Thesis-blue?style=for-the-badge" alt="Graduation Thesis">
  <img src="https://img.shields.io/badge/Platform-Raspberry%20Pi-red?style=for-the-badge" alt="Raspberry Pi">
  <img src="https://img.shields.io/badge/AI-YOLO-green?style=for-the-badge" alt="YOLO">
  <img src="https://img.shields.io/badge/Controller-ESP32-orange?style=for-the-badge" alt="ESP32">
  <img src="https://img.shields.io/badge/Mobile-Flutter-blue?style=for-the-badge" alt="Flutter">
</p>

---

## 📌 1. Giới thiệu dự án

**Hệ thống máy gom bóng Pickleball tự hành thông minh** là đề tài nghiên cứu, thiết kế và phát triển robot có khả năng phát hiện, nhận diện và hỗ trợ thu gom bóng Pickleball trên sân.

Dự án kết hợp thị giác máy tính (Computer Vision), trí tuệ nhân tạo (AI), hệ thống nhúng, điều khiển động cơ và ứng dụng di động. Raspberry Pi đảm nhiệm xử lý hình ảnh và điều phối thuật toán; ESP32 tiếp nhận lệnh và điều khiển động cơ, cơ cấu chấp hành.

### Mục tiêu và chức năng

- Nhận diện bóng Pickleball bằng mô hình YOLO.
- Phát hiện người trong khu vực hoạt động để hỗ trợ xây dựng cơ chế an toàn.
- Xử lý hình ảnh và điều phối hoạt động robot trên Raspberry Pi.
- Điều khiển động cơ và cơ cấu chấp hành bằng ESP32.
- Phát triển ứng dụng Flutter để điều khiển robot ở chế độ thủ công.
- Thiết kế sơ đồ nguyên lý, mạch PCB và tích hợp phần cứng.
- Nghiên cứu thuật toán căn chỉnh, tìm kiếm và di chuyển tự hành theo vị trí bóng.

## 🧩 2. Kiến trúc hệ thống

| Khối chức năng | Nhiệm vụ |
|---|---|
| Raspberry Pi 5 | Xử lý hình ảnh camera, chạy mô hình AI và thuật toán điều khiển |
| Camera | Thu nhận hình ảnh khu vực phía trước robot |
| ESP32 | Nhận lệnh từ Raspberry Pi và điều khiển động cơ/cơ cấu chấp hành |
| Mạch điều khiển động cơ | Điều khiển chiều quay và tốc độ động cơ DC |
| Cơ cấu thu gom | Thực hiện chức năng thu gom bóng |
| Ứng dụng Flutter | Gửi lệnh điều khiển thủ công từ điện thoại |

**Luồng điều khiển tổng quát:**

```text
Camera
   │
   ▼
Raspberry Pi 5
(Nhận diện bóng/người – xử lý ảnh – thuật toán điều khiển)
   │
   │ USB Serial
   ▼
ESP32
   │
   ├── Mạch điều khiển động cơ
   └── Cơ cấu chấp hành

Điện thoại ── Bluetooth ──► ESP32
             (Điều khiển thủ công)
```

> Sơ đồ trên mô tả các kết nối và vai trò chính của hệ thống theo cấu hình hiện tại. Giao tiếp USB Serial được sử dụng giữa Raspberry Pi và ESP32; ứng dụng Flutter điều khiển ESP32 qua Bluetooth ở chế độ thủ công.

## 🛠️ 3. Công nghệ và phần cứng

| Thành phần | Công nghệ / thiết bị |
|---|---|
| Máy tính nhúng | Raspberry Pi 5 |
| Vi điều khiển | ESP32 |
| Camera | Camera kết nối với Raspberry Pi |
| Mô hình nhận diện | YOLO11n |
| Ngôn ngữ lập trình | Python, C/C++ |
| Ứng dụng di động | Flutter |
| Giao tiếp Raspberry Pi – ESP32 | USB Serial |
| Điều khiển thủ công | Bluetooth |
| Điều khiển tự động | Wifi |
| Driver động cơ | L298N |
| Mạch nguồn | XL6009 |
| Thiết kế mạch điện | Altium Designer |
| Thiết kế cơ khí | AutoCAD |

*Lưu ý: Danh sách trên phản ánh cấu hình đang được sử dụng theo thông tin dự án. MT3608 và giao tiếp UART rời là các phương án đã khảo sát nhưng không còn nằm trong cấu hình hiện tại.*

## 📂 4. Cấu trúc repository

```text
DATN/
├── Altium_Project_DATN/       # Thiết kế sơ đồ nguyên lý và PCB
├── esp32/                     # Firmware điều khiển ESP32
├── flutter/                   # Ứng dụng Flutter điều khiển robot
├── raspberry/                 # Xử lý hình ảnh và thuật toán AI
├── AGENTS.md                  # Hướng dẫn dành cho công cụ hỗ trợ phát triển
├── Autocad.dxf                # Bản vẽ thiết kế cơ khí
├── Autocad.pdf                # Bản vẽ thiết kế cơ khí dạng PDF
├── Ke Hoach Thuc hien DATN.docx
└── README.md
```

## 📅 5. Quá trình thực hiện

Quá trình phát triển được chia thành ba giai đoạn: nghiên cứu AI và mô phỏng; thiết kế, tích hợp phần cứng; hoàn thiện cơ khí và phát triển chức năng tự hành.

### Giai đoạn 1 – Phát triển AI và mô phỏng hệ thống

#### Tuần 04 – Thiết lập Raspberry Pi và huấn luyện mô hình AI

**Nội dung thực hiện:**
- Kiểm tra và thiết lập môi trường hoạt động trên Raspberry Pi.
- Nghiên cứu, huấn luyện mô hình YOLO nhận diện bóng Pickleball.
- Đánh giá khả năng nhận diện của mô hình trên dữ liệu thử nghiệm.

**Video thử nghiệm:**

[▶️ Kiểm tra Raspberry Pi và huấn luyện mô hình nhận diện bóng Pickleball](https://github.com/user-attachments/assets/dea8821f-c263-4c26-93fc-3575cc94b2eb)

#### Tuần 05–06 – Nhận diện người và bóng Pickleball

**Nội dung thực hiện:**
- Triển khai mô hình nhận diện bóng Pickleball trên Raspberry Pi.
- Nghiên cứu và tích hợp chức năng phát hiện người.
- Kiểm tra khả năng xử lý hình ảnh và nhận diện nhiều đối tượng trong cùng khung hình.

**Video thử nghiệm:**

[▶️ Nhận diện người và bóng Pickleball trên Raspberry Pi](https://github.com/user-attachments/assets/49fac109-8aab-4fd2-b3aa-436fa5dca9bb)

#### Tuần 07 – Mô phỏng hoạt động robot

**Nội dung thực hiện:**
- Nghiên cứu nguyên lý hoạt động và cơ cấu di chuyển của robot.
- Mô phỏng chuyển động, kiểm tra phương án bố trí hệ thống.
- Đánh giá phương án thiết kế trước khi triển khai phần cứng thực tế.

**Video mô phỏng:**

[▶️ Mô phỏng hoạt động của robot](https://github.com/user-attachments/assets/4e8b72dc-ee59-4841-8160-19f2ae6cd726)

### Giai đoạn 2 – Thiết kế mạch điện và tích hợp phần cứng

#### Tuần 08 – Nghiên cứu sơ đồ nguyên lý linh kiện

Nghiên cứu nguyên lý hoạt động, cấu trúc chân, sơ đồ nguyên lý và phương pháp kết nối của các linh kiện điện tử trong hệ thống.

**1. Mạch Relay**

Tìm hiểu nguyên lý đóng/ngắt relay và phương pháp điều khiển tải.

![Relay Module Schematic](https://github.com/user-attachments/assets/ada42aae-169e-4cab-aecb-1c96b9dceb07)

**2. Mạch điều khiển động cơ TB6612FNG**

Nghiên cứu nguyên lý điều khiển động cơ DC, chức năng các chân điều khiển và phương pháp kết nối với vi điều khiển.

![TB6612FNG Schematic](https://github.com/user-attachments/assets/8562d278-cb81-40d6-8397-d42fb92a4006)

Tài liệu: [Datasheet TB6612FNG](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)

**3. Mạch chuyển đổi nguồn XL6009**

Tìm hiểu nguyên lý chuyển đổi điện áp, cấu hình mạch và ứng dụng trong hệ thống cấp nguồn.

![XL6009 Schematic](https://github.com/user-attachments/assets/9d662dd4-d9d7-4fa9-a1d5-04341955d2eb)

Tài liệu: [Datasheet XL6009](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf)

**4. Module tăng áp MT3608 – phương án đã khảo sát**

Nghiên cứu nguyên lý hoạt động của module tăng áp DC-DC trong quá trình lựa chọn phương án nguồn. Module này không thuộc cấu hình hiện tại.

![MT3608 Schematic](https://github.com/user-attachments/assets/59aa173f-4521-4b4d-9a8a-d29d945d15ea)

Tài liệu: [Datasheet MT3608](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf)

#### Tuần 09 – Kết nối và tích hợp module phần cứng

**Nội dung thực hiện:**
- Xây dựng sơ đồ kết nối tổng thể giữa các module điện tử.
- Xác định đường cấp nguồn và tín hiệu điều khiển.
- Kiểm tra tính tương thích giữa các linh kiện.
- Hoàn thiện phương án kết nối các khối chức năng.

![Hardware Module Integration](https://github.com/user-attachments/assets/25025c7c-839e-40c9-b697-a9c1152d3fa9)

#### Tuần 10 – Bố trí linh kiện và lắp ráp robot

**Bố trí linh kiện:** Sắp xếp và xác định vị trí lắp đặt các module, đảm bảo thuận tiện cho kết nối, vận hành và bảo trì.

![Component Arrangement](https://github.com/user-attachments/assets/3676f88a-8b22-472e-9013-917030f6fa7e)

**Lắp ráp khung xe:** Lắp ráp các bộ phận cơ khí và tích hợp thành phần phần cứng lên khung xe.

![Robot Assembly 1](https://github.com/user-attachments/assets/8b9141c9-c374-442d-9d91-ac0a5a73fb21)

![Robot Assembly 2](https://github.com/user-attachments/assets/b894ea78-e3ec-43f9-9399-640d5b2b9d9d)

#### Tuần 11 – Hiệu chỉnh sơ đồ nguyên lý và thử nghiệm điều khiển thủ công

**Hiệu chỉnh sơ đồ nguyên lý:** Rà soát và điều chỉnh kết nối, bố trí linh kiện nhằm hoàn thiện thiết kế mạch điện.

![Optimized Schematic](https://github.com/user-attachments/assets/8104a355-f3aa-4de2-8f71-a2d47278202d)

**Thử nghiệm điều khiển thủ công:** Triển khai chức năng điều khiển hướng di chuyển robot thông qua ứng dụng di động.

Các thao tác điều khiển:
- Tiến.
- Lùi.
- Rẽ trái.
- Rẽ phải.
- Dừng.

[▶️ Video thử nghiệm điều khiển robot ở chế độ thủ công](https://github.com/user-attachments/assets/90931f09-73d8-42c9-8ba3-23b202438503)

![Flutter Control Application](https://github.com/user-attachments/assets/8f58f09b-1d87-4a23-8bbd-aeeef55fbcc2)

#### Tuần 12 – Đi dây PCB và phủ đồng

**Nội dung thực hiện:**
- Đi dây kết nối các linh kiện trên PCB.
- Thiết lập và tối ưu đường mạch theo nguyên tắc thiết kế PCB.
- Thực hiện phủ đồng (Copper Pour).
- Kiểm tra khoảng cách, kết nối và lỗi thiết kế.

![PCB Routing 1](https://github.com/user-attachments/assets/7aa2c45c-7415-4070-8c66-615be670fd44)

![PCB Routing 2](https://github.com/user-attachments/assets/560cc3cf-2b17-48b2-93ae-ac1287035070)

![PCB Copper Pour](https://github.com/user-attachments/assets/a920e766-cedc-461e-9155-b443fec4dd4a)

#### Tuần 13 – Hiệu chỉnh và hoàn thiện thiết kế PCB

Rà soát, điều chỉnh sơ đồ nguyên lý (Schematic) và mạch in (PCB), tập trung vào bố trí linh kiện, đường dẫn tín hiệu và khả năng tích hợp phần cứng.

**Sơ đồ nguyên lý:**

![Schematic Revision](https://github.com/user-attachments/assets/3ee55a95-d232-4a8e-a4a0-9d0757863ce8)

**Thiết kế mạch in:**

![PCB Layout 1](https://github.com/user-attachments/assets/0a391704-f2ac-4748-bf5f-f6ade093fec8)

![PCB Layout 2](https://github.com/user-attachments/assets/3f910754-ab9c-45d0-8e24-b173694e13d4)

![PCB Layout 3](https://github.com/user-attachments/assets/00b1318c-7f13-4291-b336-57ca8ba10125)

![PCB Layout 4](https://github.com/user-attachments/assets/7e5bb46c-2917-4b7b-8441-4481026b5fc5)

### Giai đoạn 3 – Hoàn thiện cơ khí và phát triển chức năng tự hành

#### Tuần 14–15 – Hoàn thiện khung cơ khí

**Nội dung thực hiện:**
- Hoàn thiện khung cơ khí robot.
- Kiểm tra vị trí lắp đặt module và cơ cấu chuyển động.
- Chuẩn bị cho quá trình tích hợp phần cứng và thử nghiệm thực tế.

![Robot Chassis 1](https://github.com/user-attachments/assets/c9efab96-890d-4fc6-ad98-cc532236b336)

![Robot Chassis 2](https://github.com/user-attachments/assets/661d5175-8770-4813-90b2-65b7cf8b480d)

#### Tuần 16 – Tích hợp các thành phần và xử lý hình ảnh camera

**Nội dung thực hiện:**
- Hiển thị tốc độ khung hình (FPS) và số lượng bóng cần thu gom.
- Chia vùng quan sát thành hai khu vực: vùng 1 và vùng 2.
- Hiển thị khung nhận diện màu xanh khi bóng nằm trong vùng 1, màu vàng khi bóng nằm trong vùng 2.
- Đánh số bóng từ dưới lên trên, tương ứng thứ tự từ gần đến xa; đồng thời hiển thị độ tin cậy nhận diện.
- Chỉ sử dụng một tâm điều khiển, gán cho bóng có số thứ tự nhỏ nhất.

**Nguyên tắc điều khiển theo vùng:**
- **Vùng 1:** Điều chỉnh hướng trái/phải để đưa tâm bóng về trục giữa, sau đó tiến lên thực hiện thao tác thu gom.
- **Vùng 2:** Điều chỉnh hướng trái/phải để căn bóng theo trục giữa, đồng thời di chuyển robot đưa bóng vào vùng 1; sau đó áp dụng quy trình của vùng 1.

![Robot Integration](https://github.com/user-attachments/assets/0e68aaac-9786-4f45-8ca3-df920b1e7eb1)

#### Tuần 17–18 – Phát triển thuật toán di chuyển tự hành

**Quy ước vùng điều khiển:**
- Bóng số 1 là đối tượng ưu tiên quyết định hướng điều khiển.
- Vùng 1 được biểu diễn bằng khung xanh.
- Vùng 2 được biểu diễn bằng khung vàng, chia thành vùng 2.1 và 2.2.
- Sử dụng hai đường giới hạn song song tương ứng góc lệch ±5° để xác định trạng thái căn giữa.

**Điều kiện 1 – Bóng thuộc vùng 1 (khung xanh):**
- Khi tâm bóng nằm ngoài hai đường giới hạn: robot quay trái/phải tại chỗ ở mức 50%. Nếu tiếp tục quay, tốc độ được điều chỉnh theo thời gian: sau 10 giây chuyển lên 70%, sau 15 giây chuyển về 60%. Khi bóng vào vùng căn giữa hoặc mất dấu, robot dừng quay; lần tìm tiếp theo bắt đầu lại ở mức 50%.
- Khi tâm bóng nằm trong vùng căn giữa: robot dừng 1 giây, tiến ở mức 50% trong 2 giây, lùi ở mức 50% trong 2 giây rồi dừng. Chu trình chỉ được kích hoạt lại khi bóng rời vùng căn giữa và đi vào lại.

**Điều kiện 2 – Bóng thuộc vùng 2 (khung vàng):**
- Khi bóng lệch khỏi vùng căn giữa: robot quay trái/phải để tìm và căn chỉnh bóng theo quy tắc tìm kiếm.
- Khi bóng ở vùng 2.2: robot tiến ở mức 70%.
- Khi bóng ở vùng 2.1: robot tiến ở mức 40%; nếu sau 8 giây bóng chưa chuyển sang vùng 1, tăng lên 50% trong 1 giây rồi trở về 40%. Chu trình này được lặp lại khi cần.
- Khi bóng chuyển giữa vùng 2.1 và 2.2, robot chỉ thay đổi tốc độ tiến, không dừng để căn giữa lại.
- Khi bóng chuyển sang vùng 1, robot dừng tiến và chuyển sang Điều kiện 1.
- Khi bóng lệch tâm hoặc mất dấu, robot dừng tiến để thực hiện tìm kiếm hoặc chờ trạng thái tiếp theo.

**Quy tắc thực thi chung:**
- Các lệnh tiến/lùi theo chu trình được duy trì và cập nhật theo từng khung hình.
- Khi không có bóng, robot không tự ý quay hoặc tiến.
- Cơ cấu hút được kích hoạt khi phát hiện bóng; duy trì thêm 2 giây sau khi mất bóng.
- Lệnh điều khiển cơ cấu chấp hành và relay được gửi định kỳ theo chu kỳ đã thiết lập trong chương trình.

**Video thử nghiệm:**

[▶️ Thử nghiệm thuật toán di chuyển tự hành – giai đoạn 1](https://github.com/user-attachments/assets/24972a12-b335-46a9-b6ca-4ed26a647962)

[▶️ Thử nghiệm thuật toán di chuyển tự hành – giai đoạn 2](https://github.com/user-attachments/assets/7b9634a9-0f95-4c8d-88c0-339bbbd59201)

#### Tuần 19 – Kiểm thử và tối ưu thuật toán điều khiển

**Nội dung hiệu chỉnh:**

**1. Quy ước vùng và căn giữa**
- Bóng số 1 là đối tượng ưu tiên.
- Vùng 1: khung xanh.
- Vùng 2: khung vàng, gồm vùng 2.1 và 2.2.
- Hai đường giới hạn căn giữa tương ứng ±5°.

**2. Điều kiện 1 – Bóng trong vùng 1**
- Khi tâm bóng nằm ngoài hai đường giới hạn: robot quay trái/phải để tìm bóng theo chu trình 50% trong 5 giây → 60% trong 5 giây → 70% trong 5 giây, sau đó lặp lại từ 50%.
- Khi bóng vào vùng căn giữa hoặc mất dấu: robot dừng quay; lần tìm tiếp theo bắt đầu từ 50%.
- Khi tâm bóng nằm trong vùng căn giữa: dừng 1 giây → tiến 50% trong 2 giây → lùi 50% trong 2 giây → dừng. Chỉ kích hoạt lại khi bóng rời vùng căn giữa và đi vào lại.

**3. Điều kiện 2 – Bóng trong vùng 2**
- Khi bóng lệch khỏi vùng căn giữa: sử dụng cùng chu trình quay tìm bóng 50% → 60% → 70%, mỗi mức 5 giây.
- Khi bóng ở vùng 2.2: tiến liên tục ở mức 70%.
- Khi bóng ở vùng 2.1: tiến 40% trong 4 giây → tăng lên 50% trong 2 giây → trở về 40% và lặp lại.
- Khi chuyển đổi giữa vùng 2.1 và 2.2, chỉ thay đổi tốc độ tiến, không dừng để căn giữa lại.
- Khi bóng chuyển sang vùng 1, dừng tiến và chuyển sang Điều kiện 1.
- Khi bóng lệch tâm hoặc mất dấu, dừng tiến rồi thực hiện tìm kiếm bóng.

**4. Quy tắc xử lý và giao tiếp**
- Xử lý trạng thái điều khiển theo từng khung hình.
- Cập nhật lệnh tiến/lùi theo trạng thái thuật toán.
- Khi không có bóng, robot ở trạng thái chờ, không tự ý di chuyển.
- Cơ cấu hút sử dụng lệnh G1 khi có bóng; duy trì 2 giây sau khi mất bóng rồi chuyển về G0.
- Sử dụng giao tiếp USB Serial giữa Raspberry Pi và ESP32.
- Hiệu chỉnh nội dung hiển thị trạng thái (overlay): màu sắc, lệnh hiện tại và lệnh kế tiếp, ký hiệu vòng lặp và trạng thái chờ.

**Video thử nghiệm:**

[▶️ Kiểm thử và tối ưu thuật toán điều khiển](https://github.com/user-attachments/assets/295e7272-6eaa-4b6d-b0b2-4d18cfe439ca)

#### Tuần 20 – Đánh giá và hoàn thiện đồ án

Tiếp tục tích hợp, kiểm thử và đánh giá hoạt động tổng thể của robot. Nội dung và kết quả sẽ được cập nhật sau khi hoàn thành.

## 📊 6. Tổng quan tiến độ

| Hạng mục | Trạng thái |
|---|---|
| Thiết lập Raspberry Pi và môi trường AI | Đã triển khai |
| Huấn luyện và triển khai mô hình nhận diện bóng | Đã triển khai / tiếp tục tối ưu |
| Nhận diện người và bóng Pickleball | Đã triển khai |
| Mô phỏng hoạt động robot | Đã thực hiện |
| Nghiên cứu linh kiện và mạch điện tử | Đã thực hiện |
| Kết nối và tích hợp phần cứng | Đang hoàn thiện |
| Lắp ráp khung cơ khí robot | Đã thực hiện / tiếp tục hoàn thiện |
| Ứng dụng điều khiển thủ công | Đã triển khai |
| Thiết kế sơ đồ nguyên lý và PCB | Đang hoàn thiện |
| Phát triển thuật toán di chuyển tự hành | Đã triển khai / đang tối ưu |
| Tích hợp cơ cấu thu gom bóng | Đã triển khai / đang tối ưu |
| Kiểm thử và đánh giá toàn hệ thống | Đã triển khai / đang tối ưu |

## 📚 7. Tài liệu tham khảo

- [TB6612FNG – Datasheet](https://cdn.sparkfun.com/datasheets/Robotics/TB6612FNG.pdf)
- [XL6009 – Datasheet](https://www.haoyuelectronics.com/Attachment/XL6009/XL6009-DC-DC-Converter-Datasheet.pdf)
- [MT3608 – Datasheet](https://www.olimex.com/Products/Breadboarding/BB-PWR-3608/resources/MT3608.pdf) *(tài liệu tham khảo cho phương án đã khảo sát)*

## 🔗 8. Repository

**GitHub:** [hoang26724/DATN](https://github.com/hoang26724/DATN)

---

<p align="center">
  <strong>ĐỒ ÁN TỐT NGHIỆP – HỆ THỐNG MÁY GOM BÓNG PICKLEBALL TỰ HÀNH THÔNG MINH</strong><br>
  <em>Nghiên cứu · Thiết kế · Phát triển · Tích hợp · Kiểm thử</em>
</p>
