import json
import os
import numpy as np
from manim import *

# Bảng màu đồng nhất (tông tối hiện đại, tương phản cao)
BG_COLOR = "#0f172a"
PANEL_FILL = "#1e293b"
PANEL_STROKE = "#334155"
PRIMARY = "#38bdf8"      # xanh dương sáng
ACCENT_Y = "#facc15"     # vàng nhấn công thức
ACCENT_G = "#4ade80"     # xanh lá đúng/kiểm tra
ACCENT_O = "#fb923c"     # cam cảnh báo bẫy
ACCENT_R = "#f87171"     # đỏ nhẹ
TEXT_MAIN = "#f8fafc"
TEXT_MUTED = "#94a3b8"


def fit_width(mob, max_w=12.4):
    if mob.width > max_w:
        mob.scale_to_fit_width(max_w)
    return mob


def make_header(tag_text: str, title_text: str):
    tag = Text(tag_text, font_size=20, color=PRIMARY, weight=BOLD)
    tag_bg = RoundedRectangle(
        width=tag.width + 0.4,
        height=tag.height + 0.2,
        corner_radius=0.1,
        fill_color=PANEL_FILL,
        fill_opacity=1,
        stroke_color=PRIMARY,
        stroke_width=1.5,
    )
    badge = VGroup(tag_bg, tag)

    title = Text(title_text, font_size=34, color=TEXT_MAIN, weight=BOLD)
    fit_width(title, 10.2)

    header = VGroup(badge, title).arrange(RIGHT, buff=0.35, aligned_edge=ORIGIN)
    header.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.65)
    if header.width > 12.9:
        header.scale_to_fit_width(12.9)

    line = Line(
        LEFT * 6.45,
        RIGHT * 6.45,
        color=PANEL_STROKE,
        stroke_width=1.5,
    ).next_to(header, DOWN, buff=0.22).set_x(0)
    return header, line


def make_card(content, stroke_color=PANEL_STROKE, buff=0.35, min_w=None, min_h=None):
    w = content.width + buff * 2
    h = content.height + buff * 2
    if min_w:
        w = max(w, min_w)
    if min_h:
        h = max(h, min_h)
    box = RoundedRectangle(
        width=w,
        height=h,
        corner_radius=0.18,
        fill_color=PANEL_FILL,
        fill_opacity=0.95,
        stroke_color=stroke_color,
        stroke_width=2,
    )
    content.move_to(box.get_center())
    return VGroup(box, content)


class TimedScene(Scene):
    """Scene cơ sở tự đồng bộ thời lượng theo TARGET_DURATION do pipeline truyền vào."""

    default_duration = 12.0

    def setup(self):
        self.camera.background_color = BG_COLOR
        self._elapsed = 0.0
        self._target = float(os.environ.get("TARGET_DURATION", self.default_duration))

    def play_t(self, *anims, run_time=1.0, **kwargs):
        self.play(*anims, run_time=run_time, **kwargs)
        self._elapsed += run_time

    def wait_t(self, duration):
        if duration > 0.01:
            self.wait(duration)
            self._elapsed += duration

    def wait_until(self, fraction: float):
        """Chờ đến tỷ lệ thời gian mục tiêu (0.0 -> 1.0)."""
        target_t = self._target * fraction
        self.wait_t(target_t - self._elapsed)

    def finish(self, fade_time=0.45):
        remaining = self._target - self._elapsed - fade_time
        if remaining > 0.05:
            self.wait_t(remaining)
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=fade_time)
            self._elapsed += fade_time


