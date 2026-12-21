# Phân tích và thiết kế: lịch hẹn Vinmec

> Mã nguồn và tài liệu này là bản tham khảo có hỗ trợ AI. Đề bài quy định AI-0 nên sinh viên cần tự triển khai và tự viết phân tích để làm bài chính thức. Số đo được chạy thực tế trong môi trường kiểm thử.

## 1. Input / Output

Mỗi lịch hẹn được lưu dưới dạng tuple `(time, code)`: giờ là chuỗi cố định HH:MM, mã là chuỗi VM và 4 chữ số. Thứ tự khám theo giờ tăng dần; trùng giờ thì mã tăng dần. Vì định dạng giờ luôn có đủ 2 chữ số giờ và phút, so sánh chuỗi HH:MM cho cùng thứ tự thời gian trong phạm vi đề bài. So sánh tuple ưu tiên phần tử đầu (giờ), sau đó đến phần tử thứ hai (mã).

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lịch hẹn | Danh sách hiện tại | Các dòng theo thứ tự, ví dụ 1. 07:45 \| VM1002 | Nếu rỗng: Không còn lịch hẹn. Cùng giờ thì mã nhỏ trước. Không thay đổi lịch. |
| 2. Thêm lịch hẹn | code và time_text là str | Đã thêm, đứng thứ k trong lịch (k đếm từ 1) | Mã hẹn phải có dạng VM và 4 chữ số; Mã hẹn đã có: VM1001; Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00. Khi sai không thay đổi lịch. |
| 3. Gọi bệnh nhân tiếp theo | Lịch hiện tại | Mời bệnh nhân VM1005 (hẹn 07:00); bỏ lịch được gọi khỏi danh sách | Lỗi: Không còn lịch hẹn. Mã đã dùng không được cấp lại. |
| 4. Chọn giải pháp | Chuỗi "1" hoặc "2" | Đang dùng giải pháp 1 (hoặc 2) | Lỗi: Giải pháp phải là 1 hoặc 2. Giữ nguyên lịch và tập mã đã dùng. |
| 5. Đo | Các cỡ n = 100, 200, 400 | Bảng n, giải pháp 1 (ms), giải pháp 2 (ms) | Dữ liệu đo riêng, không làm thay đổi lịch đang quản lý. |
| 6. Thoát | Lựa chọn "6" | Tạm biệt! | Kết thúc vòng lặp. |
| Menu chính sai | Chuỗi ngoài "1"–"6" | Không thực hiện chức năng | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6. |

### Giao diện nghiệp vụ

| Hàm/phương thức | Đầu vào | Kết quả |
|---|---|---|
| ScheduleV1(items=()), ScheduleV2(items=()) | Iterable các tuple (giờ, mã) đã xếp đúng | Khởi tạo list độc lập và set mã đã dùng. |
| add(code, time_text) | Hai str | Kiểm tra mã bằng check_code, kiểm tra trùng, kiểm tra giờ bằng check_time; trả vị trí int từ 1; hoặc ValueError đúng thông báo. |
| pop_next() | Không có tham số nghiệp vụ | Bỏ và trả tuple (giờ, mã) đầu tiên, nếu trống thì ValueError("Không còn lịch hẹn"). |
| snapshot() | Không có tham số nghiệp vụ | List tuple theo thứ tự hiện tại, là bản sao. |
| switch(schedule, which) | Đối tượng lịch, chuỗi lựa chọn | Tạo đối tượng lớp tương ứng với cùng lịch và lịch sử mã đã dùng; lựa chọn sai ném ValueError. |
| make_schedule(kind=ScheduleV2) | Lớp triển khai | Đối tượng có lịch mẫu 4 lịch hẹn; giữ nguyên hàm có sẵn. |
| benchmark(sizes=(100, 200, 400)) | Iterable kích thước int | List các tuple (n, ms_v1, ms_v2). |

Quy ước triển khai: hiểu cụm "mã đã dùng giữ nguyên" là mã đã được thêm thành công vẫn không thể tái sử dụng trong cùng ngày kể cả sau khi bệnh nhân đã được gọi. Hành vi này được giữ nguyên khi đổi giải pháp.

