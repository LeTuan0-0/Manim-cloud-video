import json
import os
from pathlib import Path

import numpy as np
from manim import *


INK, FG, SOFT, GRID = '#08151F', '#F5FAFF', '#B6CED9', '#365263'
BLUE_A, PEACH, MAXI, MINI = '#45D9FF', '#FF9869', '#FFDB69', '#F294CD'
MINT = '#67E8B4'
SIDE = 3 * (1 + np.sqrt(2))  # length in wavelengths
W = 4.68
X = -3.62
A = np.array([X - W/2, -2.43, 0.])
B = A + W * RIGHT
C = B + W * UP
D = A + W * UP
M = (D + C) / 2
R = 3.15


def label(s, x, y, color=FG, size=30, width=6.6, bold=False):
    t = Text(s, font='DejaVu Sans', font_size=size, color=color,
             weight=BOLD if bold else NORMAL)
    if t.width > width:
        t.scale_to_fit_width(width)
    return t.move_to([x, y, 0])


def spot(p, color, r=.085):
    return Dot(p, radius=r, color=color).set_stroke(INK, 1.6)


def top(q):
    # Intersection of the path-difference hyperbola with DC, q = (BP-AP)/lambda.
    return M + LEFT * W / SIDE * q/2 * np.sqrt(1 + 4*SIDE**2/(SIDE**2-q**2))


def square(mid=False, solo=False):
    box = VGroup(Polygon(A, B, C, D, stroke_color=SOFT, stroke_width=2.5))
    for p, name, col, dx in [(A,'A',BLUE_A,-.34), (B,'B',SOFT if solo else PEACH,.34),
                             (C,'C',FG,.34), (D,'D',FG,-.34)]:
        box.add(spot(p, col, .11), label(name,p[0]+dx,p[1],col,26,bold=True))
    if mid:
        box.add(DashedLine(M, (A+B)/2, dash_length=.10, color=GRID, stroke_width=2),
                spot(M,MAXI), label('M',X,2.59,MAXI,22,bold=True))
    return box


def field():
    # Brightness is the amplitude, not the instantaneous displacement.
    x, y = np.meshgrid(np.linspace(0,SIDE,500),np.linspace(SIDE,0,500))
    diff = np.hypot(x,y)-np.hypot(SIDE-x,y)
    amp = np.abs(np.cos(np.pi*diff))
    rgb = [8,21,31] + amp[:,:,None]**2 * np.array([12,73,85])
    return ImageMobject(rgb.astype('uint8')).scale_to_fit_width(W).move_to((A+C)/2)