class Part1Intro(TimedScene):
    """Phần 1: Mở đầu & đặt vấn đề (0:00 – 0:10)"""

    default_duration = 10.0

    def construct(self):
        # Khung trang trí tinh gọn
        top_bar = Line(LEFT * 6.5, RIGHT * 6.5, color=PRIMARY, stroke_width=3).shift(UP * 1.45)

        kicker = Text("VẬT LÍ PHỔ THÔNG  •  KỸ NĂNG CỐT LÕI", font_size=20, color=PRIMARY)
        kicker.next_to(top_bar, UP, buff=0.35)

        title = Text("TOÁN NỀN TẢNG TRONG VẬT LÍ", font_size=50, color=TEXT_MAIN, weight=BOLD)
        fit_width(title, 12.2)
        title.move_to(UP * 0.55)

        subtitle = Text("4 thao tác bắt buộc trước khi thay số", font_size=30, color=ACCENT_Y)
        fit_width(subtitle, 10.8)
        subtitle.next_to(title, DOWN, buff=0.42)

        steps = ["1. Rút ẩn", "2. Đổi SI & thứ nguyên", "3. Tỉ lệ & xấp xỉ", "4. Đọc đồ thị"]
        badges = VGroup()
        for label in steps:
            txt = Text(label, font_size=22, color=TEXT_MAIN, weight=BOLD)
            badges.add(make_card(txt, stroke_color=PANEL_STROKE, buff=0.2))
        badges.arrange(RIGHT, buff=0.28).next_to(subtitle, DOWN, buff=0.9)
        fit_width(badges, 12.4)

        self.play_t(Create(top_bar), FadeIn(kicker, shift=DOWN * 0.2), run_time=0.8)
        self.play_t(Write(title), run_time=1.4)
        self.play_t(FadeIn(subtitle, shift=UP * 0.2), run_time=0.8)
        self.wait_until(0.50)
        self.play_t(
            LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in badges], lag_ratio=0.18),
            run_time=1.8,
        )
        self.finish()


class Part2IsolateVar(TimedScene):
    """Phần 2: Biến đổi đại lượng & cô lập ẩn (0:10 – 0:26)"""

    default_duration = 16.0

    def construct(self):
        header, hline = make_header("Phần 1/4", "Biến đổi đại lượng & cô lập ẩn")
        self.play_t(FadeIn(header, shift=DOWN * 0.15), Create(hline), run_time=0.7)

        # Khối 1: Công thức gốc & chuyển vế
        lbl1 = Text("Công thức gốc:", font_size=24, color=TEXT_MUTED)
        eq_orig = MathTex(r"v = \frac{s}{t}", font_size=46, color=TEXT_MAIN)
        arr1 = MathTex(r"\Rightarrow", font_size=42, color=PRIMARY)
        eq_mid = MathTex(r"v \cdot t = s", font_size=46, color=TEXT_MAIN)
        arr2 = MathTex(r"\Rightarrow", font_size=42, color=PRIMARY)
        eq_final = MathTex(r"t = \frac{s}{v}", font_size=46, color=ACCENT_Y)

        row1_math = VGroup(eq_orig, arr1, eq_mid, arr2, eq_final).arrange(RIGHT, buff=0.4)
        row1_content = VGroup(lbl1, row1_math).arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        fit_width(row1_content, 11.4)
        card1 = make_card(row1_content, stroke_color=PRIMARY, buff=0.32, min_w=12.0)
        card1.next_to(hline, DOWN, buff=0.45)

        self.play_t(FadeIn(card1[0]), FadeIn(lbl1), Write(eq_orig), run_time=1.1)
        self.wait_until(0.22)
        self.play_t(FadeIn(arr1), TransformFromCopy(eq_orig, eq_mid), run_time=1.1)
        self.wait_until(0.36)
        self.play_t(FadeIn(arr2), TransformFromCopy(eq_mid, eq_final), run_time=1.1)

        # Khối 2: Bẫy thường gặp (mẫu số & căn bậc hai)
        trap_tag = Text("Bẫy thường gặp (mẫu số & lũy thừa):", font_size=24, color=ACCENT_O, weight=BOLD)
        t_eq1 = MathTex(r"T = 2\pi\sqrt{\frac{l}{g}}", font_size=42, color=TEXT_MAIN)
        t_arr1 = MathTex(r"\Rightarrow", font_size=38, color=ACCENT_O)
        t_eq2 = MathTex(r"T^2 = \frac{4\pi^2 l}{g}", font_size=42, color=TEXT_MAIN)
        t_arr2 = MathTex(r"\Rightarrow", font_size=38, color=ACCENT_O)
        t_eq3 = MathTex(r"g = \frac{4\pi^2 l}{T^2}", font_size=44, color=ACCENT_G)

        row2_math = VGroup(t_eq1, t_arr1, t_eq2, t_arr2, t_eq3).arrange(RIGHT, buff=0.35)
        fit_width(row2_math, 11.4)
        row2_content = VGroup(trap_tag, row2_math).arrange(DOWN, buff=0.28, aligned_edge=LEFT)
        card2 = make_card(row2_content, stroke_color=ACCENT_O, buff=0.32, min_w=12.0)
        card2.next_to(card1, DOWN, buff=0.45)

        self.wait_until(0.50)
        self.play_t(FadeIn(card2[0]), FadeIn(trap_tag), Write(t_eq1), run_time=1.1)
        self.play_t(FadeIn(t_arr1), FadeIn(t_eq2, shift=RIGHT * 0.2), run_time=1.0)
        self.play_t(FadeIn(t_arr2), FadeIn(t_eq3, shift=RIGHT * 0.2), run_time=1.1)
        self.play_t(Circumscribe(t_eq3, color=ACCENT_G, fade_out=True), run_time=0.9)

        # Ghi chú góc dưới
        note_txt = Text("Ghi chú: Giữ ký hiệu tới bước cuối", font_size=22, color=ACCENT_Y, weight=BOLD)
        note_box = make_card(note_txt, stroke_color=ACCENT_Y, buff=0.18)
        note_box.to_edge(DOWN, buff=0.38).to_edge(RIGHT, buff=0.65)
        self.play_t(FadeIn(note_box, shift=UP * 0.2), run_time=0.7)

        self.finish()


