import argparse
import asyncio
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def run_cmd(cmd, env=None):
    print("▶", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True, env=env)


def get_media_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def fmt_srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


async def generate_tts(text: str, out_mp3: Path, voice: str, rate: str, pitch: str, max_retries: int = 5):
    import edge_tts

    last_err = None
    for attempt in range(1, max_retries + 1):
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await communicate.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                return
            raise RuntimeError(f"File TTS rỗng hoặc quá nhỏ: {out_mp3}")
        except Exception as exc:
            last_err = exc
            if out_mp3.exists():
                out_mp3.unlink()
            wait_s = attempt * 2
            print(f"  ⚠ TTS thử lần {attempt}/{max_retries} lỗi ({exc}). Đợi {wait_s}s rồi thử lại...", flush=True)
            await asyncio.sleep(wait_s)
    raise RuntimeError(f"Không tạo được TTS sau {max_retries} lần thử: {last_err}")


def find_rendered_mp4(media_dir: Path, scene_name: str) -> Path:
    candidates = sorted(
        media_dir.glob(f"videos/**/{scene_name}.mp4"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(f"Không tìm thấy video cho scene '{scene_name}' trong {media_dir}")
    return candidates[0]


def main():
    parser = argparse.ArgumentParser(description="Manim Cloud 3-stage pipeline")
    parser.add_argument("--script", default="scripts/current.json", help="Đường dẫn file kịch bản JSON")
    parser.add_argument(
        "--mode",
        choices=["preview", "preview_voice", "hq"],
        required=True,
        help="preview (nhanh, không giọng) | preview_voice (nhanh, có giọng) | hq (chất lượng cao, có giọng)",
    )
    parser.add_argument("--voice", default="", help="Ghi đè giọng TTS (vd: vi-VN-NamMinhNeural)")
    parser.add_argument("--rate", default="", help="Ghi đè tốc độ TTS (vd: +10%%)")
    parser.add_argument("--pitch", default="", help="Ghi đè cao độ TTS (vd: -4Hz)")
    parser.add_argument("--hq-quality", default="h", choices=["h", "k"], help="h=1080p60, k=4K60")
    args = parser.parse_args()

    script_path = Path(args.script)
    with open(script_path, "r", encoding="utf-8") as f:
        script = json.load(f)

    segments = script.get("segments", [])
    if not segments:
        raise ValueError("Kịch bản không có segment nào.")

    voice = args.voice.strip() or script.get("voice", "vi-VN-NamMinhNeural")
    voice_rate = args.rate.strip() or script.get("voice_rate", "+10%")
    voice_pitch = args.pitch.strip() or script.get("voice_pitch", "-4Hz")
    use_voice = args.mode in ("preview_voice", "hq")
    quality = "l" if args.mode in ("preview", "preview_voice") else args.hq_quality

    build_dir = Path("build")
    if build_dir.exists():
        shutil.rmtree(build_dir)
    audio_dir = build_dir / "audio"
    seg_dir = build_dir / "segments"
    out_dir = Path("output")
    for d in (audio_dir, seg_dir, out_dir):
        d.mkdir(parents=True, exist_ok=True)

    rendered_clips = []
    srt_lines = []
    cursor_time = 0.0

    for idx, seg in enumerate(segments, start=1):
        seg_id = seg.get("id") or f"seg_{idx:02d}"
        narration = seg.get("narration", "").strip()
        audio_path = audio_dir / f"{seg_id}.mp3"
        target_dur = float(seg.get("preview_duration", 4.5))

        if use_voice and narration:
            print(
                f"[{idx}/{len(segments)}] Tạo giọng đọc TTS ({voice}, rate={voice_rate}, pitch={voice_pitch}) cho {seg_id}...",
                flush=True,
            )
            asyncio.run(generate_tts(narration, audio_path, voice, voice_rate, voice_pitch))
            audio_dur = get_media_duration(audio_path)
            # Thêm 0.4s đệm cho tự nhiên giữa các cảnh
            target_dur = max(2.0, audio_dur + 0.4)
        else:
            audio_dur = 0.0

        # Ghi phụ đề SRT
        if narration:
            srt_lines.append(
                f"{idx}\n{fmt_srt_time(cursor_time)} --> {fmt_srt_time(cursor_time + target_dur)}\n{narration}\n"
            )
        cursor_time += target_dur

        # Lưu JSON tạm của segment
        seg_json = seg_dir / f"{seg_id}.json"
        with open(seg_json, "w", encoding="utf-8") as f:
            json.dump(seg, f, ensure_ascii=False, indent=2)

        # Cho phép dùng custom scene riêng nếu segment khai báo custom_file + custom_scene
        scene_file = seg.get("custom_file") or "pipeline/auto_scene.py"
        scene_name = seg.get("custom_scene") or "AutoSegmentScene"
        seg_media_dir = build_dir / f"media_{seg_id}"

        env = os.environ.copy()
        env["SEGMENT_JSON"] = str(seg_json.resolve())
        env["TARGET_DURATION"] = f"{target_dur:.3f}"

        print(f"[{idx}/{len(segments)}] Render {seg_id} (quality=-q{quality}, {target_dur:.1f}s)...", flush=True)
        run_cmd(
            [
                "manim",
                "render",
                f"-q{quality}",
                "--media_dir",
                str(seg_media_dir),
                scene_file,
                scene_name,
            ],
            env=env,
        )

        raw_mp4 = find_rendered_mp4(seg_media_dir, scene_name)
        muxed_mp4 = seg_dir / f"{idx:02d}_{seg_id}.mp4"

        if use_voice and audio_path.exists():
            # Ghép hình + giọng đọc, chuẩn hóa audio AAC 48kHz, padding cho khớp video
            run_cmd(
                [
                    "ffmpeg",
                    "-y",
                    "-i",
                    str(raw_mp4),
                    "-i",
                    str(audio_path),
                    "-c:v",
                    "copy",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-af",
                    "apad",
                    "-shortest",
                    str(muxed_mp4),
                ]
            )
        else:
            # Chế độ preview không giọng: chỉ copy video (hoặc tạo audio im lặng đồng nhất)
            shutil.copy2(raw_mp4, muxed_mp4)

        rendered_clips.append(muxed_mp4)

    # Xuất phụ đề SRT
    srt_path = out_dir / "subtitles.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Ghép tất cả các segment thành 1 video hoàn chỉnh
    concat_file = build_dir / "concat.txt"
    concat_file.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in rendered_clips) + "\n",
        encoding="utf-8",
    )

    out_names = {
        "preview": "preview.mp4",
        "preview_voice": "preview_voice.mp4",
        "hq": "final_hq.mp4",
    }
    final_mp4 = out_dir / out_names[args.mode]

    run_cmd(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-c",
            "copy",
            str(final_mp4),
        ]
    )

    print(f"\n✅ Hoàn tất! File xuất ra: {final_mp4} (tổng thời lượng ~{cursor_time:.1f}s)", flush=True)


if __name__ == "__main__":
    main()
