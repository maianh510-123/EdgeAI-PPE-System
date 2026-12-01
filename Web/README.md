# An Phúc PPE Dashboard

Dashboard cho dự án Edge AI PPE. Giao diện dùng tiếng Anh và hỗ trợ xem sự kiện vi phạm, duyệt cảnh báo, xuất CSV và quản lý tài khoản theo công trường.

## 1. Chọn chế độ chạy

| Chế độ | Cách mở | Dữ liệu sử dụng |
| --- | --- | --- |
| Backend có đăng nhập | Chạy `server.py serve` và mở `http://127.0.0.1:8000/` | Sự kiện và kết quả duyệt trong SQLite của công trường được gán cho tài khoản. Camera và thông tin thiết bị dùng dữ liệu mô phỏng. Thanh trên hiển thị **Backend events · Demo cameras**. |
| Simulation | Mở trực tiếp `index.html` bằng trình duyệt, địa chỉ bắt đầu bằng `file://` | Sự kiện, camera và thiết bị dùng dữ liệu mẫu. Thao tác duyệt mẫu được lưu trong trình duyệt. Chế độ này mở thẳng dashboard. |

Để sử dụng tài khoản và phân quyền, mở địa chỉ của Python server. VS Code Live Server không phục vụ các API đăng nhập và dữ liệu của dự án.

## 2. Chạy bản có đăng nhập

Yêu cầu Python 3.9 trở lên và trình duyệt cập nhật. Máy chủ dùng thư viện chuẩn Python nên có thể chạy ngay sau khi giải nén.

**macOS**

```bash
cd "/Users/[username]/...../an-phuc-auth"
python3 --version
```

**Windows PowerShell**

```powershell
Set-Location "$env:USERPROFILE\.....\an-phuc-auth"
py -3 --version
```

Điều chỉnh đường dẫn nếu đã giải nén ở chỗ khác. Các lệnh bên dưới dùng `python3` trên macOS. Trên Windows, thay `python3` bằng `py -3` hoặc `python` nếu đó là lệnh chạy Python trên máy.

**Thiết lập lần đầu**

```bash
python3 server.py account admin admin site-a
python3 server.py seed-demo site-a
python3 server.py serve
```

