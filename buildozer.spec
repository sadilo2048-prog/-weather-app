[app]

title = Weather Pro
package.name = weatherpro
package.domain = org.weatherpro

source.dir = .
source.include_exts = py,kv,png,jpg,jpeg,ttf,otf,json

version = 1.0.1

requirements = python3,kivy,certifi,plyer

orientation = portrait
fullscreen = 0

android.permissions = INTERNET, ACCESS_NETWORK_STATE, ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION

android.api = 35
android.minapi = 21
android.archs = arm64-v8a
android.build_tools_version = 35.0.0
android.skip_update = True

# Follow the stable python-for-android master branch; avoid stale commit pins.
p4a.branch = master

[buildozer]

log_level = 2
warn_on_root = 1
