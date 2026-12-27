# -*- coding: utf-8 -*-
"""Oyunun sesleri: Türkçe anonslar, motor, tren, deniz, kalabalık, ayak sesi. Hepsi ses.pak içinde."""
import io, json, math, os, random, struct, time
import pygame
from sehirler import TURKIYE, ILCE, seferler

ON, ANONS = [True], [True]                                    # ayarlardaki düğmeler
PAK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ses.pak")
KMH = 3.6 / 14
_ix, _base, _snd = {}, 0, {}
_ready = False


def start():
    global _ix, _base, _ready
    try:
        with open(PAK, "rb") as f:
            assert f.read(4) == b"SES1"
            n = struct.unpack("<I", f.read(4))[0]
            _ix = json.loads(f.read(n).decode("utf-8"))
            _base = 8 + n
        pygame.mixer.set_num_channels(16)
        pygame.mixer.set_reserved(6)                          # 0 anons, 1-4 döngüler, 5 ayak
        _ready = True
    except Exception as e:
        print("ses yok:", e)


def load(k):
    if k not in _ix:
        return None
    with open(PAK, "rb") as f:
        f.seek(_base + _ix[k][0])
        return pygame.mixer.Sound(file=io.BytesIO(f.read(_ix[k][1])))


def get(k):
    if k not in _snd:
        _snd[k] = load(k)
    return _snd[k]


def play(k, vol=1.):
    """Tek ses; bizde olmayan ad için False döner."""
    if not _ready or k not in _ix:
        return False
    if ON[0]:
        s = get(k)
        s.set_volume(vol)
        s.play()
    return True


def place(c):
    """"Akçakoca, Düzce" -> önce il, sonra ilçe okunur."""
    return ["y" + q for q in reversed(c.split(", "))]


def num(n):
    return "n%d" % n


