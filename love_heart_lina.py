from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
TURN = 142.16  # kalbin dönüş açısı (derece)
BACKGROUND = (0, 0, 0)
SEED = 14

AMBIENT_STARS = 70
GLITTER_STARS = 180
GLITTER_SHARPNESS = 10

HEART_WIDTH = 0.98
CENTER_Y = 0.46
THICKNESS = 0.24
SOFTNESS = 0.16
EDGE_SOFT = 0.26
EDGE_DIM = 0.75
CAMERA_DISTANCE = 4.5
DEPTH_DIM = 0.8
BACK_DIM = 0.06
BACK_FADE = (-0.35, 0.2)
MIN_SQUASH = 0.55
TOP_LIGHT = 0.0
KEY_LIGHT = (-0.45, 0.55, 0.70)

PHRASE_SIZE = 26
LINE_SPACING = 0.72
PHRASE_GAP = -0.18
ROW_MARGIN = -0.02
TEXT_LAYERS = 2
LAYER_SINK = 0.05
LAYER_LIGHT = 0.42
RIM_SPACING = 0.075
RIM_INSET = 0.02
RIM_SIZE = 0.8
RIM_LIGHT = 0.9
NAME = "Lina"
PHRASES = (
    ("I love you, Lina", "latin"),
    ("Te amo, Lina", "latin"),
    ("Je t'aime, Lina", "latin"),
    ("Ti amo, Lina", "latin"),
    ("Ich liebe dich, Lina", "latin"),
    ("Eu te amo, Lina", "latin"),
    ("Amo te, Lina", "latin"),
    ("Σ' αγαπώ, Λίνα", "latin"),
    ("Я тебя люблю, Лина", "latin"),
    ("愛してる、リナ", "japanese"),
    ("사랑해요, 리나", "korean"),
    ("我爱你，莉娜", "chinese"),
    ("أحبك يا لينا", "arabic"),
    ("אני אוהב אותך, לינה", "hebrew"),
    ("मैं तुमसे प्यार करता हूँ, लीना", "devanagari"),
    ("ฉันรักคุณ ลีนา", "thai"),
    ("Ik hou van jou, Lina", "latin"),
    ("Jag älskar dig, Lina", "latin"),
    ("Kocham cię, Lina", "latin"),
    ("Səni sevirəm, Lina", "latin"),
    ("Nakupenda, Lina", "latin"),
    ("Rakastan sinua, Lina", "latin"),
    ("Te iubesc, Lina", "latin"),
    ("Szeretlek, Lina", "latin"),
    ("Ég elska þig, Lina", "latin"),
    ("Is breá liom thú, Lina", "latin"),
    ("Я тебе кохаю, Ліно", "latin"),
    ("Anh yêu em, Lina", "latin"),
)
FONTS = {
    # group: (candidate font files, fallback font names for pygame.match_font)
    "latin": (("segoeui.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
              "segoeui,notosans,arial,dejavusans,helvetica"),
    "arabic": (("/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf", "arial.ttf"),
               "notosansarabic,arial,dejavusans"),
    "hebrew": (("/usr/share/fonts/truetype/noto/NotoSansHebrew-Regular.ttf", "arial.ttf"),
               "notosanshebrew,arial,dejavusans"),
    "japanese": (("YuGothM.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
                 "yugothicmedium,meiryo,msgothic,notosanscjkjp,hiraginosans"),
    "korean": (("malgun.ttf", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
               "malgungothic,applegothic,notosanscjkkr"),
    "chinese": (("msyh.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
                "microsoftyahei,simhei,notosanscjksc,pingfangsc"),
    "devanagari": (("Nirmala.ttf", "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"),
                   "nirmalaui,mangal,notosansdevanagari,kohinoordevanagari"),
    "thai": (("leelawui.ttf", "/usr/share/fonts/truetype/noto/NotoSansThai-Regular.ttf"),
             "leelawadeeui,tahoma,notosansthai,thonburi"),
}
SHAPING = {"devanagari": "Deva", "thai": "Thai", "japanese": "Jpan", "korean": "Kore", "chinese": "Hans",
           "arabic": "Arab", "hebrew": "Hebr"}
SPARKLE_SIZE = 84
SPARKLE_BRIGHTNESS = 1.7
SPARKLE_RAY = 0.085
SPARKLE_LEVELS = 6

PALETTE = ((0.00, (0, 0, 0)), (1.00, (255, 170, 225)))
NEON_GLOW = (255, 120, 200)
STAR_COLOR = (255, 236, 248)
COLOR_JITTER = 0.0
BRIGHTNESS = 1.25
GLOW = 0.8
GLOW_WIDE = 0.35

USERNAME = "for Lina"
HUD_SIZE = 25
HUD_MARGIN = 56
HUD_COLOR = (190, 190, 190)
HUD_DIM = (130, 130, 130)
HUD_FONT = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"

TAU = math.tau
MIN_FONT_PX = 6
SIZE_STEP = 1.06
SQUASH_LEVELS = 8
COLOR_LEVELS = 48
CACHE_LIMIT = 20000


def smoothstep(lo, hi, x):
    x = np.clip((np.asarray(x, dtype=np.float64) - lo) / (hi - lo), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def palette_color(light: float) -> tuple[int, int, int]:
    stops = [s for s, _ in PALETTE]
    colors = np.array([c for _, c in PALETTE], np.float64)
    rgb = [np.interp(light, stops, colors[:, k]) for k in range(3)]
    return tuple(int(round(v)) for v in rgb)


def heart_outline(samples: int = 2400) -> np.ndarray:
    t = np.linspace(0, TAU, samples, endpoint=False)
    x = np.sin(t) ** 3
    y = (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 16
    step = np.hypot(np.diff(x, append=x[0]), np.diff(y, append=y[0]))
    length = np.concatenate([[0.0], np.cumsum(step)])
    even = np.linspace(0, length[-1], samples, endpoint=False)
    x = np.interp(even, length, np.append(x, x[0]))
    y = np.interp(even, length, np.append(y, y[0]))
    width = SOFTNESS / length[-1] * samples
    blur = np.exp(-0.5 * (np.fft.fftfreq(samples) * samples * TAU / samples * width) ** 2)
    x = np.real(np.fft.ifft(np.fft.fft(x) * blur))
    y = np.real(np.fft.ifft(np.fft.fft(y) * blur))
    scale = 1.0 / np.abs(x).max()
    y = (y - 0.5 * (y.max() + y.min())) * scale
    return np.stack([x * scale, y], axis=1)


def row_segments(outline: np.ndarray, y: float, margin: float) -> list[tuple[float, float]]:
    a, b = outline, np.roll(outline, -1, axis=0)
    cross = (a[:, 1] - y) * (b[:, 1] - y) < 0
    share = (y - a[cross, 1]) / (b[cross, 1] - a[cross, 1])
    xs = np.sort(a[cross, 0] + share * (b[cross, 0] - a[cross, 0]))
    pairs = [(xs[k] + margin, xs[k + 1] - margin) for k in range(0, len(xs) - 1, 2)]
    return [(lo, hi) for lo, hi in pairs if hi > lo]


def edge_distance(outline: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    points = np.stack([np.ravel(x), np.ravel(y)], axis=1)
    return np.min(np.linalg.norm(points[:, None, :] - outline[None, ::4, :], axis=2), axis=1).reshape(np.shape(x))


def heart_depth(outline: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return THICKNESS * np.sqrt(np.clip(edge_distance(outline, x, y) / 0.55, 0.0, 1.0))


def surface_normal(outline: np.ndarray, x: np.ndarray, y: np.ndarray, side: float) -> np.ndarray:
    step = 0.02
    dx = (heart_depth(outline, x + step, y) - heart_depth(outline, x - step, y)) / (2 * step)
    dy = (heart_depth(outline, x, y + step) - heart_depth(outline, x, y - step)) / (2 * step)
    normal = np.stack([-side * dx, -side * dy, np.full_like(dx, side)], axis=1)
    return normal / np.linalg.norm(normal, axis=1, keepdims=True)


class Layout:
    def __init__(self, widths: np.ndarray, rng):
        self.widths = widths
        self.rng = rng
        self.items: list[tuple[float, float, int, float]] = []

    def pick(self, room: float, size: float, previous: int) -> int:
        fits = np.flatnonzero((self.widths * size <= room) & (np.arange(len(self.widths)) != previous))
        if len(fits) == 0:
            return -1
        return int(self.rng.choice(fits))

    def fill(self, lo: float, hi: float, y: float, size: float, swell: float) -> None:
        room_size = size * swell
        gap = PHRASE_GAP * room_size
        chosen, used, previous = [], 0.0, -1
        while True:
            phrase = self.pick(hi - lo - used - gap * (len(chosen) + 1), room_size, previous)
            if phrase < 0:
                break
            chosen.append(phrase)
            used += self.widths[phrase] * room_size
            previous = phrase
        if not chosen:
            return
        spare = (hi - lo - used) / (len(chosen) + 1)
        x = lo + spare
        for phrase in chosen:
            width = self.widths[phrase] * room_size
            self.items.append((x + width / 2, y, phrase, size))
            x += width + spare


def layout_rows(outline: np.ndarray, widths: np.ndarray, rng, size: float, offset: float):
    layout = Layout(widths, rng)
    top, bottom = outline[:, 1].max(), outline[:, 1].min()
    y = top - size * LINE_SPACING * (0.75 + offset)
    while y > bottom + size * LINE_SPACING * 0.5:
        swell = CAMERA_DISTANCE / (CAMERA_DISTANCE - float(heart_depth(outline, np.array([0.0]), np.array([y]))[0]))
        for lo, hi in row_segments(outline, y, ROW_MARGIN):
            layout.fill(lo, hi, y, size, swell)
        y -= size * LINE_SPACING * swell
    return layout.items


class Heart:
    def __init__(self, unit_px: float, measure):
        rng = np.random.default_rng(SEED)
        self.outline = heart_outline()
        widths = np.array([measure(text, group) for text, group in PHRASES]) / 100.0
        face = np.array([(x, y, phrase, 0.98 - LAYER_SINK * layer, LAYER_LIGHT ** layer)
                         for layer in range(TEXT_LAYERS)
                         for x, y, phrase, size in
                         layout_rows(self.outline, widths, rng, PHRASE_SIZE / unit_px, layer / TEXT_LAYERS)], np.float64)
        rim_x, rim_y, rim_nx, rim_ny = self.rim()
        self.front = len(face)
        rims = len(rim_x)
        phrase = np.concatenate([face[:, 2], rng.integers(0, len(PHRASES), rims)]).astype(int)
        jitter = rng.uniform(-COLOR_JITTER, COLOR_JITTER, self.front + rims)
        x = np.concatenate([face[:, 0], -face[:, 0], rim_x, -rim_x])
        y = np.concatenate([face[:, 1], face[:, 1], rim_y, rim_y])
        count = len(x)
        self.phrase = np.concatenate([phrase[:self.front], phrase[:self.front], phrase[self.front:], phrase[self.front:]])
        on_rim = np.arange(count) >= 2 * self.front
        self.size = np.where(on_rim, RIM_SIZE, 1.0) * PHRASE_SIZE
        self.light = np.concatenate([face[:, 4], face[:, 4], np.full(2 * rims, RIM_LIGHT)])
        top, bottom = self.outline[:, 1].max(), self.outline[:, 1].min()
        self.bias = np.concatenate([jitter[:self.front], jitter[:self.front], jitter[self.front:], jitter[self.front:]])
        self.bias = self.bias - TOP_LIGHT * (top - y) / (top - bottom)
        depth = heart_depth(self.outline, face[:, 0], face[:, 1]) * face[:, 3]
        self.anchor = np.stack([x, y, np.concatenate([depth, -depth, np.zeros(2 * rims)])], axis=1)
        self.normal = np.concatenate([surface_normal(self.outline, face[:, 0], face[:, 1], 1.0),
                                      surface_normal(self.outline, -face[:, 0], face[:, 1], -1.0),
                                      np.stack([rim_nx, rim_ny, np.zeros(rims)], axis=1),
                                      np.stack([-rim_nx, rim_ny, np.zeros(rims)], axis=1)])
        self.soft = EDGE_DIM + (1.0 - EDGE_DIM) * smoothstep(0.0, EDGE_SOFT, edge_distance(self.outline, x, y))
        self.stars = Stars(self, rng)

    def rim(self) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        outline = self.outline
        tangent = np.roll(outline, -1, axis=0) - np.roll(outline, 1, axis=0)
        normal = np.stack([tangent[:, 1], -tangent[:, 0]], axis=1)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        if np.sum(normal * outline) < 0:
            normal = -normal
        length = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(outline, axis=0), axis=1))])
        picks = np.searchsorted(length, np.arange(0.0, length[-1], RIM_SPACING))
        picks = picks[outline[picks, 0] > RIM_SPACING / 2]
        spot = outline[picks] - normal[picks] * RIM_INSET
        return spot[:, 0], spot[:, 1], normal[picks, 0], normal[picks, 1]


class Stars:
    def __init__(self, heart: Heart, rng):
        outline = heart.outline
        half = AMBIENT_STARS // 2
        pick = rng.integers(0, len(outline), half)
        spread = rng.uniform(1.06, 1.32, half)
        ambient = mirrored(np.stack([outline[pick, 0] * spread, outline[pick, 1] * spread,
                                     rng.uniform(-0.7, 0.7, half)], axis=1))
        ambient_light = 0.8 * np.tile(glints(rng, half, 4), 2)
        half = GLITTER_STARS // 2
        chosen = rng.integers(0, heart.front, half)
        glitter = heart.anchor[chosen] + heart.normal[chosen] * 0.03
        glitter[:, 0] += rng.uniform(-0.07, 0.07, half)
        glitter_light = np.tile(glints(rng, half, GLITTER_SHARPNESS), 2)
        self.points = np.concatenate([ambient, mirrored(glitter)])
        self.light = np.concatenate([ambient_light, glitter_light])


def glints(rng, count: int, sharpness: float) -> np.ndarray:
    return np.sin(np.pi * rng.uniform(0, 1, count)) ** (2 * sharpness)


def mirrored(points: np.ndarray) -> np.ndarray:
    return np.concatenate([points, points * np.array([-1.0, 1.0, -1.0])])


def sparkle_shape(size: int) -> np.ndarray:
    axis = np.linspace(-1.0, 1.0, size)
    x, y = np.meshgrid(axis, axis, indexing="ij")
    ray = lambda along, across: np.clip(1.0 - np.abs(along), 0.0, 1.0) ** 2.2 * np.exp(-(across / SPARKLE_RAY) ** 2)
    core = np.exp(-(x * x + y * y) / 0.012)
    return np.clip(np.maximum(ray(x, y), ray(y, x)) + core, 0.0, 1.0)


def find_font(group: str, size: int) -> pygame.font.Font:
    files, names = FONTS[group]
    path = None
    for candidate in files:
        options = [Path(candidate),
                   Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / candidate]
        path = next((str(o) for o in options if o.is_file()), None)
        if path:
            break
    font = pygame.font.Font(path or pygame.font.match_font(names), size)
    if group in SHAPING:
        try:
            font.set_script(SHAPING[group])
        except Exception:
            pass
    if group in ("arabic", "hebrew"):
        try:
            font.direction = pygame.DIRECTION_RTL
        except Exception:
            pass
    return font


class Sprites:
    def __init__(self):
        self.fonts: dict[tuple[str, int], pygame.font.Font] = {}
        self.white: dict[tuple, pygame.Surface] = {}
        self.tinted: dict[tuple, pygame.Surface] = {}
        self.colors = [palette_color(k / (COLOR_LEVELS - 1)) for k in range(COLOR_LEVELS)]
        self.texts = list(PHRASES)
        self.sparkles: dict[tuple[int, int], pygame.Surface] = {}

    def font(self, group: str, size: int) -> pygame.font.Font:
        key = (group, size)
        if key not in self.fonts:
            self.fonts[key] = find_font(group, size)
        return self.fonts[key]

    def measure(self, text: str, group: str) -> float:
        return self.font(group, 100).size(text)[0]

    def sparkle(self, size: int, light: int) -> pygame.Surface:
        key = (size, light)
        sprite = self.sparkles.get(key)
        if sprite is None:
            color = np.array(STAR_COLOR, np.float64) * light / (COLOR_LEVELS - 1)
            pixels = sparkle_shape(size)[:, :, None] * color
            sprite = pygame.surfarray.make_surface(np.round(pixels).astype(np.uint8))
            self.sparkles[key] = sprite
        return sprite

    def get(self, text_id: int, size: int, squash: int, light: int) -> pygame.Surface:
        key = (text_id, size, squash, light)
        sprite = self.tinted.get(key)
        if sprite is not None:
            return sprite
        base = self.white.get((text_id, size, squash))
        if base is None:
            plain = self.white.get((text_id, size, SQUASH_LEVELS))
            if plain is None:
                text, group = self.texts[text_id]
                plain = self.font(group, size).render(text, True, (255, 255, 255))
                self.white[(text_id, size, SQUASH_LEVELS)] = plain
            if squash == SQUASH_LEVELS:
                base = plain
            else:
                fold = MIN_SQUASH + (1.0 - MIN_SQUASH) * squash / SQUASH_LEVELS
                base = pygame.transform.smoothscale(plain, (max(1, round(plain.get_width() * fold)), plain.get_height()))
                self.white[(text_id, size, squash)] = base
        if len(self.tinted) > CACHE_LIMIT:
            self.tinted.clear()
        sprite = base.copy()
        sprite.fill((*self.colors[light], 255), special_flags=pygame.BLEND_RGBA_MULT)
        self.tinted[key] = sprite
        return sprite


class Painter:
    def __init__(self, width: int, height: int):
        self.k = width / WIDTH
        self.size = (width, height)
        self.canvas = pygame.Surface(self.size, 0, 32)
        self.hud_font = pygame.font.Font(pygame.font.match_font(HUD_FONT), max(11, round(HUD_SIZE * self.k)))
        self.sprites = Sprites()
        self.unit = HEART_WIDTH * width / 2
        self.focal = self.unit * CAMERA_DISTANCE
        self.center = (width / 2, CENTER_Y * height)
        self.heart = Heart(HEART_WIDTH * WIDTH / 2, self.sprites.measure)
        self.intro = 1.0
        self.finale = 0.0
        self.words_alpha = 1.0
        self.sparkles_alpha = 1.0
        rng = np.random.default_rng(SEED + 1)
        angle = rng.uniform(0, TAU, len(self.heart.anchor))
        dist = rng.uniform(0.7, 2.0, len(self.heart.anchor)) * self.unit
        self.scatter = np.stack([np.cos(angle) * dist, np.sin(angle) * dist], axis=1)
        key = np.array(KEY_LIGHT)
        self.key = key / np.linalg.norm(key)
        self.yaw = math.radians(TURN)

    def draw(self) -> pygame.Surface:
        self.canvas.fill(BACKGROUND)
        words = self._draw_words()
        self._draw_sparkles()
        self._draw_finale()
        self._glow()
        self._draw_hud(words)
        return self.canvas

    def _project(self, points: np.ndarray):
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        x = points[:, 0] * c + points[:, 2] * s
        z = -points[:, 0] * s + points[:, 2] * c
        y = points[:, 1]
        depth = np.maximum(CAMERA_DISTANCE - z, 0.6)
        zoom = self.focal / depth
        return self.center[0] + x * zoom, self.center[1] - y * zoom, z, CAMERA_DISTANCE / depth

    def _draw_words(self) -> int:
        heart = self.heart
        sx, sy, z, zoom = self._project(heart.anchor)
        ease = 1.0 - (1.0 - min(max(self.intro, 0.0), 1.0)) ** 3
        if ease < 1.0:
            sx = sx + self.scatter[:, 0] * (1.0 - ease)
            sy = sy + self.scatter[:, 1] * (1.0 - ease)
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        n = heart.normal
        facing = -n[:, 0] * s + n[:, 2] * c
        turned = np.stack([n[:, 0] * c + n[:, 2] * s, n[:, 1], facing], axis=1)
        front = np.clip((z + 1.0) / 2.0, 0.0, 1.0)
        shade = (DEPTH_DIM + (1.0 - DEPTH_DIM) * front ** 1.3) * (0.72 + 0.28 * np.maximum(turned @ self.key, 0.0))
        shade *= BACK_DIM + (1.0 - BACK_DIM) * smoothstep(*BACK_FADE, facing)
        soft = 1.0 + (heart.soft - 1.0) * c * c
        value = np.clip((shade * heart.light * BRIGHTNESS + heart.bias) * soft, 0.0, 1.0)
        value = value * (0.1 + 0.9 * ease) * self.words_alpha
        squash = MIN_SQUASH + (1.0 - MIN_SQUASH) * np.abs(facing)
        px = heart.size * self.k * zoom
        size_level = np.round(np.log(np.maximum(px, MIN_FONT_PX) / MIN_FONT_PX) / math.log(SIZE_STEP))
        sizes = np.round(MIN_FONT_PX * SIZE_STEP ** size_level).astype(int)
        folds = np.round((squash - MIN_SQUASH) / (1.0 - MIN_SQUASH) * SQUASH_LEVELS).clip(0, SQUASH_LEVELS).astype(int)
        levels = np.round(value * (COLOR_LEVELS - 1)).astype(int)
        shown = np.flatnonzero(levels > 1)
        order = shown[np.argsort(z[shown])]
        blits = []
        for i in order:
            sprite = self.sprites.get(heart.phrase[i], sizes[i], folds[i], levels[i])
            w, h = sprite.get_size()
            blits.append((sprite, (round(sx[i] - w / 2), round(sy[i] - h / 2))))
        self.canvas.blits(blits, doreturn=False)
        return len(order)

    def _draw_sparkles(self) -> None:
        stars = self.heart.stars
        light = stars.light
        sx, sy, z, zoom = self._project(stars.points)
        front = np.clip((z + 1.3) / 2.6, 0.0, 1.0)
        value = np.clip(SPARKLE_BRIGHTNESS * light * (0.35 + 0.65 * front), 0, 1)
        value = value * min(max(self.intro, 0.0), 1.0) * self.sparkles_alpha
        levels = np.round(value * (COLOR_LEVELS - 1)).astype(int)
        grow = np.ceil(value * SPARKLE_LEVELS) / SPARKLE_LEVELS
        size = (np.round(SPARKLE_SIZE * self.k * zoom * grow / 2) * 2 + 1).astype(int).clip(5, None)
        blits = []
        for i in np.flatnonzero(levels > 1):
            sprite = self.sprites.sparkle(size[i], levels[i])
            w, h = sprite.get_size()
            blits.append((sprite, (round(sx[i] - w / 2), round(sy[i] - h / 2)), None, pygame.BLEND_RGB_ADD))
        self.canvas.blits(blits, doreturn=False)


    def _draw_finale(self) -> None:
        """'I love you, Lina' alone in the centre, same pink and glow."""
        t = min(max(self.finale, 0.0), 1.0)
        if t <= 0.0:
            return
        ease = t * t * (3.0 - 2.0 * t)
        w, h = self.size
        text = "I love you, Lina"
        size = round(150 * self.k)
        font = find_font("latin", size)
        while font.size(text)[0] > w * 0.86 and size > 20:
            size -= 4
            font = find_font("latin", size)
        sprite = font.render(text, True, palette_color(1.0))
        scale = 0.92 + 0.08 * ease
        sprite = pygame.transform.smoothscale(
            sprite, (max(1, round(sprite.get_width() * scale)),
                     max(1, round(sprite.get_height() * scale))))
        sprite.set_alpha(round(255 * ease))
        self.canvas.blit(sprite, (round(w / 2 - sprite.get_width() / 2),
                                  round(CENTER_Y * h - sprite.get_height() / 2)))

    def _glow(self) -> None:
        w, h = self.size
        for shrink, gain in ((6, GLOW), (20, GLOW * GLOW_WIDE)):
            small = pygame.transform.smoothscale(self.canvas, (max(1, w // shrink), max(1, h // shrink)))
            pixels = pygame.surfarray.array3d(small).astype(np.float32).max(axis=2, keepdims=True)
            neon = pixels * (1.3 * gain / 255.0) * np.array(NEON_GLOW, np.float32)
            pygame.surfarray.blit_array(small, np.clip(neon, 0, 255).astype(np.uint8))
            halo = pygame.transform.smoothscale(small, self.size)
            self.canvas.blit(halo, (0, 0), special_flags=pygame.BLEND_RGB_MAX)

    def _draw_hud(self, words: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        dim = 1.0 - min(max(self.finale, 0.0), 1.0)
        if dim <= 0.0:
            return
        fade = lambda c: tuple(round(v * dim) for v in c)
        lines = ((USERNAME, fade(HUD_COLOR)),
                 (f"rotation {math.degrees(self.yaw) % 360:06.2f}°   glow {GLOW:4.0%}", fade(HUD_DIM)),
                 (f"languages {len(PHRASES)}   words {words:,}", fade(HUD_DIM)))
        top = self.size[1] - margin - line * len(lines)
        for i, (s, color) in enumerate(lines):
            self.canvas.blit(font.render(s, True, color), (margin, top + i * line))


def show(image: pygame.Surface) -> None:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / image.get_width(), desk_h * 0.88 / image.get_height())
    size = (round(image.get_width() * fit), round(image.get_height() * fit))
    window = pygame.display.set_mode(size)
    window.blit(pygame.transform.smoothscale(image, size), (0, 0))
    pygame.display.flip()
    while True:
        event = pygame.event.wait()
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            return


def main() -> None:
    import sys
    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    if "--show" not in sys.argv:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    try:
        pygame.display.set_mode((1, 1), pygame.HIDDEN)
        print("Drawing the heart for Lina...")
        image = Painter(WIDTH, HEIGHT).draw()
        out_dir = Path(__file__).parent / "output"
        out_dir.mkdir(exist_ok=True)
        path = out_dir / "love_heart_lina.png"
        pygame.image.save(image, str(path))
        print(f"Saved: {path}")
        if "--show" in sys.argv:
            pygame.display.set_caption(f"{path.name} - Esc to close")
            show(image)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