class Part3Units(TimedScene):
    """Phần 3: Quy đổi đơn vị & phân tích thứ nguyên (0:26 – 0:42)"""

    default_duration = 16.0

    def construct(self):
        header, hline = make_header("Phần 2/4", "Quy đổi đơn vị & phân tích thứ nguyên")
        self.play_t(FadeIn(header, shift=DOWN * 0.15), Create(hline), run_time=0.7)

        # Dòng 1: Đổi tốc độ
        s1_lbl = Text("Đổi tốc độ:", font_size=24, color=TEXT_MUTED)
        s1_math = MathTex(
            r"72\ \mathrm{km/h} = 72 \times \frac{1000}{3600} = 20\ \mathrm{m/s}",
            font_size=38,
            color=TEXT_MAIN,
        )
        s1_group = VGroup(s1_lbl, s1_math).arrange(RIGHT, buff=0.45)
        fit_width(s1_group, 11.4)
        card1 = make_card(s1_group, stroke_color=PRIMARY, buff=0.28, min_w=12.0)
        card1.next_to(hline, DOWN, buff=0.45)

        # Dòng 2: Đổi diện tích (bẫy bình phương)
        s2_lbl = Text("Đổi diện tích:", font_size=24, color=ACCENT_O, weight=BOLD)
        s2_math = MathTex(
            r"2\ \mathrm{cm}^2 = 2 \times 10^{-4}\ \mathrm{m}^2",
            font_size=40,
            color=ACCENT_Y,
        )
        s2_note = Text("(Bẫy bình phương!)", font_size=22, color=ACCENT_O)
        s2_row = VGroup(s2_lbl, s2_math, s2_note).arrange(RIGHT, buff=0.35)
        s2_sub = MathTex(
            r"1\ \mathrm{cm} = 10^{-2}\ \mathrm{m} \;\Rightarrow\; 1\ \mathrm{cm}^2 = (10^{-2})^2\ \mathrm{m}^2 = 10^{-4}\ \mathrm{m}^2",
            font_size=28,
            color=TEXT_MUTED,
        )
        s2_content = VGroup(s2_row, s2_sub).arrange(DOWN, buff=0.22, aligned_edge=LEFT)
        fit_width(s2_content, 11.4)
        card2 = make_card(s2_content, stroke_color=ACCENT_O, buff=0.28, min_w=12.0)
        card2.next_to(card1, DOWN, buff=0.38)

        # Dòng 3: Kiểm tra thứ nguyên
        s3_lbl = Text("Kiểm tra thứ nguyên:", font_size=24, color=ACCENT_G, weight=BOLD)
        s3_math = MathTex(
            r"\left[\frac{s}{t}\right] = \frac{\mathrm{m}}{\mathrm{s}} = [v]",
            font_size=42,
            color=ACCENT_G,
        )
        ok_badge = Text("KHỚP ĐƠN VỊ", font_size=20, color=BG_COLOR, weight=BOLD)
        ok_bg = RoundedRectangle(
            width=ok_badge.width + 0.36,
            height=ok_badge.height + 0.2,
            corner_radius=0.1,
            fill_color=ACCENT_G,
            fill_opacity=1,
            stroke_width=0,
        )
        ok_pill = VGroup(ok_bg, ok_badge)
        s3_group = VGroup(s3_lbl, s3_math, ok_pill).arrange(RIGHT, buff=0.45)
        fit_width(s3_group, 11.4)
        card3 = make_card(s3_group, stroke_color=ACCENT_G, buff=0.3, min_w=12.0)
        card3.next_to(card2, DOWN, buff=0.38)

        self.play_t(FadeIn(card1[0]), FadeIn(s1_lbl), Write(s1_math), run_time=1.5)
        self.wait_until(0.32)
        self.play_t(FadeIn(card2[0]), FadeIn(s2_lbl), Write(s2_math), FadeIn(s2_note), run_time=1.5)
        self.play_t(FadeIn(s2_sub, shift=UP * 0.15), run_time=0.9)
        self.wait_until(0.60)
        self.play_t(FadeIn(card3[0]), FadeIn(s3_lbl), Write(s3_math), run_time=1.4)
        self.play_t(FadeIn(ok_pill, scale=0.8), run_time=0.6)

        self.finish()


