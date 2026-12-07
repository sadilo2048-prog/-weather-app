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

# Pin python-for-android using its commit after cloning the stable master branch.
p4a.branch = master
p4a.commit = 699e62353398b08aaa18eb6695b6cc49c4628f69

[buildozer]

log_level = 2
warn_on_root = 1
