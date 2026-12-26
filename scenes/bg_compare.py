import math
import numpy as np
from manim import *


def make_glass_card(badge_text: str, accent_color: str, width=9.4, height=4.15):
    """Tạo thẻ kính mờ (Glassmorphism) nhiều lớp kèm nội dung Vật lí mẫu."""
    # Lớp hào quang ngoài cùng (outer soft glow)
    glow1 = RoundedRectangle(
        width=width + 0.16, height=height + 0.16, corner_radius=0.30,
        fill_opacity=0, stroke_color=accent_color, stroke_width=8, stroke_opacity=0.07,
    )
    glow2 = RoundedRectangle(
        width=width + 0.06, height=height + 0.06, corner_radius=0.27,
        fill_opacity=0, stroke_color=accent_color, stroke_width=3, stroke_opacity=0.18,
    )
    # Thân kính tối bán trong suốt
    body = RoundedRectangle(
        width=width, height=height, corner_radius=0.24,
        fill_color="#070c18", fill_opacity=0.68,
        stroke_color=WHITE, stroke_width=1.6, stroke_opacity=0.28,
    )
    # Viền sáng phản chiếu phía trên (top specular edge)
    top_edge = Line(
        body.get_corner(UL) + RIGHT * 0.45,
        body.get_corner(UR) + LEFT * 0.45,
        color=WHITE, stroke_width=2.2, stroke_opacity=0.42,
    )

    badge_txt = Text(badge_text, font_size=18, color=accent_color, weight=BOLD)
    badge_box = RoundedRectangle(
        width=badge_txt.width + 0.45, height=badge_txt.height + 0.22,
        corner_radius=0.12, fill_color=accent_color, fill_opacity=0.14,
        stroke_color=accent_color, stroke_width=1.2, stroke_opacity=0.55,
    )
    badge = VGroup(badge_box, badge_txt)

    title = Text("TOÁN NỀN TẢNG TRONG VẬT LÍ", font_size=36, color="#f8fafc", weight=BOLD)
    formula = MathTex(
        r"T = 2\pi\sqrt{\frac{l}{g}} \;\;\Rightarrow\;\; g = \frac{4\pi^2 l}{T^2}",
        font_size=46, color="#fde047",
    )
    sub = Text("Kiểm tra độ tương phản chữ & công thức trên nền kính mờ", font_size=21, color="#cbd5e1")

    content = VGroup(badge, title, formula, sub).arrange(DOWN, buff=0.34)
    content.move_to(body.get_center())

    return VGroup(glow1, glow2, body, top_edge, content), body


def make_shimmer_sweep(body: RoundedRectangle):
    """Dải ánh sáng mềm lướt gọn bên trong mặt kính mờ."""
    streak = Rectangle(
        width=1.1, height=body.height - 0.16,
        fill_color=WHITE, fill_opacity=0.0, stroke_width=0,
    )
    streak.move_to(body.get_left() + RIGHT * 0.7)
    return streak


def make_starfield(seed=42, count_far=75, count_near=28):
    """Bụi sao 2 lớp chiều sâu + nhấp nháy nhẹ."""
    rng = np.random.default_rng(seed)
    stars = []
    for count, r_min, r_max, op_min, op_max, speed in [
        (count_far, 0.012, 0.024, 0.18, 0.45, 0.09),
        (count_near, 0.028, 0.050, 0.25, 0.62, 0.22),
    ]:
        for _ in range(count):
            x = rng.uniform(-7.3, 7.3)
            y = rng.uniform(-4.2, 4.2)
            r = rng.uniform(r_min, r_max)
            base_op = rng.uniform(op_min, op_max)
            phase = rng.uniform(0, math.tau)
            twinkle = rng.uniform(1.6, 3.8)
            dot = Dot(point=[x, y, 0], radius=r, color=WHITE, fill_opacity=base_op)
            dot.set_stroke(width=0)
            stars.append((dot, base_op, phase, twinkle, speed))
    return stars


