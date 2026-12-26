[app]
title = JARVIS AI
package.name = jarvisai
package.domain = org.example
source.dir = .
source.include_exts = py,kv,png,jpg,atlas,txt,md
version = 1.0.0
requirements = python3,kivy,requests,pyjnius
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,RECORD_AUDIO,CAMERA
android.extra_manifest_xml = ./extra_manifest.xml
android.api = 35
android.minapi = 26
android.archs = arm64-v8a
android.allow_backup = false
android.enable_androidx = True

[buildozer]
log_level = 2
warn_on_root = 1