class Interference(Scene):
    def construct(self):
        self.camera.background_color = INK
        key = json.loads(Path(os.environ['SEGMENT_JSON']).read_text())['id']
        self.clip_seconds = float(os.environ['TARGET_DURATION'])
        self.clip_start = self.time
        getattr(self, 'part_' + key)()
        self.hold(1)
        for obj in self.mobjects:
            if obj.has_points() or len(obj.submobjects):
                assert obj.width < 14.23 and abs(obj.get_x()) + obj.width/2 < 7.12
                assert abs(obj.get_y()) + obj.height/2 < 4.01

    def hold(self, fraction):
        dt = fraction*self.clip_seconds - (self.time - self.clip_start)
        if dt > .025:
            self.wait(dt)

    def head(self, tag, title, footer):
        self.add(label(tag,-5.58,3.41,MINT,23,2.12,True),
                 label(title,1.04,3.41,FG,35,10.95,True),
                 Line([-6.6,2.94,0],[6.6,2.94,0],color=GRID,stroke_width=2),
                 Line([-6.6,-3,0],[6.6,-3,0],color=GRID,stroke_width=2),
                 label(footer,0,-3.49,SOFT,27,13))

    def reveal(self, frac, *items, duration=.48):
        self.hold(frac)
        self.play(*[FadeIn(item, shift=.09*UP) for item in items],run_time=duration)

    def part_waves(self):
        self.head('01   /   SÓNG','Hai nguồn cùng pha là thế nào?',
                  'Khoảng cách giữa hai đỉnh sóng liên tiếp là một bước sóng λ.')
        self.add(label('Nhìn từ trên xuống',X,2.42,SOFT,25),
                 label('Nhìn ngang',R,2.42,SOFT,25))
        clock = ValueTracker(0)
        for x, col, name in [(-4.68,BLUE_A,'A'),(-2.56,PEACH,'B')]:
            p = np.array([x,-.25,0])
            for k in range(4):
                ring = Circle(radius=.01,color=col,stroke_width=3).move_to(p)
                def expand(m, k=k):
                    phase = (clock.get_value()+k)%4
                    m.scale_to_fit_width(max(.01,1.02*phase))
                    m.set_stroke(opacity=min(1,4-phase))
                self.add(ring.add_updater(expand))
            self.add(spot(p,col,.12),label(name,x,-.64,col,26,bold=True))
        for x, col, name in [(1.7,BLUE_A,'A'),(4.6,PEACH,'B')]:
            self.add(Line([x-1.32,-.25,0],[x+1.32,-.25,0],color=GRID),
                     Line([x,-1.5,0],[x,1,0],color=GRID,stroke_width=2),
                     label(name,x,-1.96,col,29,bold=True))
            self.add(spot([x,0,0],col,.19).add_updater(
                lambda m: m.set_y(-.25+.92*np.cos(TAU*clock.get_value()))))
        self.play(clock.animate.set_value(7),rate_func=linear,run_time=self.clip_seconds*.97)

    def part_together(self):
        self.phasors(False)

    def part_opposite(self):
        self.phasors(True)

    def phasors(self, opposite):
        col = MINI if opposite else MAXI
        self.head('03   /   PHA' if opposite else '02   /   PHA',
                  'Khi một sóng lên, sóng kia xuống' if opposite else 'Hai sóng cùng đẩy phao lên',
                  'Cực tiểu: hai li độ triệt tiêu nếu hai biên độ bằng nhau.' if opposite else
                  'Cực đại: hai li độ cùng dấu, nên biên độ tổng lớn nhất.')
        self.add(square(True))
        p = top(.5) if opposite else M
        paths = VGroup(Line(A,M,color=BLUE_A), Line(B,M,color=PEACH),spot(M,col,.125))
        self.add(paths)
        if opposite:
            self.play(Transform(paths,VGroup(Line(A,p,color=BLUE_A),Line(B,p,color=PEACH),spot(p,col,.125))),run_time=1.3)
            self.add(label('P',p[0]-.15,2.59,MINI,22,bold=True))
        self.add(label('BP − AP = 0,5λ' if opposite else 'AM = BM',R,2.39,col,32,bold=True))
        # The three dots sample the same instant on a common time axis.
        clock = ValueTracker(0)
        xx = np.linspace(1.32,6.24,201)
        t = (xx-xx[0])/(xx[-1]-xx[0])*2
        cursor = DashedLine([xx[0],1.94,0],[xx[0],-2.65,0],color=SOFT,stroke_width=2)
        self.add(cursor.add_updater(lambda m: m.set_x(xx[0]+2.46*clock.get_value())))
        for y, name, color, amp in [(1.33,'A',BLUE_A,1),(.02,'B',PEACH,-1 if opposite else 1),
                                     (-1.68,'Tổng',col,0 if opposite else 2)]:
            self.add(label(name,.46,y,color,24,1.26,True),Line([1.25,y,0],[6.43,y,0],color=GRID,stroke_width=2))
            pts = np.column_stack([xx,y+.44*amp*np.cos(TAU*t),np.zeros_like(xx)])
            self.add(VMobject(color=color,stroke_width=3.6).set_points_as_corners(pts))
            dot = spot(pts[0],color,.108)
            dot.add_updater(lambda m,y=y,amp=amp: m.move_to([cursor.get_x(),y+.44*amp*np.cos(TAU*clock.get_value()),0]))
            self.add(dot)
        sweep_seconds = (self.clip_seconds - (1.6 if opposite else .3))/2
        for _ in range(2):
            clock.set_value(0)
            self.play(clock.animate.set_value(2),run_time=sweep_seconds,rate_func=linear)

    def part_ruler(self):
        self.head('04   /   QUY TẮC','Đếm phần đường đi thêm',
                  'Hai nguồn cùng pha   •   Đọc hiệu đường đi theo đơn vị bước sóng.')
        self.add(label('Δ = |BP − AP|',0,2.15,FG,40,10,True),
                 label('Hiệu đường đi',0,1.43,SOFT,25))
        self.add(Line([-5.65,.18,0],[5.65,.18,0],color=GRID))
        for k in range(7):
            x = (k-3)*1.84
            col = MINI if k%2 else MAXI
            self.reveal(.18+.072*k,spot([x,.18,0],col,.11),
                        label(['0','0,5λ','λ','1,5λ','2λ','2,5λ','3λ'][k],x,.69 if not k%2 else -.34,col,26),duration=.31)
        self.reveal(.65,label('Cực đại     Δ = kλ',-3.26,-1.54,MAXI,32,6,True),
                    label('Hai sóng cùng pha',-3.26,-2.21,SOFT,24))
        self.reveal(.79,label('Cực tiểu     Δ = (k + ½)λ',3.26,-1.54,MINI,32,6.3,True),
                    label('Hai sóng ngược pha',3.26,-2.21,SOFT,24))

    def part_count(self):
        self.head('05   /   DỮ KIỆN','Vì sao D là cực đại bậc 3?',
                  'Vùng sáng dao động mạnh. Sáu chấm hồng trên CD là sáu cực tiểu.')
        self.add(field(),square(True),label('CD có 6 cực tiểu',R,2.13,MINI,33,bold=True))
        for i in range(3):
            self.reveal(.05+i*.05,spot(top(i+.5),MINI,.09),spot(top(-i-.5),MINI,.09),duration=.28)
        self.reveal(.19,label('MD có 3 cực tiểu',R,1.34,FG,30),
                    label('Δ / λ tăng từ M đến D',R,.53,SOFT,25),
                    Line([.23,-.1,0],[6.07,-.1,0],color=GRID))
        probe = Circle(radius=.17,color=FG,stroke_width=3).move_to(M)
        self.add(probe)
        for k, text in enumerate(['0','0,5','1','1,5','2','2,5','3']):
            x = 6.07-k*5.84/6
            color = MINI if k%2 else MAXI
            self.hold(.31+.064*k)
            self.play(probe.animate.move_to(top(k/2)),FadeIn(spot([x,-.1,0],color,.095)),
                      FadeIn(label(text,x,-.56,color,23)),FadeIn(spot(top(k/2),color)),run_time=.55)
        self.reveal(.72,label('D là cực đại',R,-1.42,SOFT,26),
                    label('BD − AD = 3λ',R,-2.19,MAXI,37,bold=True))

    def part_side(self):
        self.head('06   /   HÌNH HỌC','Đổi dữ kiện sóng thành độ dài cạnh',
                  'Cạnh hình vuông: a = 3(√2 + 1)λ. Giữ giá trị chính xác khi tính tiếp.')
        self.add(square(),label('Tại D',R,2.26,FG,31,bold=True))
        self.reveal(.12,Line(A,D,color=BLUE_A,stroke_width=6),label('AD = a',R,1.47,BLUE_A,31))
        self.reveal(.28,Line(B,D,color=PEACH,stroke_width=6),label('BD = a√2',R,.69,PEACH,31))
        self.reveal(.46,label('a√2 − a = 3λ',R,-.23,MAXI,36,bold=True))
        self.reveal(.61,label('a = 3λ / (√2 − 1)',R,-1.18,FG,31))
        self.reveal(.76,label('a ≈ 7,243λ',R,-2.12,MINT,38,bold=True))

    def part_ab(self):
        self.head('a   /   AB','Có 15 cực đại trên AB?',
                  'Tại trung điểm, hai quãng đường bằng nhau: Δ = 0 cũng là cực đại.')
        self.add(label('Từ giữa ra mỗi phía:   0 ≤ Δ ≤ 7,243λ',0,2.28,FG,31,12),
                 Line([-6,0,0],[6,0,0],color=SOFT,stroke_width=3))
        for x,col,s in [(-6,BLUE_A,'A'),(6,PEACH,'B')]:
            self.add(spot([x,0,0],col,.10),label(s,x,.57,col,27,bold=True))
        self.reveal(.13,spot(ORIGIN,MAXI,.115), label('0',0,-.51,MAXI,24),
                    label('Δ / λ',0,1.19,SOFT,23))
        for side, start in [(1,.24),(-1,.53)]:
            for k in range(1,8):
                x = side*6*k/SIDE
                self.reveal(start+k*.029,spot([x,0,0],MAXI,.104),label(str(k),x,-.51,MAXI,24),duration=.19)
        self.reveal(.76,label('7  +  1  +  7  =  15',0,-1.52,MAXI,37,11,True))
        self.reveal(.87,label('a)  Đúng',0,-2.43,MINT,29,bold=True))

    def part_bc(self):
        self.head('b   /   BC','Có 4 cực tiểu trên BC?',
                  'Mốc tiếp theo là 7,5λ, lớn hơn hiệu đường đi tại B.')
        self.add(field(),square(),Line(C,B,color=FG,stroke_width=3),
                 label('Tại C:  AC − BC = 3λ',R,2.17,MAXI,28))
        self.reveal(.22,label('Tại B:  AB − 0 ≈ 7,243λ',R,1.42,PEACH,28))
        for i in range(4):
            q = i+3.5
            # sqrt(a²+y²) - y = q, measured from B towards C.
            p = B + UP * W*(SIDE**2-q**2)/(2*q*SIDE)
            self.reveal(.41+i*.09,spot(p,MINI,.12),label(str(i+1),p[0]+.35,p[1],MINI,21),
                        label(f'Δ = {i+3},5λ',R,.55-.58*i,MINI,27),duration=.4)
        self.reveal(.81,label('4 cực tiểu   •   b) Đúng',R,-2.22,MINT,29,bold=True))

    def part_near(self):
        self.head('c   /   AB','Cực tiểu gần A nhất nằm ở đâu?',
                  'Dịch P thêm x về phía B thì AP tăng x và BP giảm x. Hiệu giảm 2x.')
        self.add(label('Từ A:   Δ giảm từ 7,243λ xuống 6,5λ',0,2.35,FG,31,12),
                 Line([-5.85,1.19,0],[5.85,1.19,0],color=GRID))
        for x,col,s in [(-5.85,BLUE_A,'A'),(5.85,PEACH,'B')]:
            self.add(spot([x,1.19,0],col,.115),label(s,x,1.68,col,23,bold=True))
        px = -5.85+11.7*(SIDE-6.5)/(2*SIDE)
        self.reveal(.18,Line([-5.85,1.19,0],[px,1.19,0],color=BLUE_A,stroke_width=6),
                    Line([px,1.19,0],[5.85,1.19,0],color=PEACH,stroke_width=6),
                    spot([px,1.19,0],MINI,.105),label('P',px,1.68,MINI,23,bold=True))
        self.reveal(.36,label('x',(px-5.85)/2,.76,BLUE_A,25),label('a − x',.25,.76,PEACH,25),
                    label('AP = x',-3.2,.06,BLUE_A,29),label('BP = a − x',3.2,.06,PEACH,29))
        self.reveal(.52,label('Δ = (a − x) − x = a − 2x',0,-.74,FG,32,11))
        self.reveal(.68,label('a − 2x = 6,5λ',0,-1.48,MINI,31))
        self.reveal(.8,label('x = (a − 6,5λ) / 2 ≈ 0,37λ     •     c) Đúng',0,-2.4,MINT,31,12,True))

    def part_alone(self):
        self.head('d   /   AC','Tắt B: điểm nào ngược pha với A?',
                  'Chỉ còn một nguồn: xét khoảng cách AP, không lấy hiệu hai đường đi.')
        self.add(square(solo=True),Line(A,C,color=SOFT,stroke_width=3),
                 label('Chỉ còn nguồn A',R,2.19,BLUE_A,31,bold=True))
        self.reveal(.18,label('AP = (k + ½)λ',R,1.28,MINI,34,bold=True))
        for i in range(10):
            p = A + (C-A)*(i+.5)/(SIDE*np.sqrt(2))
            self.reveal(.25+.04*i,spot(p,MINI,.093),label(str(i+1),p[0]-.22,p[1]+.23,MINI,17),duration=.25)
        self.reveal(.58,label('AC = a√2 ≈ 10,243λ',R,.26,FG,30))
        self.reveal(.69,label('0,5λ;  1,5λ;  …;  9,5λ',R,-.61,MINI,29),
                    label('10,5λ > AC',R,-1.34,SOFT,26))
        self.reveal(.84,label('10 điểm   •   d) Đúng',R,-2.27,MINT,32,bold=True))

    def part_recap(self):
        self.head('TỔNG KẾT','Cả bốn nhận định đều đúng',
                  'Từ M đến D:   0  →  0,5λ  →  λ  →  1,5λ  →  2λ  →  2,5λ  →  3λ')
        self.add(field(),square(True))
        for i,s in enumerate(['a)   AB: 15 cực đại','b)   BC: 4 cực tiểu','c)   AP ≈ 0,37λ','d)   AC: 10 điểm ngược pha']):
            self.add(label(s,R,2.17-.75*i,MINT,28,6.55,True))
        for k in range(7):
            self.reveal(.22+.054*k,spot(top(k/2),MINI if k%2 else MAXI,.094),duration=.22)
        self.reveal(.63,Line(A,D,color=BLUE_A),Line(B,D,color=PEACH),
                    label('BD − AD = 3λ',R,-1.39,MAXI,36,bold=True),
                    label('a ≈ 7,243λ',R,-2.25,FG,32))
