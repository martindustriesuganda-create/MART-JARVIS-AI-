[app]

title = MART JARVIS AI
package.name = ai
package.domain = javax

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt

version = 1.0.0

requirements = python3,kivy,requests,plyer

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk = 25b
android.archs = arm64-v8a

android.permissions = INTERNET,RECORD_AUDIO

android.accept_sdk_license = True
android.skip_update = True
android.build_tools_version = 35.0.0

p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1
