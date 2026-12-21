[app]

title = MART JARVIS AI
package.name = ai
package.domain = javax

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,json,txt

version = 1.0.0

requirements = python3==3.13.13,hostpython3==3.13.13,kivy==2.3.1,requests,plyer

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 23
android.ndk = 28c
android.ndk_api = 23
android.archs = arm64-v8a

android.permissions = INTERNET,RECORD_AUDIO
android.accept_sdk_license = True

p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1

