[app]
title = VelanyaCraft
package.name = velanya
package.domain = org.velanya
source.dir = .
source.include_exts = py,png,ttf,pak,pem
source.exclude_dirs = __pycache__,.github,bin,.buildozer,android
version = 1.0
requirements = python3==3.10.12,hostpython3==3.10.12,pygame,pyjnius
orientation = landscape
fullscreen = 1
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
presplash.color = #121832
android.permissions = INTERNET,REQUEST_INSTALL_PACKAGES
android.add_src = android/src
android.api = 33
android.minapi = 24
android.build_tools_version = 34.0.0
android.archs = arm64-v8a
android.accept_sdk_license = True
p4a.bootstrap = sdl2
p4a.hook = android/hook.py

[buildozer]
log_level = 2
warn_on_root = 0
