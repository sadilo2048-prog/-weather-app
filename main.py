import threading
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout

from cinematic import CinematicBackdrop

from weather_api import WeatherAPI
from animations import WeatherAnimation
from charts import WeatherChart
from plyer import gps

try:
    from android.permissions import request_permissions, Permission
    ANDROID = True
except ImportError:
    ANDROID = False


Window.clearcolor = (0.025, 0.039, 0.075, 1)


# Premium palette
BG = (0.012, 0.022, 0.052, 1)
PANEL = (0.035, 0.055, 0.095, 0.78)
PANEL_LIGHT = (0.075, 0.105, 0.155, 0.72)
BLUE = (0.34, 0.62, 0.92, 1)
CYAN = (0.66, 0.79, 0.92, 1)
WHITE = (0.96, 0.96, 0.93, 1)
MUTED = (0.62, 0.69, 0.78, 1)
GOLD = (0.91, 0.72, 0.43, 1)
GREEN = (0.35, 0.76, 0.65, 1)


def weather_text(code):
    descriptions = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy",
        3: "Overcast", 45: "Fog", 48: "Depositing rime fog",
        51: "Light drizzle", 53: "Drizzle", 55: "Heavy drizzle",
        61: "Light rain", 63: "Rain", 65: "Heavy rain",
        71: "Light snow", 73: "Snow", 75: "Heavy snow",
        80: "Rain showers", 81: "Heavy showers", 82: "Violent showers",
        95: "Thunderstorm", 96: "Thunderstorm with hail",
        99: "Heavy thunderstorm"
    }
    return descriptions.get(code, "Weather conditions")


def weather_symbol(code, is_day=True):
    if code == 0:
        return "☼" if is_day else "◔"
    if code in (1, 2):
        return "◒" if is_day else "☁"
    if code in (3, 45, 48):
        return "☁"
    if code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
        return "≋"
    if code in (71, 73, 75):
        return "✳"
    if code >= 95:
        return "ϟ"
    return "☀"


class PremiumCard(BoxLayout):
    def __init__(self, fill=PANEL, radius=dp(24), accent=None, **kwargs):
        custom_padding = kwargs.pop("padding", [dp(17), dp(15), dp(17), dp(15)])
        custom_spacing = kwargs.pop("spacing", dp(9))
        super().__init__(**kwargs)
        self.orientation = "vertical"
        self.padding = custom_padding
        self.spacing = custom_spacing
        self._fill = fill
        self._radius = radius
        with self.canvas.before:
            Color(0.035, 0.055, 0.095, 0.28)
            self.shadow = RoundedRectangle(pos=(self.x, self.y - dp(3)), size=self.size, radius=[self._radius + dp(2)])
            Color(*self._fill)
            self.bg = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            Color(0.78, 0.86, 0.98, 0.055)
            self.sheen = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            Color(1.0, 0.80, 0.52, 0.28 if accent else 0.13)
            self.accent_line = Line(rounded_rectangle=(self.x + dp(1), self.y + dp(1), self.width - dp(2), self.height - dp(2), self._radius), width=0.8)
            Color(0.88, 0.93, 1.0, 0.12)
            self.top_line = Line(points=[self.x + dp(18), self.top - dp(1), self.right - dp(18), self.top - dp(1)], width=0.7)
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size
        self.shadow.pos = (self.x, self.y - dp(3))
        self.shadow.size = self.size
        self.sheen.pos = self.pos
        self.sheen.size = self.size
        self.accent_line.rounded_rectangle = (self.x + dp(1), self.y + dp(1), self.width - dp(2), self.height - dp(2), self._radius)
        self.top_line.points = [self.x + dp(18), self.top - dp(1), self.right - dp(18), self.top - dp(1)]


class SoftButton(Button):
    def __init__(self, fill=BLUE, text_color=WHITE, radius=dp(14), **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = text_color
        self.bold = True
        self._fill = fill
        self._radius = radius
        with self.canvas.before:
            Color(*self._fill)
            self.shape = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[self._radius])
        self.bind(pos=self._update_shape, size=self._update_shape)

    def _update_shape(self, *args):
        self.shape.pos = self.pos
        self.shape.size = self.size


