import asyncio
import os
import subprocess
from pathlib import Path

SAMPLE_TEXT = (
    "Trước khi lao vào đề dài, đa số lỗi sai trong Vật lí "
    "không nằm ở định luật mà ở vài phép toán nền tảng."
)


def run(cmd):
    subprocess.run(cmd, check=True)


def make_slide_image(out_png: Path, idx: int, total: int, repo_label: str, voice_name: str, note: str):
    from PIL import Image, ImageDraw, ImageFont

    img = Image.new("RGB", (1280, 720), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    bold_paths = [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    reg_paths = [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]

    def load_font(paths, size):
        for p in paths:
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
        return ImageFont.load_default()

    f_badge = load_font(bold_paths, 26)
    f_title = load_font(bold_paths, 52)
    f_sub = load_font(reg_paths, 30)
    f_quote = load_font(reg_paths, 27)

    draw.rectangle([80, 90, 1200, 96], fill=(56, 189, 248))
    draw.text((80, 125), f"REPO {idx}/{total}  •  {repo_label}", font=f_badge, fill=(56, 189, 248))
    draw.text((80, 220), voice_name, font=f_title, fill=(248, 250, 252))
    draw.text((80, 305), note, font=f_sub, fill=(250, 204, 21))

    y = 430
    for line in [
        "“Trước khi lao vào đề dài, đa số lỗi sai trong Vật lí",
        "không nằm ở định luật mà ở vài phép toán nền tảng.”",
    ]:
        draw.text((80, y), line, font=f_quote, fill=(148, 163, 184))
        y += 46

    img.save(str(out_png))


async def gen_edge(text: str, out_path: Path, voice: str, rate: str, pitch: str):
    import edge_tts

    for attempt in range(1, 6):
        try:
            c = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await c.save(str(out_path))
            if out_path.exists() and out_path.stat().st_size > 1000:
                return
            raise RuntimeError("Empty audio")
        except Exception as e:
            if out_path.exists():
                out_path.unlink()
            print(f"  ⚠ edge-tts retry {attempt}/5: {e}", flush=True)
            await asyncio.sleep(attempt * 2)
    raise RuntimeError(f"edge-tts failed for {voice}")


def gen_gtts(text: str, out_path: Path):
    from gtts import gTTS

    tts = gTTS(text=text, lang="vi")
    tts.save(str(out_path))


def gen_piper(text: str, out_wav: Path, model_path: Path):
    proc = subprocess.run(
        ["piper", "--model", str(model_path), "--output_file", str(out_wav)],
        input=text.encode("utf-8"),
        check=True,
    )
    return proc


def gen_mms_vie(text: str, out_wav: Path):
    import torch
    import scipy.io.wavfile as wavfile
    from transformers import AutoTokenizer, VitsModel

    model_id = "facebook/mms-tts-vie"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = VitsModel.from_pretrained(model_id)
    inputs = tokenizer(text, return_tensors="pt")
    with torch.no_grad():
        output = model(**inputs).waveform
    wav = output.squeeze().cpu().numpy()
    wavfile.write(str(out_wav), rate=model.config.sampling_rate, data=wav)


def add_clip(idx, total, repo_label, voice_name, note, raw_audio: Path, work_dir: Path, out_dir: Path):
    mp3_path = out_dir / f"{idx:02d}.mp3"
    png_path = work_dir / f"{idx:02d}.png"
    mp4_path = work_dir / f"{idx:02d}.mp4"

    run([
        "ffmpeg", "-y", "-i", str(raw_audio),
        "-af", "apad=pad_dur=0.6",
        "-ar", "48000", "-ac", "2", "-b:a", "160k",
        str(mp3_path),
    ])
    make_slide_image(png_path, idx, total, repo_label, voice_name, note)
    run([
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(png_path),
        "-i", str(mp3_path),
        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "15",
        "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "160k",
        "-shortest",
        str(mp4_path),
    ])
    return mp4_path


def main():
    out_dir = Path("output/multi_repo")
    work_dir = Path("build_multi_repo")
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    piper_model = Path("models/vi_VN-vais1000-medium.onnx")

    tasks = [
        ("rany2/edge-tts", "NamMinhNeural (Trầm)", "Nam · Bắc · rate=+10%, pitch=-4Hz",
         lambda p: asyncio.run(gen_edge(SAMPLE_TEXT, p, "vi-VN-NamMinhNeural", "+10%", "-4Hz")), ".mp3"),
        ("rany2/edge-tts", "NamMinhNeural (Gốc)", "Nam · Bắc · rate=+0%, pitch=+0Hz",
         lambda p: asyncio.run(gen_edge(SAMPLE_TEXT, p, "vi-VN-NamMinhNeural", "+0%", "+0Hz")), ".mp3"),
        ("rany2/edge-tts", "HoaiMyNeural", "Nữ · Bắc · rate=+0%, pitch=+0Hz",
         lambda p: asyncio.run(gen_edge(SAMPLE_TEXT, p, "vi-VN-HoaiMyNeural", "+0%", "+0Hz")), ".mp3"),
        ("rhasspy/piper", "vi_VN-vais1000-medium", "Offline ONNX · CPU siêu nhanh",
         lambda p: gen_piper(SAMPLE_TEXT, p, piper_model), ".wav"),
        ("pndurette/gTTS", "Google Translate VI", "Nữ · Cổ điển, nhẹ và ổn định",
         lambda p: gen_gtts(SAMPLE_TEXT, p), ".mp3"),
        ("facebook/mms-tts-vie", "Meta MMS-TTS (VIE)", "Model VITS tiếng Việt của Meta",
         lambda p: gen_mms_vie(SAMPLE_TEXT, p), ".wav"),
    ]

    clips = []
    report = [f"Câu mẫu: {SAMPLE_TEXT}\n"]
    total = len(tasks)

    for idx, (repo, name, note, fn, ext) in enumerate(tasks, 1):
        print(f"\n[{idx}/{total}] {repo} — {name}...", flush=True)
        raw_path = work_dir / f"raw_{idx:02d}{ext}"
        try:
            fn(raw_path)
            clip = add_clip(idx, total, repo, name, note, raw_path, work_dir, out_dir)
            clips.append(clip)
            report.append(f"{idx:02d}. [{repo}] {name} — {note} (OK)")
        except Exception as e:
            print(f"  ⚠ Bỏ qua {repo} ({name}): {e}", flush=True)
            report.append(f"{idx:02d}. [{repo}] {name} — LỖI: {e}")

    if not clips:
        raise RuntimeError("Không tạo được giọng nào!")

    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in clips) + "\n",
        encoding="utf-8",
    )
    final_mp4 = Path("output/multi_repo_showcase.mp4")
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(final_mp4),
    ])
    Path("output/report.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"\n✅ Xong! Đã xuất {len(clips)}/{total} giọng -> {final_mp4}", flush=True)


if __name__ == "__main__":
    main()