## 2. Luồng chương trình

```text
schedule = make_schedule()    (mặc định giải pháp 2)
Lặp đến khi chọn thoát:
    In menu chính, đọc choice
    Nếu choice là "1":
        Lấy snapshot và in lần lượt từ 1
        Nếu rỗng: in Không còn lịch hẹn
    Nếu choice là "2":
        Nhập mã hẹn và giờ khám
        Gọi schedule.add
        In vị trí mới
    Nếu choice là "3":
        Gọi schedule.pop_next
        In lời mời bệnh nhân hợp lệ
    Nếu choice là "4":
        In menu 1 và 2, đọc which
        schedule = switch(schedule, which)
        In giải pháp đang dùng
    Nếu choice là "5":
        Gọi benchmark, in bảng thời gian
    Nếu choice là "6":
        In lời chào và kết thúc
    Nếu choice sai: in thông báo menu sai
    Nếu ValueError tại thao tác:
        In "Lỗi: " cùng thông báo
        Quay về menu
```

Nhập và in chỉ thực hiện trong main.py, tách khỏi các hàm nghiệp vụ. Kiểm tra dữ liệu trước khi sửa list hoặc set để không làm thay đổi lịch khi gặp lỗi.

## 3. Hai giải pháp: ý tưởng, hình, mã giả

Hai lớp dùng chung các cấu trúc:

- _items: list các tuple (giờ, mã), luôn đã xếp theo thứ tự khám sau mỗi thao tác.
- _used_codes: set tất cả mã đã thêm thành công, tra mã trùng trung bình O(1).

ScheduleV2 kế thừa các phương thức khởi tạo, kiểm tra, pop_next và snapshot của ScheduleV1, chỉ thay đổi add.

### Lịch mẫu

```text
Vị trí:       1              2              3              4
           07:45          08:30          08:30          10:15
           VM1002         VM1001         VM1004         VM1003
```

### Giải pháp 1: thêm cuối rồi Selection sort toàn bộ

Ý tưởng: thêm tuple mới vào cuối danh sách. Sau đó chạy Selection sort trên toàn bộ lịch (mỗi lượt tìm tuple nhỏ nhất trong phần chưa xếp và hoán đổi). Cuối cùng tìm vị trí tuple vừa thêm và trả hạng từ 1.

Minh họa thêm (07:00, VM1005):

```text
Trước khi xếp lại:
[07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003][07:00 VM1005]

Lượt 1:
[07:00 VM1005][08:30 VM1001][08:30 VM1004][10:15 VM1003][07:45 VM1002]
Lượt 2:
[07:00 VM1005][07:45 VM1002][08:30 VM1004][10:15 VM1003][08:30 VM1001]
Lượt 3:
[07:00 VM1005][07:45 VM1002][08:30 VM1001][10:15 VM1003][08:30 VM1004]
Lượt 4:
[07:00 VM1005][07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003]
```

Vị trí trả về là 1.

Mã giả:

```text
add_v1(code, time):
    Chuẩn hóa và kiểm tra mã, giờ, trùng mã
    item = (time, code)
    append item vào cuối items
    Với i từ 0 đến len(items)-2:
        smallest = i
        Với j từ i+1 đến len(items)-1:
            Nếu items[j] < items[smallest]:
                smallest = j
        Đổi chỗ items[i] và items[smallest]
    Thêm code vào used_codes
    Trả index(item) + 1
```

### Giải pháp 2: chèn vào lịch đã xếp bằng một lượt Insertion sort

Ý tưởng: lịch cũ đã đúng thứ tự, không cần xếp lại giữa các lịch hẹn cũ. Tạm append tuple mới ở cuối rồi dịch các tuple lớn hơn nó sang phải. Đặt tuple mới vào ô trống ngay khi không còn tuple đứng trước lớn hơn. Vị trí cuối cùng được xác định trực tiếp bằng biến i.

