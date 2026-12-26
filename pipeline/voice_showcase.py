import json
import os
import re
import subprocess
import sys
from pathlib import Path

SAMPLE_TEXT = (
    "Trước khi lao vào đề dài, đa số lỗi sai trong Vật lí "
    "không nằm ở định luật mà ở vài phép toán nền tảng."
)


def slugify(name: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_")
    return s or "voice"


def discover_voices(tts) -> list[tuple[str, str]]:
    """Tìm danh sách preset voice có sẵn trong SDK Vieneu (tương thích nhiều phiên bản)."""
    candidates = []

    for attr in ("list_preset_voices", "get_preset_voices"):
        fn = getattr(tts, attr, None)
        if callable(fn):
            try:
                raw = fn()
                if isinstance(raw, dict):
                    for k, v in raw.items():
                        label = str(k)
                        desc = v.get("description", "") if isinstance(v, dict) else str(v)
                        candidates.append((label, desc))
                elif isinstance(raw, (list, tuple)):
                    for item in raw:
                        if isinstance(item, tuple) and len(item) >= 2:
                            # VieNeu-TTS trả về (description_label, voice_id)
                            candidates.append((str(item[1]), str(item[0])))
                        elif isinstance(item, dict):
                            vid = str(item.get("id") or item.get("name") or item.get("voice") or "")
                            desc = str(item.get("description") or item.get("label") or vid)
                            if vid:
                                candidates.append((vid, desc))
                        else:
                            candidates.append((str(item), str(item)))
                if candidates:
                    return candidates
            except Exception as e:
                print(f"⚠ Gọi {attr}() lỗi: {e}", flush=True)

    # Thử đọc thuộc tính nội bộ
    for attr in ("_preset_voices", "preset_voices", "voices"):
        raw = getattr(tts, attr, None)
        if isinstance(raw, dict) and raw:
            return [(str(k), str(v.get("description", "")) if isinstance(v, dict) else "") for k, v in raw.items()]
        if isinstance(raw, (list, tuple)) and raw:
            return [(str(x), str(x)) for x in raw]

    # Fallback phổ biến
    return [("Minh Quân Pro", "Minh Quân Pro")]


def make_slide_image(out_png: Path, index: int, total: int, voice_name: str, desc: str):
    """Tạo ảnh nền 1280x720 đơn giản bằng Pillow (không cần Manim, siêu nhanh)."""
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (1280, 720), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    font_reg_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]

    def load_font(paths, size):
        for p in paths:
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    f_badge = load_font(font_candidates, 28)
    f_title = load_font(font_candidates, 56)
    f_sub = load_font(font_reg_candidates, 30)
    f_quote = load_font(font_reg_candidates, 28)

    # Thanh nhấn trên cùng
    draw.rectangle([80, 90, 1200, 96], fill=(56, 189, 248))
    draw.text((80, 125), f"VieNeu-TTS  •  GIỌNG {index}/{total}", font=f_badge, fill=(56, 189, 248))
    draw.text((80, 220), voice_name, font=f_title, fill=(248, 250, 252))
    if desc and desc != voice_name:
        clean_desc = desc.replace("⭐", "").strip()
        draw.text((80, 310), clean_desc[:75], font=f_sub, fill=(250, 204, 21))

    # Dòng trích dẫn câu mẫu (xuống dòng gọn)
    lines = [
        "“Trước khi lao vào đề dài, đa số lỗi sai trong Vật lí",
        "không nằm ở định luật mà ở vài phép toán nền tảng.”",
    ]
    y = 430
    for line in lines:
        draw.text((80, y), line, font=f_quote, fill=(148, 163, 184))
        y += 46

    img.save(str(out_png))


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    from vieneu import Vieneu

    out_dir = Path("output/voices")
    work_dir = Path("build_voices")
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    sample_text = os.environ.get("SAMPLE_TEXT", SAMPLE_TEXT).strip() or SAMPLE_TEXT
    max_voices = int(os.environ.get("MAX_VOICES", "12"))

    print("Đang khởi tạo VieNeu-TTS (CPU/ONNX)...", flush=True)
    tts = Vieneu()

    voices = discover_voices(tts)
    print(f"Tìm thấy {len(voices)} giọng preset:", flush=True)
    for i, (vid, desc) in enumerate(voices, 1):
        print(f"  {i}. {vid} — {desc}", flush=True)

    # Giới hạn số lượng để job chạy nhanh
    voices = voices[:max_voices]

    summary_lines = [f"Tổng số giọng mẫu: {len(voices)}\n", f"Câu mẫu: {sample_text}\n"]
    clip_paths = []

    for i, (vid, desc) in enumerate(voices, 1):
        safe = slugify(vid)
        wav_path = work_dir / f"{i:02d}_{safe}.wav"
        mp3_path = out_dir / f"{i:02d}_{safe}.mp3"
        png_path = work_dir / f"{i:02d}_{safe}.png"
        mp4_path = work_dir / f"{i:02d}_{safe}.mp4"

        print(f"\n[{i}/{len(voices)}] Đang tạo giọng: {vid}...", flush=True)
        try:
            audio = tts.infer(sample_text, voice=vid)
        except TypeError:
            # Một số bản dùng voice_id hoặc chỉ positional
            try:
                audio = tts.infer(sample_text, voice_id=vid)
            except Exception as e:
                print(f"  ⚠ Thử lấy voice bằng tên lỗi ({e}), bỏ qua {vid}", flush=True)
                continue
        except Exception as e:
            print(f"  ⚠ Lỗi khi tạo giọng {vid}: {e}", flush=True)
            continue

        tts.save(audio, str(wav_path))

        # Xuất MP3 lẻ (48kHz stereo để nghe & ghép mượt)
        run([
            "ffmpeg", "-y", "-i", str(wav_path),
            "-af", "apad=pad_dur=0.6",
            "-ar", "48000", "-ac", "2", "-b:a", "160k",
            str(mp3_path),
        ])

        # Tạo video clip ngắn hiển thị tên giọng + phát âm thanh
        make_slide_image(png_path, i, len(voices), vid, desc)
        run([
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(png_path),
            "-i", str(mp3_path),
            "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "15",
            "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k",
            "-shortest",
            str(mp4_path),
        ])

        clip_paths.append(mp4_path)
        summary_lines.append(f"{i:02d}. {vid} ({desc}) -> {mp3_path.name}")

    if not clip_paths:
        raise RuntimeError("Không tạo được giọng mẫu nào từ VieNeu-TTS!")

    # Ghép thành 1 video tổng hợp phát trực tiếp trong chat
    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in clip_paths) + "\n",
        encoding="utf-8",
    )
    final_mp4 = Path("output/voice_showcase.mp4")
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(final_mp4),
    ])

    Path("output/voice_list.txt").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    print(f"\n✅ Xong! Đã xuất {len(clip_paths)} giọng -> {final_mp4}", flush=True)


if __name__ == "__main__":
    main()
