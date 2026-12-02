
import json
import urllib.request
import urllib.parse
import ssl
import certifi


class WeatherAPI:
    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    GEO_URL = "https://geocoding-api.open-meteo.com/v1/search"
    AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"

    def __init__(self):
        self.context = ssl.create_default_context(
            cafile=certifi.where()
        )

    def request(self, url):
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "WeatherPro/1.0"}
        )
        with urllib.request.urlopen(
            req, timeout=25, context=self.context
        ) as response:
            return json.loads(response.read().decode("utf-8"))

    def get_weather(self, city):
        city = urllib.parse.quote(city)

        geo_url = (
            f"{self.GEO_URL}?name={city}"
            "&count=1&language=en&format=json"
        )

        geo = self.request(geo_url)

        if not geo.get("results"):
            raise ValueError("City not found")

        place = geo["results"][0]
        lat = place["latitude"]
        lon = place["longitude"]

        params = {
            "latitude": lat,
            "longitude": lon,
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,is_day,precipitation,"
                "weather_code,wind_speed_10m,"
                "wind_direction_10m,surface_pressure"
            ),
            "hourly": (
                "temperature_2m,precipitation_probability,"
                "precipitation,weather_code,"
                "relative_humidity_2m,wind_speed_10m,"
                "uv_index"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,sunrise,sunset,"
                "precipitation_probability_max,"
                "uv_index_max"
            ),
            "timezone": "auto",
            "forecast_days": 14
        }

        query = urllib.parse.urlencode(params)
        data = self.request(f"{self.BASE_URL}?{query}")

        air_params = {
            "latitude": lat,
            "longitude": lon,
            "current": "european_aqi,pm10,pm2_5"
        }

        air_query = urllib.parse.urlencode(air_params)

        try:
            air = self.request(f"{self.AIR_URL}?{air_query}")
        except Exception:
            air = {}

        return {
            "city": place["name"],
            "country": place.get("country", ""),
            "latitude": lat,
            "longitude": lon,
            "timezone": data.get("timezone", ""),
            "current": data["current"],
            "hourly": data["hourly"],
            "daily": data["daily"],
            "air": air.get("current", {})
                def get_weather_by_coordinates(self, latitude, longitude):
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "apparent_temperature,is_day,precipitation,"
                "weather_code,wind_speed_10m,"
                "wind_direction_10m,surface_pressure"
            ),
            "hourly": (
                "temperature_2m,precipitation_probability,"
                "precipitation,weather_code,"
                "relative_humidity_2m,wind_speed_10m,"
                "uv_index"
            ),
            "daily": (
                "weather_code,temperature_2m_max,"
                "temperature_2m_min,sunrise,sunset,"
                "precipitation_probability_max,"
                "uv_index_max"
            ),
            "timezone": "auto",
            "forecast_days": 14
        }

        query = urllib.parse.urlencode(params)
        data = self.request(f"{self.BASE_URL}?{query}")

        return {
            "city": "My Location",
            "country": "",
            "latitude": latitude,
            "longitude": longitude,
            "timezone": data.get("timezone", ""),
            "current": data["current"],
            "hourly": data["hourly"],
            "daily": data["daily"],
            "air": {}
            def get_weather_by_coordinates(self, latitude, longitude):
        }
        }
        
