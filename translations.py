
TRANSLATIONS = {

    "fa": {
        "title": "هواشناسی حرفه‌ای",
        "search": "جستجوی شهر",
        "search_hint": "نام شهر را وارد کنید...",
        "temperature": "دمای فعلی",
        "feels_like": "دمای احساسی",
        "humidity": "رطوبت",
        "wind": "سرعت باد",
        "pressure": "فشار هوا",
        "visibility": "میزان دید",
        "uv": "شاخص فرابنفش",
        "sunrise": "طلوع خورشید",
        "sunset": "غروب خورشید",
        "hourly": "پیش‌بینی ساعتی",
        "daily": "پیش‌بینی ۱۴ روزه",
        "rain": "احتمال بارش",
        "refresh": "به‌روزرسانی",
        "loading": "در حال دریافت اطلاعات...",
        "success": "اطلاعات به‌روز شد",
        "error": "خطا در دریافت اطلاعات",
        "home": "خانه",
        "map": "نقشه",
        "cities": "شهرها",
        "settings": "تنظیمات",
        "sunny": "آفتابی",
        "cloudy": "ابری",
        "partly": "نیمه ابری",
        "rainy": "بارانی",
        "snowy": "برفی",
        "foggy": "مه‌آلود",
        "storm": "طوفانی",
        "night": "شب"
    },

    "en": {
        "title": "Weather Pro",
        "search": "Search City",
        "search_hint": "Enter city name...",
        "temperature": "Current Temperature",
        "feels_like": "Feels Like",
        "humidity": "Humidity",
        "wind": "Wind Speed",
        "pressure": "Pressure",
        "visibility": "Visibility",
        "uv": "UV Index",
        "sunrise": "Sunrise",
        "sunset": "Sunset",
        "hourly": "Hourly Forecast",
        "daily": "14-Day Forecast",
        "rain": "Rain Probability",
        "refresh": "Refresh",
        "loading": "Loading weather...",
        "success": "Weather updated",
        "error": "Weather error",
        "home": "Home",
        "map": "Map",
        "cities": "Cities",
        "settings": "Settings",
        "sunny": "Sunny",
        "cloudy": "Cloudy",
        "partly": "Partly Cloudy",
        "rainy": "Rainy",
        "snowy": "Snowy",
        "foggy": "Foggy",
        "storm": "Stormy",
        "night": "Night"
    }
}


def translate(language, key):
    language_data = TRANSLATIONS.get(
        language,
        TRANSLATIONS["en"]
    )

    return language_data.get(
        key,
        key
    )
  
