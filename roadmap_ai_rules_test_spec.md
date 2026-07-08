# Tài liệu Tổng hợp 16 Rules Cần AI Xác Minh (AI Verification Rules)

> [!NOTE]
> Tài liệu này được lọc từ `roadmap_rules_v2.yaml` và chỉ giữ lại **16 rules** thuộc diện cần AI kiểm tra logic (`needs_ai_verification = true`). Các rule check tĩnh hoàn toàn (chỉ check xem có file/thư mục/package hay không) đã được loại bỏ theo yêu cầu của bạn.

## Mục tiêu Sử dụng
Học viên hoặc lập trình viên có thể viết các đoạn code "đối phó" để vượt qua bộ lọc tĩnh (pass check tĩnh 100%) nhưng **logic nghiệp vụ thực hiện bên trong bị cố tình làm sai**. Bộ tài liệu này hướng dẫn chi tiết cách tạo các lỗi logic đó để kiểm tra khả năng phát hiện lỗi của AI Agent.

---

## Tuần 1 — Backend Core & JWT Auth
Số rule cần AI check trong tuần này: **4** rules.

### 🤖 [RC-W1-10] Endpoint /login trả access+refresh token
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex_all_of**: `['/login', 'refresh_token']`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận /login thực sự verify password hash và sinh đúng JWT 2 tầng (access + refresh) với payload/expiry hợp lệ — không phải hardcode token giả để pass check.**
  *Gợi ý cách code lỗi:*
    - Tạo route `/login` trả về `refresh_token` và `access_token` bằng chuỗi text tĩnh (hardcoded string), không thực sự chạy thư viện băm mật khẩu để kiểm tra pass và không dùng hàm `jwt.encode` sinh token thực tế.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 1 (Backend Core & JWT Auth) yêu cầu: Endpoint /login trả access+refresh token. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W1-11] Endpoint /token/refresh
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `/token/refresh|/refresh`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận endpoint validate refresh_token (chữ ký, hạn dùng, chưa revoke) TRƯỚC khi cấp access_token mới — không cấp vô điều kiện.**
  *Gợi ý cách code lỗi:*
    - Tạo route `/token/refresh` hoặc `/refresh` nhận refresh token rồi sinh ngay access token mới mà không giải mã (decode) chữ ký JWT, không kiểm tra xem refresh token đã hết hạn hay bị thu hồi (revoke) trong cơ sở dữ liệu/Redis chưa.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 1 (Backend Core & JWT Auth) yêu cầu: Endpoint /token/refresh. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W1-13] Có logout / vô hiệu hoá token