class OptionAGalaxy(Scene):
    """5s — Nền Thiên hà xoắn ốc + kính mờ + hào quang xoay + sao lấp lánh + ánh kính."""

    def construct(self):
        self.camera.background_color = "#050811"
        t_tracker = ValueTracker(0.0)

        # 1. Nền thiên hà (xoay ngang, đã hạ chói & blur nhẹ) + Ken Burns zoom
        bg = ImageMobject("assets/bg_galaxy.jpg")
        bg.scale_to_fit_width(14.8)
        bg.move_to(ORIGIN)
        scrim = Rectangle(width=15.0, height=9.0, fill_color="#050811", fill_opacity=0.28, stroke_width=0)

        # 2. Vòng quỹ đạo / hào quang xoay quanh tâm
        ring_outer = DashedVMobject(
            Circle(radius=3.55, color="#38bdf8", stroke_width=1.4, stroke_opacity=0.26),
            num_dashes=48, dashed_ratio=0.45,
        )
        ring_inner = Circle(radius=2.65, color="#e2e8f0", stroke_width=1.0, stroke_opacity=0.14)

        def update_bg(mob, dt):
            mob.scale(1.0 + 0.012 * dt)
            mob.shift(LEFT * 0.03 * dt)

        def update_ring(mob, dt):
            mob.rotate(0.11 * dt)

        bg.add_updater(update_bg)
        ring_outer.add_updater(update_ring)

        # 3. Bụi sao 2 lớp chiều sâu + nhấp nháy
        star_specs = make_starfield(seed=101, count_far=60, count_near=22)
        stars_group = VGroup(*[s[0] for s in star_specs])

        def update_stars(mob, dt):
            t = t_tracker.get_value()
            for dot, base_op, phase, twinkle, speed in star_specs:
                dot.shift(RIGHT * speed * dt + UP * speed * 0.18 * dt)
                if dot.get_x() > 7.4:
                    dot.set_x(-7.4)
                if dot.get_y() > 4.3:
                    dot.set_y(-4.3)
                op = base_op * (0.65 + 0.35 * math.sin(t * twinkle + phase))
                dot.set_fill(opacity=op)

        stars_group.add_updater(update_stars)

        # 4. Thẻ kính mờ + dải phản chiếu ánh kính
        card, body = make_glass_card("OPTION A  •  THIÊN HÀ + KÍNH MỜ", "#38bdf8")
        shimmer = make_shimmer_sweep(body)

        self.add(bg, scrim, ring_inner, ring_outer, stars_group)
        self.play(
            FadeIn(card, scale=0.96),
            t_tracker.animate.set_value(0.8),
            run_time=0.8,
            rate_func=linear,
        )
        # Dải ánh sáng mềm lướt bên trong mặt kính
        self.add(shimmer)
        self.play(
            shimmer.animate.set_fill(opacity=0.075).move_to(body.get_center()),
            t_tracker.animate.set_value(2.0),
            run_time=1.2,
            rate_func=linear,
        )
        self.play(
            shimmer.animate.set_fill(opacity=0.0).move_to(body.get_right() + LEFT * 0.7),
            t_tracker.animate.set_value(3.2),
            run_time=1.2,
            rate_func=linear,
        )
        self.play(
            t_tracker.animate.set_value(5.0),
            run_time=1.8,
            rate_func=linear,
        )


