package org.weatherpro.weatherpro

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.ui.graphics.Color

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.statusBarColor = android.graphics.Color.rgb(7, 13, 27)
        window.navigationBarColor = android.graphics.Color.rgb(7, 13, 27)
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                background = Color(0xFF070D1B),
                surface = Color(0xFF111C30),
                primary = Color(0xFFE7BD78),
                onBackground = Color(0xFFF4F2ED),
                onSurface = Color(0xFFF4F2ED)
            )) { WeatherScreen() }
        }
    }
}
