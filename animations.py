
import math
import random

from kivy.clock import Clock
from kivy.graphics import Color, Ellipse, Line
from kivy.uix.widget import Widget


class WeatherAnimation(Widget):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.weather = "sunny"
        self.particles = []
        self.elapsed = 0

        self.bind(
            pos=self.draw,
            size=self.draw
        )

        Clock.schedule_interval(self.animate, 1 / 30)

    def set_weather(self, code, is_day=True):

        if not is_day:
            self.weather = "night"
        elif code == 0:
            self.weather = "sunny"
        elif code in (1, 2):
            self.weather = "partly"
        elif code == 3:
            self.weather = "cloudy"
        elif code in (45, 48):
            self.weather = "fog"
        elif code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
            self.weather = "rain"
        elif code in (71, 73, 75, 77, 85, 86):
            self.weather = "snow"
        elif code in (95, 96, 99):
            self.weather = "storm"
        else:
            self.weather = "cloudy"

        self.particles = []

        for i in range(65):
            self.particles.append({
                "x": random.random(),
                "y": random.random(),
                "speed": random.uniform(0.3, 1.0),
                "size": random.uniform(2, 5)
            })

        self.draw()

    def animate(self, dt):

        self.elapsed += dt

        for p in self.particles:

            if self.weather in ("rain", "storm"):
                p["y"] -= p["speed"] * dt * 1.8
                p["x"] -= dt * 0.15

            elif self.weather == "snow":
                p["y"] -= p["speed"] * dt * 0.35
                p["x"] += math.sin(
                    self.elapsed + p["y"] * 8
                ) * dt * 0.12

            if p["y"] < 0:
                p["y"] = 1
                p["x"] = random.random()

            if p["x"] < 0:
                p["x"] = 1

        self.draw()

    def draw(self, *args):

        self.canvas.clear()

        x, y = self.pos
        w, h = self.size

        if w <= 0 or h <= 0:
            return

        with self.canvas:

            if self.weather in ("sunny", "partly"):

                cx = x + w * 0.5
                cy = y + h * 0.55
                radius = min(w, h) * 0.17

                for i in range(12):

                    angle = (
                        self.elapsed * 0.25
                        + i * math.pi / 6
                    )

                    x1 = cx + math.cos(angle) * radius * 1.25
                    y1 = cy + math.sin(angle) * radius * 1.25

                    x2 = cx + math.cos(angle) * radius * 1.65
                    y2 = cy + math.sin(angle) * radius * 1.65

                    Color(1, 0.75, 0.25, 0.65)
                    Line(points=[x1, y1, x2, y2], width=2)

                Color(1, 0.72, 0.15, 1)
                Ellipse(
                    pos=(cx-radius, cy-radius),
                    size=(radius*2, radius*2)
                )

            if self.weather == "night":

                Color(0.95, 0.94, 0.75, 1)
                Ellipse(
                    pos=(x+w*.40, y+h*.35),
                    size=(min(w,h)*.22, min(w,h)*.22)
                )

                Color(0.07, 0.10, 0.17, 1)
                Ellipse(
                    pos=(x+w*.45, y+h*.39),
                    size=(min(w,h)*.20, min(w,h)*.20)
                )

            if self.weather in (
                "cloudy", "partly", "rain",
                "storm", "fog", "snow"
            ):

                shift = math.sin(self.elapsed * .35) * w * .025

                Color(0.65, 0.73, 0.84, 0.95)

                Ellipse(
                    pos=(x+w*.27+shift, y+h*.40),
                    size=(w*.35, h*.20)
                )

                Ellipse(
                    pos=(x+w*.40+shift, y+h*.48),
                    size=(w*.34, h*.23)
                )

                Ellipse(
                    pos=(x+w*.55+shift, y+h*.40),
                    size=(w*.30, h*.18)
                )

            if self.weather in ("rain", "storm"):

                Color(0.55, 0.75, 1, 0.8)

                for p in self.particles:

                    px = x + p["x"] * w
                    py = y + p["y"] * h

                    Line(
                        points=[px, py, px-4, py-12],
                        width=1.2
                    )

            if self.weather == "snow":

                Color(1, 1, 1, 0.9)

                for p in self.particles:

                    px = x + p["x"] * w
                    py = y + p["y"] * h
                    size = p["size"]

                    Ellipse(
                        pos=(px, py),
                        size=(size, size)
                    )

            if self.weather == "fog":

                for i in range(3):

                    Color(0.8, 0.85, 0.9, 0.16)

                    Line(
                        points=[
                            x,
                            y+h*(.25+i*.12)+math.sin(
                                self.elapsed+i
                            )*8,
                            x+w,
                            y+h*(.25+i*.12)
                        ],
                        width=5
                    )
                  
