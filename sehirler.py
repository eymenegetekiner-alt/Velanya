# -*- coding: utf-8 -*-
"""Türkiye'nin 81 ili ve gerçek saatli sefer tarifesi."""
import math, time, zlib

_R = {  # bölge: (çim rengi, ev renkleri)
    "Marmara": ((112, 160, 98), [(232, 214, 184), (214, 150, 120), (236, 232, 224)]),
    "Ege": ((140, 166, 98), [(244, 242, 236), (238, 226, 200), (206, 222, 232)]),
    "Akdeniz": ((132, 172, 96), [(246, 238, 220), (240, 206, 160), (232, 190, 150)]),
    "İç Anadolu": ((172, 170, 110), [(226, 200, 160), (200, 160, 124), (216, 206, 190)]),
    "Karadeniz": ((84, 150, 84), [(170, 120, 84), (232, 226, 210), (190, 90, 74)]),
    "Doğu Anadolu": ((150, 158, 112), [(176, 150, 128), (150, 120, 104), (206, 196, 184)]),
    "Güneydoğu Anadolu": ((184, 168, 112), [(222, 190, 140), (206, 170, 120), (232, 212, 176)]),
}
# plaka sırasıyla: ad, bölge harfi, enlem, boylam
_D = """Adana A 37.0 35.3|Adıyaman G 37.8 38.3|Afyonkarahisar E 38.8 30.5|Ağrı D 39.7 43.0|Amasya K 40.7 35.8|Ankara İ 39.9 32.9|Antalya A 36.9 30.7
Artvin K 41.2 41.8|Aydın E 37.8 27.8|Balıkesir M 39.6 27.9|Bilecik M 40.1 30.0|Bingöl D 38.9 40.5|Bitlis D 38.4 42.1|Bolu K 40.7 31.6|Burdur A 37.7 30.3
Bursa M 40.2 29.1|Çanakkale M 40.2 26.4|Çankırı İ 40.6 33.6|Çorum K 40.6 35.0|Denizli E 37.8 29.1|Diyarbakır G 37.9 40.2|Edirne M 41.7 26.6|Elazığ D 38.7 39.2
Erzincan D 39.8 39.5|Erzurum D 39.9 41.3|Eskişehir İ 39.8 30.5|Gaziantep G 37.1 37.4|Giresun K 40.9 38.4|Gümüşhane K 40.5 39.5|Hakkâri D 37.6 43.7|Hatay A 36.2 36.2
Isparta A 37.8 30.6|Mersin A 36.8 34.6|İstanbul M 41.0 29.0|İzmir E 38.4 27.1|Kars D 40.6 43.1|Kastamonu K 41.4 33.8|Kayseri İ 38.7 35.5|Kırklareli M 41.7 27.2
Kırşehir İ 39.1 34.2|Kocaeli M 40.8 29.9|Konya İ 37.9 32.5|Kütahya E 39.4 30.0|Malatya D 38.4 38.3|Manisa E 38.6 27.4|Kahramanmaraş A 37.6 36.9|Mardin G 37.3 40.7
Muğla E 37.2 28.4|Muş D 38.7 41.5|Nevşehir İ 38.6 34.7|Niğde İ 38.0 34.7|Ordu K 41.0 37.9|Rize K 41.0 40.5|Sakarya M 40.8 30.4|Samsun K 41.3 36.3|Siirt G 37.9 41.9
Sinop K 42.0 35.2|Sivas İ 39.7 37.0|Tekirdağ M 41.0 27.5|Tokat K 40.3 36.6|Trabzon K 41.0 39.7|Tunceli D 39.1 39.5|Şanlıurfa G 37.2 38.8|Uşak E 38.7 29.4|Van D 38.5 43.4
Yozgat İ 39.8 34.8|Zonguldak K 41.5 31.8|Aksaray İ 38.4 34.0|Bayburt K 40.3 40.2|Karaman İ 37.2 33.2|Kırıkkale İ 39.8 33.5|Batman G 37.9 41.1|Şırnak G 37.5 42.5
Bartın K 41.6 32.3|Ardahan D 41.1 42.7|Iğdır D 39.9 44.0|Yalova M 40.7 29.3|Karabük K 41.2 32.6|Kilis G 36.7 37.1|Osmaniye A 37.1 36.2|Düzce K 40.8 31.2"""
_B = {"M": "Marmara", "E": "Ege", "A": "Akdeniz", "İ": "İç Anadolu", "K": "Karadeniz", "D": "Doğu Anadolu", "G": "Güneydoğu Anadolu"}
KARLI = {"Vadavadi", "Erzurum", "Kars", "Ardahan", "Ağrı", "Muş", "Bitlis", "Bayburt"}
KIYI = {"Lumadoma", "Sunagari"} | set("Adana Antalya Artvin Aydın Balıkesir Bursa Çanakkale Edirne Giresun Hatay Mersin İstanbul İzmir Kastamonu Kırklareli Kocaeli Muğla "
                                      "Ordu Rize Sakarya Samsun Sinop Tekirdağ Trabzon Van Zonguldak Bartın Yalova Düzce".split())
