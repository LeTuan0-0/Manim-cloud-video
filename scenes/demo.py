from manim import *


class DemoMath(Scene):
    """Scene mẫu kiểm tra full Manim + LaTeX trên GitHub Actions."""

    def construct(self):
        # 1. Tiêu đề
        title = Text("Manim Cloud + LaTeX", font_size=48, color=BLUE)
        subtitle = Text("Render tự động bằng GitHub Actions", font_size=28, color=GRAY_B)
        subtitle.next_to(title, DOWN, buff=0.3)

        self.play(Write(title), FadeIn(subtitle, shift=UP * 0.3))
        self.wait(1)
        self.play(FadeOut(title), FadeOut(subtitle))

        # 2. Công thức toán học (yêu cầu full LaTeX)
        eq1 = MathTex(r"e^{i\pi} + 1 = 0", font_size=72, color=YELLOW)
        label1 = Text("Đồng nhất thức Euler", font_size=28).next_to(eq1, DOWN, buff=0.5)

        self.play(Write(eq1), FadeIn(label1))
        self.wait(1.5)

        eq2 = MathTex(
            r"\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}",
            font_size=64,
            color=GREEN_B,
        )
        label2 = Text("Tích phân Gauss", font_size=28).next_to(eq2, DOWN, buff=0.5)

        self.play(TransformMatchingTex(eq1, eq2), Transform(label1, label2))
        self.wait(1.5)
        self.play(FadeOut(eq2), FadeOut(label1))

        # 3. Đồ thị hàm số
        axes = Axes(
            x_range=[-3.5, 3.5, 1],
            y_range=[-1.5, 1.5, 0.5],
            axis_config={"include_numbers": True},
        )
        graph = axes.plot(lambda x: np.sin(x), color=BLUE_C)
        graph_label = axes.get_graph_label(graph, label=MathTex(r"y = \sin(x)"))

        self.play(Create(axes), run_time=1.2)
        self.play(Create(graph), Write(graph_label), run_time=1.8)
        self.wait(2)