class WeatherApp(App):
    def build(self):
        self.api = WeatherAPI()
        self.current_data = None
        self.loading = False
        self.title = "Weather Pro"

        root = FloatLayout()
        self.backdrop = CinematicBackdrop(size_hint=(1, 1))
        root.add_widget(self.backdrop)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(2),
                                 size_hint=(1, 1), do_scroll_y=True,
                                 scroll_type=["bars", "content"])
        self.content = BoxLayout(orientation="vertical", spacing=dp(13),
                                 size_hint_y=None, padding=[0, dp(4), 0, dp(18)])
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        root.add_widget(self.scroll)

        self.create_header()
        self.create_search()
        self.create_hero()
        self.create_hourly()
        self.create_details()
        self.create_extra()
        self.create_chart()
        self.create_daily()
        self.create_status()

        for widget in (
            self.header, self.search_card, self.weather_card,
            self.hourly_card, self.details_card, self.extra_card,
            self.chart_card, self.daily_card, self.status_card
        ):
            self.content.add_widget(widget)

        Clock.schedule_once(lambda dt: self.load_weather("Tehran"), 0.8)
        return root

    def make_label(self, text="", size=dp(14), color=WHITE, bold=False,
                   halign="left"):
        label = Label(text=str(text), font_size=size, color=color, bold=bold,
                      halign=halign, valign="middle", markup=True)
        label.bind(size=lambda obj, value: setattr(obj, "text_size", value))
        return label

    def section_title(self, text, subtitle=None):
        box = BoxLayout(orientation="vertical", size_hint_y=None,
                        height=dp(43), spacing=dp(1))
        box.add_widget(self.make_label(text, dp(15), WHITE, True))
        if subtitle:
            box.add_widget(self.make_label(subtitle, dp(11), MUTED))
        return box

    def create_header(self):
        self.header = BoxLayout(size_hint_y=None, height=dp(68), spacing=dp(8), padding=[dp(5), dp(4)])
        brand = BoxLayout(orientation="vertical", spacing=0)
        brand.add_widget(self.make_label("[b]WEATHER[/b] [color=#E8BD7B]PRO[/color]",
                                         dp(22), WHITE))
        brand.add_widget(self.make_label("A MORE BEAUTIFUL WAY TO READ THE SKY",
                                         dp(9), MUTED))
        self.header.add_widget(brand)
        self.header.add_widget(Widget())
        self.header.add_widget(self.make_label("◉", dp(23), CYAN, True,
                                               halign="right"))

    def create_search(self):
        self.search_card = PremiumCard(size_hint_y=None, height=dp(62),
                                       padding=[dp(9), dp(8)])
        row = BoxLayout(spacing=dp(7))
        self.city_input = TextInput(
            hint_text="Search city",
            multiline=False,
            size_hint_x=0.70,
            font_size=dp(15),
            padding=[dp(13), dp(12)],
            background_normal="",
            background_active="",
            background_color=PANEL_LIGHT,
            foreground_color=WHITE,
            hint_text_color=MUTED,
            cursor_color=CYAN
        )
        self.city_input.bind(on_text_validate=self.search)
        search_btn = SoftButton(text="SEARCH", size_hint_x=0.30,
                                fill=(0.12, 0.40, 0.72, 1),
                                font_size=dp(12))
        search_btn.bind(on_press=self.search)
        row.add_widget(self.city_input)
        row.add_widget(search_btn)
        self.search_card.add_widget(row)

    def create_hero(self):
        self.weather_card = PremiumCard(
            size_hint_y=None, height=dp(382), fill=(0.055, 0.082, 0.135, 0.68),
            radius=dp(32), padding=[dp(22), dp(19)], spacing=dp(5),
            accent=(1.0, 0.79, 0.43, 0.24)
        )
        self.weather_card.add_widget(self.make_label("CURRENT CONDITIONS  /  LIVE", dp(9), GOLD, True, halign="center"))
        self.city_label = self.make_label("Your location", dp(20), WHITE, True,
                                          halign="center")
        self.weather_card.add_widget(self.city_label)

        self.animation = WeatherAnimation(size_hint_y=None, height=dp(128))
        self.weather_card.add_widget(self.animation)

        self.temperature_label = self.make_label("--°", dp(72), WHITE, True,
                                                 halign="center")
        self.weather_card.add_widget(self.temperature_label)
        self.description_label = self.make_label("Loading conditions...",
                                                 dp(18), GOLD, True,
                                                 halign="center")
        self.weather_card.add_widget(self.description_label)
        self.feels_label = self.make_label("FEELS LIKE  --°   •   WEATHER PRO", dp(11), MUTED,
                                           halign="center")
        self.weather_card.add_widget(self.feels_label)

        spacer = Widget(size_hint_y=1)
        self.weather_card.add_widget(spacer)
        gps_btn = SoftButton(text="◎  USE MY LOCATION", size_hint_y=None,
                             height=dp(44), fill=(0.42, 0.29, 0.15, 0.96),
                             font_size=dp(12))
        gps_btn.bind(on_press=self.start_gps)
        self.weather_card.add_widget(gps_btn)

    def create_hourly(self):
        self.hourly_card = PremiumCard(size_hint_y=None, height=dp(185))
        self.hourly_card.add_widget(
            self.section_title("THE NEXT HOURS", "A clear view of the next 48 hours")
        )
        self.hourly_grid = BoxLayout(orientation="horizontal",
                                     size_hint_x=None, spacing=dp(9))
        self.hourly_grid.bind(minimum_width=self.hourly_grid.setter("width"))
        self.hourly_scroll = ScrollView(do_scroll_x=True, do_scroll_y=False,
                                        bar_width=dp(2), scroll_type=["bars", "content"])
        self.hourly_scroll.add_widget(self.hourly_grid)
        self.hourly_card.add_widget(self.hourly_scroll)

    def create_details(self):
        self.details_card = PremiumCard(size_hint_y=None, height=dp(164))
        self.details_card.add_widget(self.section_title("ATMOSPHERIC DETAILS", "Live readings for your location"))
        grid = GridLayout(cols=3, spacing=dp(8), size_hint_y=None,
                          height=dp(85))
        self.humidity_label = self.metric("HUMIDITY", "--", "%")
        self.wind_label = self.metric("WIND", "--", "km/h")
        self.pressure_label = self.metric("PRESSURE", "--", "hPa")
        for item in (self.humidity_label, self.wind_label, self.pressure_label):
            grid.add_widget(item[0])
        self.details_card.add_widget(grid)

    def metric(self, title, value, unit=""):
        box = PremiumCard(fill=PANEL_LIGHT, radius=dp(16),
                          padding=[dp(5), dp(8)], spacing=dp(2))
        box.add_widget(self.make_label(title, dp(9), MUTED, True,
                                       halign="center"))
        value_label = self.make_label(f"{value}{unit}", dp(15), WHITE, True,
                                      halign="center")
        box.add_widget(value_label)
        return box, value_label

    def create_extra(self):
        self.extra_card = PremiumCard(size_hint_y=None, height=dp(164))
        self.extra_card.add_widget(self.section_title("AIR QUALITY & SUN"))
        grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None,
                          height=dp(86))
        self.aqi_box, self.aqi_label = self.metric("EUROPEAN AQI", "--")
        self.pm_box, self.pm_label = self.metric("PM2.5", "--", " µg/m³")
        self.uv_box, self.uv_label = self.metric("UV INDEX", "--")
        self.sun_box, self.sun_label = self.metric("SUNRISE / SUNSET", "--")
        for item in (self.aqi_box, self.pm_box, self.uv_box, self.sun_box):
            grid.add_widget(item)
        self.extra_card.add_widget(grid)

    def create_chart(self):
        self.chart_card = PremiumCard(size_hint_y=None, height=dp(230))
        self.chart_card.add_widget(
            self.section_title("TEMPERATURE CURVE", "The next 48 hours at a glance")
        )
        self.chart = WeatherChart(size_hint_y=None, height=dp(165))
        self.chart_card.add_widget(self.chart)

    def create_daily(self):
        self.daily_card = PremiumCard(size_hint_y=None, height=dp(465))
        self.daily_card.add_widget(
            self.section_title("THE 14-DAY OUTLOOK", "Plan ahead with confidence")
        )
        self.daily_grid = GridLayout(cols=1, spacing=dp(4),
                                     size_hint_y=None)
        self.daily_grid.bind(minimum_height=self.daily_grid.setter("height"))
        inner = ScrollView(do_scroll_x=False, bar_width=dp(2))
        inner.add_widget(self.daily_grid)
        self.daily_card.add_widget(inner)

    def create_status(self):
        self.status_card = BoxLayout(size_hint_y=None, height=dp(28),
                                     padding=[dp(5), 0])
        self.status = self.make_label("●  LIVE WEATHER  /  READY", dp(10), MUTED)
        self.status_card.add_widget(self.status)

    def search(self, instance=None):
        city = self.city_input.text.strip()
        if city:
            self.load_weather(city)

    def load_weather(self, city):
        if self.loading:
            return
        self.loading = True
        self.status.text = "●  UPDATING WEATHER..."
        threading.Thread(target=self.get_data, args=(city,), daemon=True).start()

    def get_data(self, city):
        try:
            data = self.api.get_weather(city)
            Clock.schedule_once(lambda dt: self.on_success(data))
        except Exception as error:
            message = str(error)
            Clock.schedule_once(lambda dt: self.on_error(message))

    def fetch_gps_weather(self, latitude, longitude):
        try:
            data = self.api.get_weather_by_coordinates(latitude, longitude)
            Clock.schedule_once(lambda dt: self.on_success(data))
        except Exception as error:
            message = str(error)
            Clock.schedule_once(lambda dt: self.on_error(message))

    def on_success(self, data, *args):
        self.loading = False
        self.current_data = data
        self.display_weather(data)
        self.status.text = "●  LIVE CONDITIONS UPDATED"

    def on_error(self, message, *args):
        self.loading = False
        self.status.text = "●  UPDATE FAILED: " + message[:90]

    def display_weather(self, data):
        current = data.get("current", {})
        city = data.get("city", "Unknown")
        country = data.get("country", "")
        self.city_label.text = f"{city}, {country}" if country else city

        temperature = current.get("temperature_2m", "--")
        self.temperature_label.text = f"{temperature}°"
        code = current.get("weather_code", 0)
        self.description_label.text = weather_text(code)
        feels = current.get("apparent_temperature", "--")
        self.feels_label.text = f"FEELS LIKE  {feels}°"

        is_day = bool(current.get("is_day", 1))
        self.animation.set_weather(code, is_day)
        self.backdrop.set_weather(code, is_day)

        self.humidity_label[1].text = (
            f"{current.get('relative_humidity_2m', '--')}%"
        )
        self.wind_label[1].text = (
            f"{current.get('wind_speed_10m', '--')} km/h"
        )
        self.pressure_label[1].text = (
            f"{current.get('surface_pressure', '--')} hPa"
        )

        self.update_extra(data)
        self.update_hourly(data)
        self.update_chart(data)
        self.update_daily(data)

    def update_extra(self, data):
        air = data.get("air", {})
        self.aqi_label.text = str(air.get("european_aqi", "--"))
        self.pm_label.text = f"{air.get('pm2_5', '--')} µg/m³"

        daily = data.get("daily", {})
        uv_values = daily.get("uv_index_max", [])
        self.uv_label.text = str(uv_values[0]) if uv_values else "--"

        sunrise_values = daily.get("sunrise", [])
        sunset_values = daily.get("sunset", [])
        sunrise = sunrise_values[0][-5:] if sunrise_values and isinstance(
            sunrise_values[0], str) else "--"
        sunset = sunset_values[0][-5:] if sunset_values and isinstance(
            sunset_values[0], str) else "--"
        self.sun_label.text = f"{sunrise} / {sunset}"

    def update_hourly(self, data):
        self.hourly_grid.clear_widgets()
        hourly = data.get("hourly", {})
        times = hourly.get("time", [])
        temps = hourly.get("temperature_2m", [])
        rain = hourly.get("precipitation_probability", [])
        codes = hourly.get("weather_code", [])

        # Display the next 48 hours starting from the current local hour.
        start_index = 0
        current_time = data.get("current", {}).get("time")
        if current_time and times:
            try:
                current_hour = datetime.fromisoformat(current_time).replace(
                    minute=0, second=0, microsecond=0)
                for index, value in enumerate(times):
                    if datetime.fromisoformat(value) >= current_hour:
                        start_index = index
                        break
            except Exception:
                start_index = 0

        for i in range(start_index, min(start_index + 48, len(times))):
            item = BoxLayout(orientation="vertical", size_hint=(None, 1),
                             width=dp(66), spacing=dp(7),
                             padding=[dp(3), dp(6)])
            time_text = times[i][-5:]
            temp = temps[i] if i < len(temps) else "--"
            chance = rain[i] if i < len(rain) else "--"
            code = codes[i] if i < len(codes) else 0
            item.add_widget(self.make_label(time_text, dp(10), MUTED,
                                            halign="center"))
            item.add_widget(self.make_label(weather_symbol(code), dp(21),
                                            WHITE, halign="center"))
            item.add_widget(self.make_label(f"{temp}°", dp(14), WHITE, True,
                                            halign="center"))
            item.add_widget(self.make_label(f"{chance}%", dp(10), CYAN,
                                            halign="center"))
            self.hourly_grid.add_widget(item)

    def update_chart(self, data):
        hourly = data.get("hourly", {})
        temperatures = hourly.get("temperature_2m", [])
        self.chart.set_data(temperatures[:48])

    def update_daily(self, data):
        self.daily_grid.clear_widgets()
        daily = data.get("daily", {})
        dates = daily.get("time", [])
        maximum = daily.get("temperature_2m_max", [])
        minimum = daily.get("temperature_2m_min", [])
        codes = daily.get("weather_code", [])
        rain = daily.get("precipitation_probability_max", [])

        for i in range(min(14, len(dates))):
            high = maximum[i] if i < len(maximum) else "--"
            low = minimum[i] if i < len(minimum) else "--"
            code = codes[i] if i < len(codes) else 0
            chance = rain[i] if i < len(rain) else "--"
            try:
                date_obj = datetime.fromisoformat(dates[i])
                day_name = "Today" if i == 0 else date_obj.strftime("%a, %b %d")
            except Exception:
                day_name = dates[i]

            row = BoxLayout(size_hint_y=None, height=dp(43), spacing=dp(7))
            row.add_widget(self.make_label(day_name, dp(12), WHITE, True))
            row.add_widget(self.make_label(weather_symbol(code), dp(18),
                                           WHITE, halign="center"))
            row.add_widget(self.make_label(f"{high}° / {low}°", dp(12),
                                           WHITE, True, halign="right"))
            row.add_widget(self.make_label(f"{chance}%", dp(10), CYAN,
                                           halign="right"))
            self.daily_grid.add_widget(row)

    def start_gps(self, *args):
        self.status.text = "●  GETTING YOUR LOCATION..."
        try:
            if ANDROID:
                request_permissions(
                    [Permission.ACCESS_FINE_LOCATION,
                     Permission.ACCESS_COARSE_LOCATION],
                    self._gps_permission_result
                )
            else:
                self._start_gps_service()
        except Exception as error:
            self.status.text = "●  LOCATION ERROR: " + str(error)[:65]

    def _gps_permission_result(self, permissions, grants):
        if any(grants):
            Clock.schedule_once(lambda dt: self._start_gps_service(), 0)
        else:
            Clock.schedule_once(
                lambda dt: setattr(self.status, "text",
                                   "●  LOCATION PERMISSION DENIED"), 0
            )

    def _start_gps_service(self):
        try:
            gps.configure(on_location=self._on_gps_location,
                          on_status=self._on_gps_status)
            gps.start(minTime=1000, minDistance=0)
        except Exception as error:
            self.status.text = "●  GPS ERROR: " + str(error)[:65]

    def _on_gps_location(self, **kwargs):
        try:
            latitude = float(kwargs.get("lat"))
            longitude = float(kwargs.get("lon"))
            Clock.schedule_once(
                lambda dt: self.fetch_gps_weather(latitude, longitude), 0
            )
        except (TypeError, ValueError):
            Clock.schedule_once(
                lambda dt: setattr(self.status, "text",
                                   "●  INVALID GPS LOCATION"), 0
            )

    def _on_gps_status(self, stype, status):
        pass


if __name__ == "__main__":
    WeatherApp().run()