TURKIYE = []
SEHIR = {}
KONUM = {"Lumadoma": (43.6, 34.0), "Sunagari": (44.0, 34.9), "Tekadoma": (44.3, 33.6), "Doragari": (44.7, 34.5), "Vadavadi": (45.3, 34.1)}
for _i, _s in enumerate(_D.replace("\n", "|").split("|")):
    _ad, _b, _la, _lo = _s.rsplit(" ", 3)
    _r = _B[_b]
    TURKIYE.append(_ad)
    SEHIR[_ad] = dict(anlam=_r + " Bölgesi", cim=(226, 234, 242) if _ad in KARLI else _R[_r][0], ev=_R[_r][1], plaka=_i + 1)
    KONUM[_ad] = (float(_la), float(_lo))

ISIMLER = ("Ahmet Mehmet Ayşe Fatma Emine Mustafa Ali Zeynep Elif Hasan Hüseyin Merve Emre Burak Kübra Esra Murat Yusuf Ömer Hatice "
           "Selin Deniz Can Ece Kerem Buse Onur Gizem Serkan Derya").split()
SOZLER = ["Merhaba, nasılsın?", "Bugün hava çok güzel.", "Çay içelim mi?", "Trene yetişmem lazım!", "Kolay gelsin.", "Simit aldım, ister misin?",
          "Uçakla gitmek çok rahat.", "Bu şehrin yemekleri harika.", "Trafik yine yoğun.", "Kediler ne tatlı, değil mi?", "Maç kaçta başlıyor?", "Kahvenin kırk yıl hatırı var."]


def km(a, b):
    """İki şehir arası kuş uçuşu kilometre."""
    (p, q), (r, s) = KONUM[a], KONUM[b]
    x = math.radians(s - q) * math.cos(math.radians((p + r) / 2))
    return max(20, int(6371 * math.hypot(math.radians(r - p), x)))


def seferler(tur, a, b, n=7):
    """Sıradaki seferler, gerçek saate göre: [(geliş, kalkış, hızlı mı)]. Herkes için aynı tarife."""
    ucak = tur == "ucak"
    ara, once = (480, 180) if ucak else (240, 120)          # kaç saniyede bir; kalkıştan kaç saniye önce gelir
    off = zlib.crc32((tur + a + b).encode()) % (ara // 60) * 60
    now = time.time()
    k = int((now + 45 - off) // ara) + 1
    return [(off + (k + i) * ara - once, off + (k + i) * ara, bool((k + i) % 2)) for i in range(n)]


def saat(t):
    q = time.localtime(t)
    return "%02d:%02d" % (q.tm_hour, q.tm_min)
