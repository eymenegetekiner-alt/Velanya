"""p4a: guncelleme.apk'yi kurulum ekranına veren sağlayıcıyı manifest'e ekler."""
def before_apk_assemble(toolchain):
    p = "src/main/AndroidManifest.xml"
    with open(p, encoding="utf-8") as f:
        s = f.read()
    if ".kur\"" not in s:
        assert s.count("</application>") == 1
        s = s.replace("</application>", '<provider android:name="org.velanya.velanya.Kur" android:authorities="org.velanya.velanya.kur" android:exported="false" android:grantUriPermissions="true" />\n</application>')
        with open(p, "w", encoding="utf-8") as f:
            f.write(s)
    print("Kur saglayicisi eklendi")
