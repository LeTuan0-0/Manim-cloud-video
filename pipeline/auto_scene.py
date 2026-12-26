import json
import math
import os
import numpy as np
from manim import *


def _safe_eval_func(expr: str):
    allowed = {
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "exp": np.exp,
        "sqrt": np.sqrt,
        "abs": np.abs,
        "pi": np.pi,
        "e": np.e,
        "log": np.log,
    }
    return lambda x: eval(expr, {"__builtins__": {}}, {**allowed, "x": x})


class AutoSegmentScene(Scene):
    """Scene tự động dựng từ JSON segment truyền qua biến môi trường SEGMENT_JSON."""

    def construct(self):
        seg_path = os.environ.get("SEGMENT_JSON", "")
        if not seg_path or not os.path.exists(seg_path):
            raise FileNotFoundError(f"Không tìm thấy file segment: {seg_path}")

        with open(seg_path, "r", encoding="utf-8") as f:
            seg = json.load(f)

        target_duration = float(os.environ.get("TARGET_DURATION", seg.get("preview_duration", 4.5)))
        seg_type = seg.get("type", "title")
        heading_text = seg.get("heading", "")

        # Đặt nền tối hiện đại
        self.camera.background_color = "#0f172a"

        elapsed = 0.0

        def play_and_track(*anims, run_time=1.0):
            nonlocal elapsed
            self.play(*anims, run_time=run_time)
            elapsed += run_time

        if seg_type == "title":
            title = Text(heading_text, font_size=46, color=BLUE_B, weight=BOLD)
            title.scale_to_fit_width(min(title.width, 11.5))
            sub_text = seg.get("subheading", "")
            if sub_text:
                sub = Text(sub_text, font_size=30, color=GRAY_B)
                sub.next_to(title, DOWN, buff=0.35)
                sub.scale_to_fit_width(min(sub.width, 10.5))
                play_and_track(Write(title), FadeIn(sub, shift=UP * 0.25), run_time=1.4)
            else:
                play_and_track(Write(title), run_time=1.2)

        elif seg_type == "formula":
            title = Text(heading_text, font_size=36, color=BLUE_B, weight=BOLD).to_edge(UP, buff=0.8)
            formula_str = seg.get("formula", "E = mc^2")
            eq = MathTex(formula_str, font_size=72, color=YELLOW_B)
            eq.scale_to_fit_width(min(eq.width, 11.0))
            caption_str = seg.get("caption", "")

            play_and_track(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)
            play_and_track(Write(eq), run_time=1.5)
            if caption_str:
                cap = Text(caption_str, font_size=26, color=GRAY_A).next_to(eq, DOWN, buff=0.6)
                cap.scale_to_fit_width(min(cap.width, 11.0))
                play_and_track(FadeIn(cap, shift=UP * 0.2), run_time=0.7)

        elif seg_type == "bullets":
            title = Text(heading_text, font_size=36, color=BLUE_B, weight=BOLD).to_edge(UP, buff=0.75)
            play_and_track(FadeIn(title, shift=DOWN * 0.2), run_time=0.6)

            items = seg.get("bullets", [])
            group = VGroup()
            for item in items:
                dot = Dot(color=TEAL_B, radius=0.07)
                txt = Text(str(item), font_size=28, color=WHITE)
                txt.scale_to_fit_width(min(txt.width, 10.2))
                row = VGroup(dot, txt).arrange(RIGHT, buff=0.25, aligned_edge=UP)
                group.add(row)

            group.arrange(DOWN, buff=0.38, aligned_edge=LEFT)
            group.next_to(title, DOWN, buff=0.65)
            if group.height > 4.8:
                group.scale_to_fit_height(4.8)

            per_item = min(0.7, max(0.35, (target_duration - 1.2) / max(len(items), 1)))
            for row in group:
                play_and_track(FadeIn(row, shift=RIGHT * 0.25), run_time=per_item)

        elif seg_type == "graph":
            title = Text(heading_text, font_size=34, color=BLUE_B, weight=BOLD).to_edge(UP, buff=0.5)
            axes = Axes(
                x_range=[-3.5, 3.5, 1],
                y_range=[-1.5, 1.5, 0.5],
                x_length=9.5,
                y_length=4.5,
                axis_config={"include_numbers": True, "color": GRAY_C},
            ).shift(DOWN * 0.35)
            expr = seg.get("expr", "sin(x)")
            func = _safe_eval_func(expr)
            curve = axes.plot(func, color=TEAL_A, stroke_width=4)
            label_tex = seg.get("label", "")

            play_and_track(FadeIn(title), Create(axes), run_time=1.0)
            if label_tex:
                lbl = axes.get_graph_label(curve, label=MathTex(label_tex, color=YELLOW_B))
                play_and_track(Create(curve), Write(lbl), run_time=1.6)
            else:
                play_and_track(Create(curve), run_time=1.5)

        else:
            # Mặc định: hiển thị heading + đoạn text ngắn
            title = Text(heading_text, font_size=40, color=BLUE_B, weight=BOLD)
            title.scale_to_fit_width(min(title.width, 11.0))
            body_text = seg.get("narration", "")
            body = Text(body_text, font_size=26, color=GRAY_A)
            body.scale_to_fit_width(min(body.width, 10.5))
            body.next_to(title, DOWN, buff=0.45)
            play_and_track(Write(title), FadeIn(body), run_time=1.4)

        # Chờ đúng phần thời lượng còn lại để khớp giọng đọc (hoặc preview_duration)
        remaining = max(0.3, target_duration - elapsed - 0.35)
        self.wait(remaining)

        # Hiệu ứng chuyển cảnh nhẹ cuối segment
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=0.35)
