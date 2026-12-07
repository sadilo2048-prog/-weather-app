package org.weatherpro.weatherpro

import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.MyLocation
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.launch
import kotlin.math.sin

private val Gold = Color(0xFFE8BD7B)
private val Ivory = Color(0xFFF5F2EA)
private val Muted = Color(0xFF9EACC1)
private fun symbol(code: Int): String = when(code) {
    0 -> "☀"; 1,2 -> "🌤"; 3,45,48 -> "☁"; in 51..67, in 80..82 -> "🌧"
    in 71..77, in 85..86 -> "❄"; else -> "⛈"
}
private fun description(code: Int) = when(code) {
    0 -> "Clear sky"; 1 -> "Mainly clear"; 2 -> "Partly cloudy"; 3 -> "Overcast"
    45,48 -> "Fog"; in 51..67 -> "Rain"; in 71..77, in 85..86 -> "Snow"
    in 80..82 -> "Rain showers"; else -> "Thunderstorm"
}

@Composable
fun WeatherScreen() {
    var city by remember { mutableStateOf("Tehran") }
    var query by remember { mutableStateOf("Tehran") }
    var weather by remember { mutableStateOf<Conditions?>(null) }
    var error by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    fun refresh() {
        scope.launch {
            loading = true; error = ""
            try { weather = WeatherRepository.load(query.ifBlank { city }); city = query.ifBlank { city } }
            catch (e: Exception) { error = e.message ?: "Unable to load weather" }
            finally { loading = false }
        }
    }
    LaunchedEffect(Unit) { refresh() }
    val w = weather
    val topTarget = when {
        w == null -> Color(0xFF101D36)
        w.code >= 95 -> Color(0xFF111827)
        w.code in 51..82 -> Color(0xFF132B42)
        w.code in 3..48 -> Color(0xFF29354B)
        w.isDay -> Color(0xFF263B59)
        else -> Color(0xFF080F24)
    }
    val top by animateColorAsState(topTarget, tween(1400, easing = FastOutSlowInEasing), label = "sky")
    val bottom by animateColorAsState(Color(0xFF080D1A), tween(1600), label = "ground")
    Box(Modifier.fillMaxSize().background(Brush.verticalGradient(listOf(top, bottom)))) {
        SkyCanvas(w?.code ?: 0, w?.isDay ?: true)
        Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp)) {
            Row(Modifier.fillMaxWidth().padding(top=14.dp,bottom=20.dp), verticalAlignment=Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text("WEATHER  PRO", color=Ivory, fontSize=19.sp, fontWeight=FontWeight.Bold, letterSpacing=2.sp)
                    Text("THE SKY, REFINED.", color=Gold, fontSize=9.sp, letterSpacing=2.4.sp)
                }
                IconButton(onClick={ refresh() }) { Icon(Icons.Default.Refresh, null, tint=Gold) }
            }
            Row(Modifier.fillMaxWidth().clip(CircleShape).background(Color.White.copy(.075f)).border(1.dp,Color.White.copy(.16f),CircleShape).padding(horizontal=16.dp,vertical=13.dp), verticalAlignment=Alignment.CenterVertically) {
                Icon(Icons.Default.Search,null,tint=Muted)
                Spacer(Modifier.width(10.dp))
                BasicTextField(value=query,onValueChange={query=it},singleLine=true,textStyle=androidx.compose.ui.text.TextStyle(color=Ivory,fontSize=14.sp),modifier=Modifier.weight(1f),decorationBox={ inner -> Box { if(query.isEmpty()) Text("Search city...",color=Muted); inner() } })
                IconButton(onClick={refresh()},modifier=Modifier.size(34.dp)) { Icon(Icons.Default.MyLocation,null,tint=Gold) }
            }
            Spacer(Modifier.height(20.dp))
            GlassPanel(Modifier.fillMaxWidth().height(360.dp), stronger=true) {
                Column(Modifier.fillMaxSize().padding(22.dp),horizontalAlignment=Alignment.CenterHorizontally) {
                    Text(if(w==null) city.uppercase() else (w.city+", "+w.country).uppercase(),color=Ivory.copy(.92f),fontSize=12.sp,letterSpacing=2.sp,fontWeight=FontWeight.SemiBold)
                    Spacer(Modifier.height(16.dp))
                    Text(if(w==null) "◌" else symbol(w.code),fontSize=74.sp)
                    Text(if(w==null) "--°" else "${w.temp}°",color=Ivory,fontSize=82.sp,fontWeight=FontWeight.Light,letterSpacing=(-4).sp)
                    Text(if(w==null) "CURRENT CONDITIONS" else description(w.code).uppercase(),color=Gold,fontSize=13.sp,fontWeight=FontWeight.SemiBold,letterSpacing=2.sp)
                    Spacer(Modifier.height(9.dp))
                    Text(if(w==null) " " else "Feels like ${w.feels}°    ·    H ${w.high}°  L ${w.low}°",color=Muted,fontSize=13.sp)
                    Spacer(Modifier.weight(1f))
                    Row(verticalAlignment=Alignment.CenterVertically) {
                        Box(Modifier.width(28.dp).height(1.dp).background(Gold.copy(.6f)))
                        Text(if(loading) "  UPDATING WEATHER  " else "  LIVE WEATHER  ",color=Gold.copy(.9f),fontSize=9.sp,letterSpacing=2.sp)
                        Box(Modifier.width(28.dp).height(1.dp).background(Gold.copy(.6f)))
                    }
                }
            }
            if(error.isNotBlank()) Text(error,color=Color(0xFFFF9A9A),modifier=Modifier.padding(8.dp))
            Spacer(Modifier.height(22.dp))
            SectionTitle("THE NEXT HOURS","12-hour outlook")
            Spacer(Modifier.height(12.dp))
            Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                (w?.hours ?: emptyList()).forEachIndexed { i,h ->
                    GlassPanel(Modifier.width(76.dp).height(122.dp)) {
                        Column(Modifier.fillMaxSize().padding(vertical=13.dp),horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(8.dp)) {
                            Text(if(i==0) "NOW" else h.time,color=Muted,fontSize=10.sp)
                            Text(symbol(h.code),fontSize=22.sp)
                            Text("${h.temp}°",color=Ivory,fontSize=17.sp,fontWeight=FontWeight.SemiBold)
                        }
                    }
                }
            }
            Spacer(Modifier.height(22.dp))
            SectionTitle("ATMOSPHERIC DETAILS","A closer look at your local conditions")
            Spacer(Modifier.height(12.dp))
            Column(verticalArrangement=Arrangement.spacedBy(10.dp)) {
                Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                    MetricCard("HUMIDITY",w?.let{"${it.humidity}%"} ?: "--","Relative humidity",Modifier.weight(1f))
                    MetricCard("WIND",w?.let{"${it.wind} km/h"} ?: "--","Surface wind",Modifier.weight(1f))
                }
                Row(horizontalArrangement=Arrangement.spacedBy(10.dp)) {
                    MetricCard("PRESSURE",w?.let{"${it.pressure} hPa"} ?: "--","Atmospheric pressure",Modifier.weight(1f))
                    MetricCard("FEELS LIKE",w?.let{"${it.feels}°"} ?: "--","Perceived temperature",Modifier.weight(1f))
                }
            }
            Spacer(Modifier.height(28.dp))
            Text("WEATHER PRO  /  DESIGNED TO FEEL THE SKY",color=Muted.copy(.7f),fontSize=9.sp,letterSpacing=1.5.sp,modifier=Modifier.align(Alignment.CenterHorizontally).padding(bottom=24.dp))
        }
    }
}

