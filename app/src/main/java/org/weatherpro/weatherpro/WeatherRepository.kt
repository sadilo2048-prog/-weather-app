package org.weatherpro.weatherpro

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder

data class Hour(val time: String, val temp: Int, val code: Int)
data class Conditions(
    val city: String, val country: String, val temp: Int, val feels: Int,
    val code: Int, val isDay: Boolean, val humidity: Int, val wind: Int,
    val pressure: Int, val hours: List<Hour>, val high: Int, val low: Int
)

object WeatherRepository {
    private fun get(url: String): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 12000; c.readTimeout = 12000
        return try { JSONObject(c.inputStream.bufferedReader().use { it.readText() }) }
        finally { c.disconnect() }
    }
    suspend fun load(city: String): Conditions = withContext(Dispatchers.IO) {
        val q = URLEncoder.encode(city.trim(), "UTF-8")
        val geo = get("https://geocoding-api.open-meteo.com/v1/search?name=$q&count=1&language=en&format=json")
        val place = geo.optJSONArray("results")?.optJSONObject(0) ?: error("Location not found")
        val lat = place.getDouble("latitude"); val lon = place.getDouble("longitude")
        val url = "https://api.open-meteo.com/v1/forecast?latitude=$lat&longitude=$lon" +
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,is_day,weather_code,wind_speed_10m,surface_pressure" +
            "&hourly=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min&forecast_days=7&timezone=auto"
        val data = get(url); val current = data.getJSONObject("current")
        val hourly = data.getJSONObject("hourly"); val times = hourly.getJSONArray("time")
        val temps = hourly.getJSONArray("temperature_2m"); val codes = hourly.getJSONArray("weather_code")
        val now = current.getString("time").take(13)
        var start = 0
        for (i in 0 until times.length()) if (times.getString(i).startsWith(now)) { start = i; break }
        val hours = (start until minOf(start + 12, times.length())).map { i ->
            Hour(times.getString(i).substringAfter("T"), temps.getDouble(i).toInt(), codes.getInt(i))
        }
        val daily = data.getJSONObject("daily")
        Conditions(place.getString("name"), place.optString("country"), current.getDouble("temperature_2m").toInt(),
            current.getDouble("apparent_temperature").toInt(), current.getInt("weather_code"),
            current.getInt("is_day") == 1, current.getInt("relative_humidity_2m"),
            current.getDouble("wind_speed_10m").toInt(), current.getDouble("surface_pressure").toInt(),
            hours, daily.getJSONArray("temperature_2m_max").getDouble(0).toInt(),
            daily.getJSONArray("temperature_2m_min").getDouble(0).toInt())
    }
}
