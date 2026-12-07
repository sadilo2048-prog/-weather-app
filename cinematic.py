import math
import random

from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line, RoundedRectangle
from kivy.uix.widget import Widget


class CinematicBackdrop(Widget):
    """Animated atmospheric background for the full Weather Pro screen."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.kind = "clear"
        self.is_day = True
        self.elapsed = 0.0
        self.particles = []
        self.bind(pos=self.draw, size=self.draw)
        Clock.schedule_interval(self.animate, 1 / 20)

    def set_weather(self, code, is_day=True):
        self.is_day = bool(is_day)
        if code == 0:
            self.kind = "clear"
        elif code in (1, 2):
            self.kind = "partly"
        elif code in (45, 48, 3):
            self.kind = "cloud"
        elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            self.kind = "rain"
        elif code in (71, 73, 75, 77, 85, 86):
            self.kind = "snow"
        elif code >= 95:
            self.kind = "storm"
        else:
            self.kind = "cloud"
        count = 34 if self.kind in ("rain", "storm", "snow") else 18
        self.particles = [
            {"x": random.random(), "y": random.random(),
             "speed": random.uniform(.12, .48),
             "size": random.uniform(1.0, 2.8)}
            for _ in range(count)
        ]
        self.draw()

    def animate(self, dt):
        self.elapsed += dt
        for p in self.particles:
            p["y"] -= p["speed"] * dt * (1.7 if self.kind in ("rain", "storm") else .28)
            p["x"] += math.sin(self.elapsed * .35 + p["y"] * 5) * dt * .025
            if p["y"] < -.03:
                p["y"] = 1.03
                p["x"] = random.random()
        self.draw()

    def draw(self, *args):
        self.canvas.clear()
        x, y = self.pos
        w, h = self.size
        if w <= 0 or h <= 0:
            return
        t = self.elapsed
        with self.canvas:
            Color(.012, .022, .052, 1)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
            # Broad atmospheric light fields create a cinematic depth without images.
            if self.is_day:
                glow = (1.0, .57, .25)
                alpha = .12 if self.kind == "clear" else .055
            else:
                glow = (.25, .48, .82)
                alpha = .095
            pulse = 1 + .035 * math.sin(t * .22)
            Color(glow[0], glow[1], glow[2], alpha)
            Ellipse(pos=(x + w * .34, y + h * .62),
                    size=(w * .9 * pulse, h * .58 * pulse))
            Color(.12, .28, .53, .10)
            Ellipse(pos=(x - w * .30, y + h * .18),
                    size=(w * 1.05, h * .72))
            Color(.55, .68, .88, .025)
            Ellipse(pos=(x + w * .35, y - h * .42),
                    size=(w * .85, h * .85))
            # Fine gold horizon line and subtle atmospheric arcs.
            Color(1.0, .77, .43, .15)
            Line(points=[x + w * .08, y + h * .30,
                         x + w * .92, y + h * .30], width=1)
            Color(.72, .82, 1.0, .10)
            Line(circle=(x + w * .78, y + h * .80, min(w, h) * .22), width=.7)
            if self.kind in ("rain", "storm"):
                Color(.55, .72, .96, .24)
                for p in self.particles:
                    px, py = x + p["x"] * w, y + p["y"] * h
                    Line(points=[px, py, px - 3, py - 11], width=1)
            elif self.kind == "snow":
                Color(.90, .95, 1, .55)
                for p in self.particles:
                    size = p["size"]
                    Ellipse(pos=(x + p["x"] * w, y + p["y"] * h),
                            size=(size, size))
            else:
                Color(1, .88, .68, .36 if not self.is_day else .18)
                for p in self.particles:
                    twinkle = .45 + .4 * math.sin(t * 1.5 + p["x"] * 17)
                    Color(1, .88, .68, twinkle * (.45 if self.is_day else 1))
                    Ellipse(pos=(x + p["x"] * w, y + p["y"] * h),
                            size=(p["size"], p["size"]))
