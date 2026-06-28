# assets/README.md

## Logo trường

File logo thật **chưa có** trong dự án này. Quy ước đường dẫn:

```text
assets/logo_hcmue.png
```

File hiện tại `assets/logo_hcmue_PLACEHOLDER.txt` chỉ là placeholder văn
bản, không phải ảnh logo. Toàn bộ LaTeX/Beamer trong `reports/` dùng logic
có điều kiện (`\IfFileExists{assets/logo_hcmue.png}{...}{...}`) để:

* Hiển thị logo nếu `assets/logo_hcmue.png` tồn tại.
* Vẫn biên dịch được nếu file chưa tồn tại (không có lỗi compile).

## Cách thêm logo thật

1. Lấy file logo chính thức của Trường Đại học Sư phạm Thành phố Hồ Chí
   Minh (HCMUE) từ nguồn chính thức (ví dụ website trường, theo đúng quy
   định sử dụng logo của trường). Không tự vẽ lại logo, không dùng logo
   không rõ nguồn.
2. Đặt file vào đúng đường dẫn: `assets/logo_hcmue.png`.
3. Biên dịch lại các file LaTeX/Beamer trong `reports/` — logo sẽ tự xuất
   hiện ở trang bìa nhờ logic `\IfFileExists`.
4. Không cần sửa code LaTeX khi thêm logo.

## Quy tắc

* Không tự tải logo không rõ nguồn gốc.
* Không tự vẽ lại logo bằng tay (vector hóa lại, mô phỏng...).
* Không dùng logo giả hoặc logo của trường khác.
