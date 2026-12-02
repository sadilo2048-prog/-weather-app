
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView

from weather_api import WeatherAPI
from animations import WeatherAnimation
from translations import translate


Window.clearcolor = (0.035, 0.055, 0.11, 1)


def weather_text(code, language):
    if language == "fa":
        descriptions = {
            0: "آفتابی",
            1: "صاف",
            2: "نیمه ابری",
            3: "ابری",
            45: "مه آلود",
            48: "مه آلود",
            51: "نم نم باران",
            53: "بارانی",
            55: "باران شدید",
            61: "باران سبک",
            63: "بارانی",
            65: "باران شدید",
            71: "برف سبک",
            73: "برفی",
            75: "برف شدید",
            80: "رگبار",
            81: "رگبار",
            82: "رگبار شدید",
            95: "طوفانی",
            96: "رعد و برق",
            99: "طوفان شدید"
        }
    else:
        descriptions = {
            0: "Clear Sky",
            1: "Mostly Clear",
            2: "Partly Cloudy",
            3: "Cloudy",
            45: "Fog",
            48: "Fog",
            51: "Light Drizzle",
            53: "Drizzle",
            55: "Heavy Drizzle",
            61: "Light Rain",
            63: "Rain",
            65: "Heavy Rain",
            71: "Light Snow",
            73: "Snow",
            75: "Heavy Snow",
            80: "Rain Showers",
            81: "Rain Showers",
            82: "Heavy Showers",
            95: "Thunderstorm",
            96: "Thunderstorm",
            99: "Heavy Thunderstorm"
        }

    return descriptions.get(code, "Unknown")


class Card(BoxLayout):

    def __init__(self, color=(0.09, 0.14, 0.25, 1), **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            Color(*color)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(22)]
            )

        self.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size