class Part4Proportion(TimedScene):
    """Phần 4: Tỉ lệ thuận, tỉ lệ nghịch & xấp xỉ nhỏ (0:42 – 0:58)"""

    default_duration = 16.0

    def construct(self):
        header, hline = make_header("Phần 3/4", "Tỉ lệ & xấp xỉ góc nhỏ")
        self.play_t(FadeIn(header, shift=DOWN * 0.15), Create(hline), run_time=0.7)

        # Panel trên: Tỉ lệ nghịch bình phương
        p_lbl = Text("Tỉ lệ:", font_size=26, color=PRIMARY, weight=BOLD)
        f_eq = MathTex(r"F = \frac{k q_1 q_2}{r^2}", font_size=46, color=TEXT_MAIN)
        arr = MathTex(r"\Rightarrow", font_size=40, color=ACCENT_Y)
        r_chg = VGroup(
            MathTex(r"r", font_size=36, color=ACCENT_O),
            Text("tăng 2 lần", font_size=26, color=ACCENT_O),
        ).arrange(RIGHT, buff=0.14)
        arr2 = MathTex(r"\Rightarrow", font_size=36, color=ACCENT_Y)
        f_chg = VGroup(
            MathTex(r"F", font_size=36, color=ACCENT_G),
            Text("giảm 4 lần", font_size=26, color=ACCENT_G, weight=BOLD),
        ).arrange(RIGHT, buff=0.14)

        top_row = VGroup(p_lbl, f_eq, arr, r_chg, arr2, f_chg).arrange(RIGHT, buff=0.28)
        fit_width(top_row, 11.4)

        # Thanh trực quan so sánh F và F/4
        bar1 = Rectangle(width=4.0, height=0.36, fill_color=PRIMARY, fill_opacity=0.9, stroke_width=0)
        bar1_lbl = Text("Ban đầu: F", font_size=20, color=TEXT_MAIN).next_to(bar1, LEFT, buff=0.25)
        bar2 = Rectangle(width=1.0, height=0.36, fill_color=ACCENT_G, fill_opacity=0.9, stroke_width=0)
        bar2.next_to(bar1, DOWN, buff=0.22, aligned_edge=LEFT)
        bar2_lbl = Text("Sau khi 2r: F/4", font_size=20, color=ACCENT_G).next_to(bar2, RIGHT, buff=0.25)
        bars = VGroup(bar1_lbl, bar1, bar2, bar2_lbl)

        top_content = VGroup(top_row, bars).arrange(DOWN, buff=0.35)
        fit_width(top_content, 11.5)
        card_top = make_card(top_content, stroke_color=PRIMARY, buff=0.3, min_w=12.0)
        card_top.next_to(hline, DOWN, buff=0.45)

        self.play_t(FadeIn(card_top[0]), FadeIn(p_lbl), Write(f_eq), run_time=1.2)
        self.wait_until(0.22)
        self.play_t(FadeIn(arr), FadeIn(r_chg), FadeIn(arr2), FadeIn(f_chg), run_time=1.2)
        self.play_t(GrowFromEdge(bar1, LEFT), FadeIn(bar1_lbl), run_time=0.7)
        self.play_t(GrowFromEdge(bar2, LEFT), FadeIn(bar2_lbl), run_time=0.7)

        # Panel dưới: Xấp xỉ góc nhỏ
        approx_title = VGroup(
            Text("Xấp xỉ góc nhỏ", font_size=28, color=ACCENT_Y, weight=BOLD),
            Text("(", font_size=26, color=TEXT_MUTED),
            MathTex(r"\alpha", font_size=34, color=TEXT_MUTED),
            Text("tính bằng rad):", font_size=24, color=TEXT_MUTED),
        ).arrange(RIGHT, buff=0.14)

        eq_sin = make_card(MathTex(r"\sin\alpha \approx \alpha", font_size=38, color=TEXT_MAIN), stroke_color=ACCENT_Y, buff=0.28, min_w=3.4)
        eq_tan = make_card(MathTex(r"\tan\alpha \approx \alpha", font_size=38, color=TEXT_MAIN), stroke_color=ACCENT_Y, buff=0.28, min_w=3.4)
        eq_cos = make_card(MathTex(r"\cos\alpha \approx 1 - \frac{\alpha^2}{2}", font_size=36, color=TEXT_MAIN), stroke_color=ACCENT_Y, buff=0.28, min_w=4.1)

        approx_cards = VGroup(eq_sin, eq_tan, eq_cos).arrange(RIGHT, buff=0.4)
        fit_width(approx_cards, 12.0)

        approx_section = VGroup(approx_title, approx_cards).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        approx_section.next_to(card_top, DOWN, buff=0.55)
        fit_width(approx_section, 12.0)
        approx_section.set_x(0)

        self.wait_until(0.55)
        self.play_t(FadeIn(approx_title), run_time=0.7)
        self.play_t(
            LaggedStart(
                FadeIn(eq_sin, shift=UP * 0.2),
                FadeIn(eq_tan, shift=UP * 0.2),
                FadeIn(eq_cos, shift=UP * 0.2),
                lag_ratio=0.25,
            ),
            run_time=1.8,
        )

        self.finish()