class OptionBCosmicDynamic(Scene):
    """5s — Nền Không gian động: cực quang mờ + lưới vật lí + bụi sao 3 lớp + sao băng + kính mờ."""

    def construct(self):
        self.camera.background_color = "#040710"
        t_tracker = ValueTracker(0.0)

        # 1. Các vầng cực quang / tinh vân mờ trôi chậm (radial glow bằng nhiều vòng đồng tâm)
        def make_nebula_orb(color, max_r, pos, peak_op=0.055):
            orb = VGroup()
            for k in range(10, 0, -1):
                r = max_r * (k / 10.0)
                c = Circle(radius=r, fill_color=color, fill_opacity=peak_op * (1 - k / 11.5), stroke_width=0)
                orb.add(c)
            orb.move_to(pos)
            return orb

        orb1 = make_nebula_orb("#0ea5e9", 3.6, LEFT * 3.8 + UP * 1.6, peak_op=0.075)
        orb2 = make_nebula_orb("#6366f1", 3.9, RIGHT * 3.6 + DOWN * 1.5, peak_op=0.075)
        orb3 = make_nebula_orb("#a855f7", 2.8, RIGHT * 1.2 + UP * 2.2, peak_op=0.055)

        def update_orbs(mob, dt):
            t = t_tracker.get_value()
            orb1.move_to(LEFT * 3.8 + UP * 1.6 + np.array([math.sin(t * 0.7) * 0.45, math.cos(t * 0.5) * 0.25, 0]))
            orb2.move_to(RIGHT * 3.6 + DOWN * 1.5 + np.array([math.cos(t * 0.6) * 0.5, math.sin(t * 0.8) * 0.3, 0]))
            orb3.move_to(RIGHT * 1.2 + UP * 2.2 + np.array([math.sin(t * 0.9) * 0.35, math.cos(t * 0.7) * 0.3, 0]))

        orbs = VGroup(orb1, orb2, orb3)
        orbs.add_updater(update_orbs)

        # 2. Lưới tọa độ vật lí siêu mảnh ẩn phía sau
        grid = NumberPlane(
            x_range=[-8, 8, 1],
            y_range=[-5, 5, 1],
            background_line_style={"stroke_color": "#38bdf8", "stroke_width": 0.9, "stroke_opacity": 0.085},
            axis_config={"stroke_opacity": 0},
        )

        # 3. Bụi sao 3 lớp (tạo hiệu ứng chiều sâu + nhấp nháy)
        star_specs = make_starfield(seed=777, count_far=95, count_near=34)
        stars_group = VGroup(*[s[0] for s in star_specs])

        def update_stars(mob, dt):
            t = t_tracker.get_value()
            for dot, base_op, phase, twinkle, speed in star_specs:
                dot.shift(RIGHT * speed * 1.15 * dt + UP * speed * 0.25 * dt)
                if dot.get_x() > 7.4:
                    dot.set_x(-7.4)
                if dot.get_y() > 4.3:
                    dot.set_y(-4.3)
                op = base_op * (0.55 + 0.45 * math.sin(t * twinkle + phase))
                dot.set_fill(opacity=op)

        stars_group.add_updater(update_stars)

        # 4. Vệt sao băng chéo nhẹ
        meteor_tail = Line(ORIGIN, LEFT * 1.8 + UP * 0.9, stroke_width=2.5, stroke_color="#bae6fd", stroke_opacity=0.0)
        meteor_head = Dot(ORIGIN, radius=0.045, color=WHITE, fill_opacity=0.0)
        meteor = VGroup(meteor_tail, meteor_head).move_to(LEFT * 5.8 + UP * 3.8)

        # 5. Thẻ kính mờ + ánh kính lướt ngang
        card, body = make_glass_card("OPTION B  •  KHÔNG GIAN ĐỘNG + KÍNH MỜ", "#818cf8")
        shimmer = make_shimmer_sweep(body)

        self.add(orbs, grid, stars_group, meteor)
        self.play(
            FadeIn(card, scale=0.96),
            t_tracker.animate.set_value(0.8),
            run_time=0.8,
            rate_func=linear,
        )
        # Sao băng xẹt qua + ánh sáng mềm lướt trong mặt kính
        self.add(shimmer)
        self.play(
            shimmer.animate.set_fill(opacity=0.075).move_to(body.get_center()),
            meteor_tail.animate.set_stroke(opacity=0.65),
            meteor_head.animate.set_fill(opacity=0.95),
            meteor.animate.shift(RIGHT * 6.0 + DOWN * 2.9),
            t_tracker.animate.set_value(2.0),
            run_time=1.2,
            rate_func=linear,
        )
        self.play(
            shimmer.animate.set_fill(opacity=0.0).move_to(body.get_right() + LEFT * 0.7),
            meteor_tail.animate.set_stroke(opacity=0.0),
            meteor_head.animate.set_fill(opacity=0.0),
            meteor.animate.shift(RIGHT * 5.8 + DOWN * 2.8),
            t_tracker.animate.set_value(3.2),
            run_time=1.2,
            rate_func=linear,
        )
        self.play(
            t_tracker.animate.set_value(5.0),
            run_time=1.8,
            rate_func=linear,
        )