```text
Bảng cũ: [07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003]
Tuple cần thêm: 07:00 VM1005

Tạm thêm cuối:
[07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003][trống]
Dịch 10:15: [07:45 VM1002][08:30 VM1001][08:30 VM1004][trống][10:15 VM1003]
Dịch 08:30: [07:45 VM1002][08:30 VM1001][trống][08:30 VM1004][10:15 VM1003]
Dịch 08:30: [07:45 VM1002][trống][08:30 VM1001][08:30 VM1004][10:15 VM1003]
Dịch 07:45: [trống][07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003]
Chèn mới:   [07:00 VM1005][07:45 VM1002][08:30 VM1001][08:30 VM1004][10:15 VM1003]
```

"Trống" là vị trí khái niệm khi dịch, tuple mới được giữ riêng trong biến item; không cần tạo ô None thật. Vị trí mới là 1. Cùng giờ thì so mã: nếu thêm VM1000 lúc 08:30, VM1000 đứng trước VM1001; nếu thêm VM1007 lúc 08:30, nó đứng sau VM1004.

Mã giả:

```text
add_v2(code, time):
    Chuẩn hóa và kiểm tra mã, giờ, trùng mã
    item = (time, code)
    append item vào cuối items
    i = len(items) - 1
    Trong khi i > 0 và item < items[i-1]:
        items[i] = items[i-1]
        i = i-1
    items[i] = item
    Thêm code vào used_codes
    Trả i + 1
```

Khi đổi giải pháp, tạo đối tượng mới từ snapshot đã xếp, rồi sao chép set mã đã dùng. Không thêm lần lượt và không xếp lại. Vì các tuple chỉ chứa str bất biến, bản sao list đủ để tránh thay đổi lịch nguồn.

## 4. Số phép so sánh mỗi lần thêm

Gọi n là số lịch đang chờ trước khi thêm thành công 1 lịch. Chỉ đếm phép so sánh thứ tự giữa hai tuple trong bước xếp/chèn.

### Giải pháp 1

Sau append, có n+1 phần tử. Selection sort tìm nhỏ nhất n lượt, với số so sánh lần lượt n, n-1, ..., 1.

C1(n) = n(n+1)/2.

Nếu n=4 thì C1=10. Ngoài ra index để tìm hạng thực hiện tối đa n+1 phép kiểm tra bằng nhau, O(n), không làm thay đổi độ phức tạp O(n²). Tra trùng mã trong set trung bình O(1).

### Giải pháp 2

Gọi r là chỉ số chèn từ 0 đến n. Nếu r=0, phải dịch cả n tuple và so n lần. Nếu r>0, cần dịch n-r tuple, rồi thêm một phép so sánh không đạt điều kiện dừng.

C2(n,r) = n nếu r=0; n-r+1 nếu 1 <= r <= n.

Với n=0, C2=0. Với n>=1, ít nhất 1 phép so sánh khi item đứng cuối và nhiều nhất n phép khi item đứng đầu. Thời gian trung bình/xấu nhất O(n), tốt nhất O(1) khấu hao nếu đứng cuối và kiểm tra set trung bình O(1).

Ví dụ trên lịch mẫu n=4, thêm VM1005 lúc 07:00: 4 phép so sánh và 4 lần dịch, còn giải pháp 1 có 10 phép so sánh.

### Tổng chi phí n lần thêm vào lịch rỗng

Giải pháp 1: tổng số so sánh từ i=0 đến n-1 của i(i+1)/2 là n(n-1)(n+1)/6, tức O(n³).

Giải pháp 2: tổng số so sánh xấu nhất là 0+1+...+(n-1)=n(n-1)/2, tức O(n²). Nếu mỗi lịch mới ở cuối, tổng thời gian O(n) theo mức khấu hao.

| Số lịch thêm | V1 (số so sánh xếp) | V2 (tối đa) |
|---:|---:|---:|
| 100 | 166.650 | 4.950 |
| 200 | 1.333.300 | 19.900 |
| 400 | 10.666.600 | 79.800 |

## 5. So sánh 5 tiêu chí và số đo

### Bảng thời gian