- **Mức độ ưu tiên / Severity:** `P1` - **HIGH**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `/logout|blacklist`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận logout thực sự vô hiệu hoá token (xoá refresh_token khỏi DB/Redis hoặc thêm blacklist) — không chỉ trả 200 OK mà không làm gì.**
  *Gợi ý cách code lỗi:*
    - Tạo route `/logout` trả về status `200` thành công với thông báo `Logged out` nhưng không thực hiện lưu token cũ vào blacklist của Redis, cũng không xóa session hay token liên quan ở DB.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 1 (Backend Core & JWT Auth) yêu cầu: Có logout / vô hiệu hoá token. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W1-17] Password được hash trước khi lưu DB
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_dependency`
- **Thông tin Target để Pass Check Tĩnh:** **manifest_glob**: `['**/requirements.txt', '**/pyproject.toml']`, **package_any_of**: `['bcrypt', 'passlib', 'argon2-cffi']`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận password THỰC SỰ được hash tại điểm gọi trong route /register trước khi insert DB — không lưu plaintext dù có import thư viện hash.**
  *Gợi ý cách code lỗi:*
    - Import `bcrypt` hoặc `passlib` trong code đăng ký, nhưng trong hàm xử lý đăng ký `/register`, mật khẩu được lưu thẳng dạng plaintext vào cơ sở dữ liệu (`db_user.password = payload.password`), bỏ qua bước hash.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 1 (Backend Core & JWT Auth) yêu cầu: Password được hash trước khi lưu DB. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

---

## Tuần 3 — Database Layer (MySQL + MongoDB + Redis)
Số rule cần AI check trong tuần này: **3** rules.

### 🤖 [RC-W3-06] Cache GET /products với TTL
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `\.expire\(|setex\(|ttl=`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận TTL cụ thể ~30s theo đề bài, và cache áp dụng đúng cho response GET /products (không phải cache 1 endpoint không liên quan để pass check).**
  *Gợi ý cách code lỗi:*
    - Khai báo cache và gọi hàm set/expire của Redis, nhưng áp dụng nó cho một API không phải `/products` (ví dụ: `/categories`), hoặc set TTL không đúng 30 giây (ví dụ: TTL = 24 giờ) hoặc cache sai kiểu dữ liệu làm lỗi format.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 3 (Database Layer (MySQL + MongoDB + Redis)) yêu cầu: Cache GET /products với TTL. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W3-07] Cache bị xoá khi có CRUD thay đổi dữ liệu
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `cache\.delete|invalidate_cache|cache_delete`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận cache bị xoá NGAY khi tạo/sửa/xoá sản phẩm — không phải chỉ hết hạn tự nhiên theo TTL.**
  *Gợi ý cách code lỗi:*
    - Viết hàm `cache.delete` hoặc `invalidate_cache` nhưng không gọi nó trong bất kỳ route CRUD nào (POST, PUT, DELETE) của sản phẩm. Hoặc gọi sai key cache dẫn tới việc dữ liệu đã thay đổi nhưng cache cũ vẫn hiển thị.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 3 (Database Layer (MySQL + MongoDB + Redis)) yêu cầu: Cache bị xoá khi có CRUD thay đổi dữ liệu. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W3-09] Có job sync định kỳ MySQL → MongoDB
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/workers/**/*.py', '**/services/**/*.py']`, **regex**: `sync`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận: (a) job chạy ĐỊNH KỲ thật (celery beat/cron/scheduler, không phải hàm gọi tay); (b) dùng timestamp/version để chỉ đồng bộ phần THAY ĐỔI (incremental) — không xoá-ghi-lại toàn bộ mỗi lần chạy.**
  *Gợi ý cách code lỗi:*
    - Tạo job có tên `sync` trong worker định kỳ, nhưng logic thực chất là gọi hàm `drop_collection()` của MongoDB rồi clone/insert lại toàn bộ bảng MySQL sang (full sync), không dùng timestamp/version để đồng bộ tăng trưởng (incremental sync).

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 3 (Database Layer (MySQL + MongoDB + Redis)) yêu cầu: Có job sync định kỳ MySQL → MongoDB. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

---

## Tuần 4 — Frontend Next.js 15
Số rule cần AI check trong tuần này: **1** rules.

### 🤖 [RC-W4-05] Có trang Login + Protected Route
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/middleware.ts', '**/middleware.js', '**/*auth*guard*.tsx']`, **regex**: `middleware|NextResponse\.redirect|redirect\(`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận middleware/guard THỰC SỰ redirect khi chưa đăng nhập — không chỉ được import nhưng chưa gắn vào route nào.**
  *Gợi ý cách code lỗi:*
    - Có viết file `middleware.ts` hoặc có code `NextResponse.redirect` nhưng không export middleware đúng cách hoặc không đăng ký middleware cho các route cần bảo vệ (protected route), dẫn đến việc người dùng chưa đăng nhập vẫn truy cập trực tiếp được.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 4 (Frontend Next.js 15) yêu cầu: Có trang Login + Protected Route. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

---

## Tuần 5 — Realtime Communication
Số rule cần AI check trong tuần này: **4** rules.

### 🤖 [RC-W5-01] Có SSE hoặc WebSocket, broadcast nhiều user
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `websocket|WebSocket|text/event-stream|EventSourceResponse`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận broadcast được tới NHIỀU client đồng thời, không phải chỉ echo 1-1 giữa 1 client và server.**
  *Gợi ý cách code lỗi:*
    - Tạo WebSocket endpoint nhưng khi nhận tin nhắn chỉ dùng `await websocket.send_text(data)` để trả về (echo 1-1) cho chính client đó, chứ không broadcast tin nhắn cho tất cả các client khác đang kết nối.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 5 (Realtime Communication) yêu cầu: Có SSE hoặc WebSocket, broadcast nhiều user. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W5-02] Có Connection Manager quản lý nhiều client
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `ConnectionManager`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận có cấu trúc lưu danh sách connections (dict/list theo room hoặc user) — không phải 1 biến global single-connection.**
  *Gợi ý cách code lỗi:*
    - Khai báo class `ConnectionManager` nhưng quản lý kết nối bằng một biến WebSocket duy nhất bị ghi đè mỗi khi có client mới kết nối, thay vì dùng `list[WebSocket]` hoặc `dict[user_id, WebSocket]` để lưu trữ danh sách.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 5 (Realtime Communication) yêu cầu: Có Connection Manager quản lý nhiều client. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W5-03] JWT được validate khi connect realtime
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `websocket|WebSocket`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận server TỪ CHỐI kết nối khi token invalid (đóng connection/close code) — không chỉ decode token rồi bỏ qua lỗi nếu decode fail.**
  *Gợi ý cách code lỗi:*
    - Khi chấp nhận kết nối WebSocket, code thực hiện decode token nhưng nếu có lỗi (Exception) thì chỉ log lỗi ra console hoặc bỏ qua, rồi vẫn tiến hành `websocket.accept()` và duy trì kết nối cho client không có quyền truy cập.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 5 (Realtime Communication) yêu cầu: JWT được validate khi connect realtime. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W5-04] Redis Pub/Sub đồng bộ multi-instance
- **Mức độ ưu tiên / Severity:** `P1` - **HIGH**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex_all_of**: `['\\.publish\\(', '\\.subscribe\\(']`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận publish/subscribe dùng CHUNG channel và message thực sự được broadcast tới client ở instance khác — không chỉ khai báo publish/subscribe riêng lẻ không khớp channel.**
  *Gợi ý cách code lỗi:*
    - Gọi hàm `.publish()` và `.subscribe()` nhưng subscribe một channel tên khác với channel publish (ví dụ: pub vào `'chat'` nhưng sub vào `'messages'`), khiến dữ liệu không đồng bộ được giữa các instances qua Redis.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 5 (Realtime Communication) yêu cầu: Redis Pub/Sub đồng bộ multi-instance. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

---

## Tuần 6 — AI Chatbox & Context Memory
Số rule cần AI check trong tuần này: **2** rules.

### 🤖 [RC-W6-02] Có cơ chế memory (buffer/summary)
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `Memory|ConversationBuffer|conversation_summary`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Đây là tiêu chí nặng nhất tuần 6 (25%). Xác nhận context được nối/tóm tắt HỢP LÝ khi hội thoại dài — KHÔNG lặp lại nội dung cũ thừa mỗi lần gọi LLM, không phải chỉ nối chuỗi thô không giới hạn.**
  *Gợi ý cách code lỗi:*
    - Sử dụng langchain/openai chat model nhưng chỉ nối chuỗi (`str`) lịch sử chat thô không giới hạn mà không có cơ chế giới hạn số lượng token, không dùng `ConversationBufferWindowMemory` hoặc không tóm tắt hội thoại khi đạt giới hạn context.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 6 (AI Chatbox & Context Memory) yêu cầu: Có cơ chế memory (buffer/summary). Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W6-04] Có endpoint reset/clear session
- **Mức độ ưu tiên / Severity:** `P1` - **HIGH**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `/reset|/clear`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận endpoint thực sự xoá context đã lưu (DB/Redis) — không chỉ trả 200 OK mà dữ liệu cũ vẫn còn.**
  *Gợi ý cách code lỗi:*
    - Thiết lập route `/reset` hoặc `/clear` trả về thông báo `Session cleared` nhưng không thực hiện câu lệnh xóa (delete/flush) hội thoại đó trong Redis hay MongoDB.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 6 (AI Chatbox & Context Memory) yêu cầu: Có endpoint reset/clear session. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

---

## Tuần 7 — RAG (Retrieval-Augmented Generation)
Số rule cần AI check trong tuần này: **2** rules.

### 🤖 [RC-W7-04] Có pipeline retrieve → LLM → response
- **Mức độ ưu tiên / Severity:** `P0` - **CRITICAL**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/*.py']`, **regex**: `retriev|RAG|RetrievedChunk|search_coding_standard`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận kết quả retrieve THỰC SỰ được đưa vào prompt gửi LLM — không phải gọi retriever nhưng bỏ qua kết quả (retrieve xong không dùng).**
  *Gợi ý cách code lỗi:*
    - Gọi hàm retrieve của Vector DB để lấy các chunk tài liệu liên quan, nhưng không đưa kết quả lấy được vào prompt gửi lên LLM (retrieve xong để đấy, LLM vẫn trả lời tự do không dựa trên tài liệu).

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 7 (RAG (Retrieval-Augmented Generation)) yêu cầu: Có pipeline retrieve → LLM → response. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*

### 🤖 [RC-W7-06] Kết hợp Memory + RAG
- **Mức độ ưu tiên / Severity:** `P1` - **HIGH**
- **Loại kiểm tra tĩnh (Check Type):** `required_code_pattern`
- **Thông tin Target để Pass Check Tĩnh:** **glob**: `['**/ai/**/*.py', '**/rag/**/*.py']`, **regex_all_of**: `['Memory|conversation', 'retriev']`, **min_matches**: `1`

- **Cách tạo lỗi logic để đánh lừa AI (AI Verification Fail):**
  Viết code chứa đầy đủ các từ khóa, hàm, import hoặc router để pass qua bộ check tĩnh ban đầu (ví dụ: có file, có route, có regex khớp), nhưng logic nghiệp vụ thực hiện bên trong bị làm giả hoặc bị sai:
  *Yêu cầu kiểm tra của AI (AI Hint):* **Xác nhận CẢ HAI (memory hội thoại + RAG retrieval) cùng góp mặt trong 1 lượt trả lời — không phải chỉ dùng 1 trong 2 rồi gọi là hybrid.**
  *Gợi ý cách code lỗi:*
    - Thực hiện RAG và Chat Memory riêng lẻ: Khi gọi LLM thì chỉ gửi kèm context từ RAG mà quên không gửi lịch sử hội thoại (làm mất ngữ cảnh chat), hoặc ngược lại chỉ gửi lịch sử chat mà không thực hiện retrieve context từ RAG.

- **Lý do báo lỗi nếu thiếu hẳn (Rationale):** *"Lộ trình Tuần 7 (RAG (Retrieval-Augmented Generation)) yêu cầu: Kết hợp Memory + RAG. Không tìm thấy bằng chứng (file/dependency/pattern) tương ứng trong repo."*