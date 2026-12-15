# YouTube Highlight Tool

GUI (Tkinter) cắt video thành từng đoạn, tự chấm điểm các đoạn có cảnh "hay", gộp lại thành highlight video và xuất thumbnail.

## Yêu cầu

- Python 3.8+
- ffmpeg và ffprobe có trong `PATH` ([tải tại đây](https://ffmpeg.org/download.html))

## Cách dùng

```bash
python app.py
```

1. **Chọn video** (`.mp4 .mkv .mov`) và **chọn thư mục lưu** kết quả.
2. Nhập **thời lượng mỗi đoạn** (giây, mặc định 60).
3. Bấm theo thứ tự:
   - `1️⃣ Cắt video thành đoạn` → `part_000.mp4`, `part_001.mp4`, ...
   - `2️⃣ Gộp các đoạn hay nhất (tự chọn)` → `highlight_video.mp4`
   - `3️⃣ Tạo Thumbnail đẹp` → `thumbnail.jpg`

## Ghi chú kỹ thuật

- Cắt và gộp dùng `-c copy` — không re-encode, nhanh, không mất chất lượng.
- Điểm "hay" của mỗi đoạn = số lần ffmpeg phát hiện chuyển cảnh (`select=gt(scene\,0.3)`), đoạn nào từ điểm trung bình trở lên và > 0 thì được chọn.
- Thumbnail lấy frame đầu tiên có chuyển cảnh mạnh (`scene > 0.4`).
- Đóng gói EXE bằng PyInstaller: `pyinstaller app.spec` (kèm `app.spec` trong repo).

## Cấu trúc

```
app.py     # toàn bộ tool: core ffmpeg + UI
app.spec   # cấu hình PyInstaller
```