1. Lệnh `account` tạo username `admin`, vai trò `admin` và gán vào công trường `site-a`. Khi Terminal hỏi `New password:`, nhập mật khẩu tự chọn dài ít nhất **12** ký tự rồi nhấn Enter. Terminal ẩn ký tự trong khi nhập.
2. Lệnh `seed-demo` là tùy chọn. Lệnh thêm hai sự kiện minh họa vào ngày hiện tại theo giờ Việt Nam. Chạy lại trên cùng công trường sẽ bỏ qua những ID mẫu đã có.
3. Giữ Terminal chạy và mở [dashboard](http://127.0.0.1:8000/). Nhập `admin` và mật khẩu vừa đặt vào form **Sign in**.

**Những lần sau**

Chạy `python3 server.py serve` trong cùng thư mục rồi đăng nhập bằng tài khoản đã tạo. Nhấn **Ctrl+C** để dừng máy chủ. Nếu cổng 8000 đang bận, dùng `python3 server.py serve --port 8001` và mở [dashboard ở cổng 8001](http://127.0.0.1:8001/).

## 3. Sử dụng dashboard

| Trang | Thao tác |
| --- | --- |
| **Overview** | Xem tổng quan, biểu đồ và hàng chờ duyệt. Mở một sự kiện từ danh sách để xem chi tiết. |
| **PPE Violations** | Tìm theo ID, camera, vị trí hoặc loại vi phạm. Lọc theo trạng thái, loại PPE và camera. Bấm **Details** để mở sự kiện. |
| **Cameras & Devices** | Xem danh sách camera, trạng thái và thông tin thiết bị minh họa. |
| **Reports** | Xem thống kê theo **Today**, **7 days** hoặc **30 days**. |
| **Users & Access** | Tạo, cập nhật hoặc thu hồi tài khoản trong công trường. Trang dành cho admin. |
| **Event Delivery** | Xem trạng thái ACK, buffered và retry của các sự kiện. Trang dành cho admin khi chạy backend. **Simulate retry** chỉ có trong Simulation. |

Trong **Details**, operator hoặc admin có thể dùng **Save note**, **Confirm violation**, **Mark as false alarm** hoặc **Reopen review** tùy trạng thái sự kiện. Ghi chú dài tối đa 500 ký tự. Khi chạy backend, hệ thống lưu người duyệt và thời điểm duyệt theo UTC. Nếu có người vừa cập nhật cùng sự kiện, mở lại chi tiết để lấy phiên bản mới trước khi thao tác tiếp.

**Export CSV** xuất toàn bộ kết quả khớp bộ lọc ở **PPE Violations**, kể cả các trang sau. Ở **Overview** và **Reports**, phạm vi xuất theo khoảng thời gian đang chọn.

## 4. Tài khoản và phân quyền

| Vai trò | Quyền trong công trường được gán |
| --- | --- |
| `viewer` | Xem sự kiện, bằng chứng và báo cáo. |
| `operator` | Quyền của viewer, thêm ghi chú, xác nhận vi phạm, đánh dấu báo nhầm, mở lại lượt duyệt và xuất CSV. |
| `admin` | Quyền của operator, quản lý tài khoản và xem **Event Delivery**. |

Trong **Users & Access**, nhập username, vai trò và mật khẩu rồi bấm **Save account**. Lưu lại một username đã tồn tại trong cùng công trường sẽ cập nhật vai trò, đặt lại mật khẩu và kết thúc các phiên của tài khoản đó. **Remove access** thu hồi tài khoản. Admin có thể quản lý các tài khoản khác của công trường mình. Mỗi username dùng duy nhất trong một cơ sở dữ liệu.

Phiên đăng nhập có hạn 8 giờ. Bấm **Sign out** để kết thúc phiên. Nếu quên mật khẩu admin, mở Terminal trong thư mục dự án và chạy lại:

```bash
python3 server.py account admin admin site-a
```

Với tài khoản khác, dùng đúng username, vai trò và mã công trường đang được gán. Để cấp admin đầu tiên cho một công trường mới, dùng cùng lệnh với username mới và mã công trường tương ứng.

## 5. Nhập sự kiện từ Edge AI

Tạo `event.json` chứa một sự kiện. Dùng ngày giờ phát hiện thực tế theo giờ Việt Nam để sự kiện xuất hiện trong khoảng báo cáo phù hợp.

```json
{
  "id": "EDGE-A-001",
  "day": "2026-11-20",
  "time": "09:15:27",
  "cam": "CAM-01",
  "kind": "no_helmet",
  "confidence": 0.94,
  "delivery": "ack"
}
```

| Trường | Giá trị |
| --- | --- |
| `id` | Tối đa 64 ký tự ASCII gồm chữ cái, số, gạch ngang hoặc gạch dưới. ID phải duy nhất trong công trường. |
| `day` và `time` | `YYYY-MM-DD` và `HH:MM:SS` theo giờ Việt Nam (UTC+7). |
| `cam` | `CAM-01` đến `CAM-16`. |
| `kind` | `no_helmet` hoặc `no_vest`. |
| `confidence` | Số từ 0 đến 1. |
| `delivery` | `ack`, `buffered` hoặc `retry`. |

Chạy một trong hai lệnh từ Terminal trong thư mục dự án. Nếu server đang chạy, dùng một tab Terminal khác.

```bash
# Chỉ nhập sự kiện
python3 server.py import-event site-a event.json

# Nhập sự kiện kèm JPEG tối đa 8 MiB
python3 server.py import-event site-a event.json --snapshot evidence.jpg
```

Sự kiện mới bắt đầu ở trạng thái **Pending review**. Tải lại trang rồi mở **PPE Violations → Details** để xem sự kiện và ảnh bằng chứng nếu có. Thumbnail trong bảng là ảnh minh họa. Để nối pipeline Edge AI ở bản local, chuyển mỗi sự kiện sang định dạng trên và đưa vào bằng `import-event`. Sau khi đăng nhập, giao diện lấy sự kiện theo công trường qua `GET /api/ppe/events`, với phản hồi gồm `as_of` và `events`.

## 6. Dữ liệu và tệp dự án

| Tệp | Vai trò |
| --- | --- |
| `index.html`, `style.css` | Bố cục và giao diện. |
| `app.js` | Dashboard, điều hướng, báo cáo và thao tác duyệt. |
| `access.js` | Đăng nhập, đăng xuất và quản lý tài khoản. |
| `backend.js` | Tải và kiểm tra dữ liệu từ API sự kiện. |
| `server.py` | Phục vụ giao diện và API, xử lý phân quyền và SQLite. |
| `sample-events.json`, `assets/site-camera.jpg` | Sự kiện mẫu cho lệnh seed và ảnh dùng trong giao diện. |
| `ppe.sqlite3` | Cơ sở dữ liệu tự tạo chứa tài khoản, sự kiện, ảnh và lịch sử duyệt. |

Để sao lưu, dừng server rồi sao chép `ppe.sqlite3` ra vị trí khác. Có thể đặt đường dẫn khác qua biến môi trường `PPE_DATABASE`. Dùng cùng giá trị cho lệnh tạo tài khoản, seed dữ liệu, nhập sự kiện và khởi động server để tất cả thao tác trên cùng cơ sở dữ liệu.

Máy chủ hiện phục vụ trên `127.0.0.1` để trình diễn cục bộ. Danh mục camera, preview, bounding box, IP và telemetry là dữ liệu minh họa. Bản này chưa tích hợp live stream RTSP, heartbeat hoặc bộ nhận sự kiện MQTT, CoAP hay HTTP từ thiết bị edge. Khi triển khai qua mạng, cần máy chủ ứng dụng phù hợp, HTTPS và cookie Secure.

## 7. Xử lý lỗi thường gặp

| Hiện tượng | Cách xử lý |
| --- | --- |
| Màn hình đen ngay khi mở, chưa thấy **Sign in** | Mở địa chỉ của Python server. Thử [mở access.js](http://127.0.0.1:8000/access.js). Nếu thấy `401` ở đường dẫn này, kiểm tra `STATIC` trong `server.py` có `'/access.js'`, rồi khởi động lại server. |
| Đăng nhập được, thấy sidebar nhưng vùng giữa trống | Kiểm tra trong `app.js` có dòng `const main = document.querySelector('#content');`. Sau khi lưu, tải lại mạnh bằng **⌘+Shift+R** trên Chrome macOS hoặc **Ctrl+Shift+R** trên Windows. |
| Dashboard mở được nhưng ít hoặc trống sự kiện | Xóa bộ lọc **PPE Violations**, kiểm tra công trường của tài khoản và khoảng ngày trong báo cáo. Bản backend chỉ có những sự kiện đã seed hoặc nhập vào cơ sở dữ liệu của công trường đó. |
| Quên mật khẩu hoặc gặp **Sign in with a valid account** | Kiểm tra username, mật khẩu và cơ sở dữ liệu mà server đang dùng. Đặt lại mật khẩu theo mục 4 nếu cần. Phản hồi `401` tại `/api/session` khi chưa đăng nhập là bình thường. |
| Báo **Too many attempts** | Chờ khoảng 5 phút rồi thử lại. |
| Trình duyệt báo không kết nối hoặc Terminal báo cổng đã dùng | Giữ cửa sổ server đang chạy, kiểm tra cổng Terminal hiển thị hoặc khởi động ở cổng 8001. |
| Thấy chữ **Simulation** dù muốn dùng tài khoản | Đóng tab đang mở tệp trực tiếp và mở địa chỉ `http://127.0.0.1:8000/` sau khi khởi động Python server. |

Xem danh sách lệnh bằng `python3 server.py --help` hoặc xem tùy chọn của từng lệnh bằng `python3 server.py import-event --help`.