@Composable
private fun SectionTitle(title:String,subtitle:String) {
    Column {
        Text(title,color=Ivory,fontSize=14.sp,fontWeight=FontWeight.SemiBold,letterSpacing=1.5.sp)
        Spacer(Modifier.height(4.dp)); Text(subtitle,color=Muted,fontSize=11.sp)
    }
}
@Composable
private fun MetricCard(title:String,value:String,caption:String,modifier:Modifier=Modifier) {
    GlassPanel(modifier.height(112.dp)) {
        Column(Modifier.fillMaxSize().padding(15.dp),verticalArrangement=Arrangement.SpaceBetween) {
            Text(title,color=Gold,fontSize=9.sp,letterSpacing=1.4.sp)
            Text(value,color=Ivory,fontSize=20.sp,fontWeight=FontWeight.SemiBold)
            Text(caption,color=Muted,fontSize=10.sp)
        }
    }
}
@Composable
private fun GlassPanel(modifier:Modifier,stronger:Boolean=false,content:@Composable ColumnScope.()->Unit) {
    Column(modifier.clip(RoundedCornerShape(26.dp))
        .background(Brush.linearGradient(listOf(Color.White.copy(if(stronger).15f else .105f),Color(0xFF17243A).copy(.28f),Color.White.copy(.035f))))
        .border(1.dp,Brush.linearGradient(listOf(Color.White.copy(.28f),Gold.copy(.22f),Color.White.copy(.06f))),RoundedCornerShape(26.dp)),
        content=content)
}
@Composable
private fun SkyCanvas(code:Int,isDay:Boolean) {
    val transition= rememberInfiniteTransition(label="ambient")
    val drift by transition.animateFloat(0f,1f,infiniteRepeatable(tween(11000),RepeatMode.Reverse),label="drift")
    Canvas(Modifier.fillMaxSize()) {
        val glow=if(isDay) Color(0xFFFFC77D) else Color(0xFF7DA7E8)
        drawCircle(glow.copy(alpha=.11f),size.width*.48f,Offset(size.width*(.78f-.08f*drift),size.height*.18f))
        drawCircle(Color(0xFF5C7FB7).copy(alpha=.09f),size.width*.42f,Offset(size.width*.05f,size.height*.52f))
        if(code in 51..82 || code>=95) {
            repeat(72) { i ->
                val x=(i*83f+drift*190f)%size.width
                val y=(i*137f+drift*size.height*1.6f)%size.height
                drawLine(Color(0xFFB7D4F5).copy(alpha=.22f),Offset(x,y),Offset(x-5f,y+22f),1.2f)
            }
        } else if(code in 71..77 || code in 85..86) {
            repeat(55) { i ->
                val x=(i*97f+sin(drift*6+i)*16f)%size.width
                val y=(i*151f+drift*size.height)%size.height
                drawCircle(Color.White.copy(alpha=.48f),2.2f,Offset(x,y))
            }
        } else {
            repeat(48) { i ->
                val x=(i*97f+drift*25f)%size.width
                val y=(i*151f+sin(drift*5+i)*12f)%size.height
                drawCircle(Color.White.copy(alpha=.20f),1.3f,Offset(x,y))
            }
        }
        if(code>=95) {
            val p=Path().apply { moveTo(size.width*.72f,size.height*.14f); lineTo(size.width*.65f,size.height*.22f); lineTo(size.width*.70f,size.height*.22f); lineTo(size.width*.62f,size.height*.31f) }
            drawPath(p,Gold.copy(alpha=.4f),style=Stroke(width=2.dp.toPx()))
        }
    }
}