Mỗi n tạo trước một danh sách n cặp (mã, giờ) với random.Random(7), giờ từ 07:00 đến 16:59, dùng mã VM0000 trở đi. Cả hai lớp nhận cùng dãy dữ liệu theo đúng thứ tự. Đo bằng timeit.timeit(..., number=1), gồm khởi tạo lịch rỗng và n lần add, không gồm sinh dữ liệu hoặc in.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---:|---:|---:|
| 100 | 15,430 | 0,295 |
| 200 | 108,043 | 2,396 |
| 400 | 779,040 | 4,540 |

Python 3.12.16; Linux x86_64; Intel Xeon Platinum 8573C.

Kiểm thử bổ sung 5.000 lịch ngẫu nhiên (seed 8) trên V2: 0,929 giây; 5.000 tuple có thứ tự đúng. Số đo phụ thuộc máy; một lần đo đơn lẻ có thể dao động.

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ | O(n²) mỗi lần thêm, O(n³) khi thêm n lịch từ rỗng; 779,040 ms ở 400 lần thêm | O(n) xấu nhất mỗi lần thêm, O(n²) khi thêm n lịch từ rỗng; 4,540 ms ở 400 lần thêm |
| Bộ nhớ | List O(n) và set O(u), u là số mã đã dùng; thuật toán xếp dùng O(1) biến phụ | Cùng O(n+u), chỉ một tuple tạm và chỉ số, O(1) ngoài cấu trúc |
| Dễ đọc | Selection sort quen thuộc nhưng có 2 vòng lặp lồng nhau, phải tìm hạng | Một vòng lặp dịch, hạng có sẵn khi dừng |
| Dễ bảo trì | Dễ đối chiếu với bài xếp toàn bộ nhưng lãng phí khi lịch đã xếp | Dùng chung kiểm tra và các thao tác khác; giữ bất biến lịch đúng thứ tự sau mỗi lần thêm |
| Phù hợp bối cảnh | Chỉ hợp với lịch rất nhỏ hoặc làm bản đối sánh | Phù hợp lịch nhiều bệnh nhân và yêu cầu thêm thường xuyên |

Các chức năng dùng chung: pop_next dùng pop(0), O(n) vì dịch các phần tử còn lại; snapshot O(n) thời gian và bộ nhớ; switch O(n+u) thời gian và bộ nhớ để sao chép lịch và set. Set có thể tăng đến số mã dùng trong ngày; không giảm khi gọi bệnh nhân.

## 6. Lựa chọn

Dùng ScheduleV2 làm mặc định: lịch không mất thứ tự khi chỉ chèn một tuple mới; không cần xếp lại các lịch cũ. V2 nhanh hơn ở mọi cỡ đo và đáp ứng giới hạn 5.000 lần thêm dưới 2 giây. Giữ V1 như bản đối chứng, có thể chuyển giữa hai cách mà không mất lịch hoặc mã đã sử dụng.

### Kiểm chứng

| Dữ liệu / thao tác | Mong đợi | Kết quả thực tế |
|---|---|---|
| make_schedule ở V1 và V2 | Cùng 4 lịch đúng thứ tự | Khớp |
| Thêm vm1005 lúc " 07:00 " | Vị trí 1 | Khớp |
| Thêm VM1007 lúc 08:30 | Đứng sau VM1001 và VM1004 | Khớp |
| Thêm mã trùng, mã sai, giờ 17:01 | Đúng thông báo lỗi, lịch không đổi | Khớp |
| pop_next khi trống | ValueError("Không còn lịch hẹn") | Khớp |
| 100 chuỗi thao tác ngẫu nhiên | Cùng giá trị hoặc lỗi và snapshot | Khớp |
| Pop, đổi giải pháp, thêm lại mã đã dùng | Từ chối mã trùng | Khớp kiểm thử bổ sung |
| 5.000 lịch hẹn ở V2 | Đúng thứ tự, dưới 2 giây | 0,929 giây |
| Chạy CLI theo kịch bản đề | Đúng toàn bộ thông báo | Khớp |

Kết quả lệnh python kiem_tra.py trên bộ kiểm tra chính thức: 5/5 mục đạt.

Nguồn tệp khởi đầu và bộ kiểm tra: https://github.com/cuongtm191221/it301-bai-tap-ve-nha/tree/main/session-16-thuc-hanh-cli/bai-07