class Player:
    def __init__(self):
        self.q, self.amb, self.vol = [], {}, {}
        self.obj = None
        self.mem = set()
        self.t = self.next = self.wait = 0.
        self.step = 0

    # ---- anons
    def say(self, *parts, head="ding", now=False):
        """Parçaları birleştirip okur; sırada en çok iki anons bekler."""
        if not (_ready and ON[0] and ANONS[0]):
            return
        l = ([head] if head else []) + [p for p in parts if p]
        if any(p not in _ix for p in l):
            return
        if now:
            self.q = []
            pygame.mixer.Channel(0).fadeout(120)
        if len(self.q) < 2:
            self.q.append(l)

    def talk(self):
        ch = pygame.mixer.Channel(0)
        if self.q and not ch.get_busy():
            f, _, c = pygame.mixer.get_init()
            one = 2 * c
            raw = b""
            for k in self.q.pop(0):
                s = load(k) if k[0] == "y" else get(k)
                raw += s.get_raw() + b"\0" * (int(f * (.05 if k[0] != "d" else 0)) * one)
            ch.play(pygame.mixer.Sound(buffer=raw))
            ch.set_volume(1.)

    def once(self, *key):
        if key in self.mem:
            return False
        self.mem.add(key)
        return True

    # ---- döngüler
    def loops(self, want, dt):
        for k in list(self.amb):
            if k not in want:
                want[k] = 0.
        for k, v in want.items():
            if k not in self.amb:
                if v < .02:
                    continue
                free = [i for i in range(1, 5) if i not in self.amb.values()]
                if not free:
                    continue
                self.amb[k], self.vol[k] = free[0], 0.
                ch = pygame.mixer.Channel(free[0])
                ch.set_volume(0.)
                ch.play(get(k), loops=-1)
                ch.set_volume(0.)
            old = self.vol[k]
            self.vol[k] += (v - old) * min(1, dt * 5)
            ch = pygame.mixer.Channel(self.amb[k])
            if v <= 0 and self.vol[k] < .015:
                ch.stop()
                del self.amb[k], self.vol[k]
            elif abs(self.vol[k] - old) > .002:
                ch.set_volume(max(0., min(1., self.vol[k])))

    def silence(self):
        self.q = []
        for i in range(6):
            pygame.mixer.Channel(i).stop()
        self.amb, self.vol = {}, {}

    @staticmethod
    def motor(want, v, top=130., g=.5):
        """Hıza göre üç motor sesi birbirine geçer."""
        r = max(0., min(1., v / top)) ** .8 * 2
        for i, k in enumerate(("l_mot1", "l_mot2", "l_mot3")):
            want[k] = max(0., 1 - abs(r - i)) * g * (.75 + .125 * r)

    # ---- her kare
    def tick(self, S, G, menu, dt):
        if not _ready:
            return
        if not ON[0]:
            if self.amb or self.q or pygame.mixer.Channel(0).get_busy():
                self.silence()
            return
        name = type(S).__name__
        old = self.obj
        if S is not old:
            if old is not None:
                self.q = []
                if name != "Station" or type(old).__name__ != "Train":
                    pygame.mixer.Channel(0).fadeout(250)
            self.obj, self.mem, self.t = S, set(), 0.
            self.next, self.wait = 1.2, getattr(S, "wait", 0) or 0
            if type(old).__name__ == "Road" and name == "City" and G.city == getattr(old, "to", ""):
                self.say("vardi", head=None)
            self.step = 0
        want = {}
        if name != "Title" and hasattr(self, name.lower()):
            if not menu:
                self.t += dt
                getattr(self, name.lower())(S, G, want, dt)
                self.feet(S)
                self.last = dict(want)
            else:
                want = {k: v * .4 for k, v in getattr(self, "last", {}).items()}
        self.loops(want, dt)
        self.talk()

    def feet(self, S):
        w = getattr(S, "walk", None)
        if w is None or getattr(S, "drive", None) or getattr(S, "sit", None):
            return
        n = int(w / math.pi)
        if n != self.step:
            if abs(n - self.step) == 1 and getattr(S, "amp", 0) > .12:
                s = get("adim%d" % (1 + n % 2))
                s.set_volume(random.uniform(.5, .75))
                pygame.mixer.Channel(5).play(s)
            self.step = n

    # ---- sahneler
    def city(self, S, G, want, dt):
        want["l_sehir"] = .7 if not S.drive else .3
        if S.drive:
            self.motor(want, abs(S.drive.v), 330.)

    def station(self, S, G, want, dt):
        want["l_kalabalik"] = .5
        v = abs(S.tx - getattr(self, "tx", S.tx)) / max(dt, .001)
        self.tx = S.tx
        if v > 5 and v < 4000:
            want["l_tren"] = min(.8, .15 + v / 700) * max(.2, 1 - abs(S.tx) / 3200)
        elif v <= 5 and self.once("dur") and S.tx > -5 and self.t > 1:
            play("hava", .5)
        t, now = G.ticket, time.time()
        if t and t.get("tur") in ("ucak", "gemi"):
            t = None
        if t and t.get("kalkis"):
            who, a, b = place(t["to"]), t["gelis"] - now, t["kalkis"] - now
            n = num(max(1, min(30, math.ceil(b / 60 - .25))))
            if a > 25:
                if self.once("bekle", t["kalkis"]) and a < 1800:
                    self.say(*who, "treni", num(max(1, min(30, round(a / 60)))), "gelecek")
            elif a > -4:
                if self.once("gel", t["kalkis"]):
                    self.mem.add(("peron", t["kalkis"]))
                    self.say("perona", *who, "treni", n, "sonra", "sari", now=True)
            elif b > 32:
                if self.once("peron", t["kalkis"]):
                    self.say("perondaki", *who, "treni", n, "sonra")
            elif 2 < b < 22 and self.once("uzere", t["kalkis"]):
                self.say(*who, "treni", "uzere", now=True)
        elif t:
            if self.once("gise", id(t)):
                self.say("perona", *place(t["to"]), "treni", "birazdan", "sari", now=True)
        elif self.t > self.next:                              # biletin yokken: gerçek tarifeden sıradaki tren
            first = self.next < 5 and S.tx < -5
            c = random.choice(TURKIYE)
            if random.random() < .6:
                c = random.choice(ILCE[c])[1]
            if c != G.city:
                a, b, _ = seferler("tren", G.city, c)[0]
                self.say("perona" if first else None, *place(c), "treni", num(2 if first else max(1, min(30, round((b - now) / 60)))), "sonra", "sari" if first else None)
            self.next = self.t + random.uniform(32, 50)

    def train(self, S, G, want, dt):
        want["l_tren"] = min(.8, S.v / 160 * .6 + (.12 if S.v > 3 else 0))
        want["l_kalabalik"] = .12
        w = S.waiting()
        if S.total > 25 and S.total - S.left < 20 and self.once("hos"):
            self.say("sayin", *place(S.t["to"]), "trenhos")
        if w and S.t["kalkis"] - time.time() < 9 and self.once("kapi"):
            self.say("kapanir", head="bip", now=True)
        if S.left < (26 if S.total > 70 else 12) and not w and self.once("var"):
            self.say("gelist", *place(S.t["to"]), "esya", now=True)

    def flight(self, S, G, want, dt):
        want["l_ucak"] = .25 + min(.55, S.v / 850 * .55)
        want["l_kalabalik"] = .08
        if S.total > 30 and S.total - S.left < 20 and self.once("hos"):
            self.say("k_sayin", *place(S.t["to"]), "k_hos", head="gong")
        if S.left < (45 if S.total > 120 else 14) and not S.waiting() and self.once("var"):
            self.say(*place(S.t["to"]), "k_inis", head="gong", now=True)

    def ferry(self, S, G, want, dt):
        want["l_deniz"] = .8
        want["l_mot1"] = .12 + min(.2, S.v / 200)
        w = S.waiting()
        if S.total > 25 and S.total - S.left < 20 and self.once("hos"):
            self.say("sayin", *place(S.t["to"]), "gemihos")
        if not w and S.total - S.left < 20 and self.t > (11 if not S.t.get("kalkis") else 0) and self.once("duduk"):
            play("duduk", .7)
        if S.left < (40 if S.total > 100 else 13) and not w and self.once("var"):
            play("duduk", .5)
            self.say(*place(S.t["to"]), "liman", now=True)
        if self.t > self.next:
            play("marti", random.uniform(.25, .6))
            self.next = self.t + random.uniform(5, 16)

    def cab(self, S, G, want, dt):
        want["l_tren"] = min(.75, S.v / 160 * .6 + (.1 if S.v > 2 else 0))
        if S.lever > 0 or S.v > 5:
            want["l_mot1"] = .1 + (.15 if S.lever > 0 else 0)
        if S.wait > 0 and self.wait <= 0:
            play("hava", .6)
            last = S.end is not None and S.stop == S.end
            self.say("acilir", "son" if last else None, now=True)
        elif 0 < S.wait < 2.2 and self.once("kapan", S.n) and not (S.end is not None and S.stop == S.end) and not S.sag:
            self.say("kapanir", head="bip", now=True)
        self.wait = S.wait
        if S.stop is not None and S.wait <= 0 and 20 < S.v < 1500:
            left = (S.stop - S.d) * KMH
            if 0 < left / S.v < max(12., S.v / 90) and self.once("yakin", round(S.stop)):
                if S.end is not None and S.stop == S.end:
                    self.say("gelist", *place(S.to), "esya", now=True)
                else:
                    self.say("cikis" if S.sag else "durak", now=True)

    def road(self, S, G, want, dt):
        self.motor(want, S.v, max(130., min(S.top, 400.)), .55)
        if S.v > 60:
            want["l_ucak"] = min(.3, S.v / 900)               # rüzgâr
        if self.t > .8 and self.once("hedef"):
            self.say("hedef", *place(S.to), "iyiyol", head=None)
        left = (S.end - S.d) / 14000
        if S.v < 1500:
            for n in (500, 200, 100, 50, 20, 10, 5, 2, 1):
                if left <= n < left + max(.12, S.v / 3600 * 2) and self.once("km", n):
                    self.say("kala", num(n), "km", head=None)

    def airport(self, S, G, want, dt):
        want["l_kalabalik"] = .2
        want["l_ucak"] = .22
        t, now = G.ticket, time.time()
        if t and t.get("tur") == "ucak":
            b = t["kalkis"] - now if t.get("kalkis") else None
            ready = not t.get("gelis") or now > t["gelis"]
            if ready and (b is None or b > 6):
                if self.once("bin", id(t)):
                    self.say(*place(t["to"]), "binis", head="gong")
            elif b is not None and 60 < b < 1800 and self.once("bekle", id(t)):
                self.say(*place(t["to"]), "ucagi", num(max(1, min(30, round(b / 60)))), "kalkar", head="gong")

    def jet(self, S, G, want, dt):
        want["l_jet"] = .3 + min(.6, S.v / 1500 * .5)


PLAYER = Player()
