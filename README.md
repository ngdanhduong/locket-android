# Locket Android Mod (`com.locket.Locket` v1.247.3)

Bộ cấu hình và script tự động đóng gói **Locket Widget `1.247.3`** (non-root) sử dụng **Morphe CLI (`v2.7.0-dev.2`)** + **137 patch** từ [`k4z3x0r/kazexor-patches`](https://github.com/k4z3x0r/kazexor-patches) (`v1.82.1`).

> File APK build sẵn (`Locket_1.247.3_kazexor_60s.apk`) được đính kèm trong mục **GitHub Releases** của repo này để tải và cài trực tiếp mà không làm nặng lịch sử Git.

## Tính năng chính đã tích hợp (137/137 patches)

- **Photobooth & Khung ảnh:**
  - `Live 4-Shot Burst Photobooth Camera` & `Photobooth & Collage Studio` (2×2, 1×2, Dải 4 ảnh, Polaroid Đôi — xuất `1440×1440`).
  - `Pro-Mist glow, Leica frames & Photobooth studio` (khung Leica Trắng / Đen, viền cuộn film 35mm).
  - `No-Crop gallery blur fit & Polaroid` (giữ nguyên tỷ lệ ảnh/video không bị cắt với nền blur, Polaroid, Cinema Matte).
  - `35mm Half-Frame Diptych camera` (`17A | 18A`) & `Dual-Camera PiP mode`.
- **Sticker & Chỉnh ảnh:**
  - `Interactive Sticker & Transparent PNG Editor` (12 sticker Film/VN có sẵn + nhập ảnh PNG trong suốt kéo/xoay/phóng 2 ngón).
  - `Doodle & privacy mosaic blur studio`.
- **Quay video 60 giây & Xử lý video:**
  - `High-quality media` với **`maxRecordingSeconds=60`** (bitrate tự động tối ưu dưới ngưỡng upload Firebase Storage, hỗ trợ chỉnh bitrate trực tiếp trong Settings).
  - `Upload videos from camera roll`, `Video GPU filters, date stamp & no-crop`, `Video Speed (Slow-Mo / 2×)`, `Video Voice FX & Custom MP3/M4A BGM Mixer`.
- **Caption & Overlay:**
  - `Unlock all caption overlays` (Music, Weather, Location, Holiday 24/7) + Custom Gradient Caption Studio.
  - `Vietnamese viral caption pack` (`🇻🇳 Trend VN`), `Unlimited captions`, `Extra caption presets`.
- **Màu film kiểu Dazz Cam:**
  - `Live camera filters (iOS & Film)`, `CineStill 800T Halation, Light Leak & RGB FX`, `3D LUT (.cube) cinema color grading`, `Live viewfinder Pro Color Tone & LUT preview`, `Retro film date stamp`, `Optical Lens FX`.
- **Gold & Quyền riêng tư:**
  - `Unlock Gold`, `Locket Gold ring & badge`, `App icon studio (35 icons)`, `Remove ads`, `Ghost mode`, `Anti-unsend`, `Keep deleted Lockets`, `Save & share any moment`, `Spoof Firebase signing certificate`.

## Cách mở menu tính năng trong app

1. Mở **Locket → Ảnh đại diện (Profile, góc trên trái) → Hỗ trợ (Support) → `Locket Patches`** *(hoặc nhấn giữ icon app Locket ngoài màn hình chính → chọn `Locket Patches`)*.
2. Dùng thanh tìm kiếm ở trên cùng và gõ từ khóa (`photobooth`, `leica`, `polaroid`, `sticker`, `lut`, `cinestill`, `date`, `caption`) để mở nhanh từng studio hoặc bật/tắt sống.

## Cách tự build lại trên Windows

Yêu cầu: **JDK 17+**, **Python 3.10+**, **GitHub CLI (`gh`)**, và **ADB** (nếu muốn cài thẳng qua USB).

```powershell
# Chỉ build ra dist/Locket_1.247.3_kazexor_60s.apk
.\scripts\build-and-install.ps1

# Build và cài thẳng lên điện thoại Android đang cắm USB
.\scripts\build-and-install.ps1 -Install
```

## Cấu trúc thư mục

- `config/patch-config.json` — Thông số phiên bản Locket, Morphe CLI, gói patch và tùy chọn quay 60s.
- `scripts/download_locket.py` — Script tải đa luồng bản `Locket_1.247.3.xapk` sạch có kiểm tra dung lượng & ZIP CRC.
- `scripts/build-and-install.ps1` — Script tự động tải công cụ, patch APK và cài qua ADB.
- `docs/locket_patches.txt` — Toàn bộ danh sách 141 patch và option của `com.locket.Locket`.
- `docs/patch-result.json` — Kết quả build đã xác nhận (`137 applied`, `0 failed`).
