
import threading
import urllib.request
import urllib.parse
import json
import ssl
import certifi

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle

Window.clearcolor = (0.07, 0.10, 0.17, 1)


class Card(BoxLayout):
    def __init__(self, color=(0.12, 0.17, 0.27, 1), **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*color)
            self.bg = RoundedRectangle(
                radius=[20], pos=self.pos, size=self.size
            )
        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size


def weather_description(code):
    codes = {
        0: "Clear sky",
        1: "Mostly clear",
        2: "Partly cloudy",
        3: "Cloudy",
        45: "Fog",
        48: "Fog",
        51: "Light drizzle",
        53: "Drizzle",
        55: "Heavy drizzle",
        61: "Light rain",
        63: "Rain",
        65: "Heavy rain",
        71: "Light snow",
        73: "Snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Rain showers",
        82: "Heavy showers",
        95: "Thunderstorm",
        96: "Thunderstorm",
        99: "Heavy thunderstorm"
    }
    return codes.get(code, "Unknown")


class WeatherApp(App):

    def build(self):
        main = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=12
        )

        title = Label(
            text="WEATHER",
            font_size=30,
            bold=True,
            size_hint_y=None,
            height=55
        )

        subtitle = Label(
            text="Live weather information",
            font_size=16,
            color=(0.7, 0.75, 0.85, 1),
            size_hint_y=None,
            height=30
        )

        search_box = BoxLayout(
            spacing=8,
            size_hint_y=None,
            height=55
        )

        self.city_input = TextInput(
            hint_text="Enter city...",
            multiline=False,
            font_size=20,
            padding=[12, 12, 12, 12]
        )

        search_button = Button(
            text="SEARCH",
            font_size=16,
            bold=True,
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.20, 0.48, 0.90, 1)
        )

        search_button.bind(on_press=self.search)

        search_box.add_widget(self.city_input)
        search_box.add_widget(search_button)

        self.weather_card = Card(
            orientation="vertical",
            padding=15,
            spacing=5,
            size_hint_y=0.60,
            color=(0.13, 0.21, 0.36, 1)
        )

        self.city_label = Label(
            text="City",
            font_size=24,
            bold=True
        )

        self.temp_label = Label(
            text="--°C",
            font_size=64,
            bold=True
        )

        self.description_label = Label(
            text="Waiting for data",
            font_size=22,
            color=(0.75, 0.82, 0.95, 1)
        )

        self.weather_card.add_widget(self.city_label)
        self.weather_card.add_widget(self.temp_label)
        self.weather_card.add_widget(self.description_label)

        details = GridLayout(
            cols=2,
            spacing=12,
            size_hint_y=0.28
        )

        self.humidity_card = Card(
            orientation="vertical",
            padding=10
        )

        self.wind_card = Card(
            orientation="vertical",
            padding=10
        )

        self.humidity_card.add_widget(
            Label(text="HUMIDITY", font_size=16)
        )

        self.humidity_value = Label(
            text="-- %",
            font_size=28,
            bold=True
        )

        self.humidity_card.add_widget(self.humidity_value)

        self.wind_card.add_widget(
            Label(text="WIND SPEED", font_size=16)
        )

        self.wind_value = Label(
            text="-- km/h",
            font_size=28,
            bold=True
        )

        self.wind_card.add_widget(self.wind_value)

        details.add_widget(self.humidity_card)
        details.add_widget(self.wind_card)

        self.status = Label(
            text="Enter a city to begin",
            font_size=16,
            size_hint_y=None,
            height=35,
            color=(0.7, 0.75, 0.85, 1)
        )

        refresh = Button(
            text="REFRESH",
            font_size=18,
            size_hint_y=None,
            height=50,
            background_normal="",
            background_color=(0.15, 0.35, 0.65, 1)
        )

        refresh.bind(on_press=self.search)

        main.add_widget(title)
        main.add_widget(subtitle)
        main.add_widget(search_box)
        main.add_widget(self.weather_card)
        main.add_widget(details)
        main.add_widget(self.status)
        main.add_widget(refresh)

        return main

    def search(self, instance):
        city = self.city_input.text.strip()

        if not city:
            self.status.text = "Please enter a city!"
            return

        self.status.text = "Connecting..."

        threading.Thread(
            target=self.get_data,
            args=(city,),
            daemon=True
        ).start()

    def get_data(self, city):
        try:
            ssl_context = ssl.create_default_context(
                cafile=certifi.where()
            )

            city_encoded = urllib.parse.quote(city)

            url = (
                "https://geocoding-api.open-meteo.com/v1/search"
                f"?name={city_encoded}&count=1&language=en&format=json"
            )

            req = urllib.request.Request(
                url,
                headers={"User-Agent": "WeatherApp"}
            )

            with urllib.request.urlopen(
                req, timeout=20, context=ssl_context
            ) as response:
                geo = json.loads(response.read().decode())

            if not geo.get("results"):
                Clock.schedule_once(
                    lambda dt: self.show_error("City not found")
                )
                return

            place = geo["results"][0]
            lat = place["latitude"]
            lon = place["longitude"]
            name = place["name"]
            country = place.get("country", "")

            weather_url = (
                "https://api.open-meteo.com/v1/forecast"
                f"?latitude={lat}&longitude={lon}"
                "&current=temperature_2m,relative_humidity_2m,"
                "wind_speed_10m,weather_code"
            )

            req2 = urllib.request.Request(
                weather_url,
                headers={"User-Agent": "WeatherApp"}
            )

            with urllib.request.urlopen(
                req2, timeout=20, context=ssl_context
            ) as response:
                data = json.loads(response.read().decode())

            current = data["current"]

            temp = current["temperature_2m"]
            humidity = current["relative_humidity_2m"]
            wind = current["wind_speed_10m"]
            code = current["weather_code"]
            desc = weather_description(code)

            Clock.schedule_once(
                lambda dt: self.update_weather(
                    name, country, temp, humidity, wind, desc
                )
            )

        except Exception as e:
            error = str(e)[:150]
            Clock.schedule_once(
                lambda dt: self.show_error(error)
            )

    def update_weather(self, name, country, temp,
                       humidity, wind, desc):

        self.city_label.text = name + ", " + country
        self.temp_label.text = f"{temp}°C"
        self.description_label.text = desc
        self.humidity_value.text = f"{humidity}%"
        self.wind_value.text = f"{wind} km/h"
        self.status.text = "Weather updated successfully"

    def show_error(self, message):
        self.status.text = message


WeatherApp().run()
