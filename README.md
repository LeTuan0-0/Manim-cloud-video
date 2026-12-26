# Manim Cloud — Quy trình 3 bước từ Kịch bản → Video HQ

Chạy hoàn toàn trên **GitHub Actions** với **Manim Community bản full (kèm LaTeX + FFmpeg + Pango + Cairo)** và lồng giọng AI tiếng Việt miễn phí bằng **`edge-tts`**.

## Quy trình làm việc

1. **Đưa kịch bản** vào [scripts/current.json](scripts/current.json) (hoặc nhờ Antigravity tạo/sửa hộ).
2. Vào tab **Actions** → chọn **Manim Video Pipeline** → nhấn **Run workflow**:
   - **Bước 1 — `preview`**: Render nhanh `480p 15fps`, chưa lồng giọng → tải `preview.mp4` xem thử bố cục & nội dung.
   - **Bước 2 — `preview_voice`**: Render nhanh `480p 15fps`, **có lồng giọng AI (`vi-VN-HoaiMyNeural` hoặc `vi-VN-NamMinhNeural`)** + phụ đề `subtitles.srt` → tải `preview_voice.mp4` nghe thử độ khớp.
   - **Bước 3 — `hq`**: Ưng ý rồi thì chọn `hq` (`h` = Full HD 1080p60, `k` = 4K60) → tự động xuất `final_hq.mp4` + `subtitles.srt`.

## Cấu trúc file
- [scripts/current.json](scripts/current.json) — Kịch bản dạng JSON (hỗ trợ loại cảnh `title`, `formula`, `bullets`, `graph`, hoặc gắn `custom_file` + `custom_scene` nếu muốn animation riêng).
- [pipeline/auto_scene.py](pipeline/auto_scene.py) — Bộ dựng hình Manim tự động từ JSON.
- [pipeline/run_pipeline.py](pipeline/run_pipeline.py) — Bộ điều phối: sinh giọng TTS → đo độ dài → đồng bộ thời lượng scene → render → ghép video bằng `ffmpeg`.
- [.github/workflows/render-manim.yml](.github/workflows/render-manim.yml) — Workflow GitHub Actions 3 chế độ.
- [scenes/demo.py](scenes/demo.py) — Scene mẫu thủ công tham khảo.

## Các loại cảnh có sẵn trong `scripts/current.json`
| `type` | Thuộc tính chính | Công dụng |
|---|---|---|
| `title` | `heading`, `subheading` | Mở đầu / chuyển chương |
| `formula` | `heading`, `formula` (LaTeX), `caption` | Công thức toán đẹp bằng LaTeX |
| `bullets` | `heading`, `bullets` (danh sách chuỗi) | Liệt kê ý chính |
| `graph` | `heading`, `expr` (vd `sin(x)`), `label` | Vẽ đồ thị hàm số |
| *(tuỳ chỉnh)* | `custom_file`, `custom_scene` | Gắn class `Scene` Manim viết riêng |

## Đưa lên GitHub (chỉ làm 1 lần)
```bash
cd /data/user/0/ai.antigem/files/home/.gemini/antigravity-cli/scratch/manim-cloud
git init
git add .
git commit -m "Setup 3-stage Manim Cloud pipeline with TTS"
git branch -M main
git remote add origin https://github.com/<USERNAME>/<REPO_NAME>.git
git push -u origin main
```
