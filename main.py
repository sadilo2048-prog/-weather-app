
import threading

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView

from weather_api import WeatherAPI
from animations import WeatherAnimation
from charts import WeatherChart

from plyer import gps


try:
    from android.permissions import request_permissions, Permission
    ANDROID = True
except ImportError:
    ANDROID = False


Window.clearcolor = (0.035, 0.055, 0.10, 1)


def weather_text(code):
    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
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
        81: "Heavy showers",
        82: "Violent showers",
        95: "Thunderstorm",
        96: "Thunderstorm with hail",
        99: "Heavy thunderstorm"
    }
    return descriptions.get(code, "Unknown weather")


def safe_value(data, key, index=None, default="--"):
    try:
        value = data[key]
        if index is not None:
            value = value[index]
        if value is None:
            return default
        return value
    except (KeyError, IndexError, TypeError):
        return default


class Card(BoxLayout):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "vertical"
        self.padding = dp(14)
        self.spacing = dp(8)

        with self.canvas.before:
            Color(0.075, 0.11, 0.18, 1)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(18)]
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
        self.current_data = None
        self.loading = False

        self.title = "Weather Pro"

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(12)
        )

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        self.content = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None
        )
        self.content.bind(
            minimum_height=self.content.setter("height")
        )

        scroll.add_widget(self.content)
        root.add_widget(scroll)

        self.create_header()
        self.create_search()
        self.create_weather_card()
        self.create_details()
        self.create_extra()
        self.create_hourly()
        self.create_chart()
        self.create_daily()
        self.create_status()

        self.content.add_widget(self.header)
        self.content.add_widget(self.search_card)
        self.content.add_widget(self.weather_card)
        self.content.add_widget(self.details_card)
        self.content.add_widget(self.extra_card)
        self.content.add_widget(self.hourly_card)
        self.content.add_widget(self.chart_card)
        self.content.add_widget(self.daily_card)
        self.content.add_widget(self.status_card)

        Clock.schedule_once(
            lambda dt: self.load_weather("Tehran"),
            1
        )

        return root

    def make_label(
        self,
        text="",
        size=dp(15),
        color=(1, 1, 1, 1),
        bold=False
    ):
        return Label(
            text=str(text),
            font_size=size,
            color=color,
            bold=bold,
            halign="center",
            valign="middle"
        )

    def create_header(self):

        self.header = BoxLayout(
            size_hint_y=None,
            height=dp(55)
        )

        title = self.make_label(
            "WEATHER PRO",
            dp(23),
            (0.35, 0.78, 1, 1),
            True
        )

        self.header.add_widget(title)

    def create_search(self):

        self.search_card = Card(
            size_hint_y=None,
            height=dp(125)
        )

        row = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(6)
        )

        self.city_input = TextInput(
            hint_text="Enter city name",
            multiline=False,
            size_hint_x=0.65,
            background_color=(0.12, 0.17, 0.25, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.65, 0.7, 0.8, 1),
            cursor_color=(1, 1, 1, 1)
        )

        search_btn = Button(
            text="Search",
            size_hint_x=0.35,
            background_normal="",
            background_color=(0.12, 0.43, 0.72, 1)
        )
        search_btn.bind(on_press=self.search)

        row.add_widget(self.city_input)
        row.add_widget(search_btn)

        gps_btn = Button(
            text="Use My Location (GPS)",
            size_hint_y=None,
            height=dp(42),
            background_normal="",
            background_color=(0.12, 0.52, 0.42, 1)
        )
        gps_btn.bind(on_press=self.start_gps)

        self.search_card.add_widget(row)
        self.search_card.add_widget(gps_btn)

    def create_weather_card(self):

        self.weather_card = Card(
            size_hint_y=None,
            height=dp(235)
        )

        self.city_label = self.make_label(
            "Tehran",
            dp(22),
            (1, 1, 1, 1),
            True
        )

        self.animation = WeatherAnimation(
            size_hint_y=None,
            height=dp(85)
        )

        self.temperature_label = self.make_label(
            "--°",
            dp(48),
            (1, 1, 1, 1),
            True
        )

        self.description_label = self.make_label(
            "Loading weather...",
            dp(17),
            (0.7, 0.82, 0.95, 1)
        )

        self.feels_label = self.make_label(
            "Feels like: --°",
            dp(14)
        )

        self.weather_card.add_widget(self.city_label)
        self.weather_card.add_widget(self.animation)
        self.weather_card.add_widget(self.temperature_label)
        self.weather_card.add_widget(self.description_label)
        self.weather_card.add_widget(self.feels_label)

    def create_details(self):

        self.details_card = Card(
            size_hint_y=None,
            height=dp(125)
        )

        title = self.make_label(
            "CURRENT CONDITIONS",
            dp(16),
            (0.35, 0.78, 1, 1),
            True
        )

        grid = GridLayout(
            cols=3,
            spacing=dp(5)
        )

        self.humidity_label = self.make_label("Humidity\n--")
        self.wind_label = self.make_label("Wind\n--")
        self.pressure_label = self.make_label("Pressure\n--")

        grid.add_widget(self.humidity_label)
        grid.add_widget(self.wind_label)
        grid.add_widget(self.pressure_label)

        self.details_card.add_widget(title)
        self.details_card.add_widget(grid)

    def create_extra(self):

        self.extra_card = Card(
            size_hint_y=None,
            height=dp(130)
        )

        title = self.make_label(
            "AIR QUALITY & SUN",
            dp(16),
            (0.35, 0.78, 1, 1),
            True
        )

        self.aqi_label = self.make_label("AQI: --")
        self.pm_label = self.make_label("PM2.5: --")
        self.uv_label = self.make_label("UV Index: --")
        self.sun_label = self.make_label("Sunrise: --   Sunset: --")

        self.extra_card.add_widget(title)
        self.extra_card.add_widget(self.aqi_label)
        self.extra_card.add_widget(self.pm_label)
        self.extra_card.add_widget(self.uv_label)
        self.extra_card.add_widget(self.sun_label)

    def create_hourly(self):

        self.hourly_card = Card(
            size_hint_y=None,
            height=dp(210)
        )

        title = self.make_label(
            "48-HOUR FORECAST",
            dp(16),
            (0.35, 0.78, 1, 1),
            True
        )

        self.hourly_grid = GridLayout(
            cols=4,
            spacing=dp(8),
            size_hint_y=None
        )
        self.hourly_grid.bind(
            minimum_height=self.hourly_grid.setter("height")
        )

        self.hourly_card.add_widget(title)

        inner_scroll = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True
        )
        inner_scroll.add_widget(self.hourly_grid)

        self.hourly_card.add_widget(inner_scroll)

    def create_chart(self):

        self.chart_card = Card(
            size_hint_y=None,
            height=dp(220)
        )

        title = self.make_label(
            "TEMPERATURE CHART",
            dp(16),
            (0.35, 0.78, 1, 1),
            True
        )

        self.chart = WeatherChart(
            size_hint_y=None,
            height=dp(165)
        )

        self.chart_card.add_widget(title)
        self.chart_card.add_widget(self.chart)

    def create_daily(self):

        self.daily_card = Card(
            size_hint_y=None,
            height=dp(440)
        )

        title = self.make_label(
            "14-DAY FORECAST",
            dp(16),
            (0.35, 0.78, 1, 1),
            True
        )

        self.daily_grid = GridLayout(
            cols=1,
            spacing=dp(5),
            size_hint_y=None
        )

        self.daily_grid.bind(
            minimum_height=self.daily_grid.setter("height")
        )

        self.daily_card.add_widget(title)

        inner_scroll = ScrollView(
            do_scroll_x=False
        )
        inner_scroll.add_widget(self.daily_grid)

        self.daily_card.add_widget(inner_scroll)

    def create_status(self):

        self.status_card = Card(
            size_hint_y=None,
            height=dp(55)
        )

        self.status = self.make_label(
            "Ready",
            dp(13),
            (0.65, 0.8, 0.9, 1)
        )

        self.status_card.add_widget(self.status)

    def search(self, instance):

        city = self.city_input.text.strip()

        if city:
            self.load_weather(city)

    def load_weather(self, city):

        if self.loading:
            return

        self.loading = True
        self.status.text = "Loading weather..."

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

            message = str(error)

            Clock.schedule_once(
                lambda dt: self.on_error(message)
            )

    def fetch_gps_weather(self, latitude, longitude):

        try:
            data = self.api.get_weather_by_coordinates(
                latitude,
                longitude
            )

            Clock.schedule_once(
                lambda dt: self.on_success(data)
            )

        except Exception as error:

            message = str(error)

            Clock.schedule_once(
                lambda dt: self.on_error(message)
            )

    def on_success(self, data, *args):

        self.loading = False
        self.current_data = data

        self.display_weather(data)

        self.status.text = "Weather updated successfully"

    def on_error(self, message, *args):

        self.loading = False
        self.status.text = "Error: " + message

    def display_weather(self, data):

        current = data["current"]

        self.city_label.text = (
            data.get("city", "Unknown") +
            ", " +
            data.get("country", "")
        )

        temperature = current.get("temperature_2m", "--")

        self.temperature_label.text = f"{temperature}°"

        code = current.get("weather_code", 0)

        self.description_label.text = weather_text(code)

        feels = current.get("apparent_temperature", "--")

        self.feels_label.text = f"Feels like: {feels}°"

        is_day = current.get("is_day", 1)

        self.animation.set_weather(code, bool(is_day))

        self.humidity_label.text = (
            "Humidity\n" +
            str(current.get("relative_humidity_2m", "--")) +
            "%"
        )

        self.wind_label.text = (
            "Wind\n" +
            str(current.get("wind_speed_10m", "--")) +
            " km/h"
        )

        self.pressure_label.text = (
            "Pressure\n" +
            str(current.get("surface_pressure", "--")) +
            " hPa"
        )

        self.update_extra(data)
        self.update_hourly(data)
        self.update_chart(data)
        self.update_daily(data)

    def update_extra(self, data):

        air = data.get("air", {})

        aqi = air.get("european_aqi", "--")
        pm = air.get("pm2_5", "--")

        self.aqi_label.text = f"European AQI: {aqi}"
        self.pm_label.text = f"PM2.5: {pm} µg/m³"

        uv = safe_value(
            data["daily"],
            "uv_index_max",
            0
        )

        self.uv_label.text = f"UV Index: {uv}"

        sunrise = safe_value(
            data["daily"],
            "sunrise",
            0
        )

        sunset = safe_value(
            data["daily"],
            "sunset",
            0
        )

        if isinstance(sunrise, str):
            sunrise = sunrise[-5:]

        if isinstance(sunset, str):
            sunset = sunset[-5:]

        self.sun_label.text = (
            f"Sunrise: {sunrise}   Sunset: {sunset}"
        )

    def update_hourly(self, data):

        self.hourly_grid.clear_widgets()

        hourly = data["hourly"]

        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        rain = hourly.get("precipitation_probability", [])

        for i in range(min(48, len(times))):

            time_text = times[i][-5:]

            temp = temps[i] if i < len(temps) else "--"
            chance = rain[i] if i < len(rain) else "--"

            item = Card(
                size_hint_y=None,
                height=dp(95),
                padding=dp(5)
            )

            item.add_widget(
                self.make_label(time_text, dp(12))
            )

            item.add_widget(
                self.make_label(f"{temp}°", dp(17), (0.4, 0.8, 1, 1), True)
            )

            item.add_widget(
                self.make_label(f"Rain {chance}%", dp(11))
            )

            self.hourly_grid.add_widget(item)

    def update_chart(self, data):

        temperatures = data["hourly"].get(
            "temperature_2m",
            []
        )

        values = temperatures[:48]

        self.chart.set_data(values)

    def update_daily(self, data):

        self.daily_grid.clear_widgets()

        daily = data["daily"]

        dates = daily.get("time", [])
        maximum = daily.get("temperature_2m_max", [])
        minimum = daily.get("temperature_2m_min", [])
        codes = daily.get("weather_code", [])
        rain = daily.get("precipitation_probability_max", [])

        for i in range(min(14, len(dates))):

            date = dates[i]

            high = maximum[i] if i < len(maximum) else "--"
            low = minimum[i] if i < len(minimum) else "--"
            code = codes[i] if i < len(codes) else 0
            chance = rain[i] if i < len(rain) else "--"

            row = BoxLayout(
                size_hint_y=None,
                height=dp(42),
                spacing=dp(5)
            )

            row.add_widget(
                self.make_label(date, dp(12))
            )

            row.add_widget(
                self.make_label(weather_text(code), dp(11))
            )

            row.add_widget(
                self.make_label(f"{high}° / {low}°", dp(12))
            )

            row.add_widget(
                self.make_label(f"Rain {chance}%", dp(11))
            )

            self.daily_grid.add_widget(row)

    # GPS FUNCTIONS

    def start_gps(self, instance=None):

        self.status.text = "Requesting GPS permission..."

        if ANDROID:

            request_permissions(
                [
                    Permission.ACCESS_FINE_LOCATION,
                    Permission.ACCESS_COARSE_LOCATION
                ],
                self.gps_permission_result
            )

        else:
            self.activate_gps()

    def gps_permission_result(self, permissions, grants):

        if all(grants):
            Clock.schedule_once(
                lambda dt: self.activate_gps()
            )
        else:
            Clock.schedule_once(
                lambda dt: self.show_gps_error()
            )

    def show_gps_error(self):

        self.status.text = "GPS permission denied"

    def activate_gps(self):

        try:

            gps.configure(
                on_location=self.on_gps_location,
                on_status=self.on_gps_status
            )

            gps.start(
                minTime=1000,
                minDistance=10
            )

            self.status.text = "Searching for your location..."

        except NotImplementedError:

            self.status.text = "GPS is not available"

        except Exception as error:

            self.status.text = "GPS error: " + str(error)
    def on_gps_location(self, **kwargs):

        latitude = kwargs.get("lat")
        longitude = kwargs.get("lon")

        if latitude is None or longitude is None:
            return

        try:
            gps.stop()
        except Exception:
            pass

        Clock.schedule_once(
            lambda dt: self.get_gps_weather(
                latitude,
                longitude
            )
        )
            )
        )

    def on_gps_status(self, stype, status):

        pass

    def get_gps_weather(self, latitude, longitude):

        if self.loading:
            return

        self.loading = True
        self.status.text = "Getting local weather..."

        threading.Thread(
            target=self.fetch_gps_weather,
            args=(latitude, longitude),
            daemon=True
        ).start()

    def on_stop(self):

        try:
            gps.stop()
        except Exception:
            pass


if __name__ == "__main__":
    WeatherApp().run()
        
