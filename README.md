<p align="center">
  <img src="./public/tqn-logo.svg" alt="Logo CLB Than Quảng Ninh" width="120" />
</p>

<h1 align="center">Than Quảng Ninh (1956 – 2021)</h1>
<p align="center"><strong>Bách khoa toàn thư &amp; Bảo tàng số Vùng Mỏ</strong></p>
<p align="center">
  🌐 <strong>Trang web công khai:</strong> <a href="https://than-quang-ninh-in-our-hearts.vercel.app">https://than-quang-ninh-in-our-hearts.vercel.app</a>
</p>

---

Dự án lưu trữ, số hóa và tái hiện lịch sử **CLB Bóng đá Than Quảng Ninh (24/04/1956 – 25/08/2021)** bằng giao diện Dark Mode mang bản sắc vùng Mỏ (`#003399` Xanh Dương – `#121212` Đen Than – `#D4AF37` Vàng Đồng), tuân thủ tuyệt đối nguyên tắc **không bịa đặt số liệu**.

## Quy mô dữ liệu đã kiểm chứng

| Hạng mục | Số liệu | Phạm vi & Nguồn đối chiếu |
| --- | ---: | --- |
| **Trận đấu** | **363** | 6 giải đấu: V.League 1 (`185`), V.League 2 (`140`), Cúp Quốc gia (`24`), Siêu Cúp Quốc gia (`1`), AFC Cup (`7`), Giao hữu CLB (`6`) |
| **Cầu thủ** | **156** | Bao gồm các thế hệ lịch sử `1956–2007`, đội hình Hạng Nhất `2009–2013` và toàn bộ đội hình V.League 1 `2014–2021` (`280/280` bàn thắng khớp kho trận đấu) |
| **Huấn luyện viên** | **5 giai đoạn** | Phủ trọn `357/357` trận đấu chính thức giai đoạn `2008–2021` (Đinh Cao Nghĩa, Phan Thanh Hùng, Hoàng Thọ, Phạm Như Thuần) |
| **Góc Khán đài** | **15 video** | 3 ca khúc truyền thống vùng Mỏ &amp; Hội CĐV + 12 video trận đấu kinh điển đã kiểm tra oEmbed YouTube HTTP 200 |

## Nguyên tắc minh bạch dữ liệu

- Mọi chỉ số trận đấu, cầu thủ và HLV đều gắn nguồn kiểm chứng (`source`).
- Chỉ số nào chưa có tư liệu số hóa (như số phút thi đấu, kiến tạo hoặc thẻ phạt ở các mùa cũ trước V.League 1) **được giữ `null`** và hiển thị trạng thái **`Chưa đủ`** hoặc **`số+`** thay vì tự động cộng ra số `0` giả.
- Các tư liệu hình ảnh/video chưa xác thực được nguồn công khai hợp lệ đều được ghi rõ lý do thiếu (`missing_data_notes`, `missingVideoReason`).

## Công nghệ sử dụng

- **React 19** + **Vite 6** + **Tailwind CSS 4**
- **Lucide React** (hệ thống icon)
- **GitHub Actions** (CI tự động build và kiểm tra toàn vẹn dữ liệu offline khi push/PR vào `main`)
- **Vercel** (hosting tĩnh, SPA routing, HTTP cache/security headers qua [vercel.json](./vercel.json))

## Chạy và kiểm thử tại máy local

```bash
# Cài đặt dependencies
npm install

# Khởi chạy server dev
npm run dev

# Build bản production
npm run build

# Kiểm tra toàn vẹn dữ liệu (khớp tỷ số, cầu thủ, HLV, logo và oEmbed YouTube)
python scripts/verify_all_integrity.py
```

## Quy trình CI/CD (GitHub + Vercel)

1. Mỗi lần `git push` hoặc mở Pull Request lên nhánh `main`, workflow [ci.yml](./.github/workflows/ci.yml) sẽ tự động cài đặt dependencies, chạy `npm run build` và đối chiếu toàn bộ `363` trận đấu, `156` cầu thủ, `5` giai đoạn HLV cùng tài nguyên tĩnh trong `dist/`.
2. Khi kết nối repository với **Vercel**, mọi commit mới trên `main` sẽ tự động được build bằng Vite (`npm run build`) và phát hành ra link công khai (`outputDirectory: dist`).