class WeatherApp(App):

    def build(self):

        self.api = WeatherAPI()
        self.language = "en"
        self.last_city = "Tehran"
        self.loading = False

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        scroll = ScrollView(
            do_scroll_x=False
        )

        self.content = BoxLayout(
            orientation="vertical",
            spacing=dp(13),
            size_hint_y=None,
            padding=[0, dp(5), 0, dp(15)]
        )

        self.content.bind(
            minimum_height=self.content.setter("height")
        )

        self.create_header()
        self.create_search()
        self.create_weather_card()
        self.create_details()
        self.create_hourly()
        self.create_daily()
        self.create_status()

        scroll.add_widget(self.content)
        self.root_layout.add_widget(scroll)

        Clock.schedule_once(
            lambda dt: self.load_weather("Tehran"),
            1
        )

        return self.root_layout

    def make_label(self, text, size=16, color=(1, 1, 1, 1),
                   bold=False, height=None):

        return Label(
            text=text,
            font_size=sp(size),
            color=color,
            bold=bold,
            halign="center",
            valign="middle",
            size_hint_y=None if height else 1,
            height=dp(height) if height else None
        )

    def create_header(self):

        header = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(5)
        )

        self.title = Label(
            text="WEATHER PRO",
            font_size=sp(26),
            bold=True,
            color=(0.45, 0.75, 1, 1)
        )

        self.language_button = Button(
            text="FA",
            size_hint_x=None,
            width=dp(60),
            background_normal="",
            background_color=(0.15, 0.30, 0.48, 1)
        )

        self.language_button.bind(
            on_press=self.change_language
        )

        header.add_widget(self.title)
        header.add_widget(self.language_button)

        self.content.add_widget(header)

    def create_search(self):

        search = BoxLayout(
            spacing=dp(8),
            size_hint_y=None,
            height=dp(50)
        )

        self.city_input = TextInput(
            text="Tehran",
            hint_text="Enter city...",
            multiline=False,
            font_size=sp(17),
            padding=dp(12),
            background_color=(0.12, 0.17, 0.27, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(1, 1, 1, 1)
        )

        self.search_button = Button(
            text="SEARCH",
            size_hint_x=0.32,
            background_normal="",
            background_color=(0.12, 0.42, 0.78, 1)
        )

        self.search_button.bind(
            on_press=self.search
        )

        search.add_widget(self.city_input)
        search.add_widget(self.search_button)

        self.content.add_widget(search)

    def create_weather_card(self):

        self.weather_card = Card(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(3),
            size_hint_y=None,
            height=dp(340),
            color=(0.10, 0.19, 0.34, 1)
        )

        self.city_label = self.make_label(
            "Tehran", 23, bold=True, height=35
        )

        self.animation = WeatherAnimation(
            size_hint_y=None,
            height=dp(145)
        )

        self.temp_label = self.make_label(
            "--°C", 55, bold=True, height=75
        )

        self.description_label = self.make_label(
            "Loading weather...", 19,
            color=(0.72, 0.83, 1, 1),
            height=35
        )

        self.feels_label = self.make_label(
            "Feels like: --°C", 14,
            color=(0.75, 0.80, 0.90, 1),
            height=30
        )

        self.weather_card.add_widget(self.city_label)
        self.weather_card.add_widget(self.animation)
        self.weather_card.add_widget(self.temp_label)
        self.weather_card.add_widget(self.description_label)
        self.weather_card.add_widget(self.feels_label)

        self.content.add_widget(self.weather_card)

    def create_details(self):

        self.details = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(190)
        )

        self.detail_labels = {}

        items = [
            ("humidity", "Humidity", "-- %"),
            ("wind", "Wind Speed", "-- km/h"),
            ("pressure", "Pressure", "-- hPa"),
            ("rain", "Precipitation", "-- mm")
        ]

        for key, title, value in items:

            card = Card(
                orientation="vertical",
                padding=dp(8),
                spacing=dp(5)
            )

            label = self.make_label(
                title, 14,
                color=(0.70, 0.78, 0.92, 1)
            )

            value_label = self.make_label(
                value, 23, bold=True
            )

            card.add_widget(label)
            card.add_widget(value_label)

            self.detail_labels[key] = (
                label, value_label
            )

            self.details.add_widget(card)

        self.content.add_widget(self.details)

    def create_hourly(self):

        self.hourly_card = Card(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(190)
        )

        self.hourly_title = self.make_label(
            "HOURLY FORECAST", 18, bold=True, height=35
        )

        self.hourly_grid = GridLayout(
            cols=4,
            spacing=dp(5)
        )

        self.hourly_card.add_widget(self.hourly_title)
        self.hourly_card.add_widget(self.hourly_grid)

        self.content.add_widget(self.hourly_card)

    def create_daily(self):

        self.daily_card = Card(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8),
            size_hint_y=None,
            height=dp(310)
        )

        self.daily_title = self.make_label(
            "14 DAY FORECAST", 18, bold=True, height=35
        )

        self.daily_grid = GridLayout(
            cols=1,
            spacing=dp(4)
        )

        self.daily_card.add_widget(self.daily_title)
        self.daily_card.add_widget(self.daily_grid)

        self.content.add_widget(self.daily_card)

    def create_status(self):

        self.status = self.make_label(
            "Ready", 13,
            color=(0.65, 0.75, 0.90, 1),
            height=35
        )

        refresh = Button(
            text="REFRESH",
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=(0.12, 0.36, 0.65, 1)
        )

        refresh.bind(on_press=self.search)

        self.content.add_widget(self.status)
        self.content.add_widget(refresh)

    def change_language(self, instance):

        if self.language == "en":
            self.language = "fa"
            self.language_button.text = "EN"
        else:
            self.language = "en"
            self.language_button.text = "FA"

        self.update_language()

    def update_language(self):

        t = lambda key: translate(self.language, key)

        self.title.text = (
            "هواشناسی حرفه‌ای" if self.language == "fa"
            else "WEATHER PRO"
        )

        self.search_button.text = t("search")
        self.city_input.hint_text = t("search_hint")

        self.detail_labels["humidity"][0].text = t("humidity")
        self.detail_labels["wind"][0].text = t("wind")
        self.detail_labels["pressure"][0].text = t("pressure")
        self.detail_labels["rain"][0].text = t("rain")

        self.hourly_title.text = t("hourly")
        self.daily_title.text = t("daily")

        if hasattr(self, "last_data"):
            self.display_weather(self.last_data)

    def search(self, instance):

        city = self.city_input.text.strip()

        if not city:
            self.status.text = "Enter a city name"
            return

        self.load_weather(city)

    def load_weather(self, city):

        if self.loading:
            return

        self.loading = True
        self.last_city = city

        self.status.text = (
            "در حال دریافت اطلاعات..."
            if self.language == "fa"
            else "Connecting to weather service..."
        )

        threading.Thread(
            target=self.get_data,
            args=(city,),
            daemon=True
        ).start()

    def get_data(self, city):

        try:
            data = self.api.get_weather(city)

            Clock.schedule_once(
                lambda dt: self.on_success(data)
            )

        except Exception as error:

            message = str(error)[:120]

            Clock.schedule_once(
                lambda dt: self.on_error(message)
            )

    def on_success(self, data):

        self.loading = False
        self.last_data = data
        self.display_weather(data)

    def on_error(self, message):

        self.loading = False

        self.status.text = (
            "خطا: " + message
            if self.language == "fa"
            else "Error: " + message
        )

    def display_weather(self, data):

        current = data["current"]

        city = data["city"]
        country = data["country"]

        temp = current["temperature_2m"]
        feels = current["apparent_temperature"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        pressure = current["surface_pressure"]
        rain = current["precipitation"]
        code = current["weather_code"]
        is_day = current["is_day"]

        self.city_label.text = city + ", " + country
        self.temp_label.text = f"{temp}°C"

        self.description_label.text = weather_text(
            code, self.language
        )

        self.feels_label.text = (
            f"{translate(self.language, 'feels_like')}: {feels}°C"
        )

        self.detail_labels["humidity"][1].text = f"{humidity}%"
        self.detail_labels["wind"][1].text = f"{wind} km/h"
        self.detail_labels["pressure"][1].text = f"{pressure} hPa"
        self.detail_labels["rain"][1].text = f"{rain} mm"

        self.animation.set_weather(code, bool(is_day))

        self.update_hourly(data["hourly"])
        self.update_daily(data["daily"])

        self.status.text = (
            "اطلاعات با موفقیت به‌روز شد"
            if self.language == "fa"
            else "Weather updated successfully"
        )

    def update_hourly(self, hourly):

        self.hourly_grid.clear_widgets()

        times = hourly["time"]
        temperatures = hourly["temperature_2m"]
        probabilities = hourly["precipitation_probability"]

        for i in range(min(8, len(times))):

            time = times[i][-5:]

            cell = BoxLayout(
                orientation="vertical",
                spacing=dp(4)
            )

            cell.add_widget(
                self.make_label(time, 13)
            )

            cell.add_widget(
                self.make_label(
                    f"{temperatures[i]}°",
                    19, bold=True
                )
            )

            cell.add_widget(
                self.make_label(
                    f"{probabilities[i]}%",
                    12,
                    color=(0.55, 0.75, 1, 1)
                )
            )

            self.hourly_grid.add_widget(cell)

    def update_daily(self, daily):

        self.daily_grid.clear_widgets()

        dates = daily["time"]
        maximum = daily["temperature_2m_max"]
        minimum = daily["temperature_2m_min"]
        rain = daily["precipitation_probability_max"]

        for i in range(min(7, len(dates))):

            row = BoxLayout(
                size_hint_y=None,
                height=dp(32),
                spacing=dp(5)
            )

            row.add_widget(
                self.make_label(dates[i][5:], 13)
            )

            row.add_widget(
                self.make_label(
                    f"{minimum[i]}° / {maximum[i]}°",
                    14, bold=True
                )
            )

            row.add_widget(
                self.make_label(
                    f"{rain[i]}%",
                    12,
                    color=(0.55, 0.75, 1, 1)
                )
            )

            self.daily_grid.add_widget(row)


WeatherApp().run()
            
