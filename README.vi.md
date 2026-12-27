# PocketPilot

[![Tests](https://github.com/flower290602-wq/PocketPilot/actions/workflows/tests.yml/badge.svg)](https://github.com/flower290602-wq/PocketPilot/actions/workflows/tests.yml)

[English](README.md) · [Lộ trình](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Danh sách kiểm thử thủ công](docs/TESTING.md) · [Các issue đang mở](https://github.com/flower290602-wq/PocketPilot/issues)

**Trạng thái dự án:** bản xem trước v0.1.0 chưa phát hành. Các kiểm tra cốt lõi tự động đã đạt; việc kiểm chứng trên thiết bị Windows và di động thật, cũng như mức độ người dùng thực tế sử dụng, vẫn chưa được xác lập. Dự án chưa sẵn sàng cho môi trường production (not production-ready).

Một nguyên mẫu máy tính từ xa thử nghiệm, được triển khai độc lập, chạy trên mạng nội bộ (LAN) để điều khiển chính máy Windows của bạn từ trình duyệt điện thoại. Dự án không dùng mã nguồn của RustDesk, không dùng đám mây (cloud), tài khoản hay API trả phí.

## Tính năng

- Xem trước hình ảnh màn hình chính (primary-screen) dạng JPEG bằng cơ chế hỏi định kỳ (polling), không phải truyền video (video streaming).
- Chạm để nhấp (touch-to-click), nhấp chuột phải, nhấp đúp, cuộn, bàn phím cơ bản và văn bản ASCII in được.
- Cần sự đồng ý rõ ràng của máy chủ (host consent), cửa sổ điều khiển (console) luôn hiển thị, mã PIN ghép nối dùng một lần, khóa sau năm lần nhập sai, một phiên (session) duy nhất có thời hạn 15 phút.
- Truyền tải qua HTTPS, kiểm tra nguồn (origin) và máy chủ (host), token phiên lưu trong bộ nhớ (in-memory session token), không thu thập dữ liệu sử dụng (telemetry), không truyền tệp.
- Nhấn Ctrl+C trên máy tính để tắt máy chủ; cơ chế an toàn khi di chuột vào góc màn hình của PyAutoGUI (corner fail-safe) sẽ thu hồi quyền điều khiển khi được kích hoạt.

## Bắt đầu trên Windows

Yêu cầu Python 3.11 trở lên và một phiên làm việc trên máy tính để bàn (desktop session). Trong PowerShell, tại thư mục dự án:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ipconfig
```

Tìm địa chỉ IPv4 riêng (private IPv4) của Wi-Fi trên máy tính, chẳng hạn `192.168.1.25`, rồi dùng địa chỉ đó thay cho địa chỉ ví dụ bên dưới để tạo chứng chỉ TLS và khởi động máy chủ (host):

```powershell
.\.venv\Scripts\python.exe make_cert.py 192.168.1.25
.\.venv\Scripts\python.exe pocketpilot.py --host 192.168.1.25
```

Gõ `ALLOW` trực tiếp trên máy tính. Kết nối điện thoại vào cùng mạng Wi-Fi tin cậy, rồi mở địa chỉ HTTPS mà máy chủ in ra. Dùng một chứng chỉ khác bằng `--cert` và `--key`. Nhập mã PIN dùng một lần hiển thị trên máy tính. Nếu Windows Firewall hỏi, chỉ cho phép trên mạng riêng (private network). **Đừng mở cổng trên router (port forwarding) hay công khai máy chủ ra mạng công cộng/Internet.** Trình duyệt có thể cảnh báo về chứng chỉ tự ký (self-signed certificate) được tạo tại máy của bạn; chỉ tiếp tục khi địa chỉ và chứng chỉ đúng là của máy của bạn, và **tuyệt đối không chấp nhận một cách mù quáng các chứng chỉ không xác định trên các mạng khác**. Dự án không dành cho truy cập không người giám sát (unattended access).

## Kiểm thử

```sh
python -m unittest discover -s tests -v
```

## Trạng thái và giới hạn

Đây là một nguyên mẫu ở giai đoạn đầu, chưa được tăng cường bảo mật (hardened) và chưa sẵn sàng cho môi trường production với vai trò sản phẩm truy cập từ xa. Việc kiểm chứng trên thiết bị Windows và di động thật, cũng như mức độ người dùng thực tế sử dụng, vẫn chưa được xác lập. Dự án chưa được kiểm toán bảo mật độc lập, việc kiểm thử trên thiết bị thật còn hạn chế, và độ trễ của hình ảnh xem trước màn hình có thể thay đổi tùy theo mạng và phần cứng. Đừng dùng PocketPilot cho các máy tính chứa dữ liệu nhạy cảm, và đừng để máy chủ chạy không có người giám sát. Xem [SECURITY.md](SECURITY.md) để biết thêm.

## Lộ trình

1. Kiểm chứng trên Windows và thiết bị di động thật, đồng thời cải thiện độ trễ của hình ảnh xem trước màn hình.
2. Rà soát bảo mật, khả năng khôi phục phiên (session recovery) và tài liệu hướng dẫn cài đặt.
3. Tính năng truy cập (accessibility) và tùy chọn đầu vào.
4. Đóng gói và cải thiện trải nghiệm cài đặt.

## Giấy phép

MIT. Xem [LICENSE](LICENSE). Các thư viện phụ thuộc (dependencies) có giấy phép riêng của chúng.