class Part5Graphs(TimedScene):
    """Phần 5: Đồ thị, độ dốc & chốt khung test (0:58 – 1:12)"""

    default_duration = 14.0

    def construct(self):
        header, hline = make_header("Phần 4/4", "Đồ thị: độ dốc & diện tích")
        self.play_t(FadeIn(header, shift=DOWN * 0.15), Create(hline), run_time=0.6)

        # ---- Đồ thị trái: s(t) -> độ dốc = v ----
        ax_s = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 4, 1],
            x_length=4.4,
            y_length=2.8,
            axis_config={"include_tip": True, "color": TEXT_MUTED, "tip_length": 0.18},
        )
        t_lbl_s = MathTex("t", font_size=26, color=TEXT_MUTED).next_to(ax_s.x_axis.get_end(), RIGHT, buff=0.1)
        s_lbl_s = MathTex("s", font_size=26, color=TEXT_MUTED).next_to(ax_s.y_axis.get_end(), UP, buff=0.1)
        curve_s = ax_s.plot(lambda x: 0.2 + 0.85 * x, x_range=[0, 3.8], color=PRIMARY, stroke_width=4)

        # Tam giác độ dốc
        x1, x2 = 1.0, 2.8
        y1, y2 = 0.2 + 0.85 * x1, 0.2 + 0.85 * x2
        p1 = ax_s.c2p(x1, y1)
        p2 = ax_s.c2p(x2, y1)
        p3 = ax_s.c2p(x2, y2)
        dt_line = DashedLine(p1, p2, color=ACCENT_Y, stroke_width=2.5)
        ds_line = DashedLine(p2, p3, color=ACCENT_Y, stroke_width=2.5)
        dt_txt = MathTex(r"\Delta t", font_size=22, color=ACCENT_Y).next_to(dt_line, DOWN, buff=0.08)
        ds_txt = MathTex(r"\Delta s", font_size=22, color=ACCENT_Y).next_to(ds_line, RIGHT, buff=0.08)

        slope_eq = VGroup(
            Text("Độ dốc:", font_size=22, color=TEXT_MAIN, weight=BOLD),
            MathTex(r"\frac{\Delta s}{\Delta t} = v", font_size=30, color=ACCENT_Y),
        ).arrange(RIGHT, buff=0.18)

        left_inner = VGroup(VGroup(ax_s, t_lbl_s, s_lbl_s, curve_s, dt_line, ds_line, dt_txt, ds_txt), slope_eq).arrange(DOWN, buff=0.25)
        left_card = make_card(left_inner, stroke_color=PRIMARY, buff=0.26, min_w=5.7, min_h=4.15)

        # ---- Đồ thị phải: v(t) -> diện tích = ∫ v dt ----
        ax_v = Axes(
            x_range=[0, 4, 1],
            y_range=[0, 3.2, 1],
            x_length=4.4,
            y_length=2.8,
            axis_config={"include_tip": True, "color": TEXT_MUTED, "tip_length": 0.18},
        )
        t_lbl_v = MathTex("t", font_size=26, color=TEXT_MUTED).next_to(ax_v.x_axis.get_end(), RIGHT, buff=0.1)
        v_lbl_v = MathTex("v", font_size=26, color=TEXT_MUTED).next_to(ax_v.y_axis.get_end(), UP, buff=0.1)
        curve_v = ax_v.plot(lambda x: 0.9 + 0.55 * x - 0.08 * x**2 + 0.35 * np.sin(x), x_range=[0, 3.8], color=ACCENT_G, stroke_width=4)
        area_v = ax_v.get_area(curve_v, x_range=[0.6, 3.2], color=ACCENT_G, opacity=0.35)

        area_eq = VGroup(
            Text("Diện tích:", font_size=22, color=TEXT_MAIN, weight=BOLD),
            MathTex(r"S = \int v\,dt", font_size=30, color=ACCENT_G),
        ).arrange(RIGHT, buff=0.18)

        right_inner = VGroup(VGroup(ax_v, t_lbl_v, v_lbl_v, area_v, curve_v), area_eq).arrange(DOWN, buff=0.25)
        right_card = make_card(right_inner, stroke_color=ACCENT_G, buff=0.26, min_w=5.7, min_h=4.15)

        both_graphs = VGroup(left_card, right_card).arrange(RIGHT, buff=0.5)
        fit_width(both_graphs, 12.2)
        both_graphs.next_to(hline, DOWN, buff=0.36)

        # ---- Thẻ chốt Checklist ----
        chk_title = Text("Checklist:", font_size=23, color=ACCENT_Y, weight=BOLD)
        items = VGroup(
            Text("Rút ẩn", font_size=23, color=TEXT_MAIN),
            MathTex(r"\rightarrow", font_size=26, color=ACCENT_Y),
            Text("Đổi SI", font_size=23, color=TEXT_MAIN),
            MathTex(r"\rightarrow", font_size=26, color=ACCENT_Y),
            Text("Soi thứ nguyên", font_size=23, color=TEXT_MAIN),
            MathTex(r"\rightarrow", font_size=26, color=ACCENT_Y),
            Text("Đọc đồ thị", font_size=23, color=TEXT_MAIN),
        ).arrange(RIGHT, buff=0.22)
        chk_row = VGroup(chk_title, items).arrange(RIGHT, buff=0.3)
        fit_width(chk_row, 11.4)
        chk_card = make_card(chk_row, stroke_color=ACCENT_Y, buff=0.22, min_w=12.0)
        chk_card.to_edge(DOWN, buff=0.34)

        self.play_t(
            FadeIn(left_card[0]), Create(ax_s), FadeIn(t_lbl_s), FadeIn(s_lbl_s),
            Create(curve_s), run_time=1.3,
        )
        self.play_t(Create(dt_line), Create(ds_line), FadeIn(dt_txt), FadeIn(ds_txt), FadeIn(slope_eq), run_time=1.1)

        self.wait_until(0.36)
        self.play_t(
            FadeIn(right_card[0]), Create(ax_v), FadeIn(t_lbl_v), FadeIn(v_lbl_v),
            Create(curve_v), run_time=1.3,
        )
        self.play_t(FadeIn(area_v), FadeIn(area_eq), run_time=1.1)

        self.wait_until(0.68)
        self.play_t(FadeIn(chk_card, shift=UP * 0.25), run_time=0.9)
        self.finish()
