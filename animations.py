import math
import random

from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line
from kivy.uix.widget import Widget


class WeatherAnimation(Widget):
    """Lightweight weather illustration with day/night-aware conditions."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.weather = "sunny"
        self.is_day = True
        self.particles = []
        self.elapsed = 0.0
        self.bind(pos=self.draw, size=self.draw)
        self._animation_event = Clock.schedule_interval(self.animate, 1 / 24)

    def set_weather(self, code, is_day=True):
        self.is_day = bool(is_day)

        if code == 0:
            self.weather = "sunny"
        elif code in (1, 2):
            self.weather = "partly"
        elif code == 3:
            self.weather = "cloudy"
        elif code in (45, 48):
            self.weather = "fog"
        elif code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
            self.weather = "rain"
        elif code in (71, 73, 75, 77, 85, 86):
            self.weather = "snow"
        elif code in (95, 96, 99):
            self.weather = "storm"
        else:
            self.weather = "cloudy"

        self.particles = []
        if self.weather in ("rain", "storm", "snow"):
            count = 34 if self.weather == "snow" else 42
            for _ in range(count):
                self.particles.append({
                    "x": random.random(),
                    "y": random.random(),
                    "speed": random.uniform(0.35, 1.0),
                    "size": random.uniform(2, 4.5)
                })
        self.draw()

    def animate(self, dt):
        self.elapsed += dt
        if self.weather in ("rain", "storm", "snow"):
            for particle in self.particles:
                if self.weather in ("rain", "storm"):
                    particle["y"] -= particle["speed"] * dt * 1.8
                    particle["x"] -= dt * 0.15
                else:
                    particle["y"] -= particle["speed"] * dt * 0.35
                    particle["x"] += math.sin(
                        self.elapsed + particle["y"] * 8
                    ) * dt * 0.12

                if particle["y"] < 0:
                    particle["y"] = 1
                    particle["x"] = random.random()
                if particle["x"] < 0:
                    particle["x"] = 1
                elif particle["x"] > 1:
                    particle["x"] = 0

        self.draw()

    def draw(self, *args):
        self.canvas.clear()
        x, y = self.pos
        w, h = self.size
        if w <= 0 or h <= 0:
            return

        with self.canvas:
            cx = x + w * 0.5
            cy = y + h * 0.55
            radius = min(w, h) * 0.17

            # Keep the celestial body visible at night even when clouds or
            # precipitation are present; condition and time of day are separate.
            if self.is_day and self.weather in ("sunny", "partly"):
                pulse = 0.92 + math.sin(self.elapsed * 1.15) * 0.06
                halo = radius * 2.45 * pulse
                Color(1.0, 0.70, 0.28, 0.07)
                Ellipse(pos=(cx - halo, cy - halo), size=(halo * 2, halo * 2))
                Color(1.0, 0.76, 0.38, 0.13)
                Ellipse(pos=(cx - radius * 1.48, cy - radius * 1.48),
                        size=(radius * 2.96, radius * 2.96))
                for i in range(12):
                    angle = self.elapsed * 0.12 + i * math.pi / 6
                    x1 = cx + math.cos(angle) * radius * 1.32
                    y1 = cy + math.sin(angle) * radius * 1.32
                    x2 = cx + math.cos(angle) * radius * 1.68
                    y2 = cy + math.sin(angle) * radius * 1.68
                    Color(1.0, 0.82, 0.48, 0.72)
                    Line(points=[x1, y1, x2, y2], width=1.8)
                Color(1.0, 0.78, 0.36, 1)
                Ellipse(pos=(cx - radius, cy - radius),
                        size=(radius * 2, radius * 2))
                Color(1.0, 0.91, 0.67, 0.8)
                Ellipse(pos=(cx - radius * 0.48, cy + radius * 0.12),
                        size=(radius * 0.52, radius * 0.34))

            elif not self.is_day:
                moon_size = min(w, h) * 0.22
                Color(0.62, 0.78, 1.0, 0.10)
                Ellipse(pos=(x + w * 0.36, y + h * 0.28),
                        size=(moon_size * 1.7, moon_size * 1.7))
                Color(0.94, 0.94, 0.82, 1)
                Ellipse(pos=(x + w * 0.40, y + h * 0.35),
                        size=(moon_size, moon_size))
                Color(0.045, 0.075, 0.14, 1)
                Ellipse(pos=(x + w * 0.455, y + h * 0.395),
                        size=(moon_size * 0.91, moon_size * 0.91))
                Color(0.82, 0.88, 1.0, 0.78)
                for sx, sy, sr in ((0.18, 0.78, 2.0), (0.76, 0.82, 1.6),
                                   (0.83, 0.30, 2.1), (0.24, 0.24, 1.4)):
                    twinkle = 0.55 + 0.35 * math.sin(self.elapsed * 1.8 + sx * 9)
                    Color(0.82, 0.88, 1.0, twinkle)
                    Ellipse(pos=(x + w * sx, y + h * sy), size=(sr, sr))

            if self.weather in ("cloudy", "partly", "rain", "storm", "fog", "snow"):
                shift = math.sin(self.elapsed * 0.20) * w * 0.022
                Color(0.70, 0.81, 0.94, 0.94)
                Ellipse(pos=(x + w * 0.27 + shift, y + h * 0.40),
                        size=(w * 0.35, h * 0.20))
                Ellipse(pos=(x + w * 0.40 + shift, y + h * 0.48),
                        size=(w * 0.34, h * 0.23))
                Ellipse(pos=(x + w * 0.55 + shift, y + h * 0.40),
                        size=(w * 0.30, h * 0.18))

            if self.weather in ("rain", "storm"):
                Color(0.55, 0.75, 1, 0.8)
                for particle in self.particles:
                    px = x + particle["x"] * w
                    py = y + particle["y"] * h
                    Line(points=[px, py, px - 4, py - 12], width=1.2)

            elif self.weather == "snow":
                Color(1, 1, 1, 0.9)
                for particle in self.particles:
                    px = x + particle["x"] * w
                    py = y + particle["y"] * h
                    size = particle["size"]
                    Ellipse(pos=(px, py), size=(size, size))

            elif self.weather == "fog":
                for i in range(3):
                    Color(0.8, 0.85, 0.9, 0.16)
                    offset = math.sin(self.elapsed + i) * 8
                    Line(points=[x, y + h * (0.25 + i * 0.12) + offset,
                                 x + w, y + h * (0.25 + i * 0.12)],
                         width=5)
