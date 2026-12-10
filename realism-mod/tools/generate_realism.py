#!/usr/bin/env python3
"""Generate original photorealistic textures and the Realism mod's block assets.

Textures are procedural. Nothing here is copied from Minecraft's art.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "src" / "main" / "resources"
SIZE = 128
ITEM = 64

MATERIALS = [
    ("stone", "minecraft:stone", "pickaxe"),
    ("cobblestone", "minecraft:cobblestone", "pickaxe"),
    ("deepslate", "minecraft:cobbled_deepslate", "pickaxe"),
    ("oak", "minecraft:oak_planks", "axe"),
    ("spruce", "minecraft:spruce_planks", "axe"),
    ("sandstone", "minecraft:sandstone", "pickaxe"),
    ("brick", "minecraft:bricks", "pickaxe"),
    ("dirt", "minecraft:dirt", "shovel"),
    ("marble", "realism:marble", "pickaxe"),
    ("slate", "realism:slate", "pickaxe"),
]

FULL_BLOCKS = ("marble", "slate")

SHAPES = (
    "vertical_slab",
    "slope",
    "steep_slope",
    "wedge",
    "corner",
    "inner_corner",
    "pillar",
    "beam",
    "arch",
    "plate",
)

WOODS = (
    "oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove",
    "cherry", "bamboo", "crimson", "warped", "pale_oak",
)

COLORS = {
    "white": (236, 236, 236),
    "orange": (216, 122, 48),
    "magenta": (198, 78, 186),
    "light_blue": (110, 176, 214),
    "yellow": (230, 196, 58),
    "lime": (112, 186, 42),
    "pink": (232, 148, 176),
    "gray": (92, 92, 96),
    "light_gray": (176, 176, 172),
    "cyan": (42, 138, 148),
    "purple": (132, 62, 186),
    "blue": (58, 72, 176),
    "brown": (122, 82, 52),
    "green": (78, 112, 38),
    "red": (168, 48, 42),
    "black": (38, 38, 42),
}

PLANTS = {
    "short_grass", "tall_grass_bottom", "tall_grass_top", "fern", "large_fern_bottom",
    "large_fern_top", "dead_bush", "dandelion", "poppy", "blue_orchid", "allium",
    "azure_bluet", "red_tulip", "orange_tulip", "white_tulip", "pink_tulip",
    "oxeye_daisy", "cornflower", "lily_of_the_valley", "wither_rose",
    "sunflower_front", "sunflower_back", "lilac_top", "lilac_bottom",
    "rose_bush_top", "rose_bush_bottom", "peony_top", "peony_bottom",
    "torchflower", "open_eyeblossom", "closed_eyeblossom", "pink_petals", "wildflowers",
    "oak_sapling", "spruce_sapling", "birch_sapling", "jungle_sapling", "acacia_sapling",
    "dark_oak_sapling", "cherry_sapling", "pale_oak_sapling", "mangrove_propagule",
    "vine", "glow_lichen", "lily_pad", "hanging_roots", "spore_blossom",
    "sugar_cane", "brown_mushroom", "red_mushroom",
}

DISPLAY = {
    "gui": {"rotation": [30, 225, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
    "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
    "fixed": {"rotation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
    "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "thirdperson_lefthand": {"rotation": [75, 225, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [0.40, 0.40, 0.40]},
    "firstperson_lefthand": {"rotation": [0, 225, 0], "scale": [0.40, 0.40, 0.40]},
}


def seed_of(name: str) -> int:
    value = 2166136261
    for char in name:
        value ^= ord(char)
        value = (value * 16777619) & 0xFFFFFFFF
    return value


def periodic_noise(size: int, cells: int, seed: int) -> np.ndarray:
    cells = max(2, cells)
    grid = np.random.default_rng(seed).random((cells, cells))
    ys = np.arange(size) * cells / size
    xs = np.arange(size) * cells / size
    y0 = np.floor(ys).astype(np.int32) % cells
    x0 = np.floor(xs).astype(np.int32) % cells
    y1 = (y0 + 1) % cells
    x1 = (x0 + 1) % cells
    fy = ys - np.floor(ys)
    fx = xs - np.floor(xs)
    fy = (fy * fy * (3 - 2 * fy))[:, None]
    fx = (fx * fx * (3 - 2 * fx))[None, :]
    n00 = grid[y0][:, x0]
    n10 = grid[y1][:, x0]
    n01 = grid[y0][:, x1]
    n11 = grid[y1][:, x1]
    return (n00 * (1 - fy) + n10 * fy) * (1 - fx) + (n01 * (1 - fy) + n11 * fy) * fx


def fbm(size: int, seed: int, octaves: int = 5, base: int = 3) -> np.ndarray:
    total = np.zeros((size, size), dtype=np.float64)
    weight = 0.0
    amp = 1.0
    for octave in range(octaves):
        cells = base * (2 ** octave)
        if cells > size // 2:
            break
        total += amp * periodic_noise(size, cells, seed + octave * 97)
        weight += amp
        amp *= 0.55
    return total / weight


def worley(size: int, cells: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    points = []
    ids = []
    index = 0
    for y in range(cells):
        for x in range(cells):
            points.append(((x + rng.random()) / cells, (y + rng.random()) / cells))
            ids.append(index)
            index += 1
    pts = np.asarray(points)
    ys = (np.arange(size) + 0.5) / size
    xs = (np.arange(size) + 0.5) / size
    nearest = np.empty((size, size))
    border = np.empty((size, size))
    cell = np.empty((size, size), dtype=np.int32)
    chunk = 32
    for y0 in range(0, size, chunk):
        y1 = min(size, y0 + chunk)
        dy = np.abs(ys[y0:y1][:, None, None] - pts[None, None, :, 1])
        dx = np.abs(xs[None, :, None] - pts[None, None, :, 0])
        dy = np.minimum(dy, 1.0 - dy)
        dx = np.minimum(dx, 1.0 - dx)
        dist = np.sqrt(dx * dx + dy * dy)
        order = np.argpartition(dist, 2, axis=2)
        first = order[:, :, 0]
        second = order[:, :, 1]
        d1 = np.take_along_axis(dist, first[:, :, None], axis=2)[:, :, 0]
        d2 = np.take_along_axis(dist, second[:, :, None], axis=2)[:, :, 0]
        swap = d1 > d2
        d1_fixed = np.where(swap, d2, d1)
        d2_fixed = np.where(swap, d1, d2)
        id1 = np.where(swap, second, first)
        nearest[y0:y1] = d1_fixed
        border[y0:y1] = d2_fixed - d1_fixed
        cell[y0:y1] = id1
    return nearest, border, cell


def tint(base: np.ndarray, color: tuple[int, int, int], contrast: float = 1.0) -> np.ndarray:
    shade = (base - 0.5) * contrast + 0.72
    rgb = np.zeros(base.shape + (3,), dtype=np.float64)
    for channel, value in enumerate(color):
        rgb[:, :, channel] = shade * value
    return np.clip(rgb, 0, 255)


def save_rgb(path: Path, array: np.ndarray, alpha: np.ndarray | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rgb = np.clip(array, 0, 255).astype(np.uint8)
    if alpha is None:
        Image.fromarray(rgb, "RGB").save(path, optimize=True)
        return
    image = np.dstack([rgb, np.clip(alpha, 0, 255).astype(np.uint8)])
    Image.fromarray(image, "RGBA").save(path, optimize=True)


def style_array(name: str, size: int = SIZE) -> tuple[np.ndarray, np.ndarray | None]:
    kind = classify(name)
    seed = seed_of(name)
    detail = fbm(size, seed, 5, 3)
    fine = fbm(size, seed + 3, 3, 8)
    if kind == "leaves":
        return leaf_texture(name, size)
    if kind == "plant":
        return plant_image(name, size)
    if kind == "log_side":
        return bark(name, size, vertical=True), None
    if kind == "log_top":
        return log_top(name, size), None
    if kind == "planks":
        return planks(name, size), None
    if kind == "cobble":
        return cobble(name, size, (128, 126, 122)), None
    if kind == "bricks":
        return bricks(name, size, brick_color(name)), None
    if kind == "sand":
        return grains(name, size, sand_color(name), 18), None
    if kind == "dirt":
        return dirt(name, size), None
    if kind == "grass_top":
        return grass_top(size, seed), None
    if kind == "overlay":
        return overlay(size, seed)
    if kind == "grass_side":
        return grass_side(size, seed), None
    if kind == "ore":
        return ore(name, size), None
    if kind == "metal":
        return metal(name, size), None
    if kind == "wool":
        return wool(name, size), None
    if kind == "concrete":
        color = color_from_name(name, (150, 150, 150))
        return tint(0.5 + detail * 0.22 + fine * 0.08, color, 0.35), None
    if kind == "terracotta":
        color = color_from_name(name, (152, 92, 68))
        return tint(0.48 + detail * 0.35, color, 0.55), None
    if kind == "glass":
        return glass(name, size)
    if kind == "ice":
        rgb = tint(0.62 + detail * 0.25, (198, 224, 232), 0.4)
        cracks = np.where(np.abs(detail - 0.5) < 0.015, 80, 0)
        rgb[:, :, 2] = np.clip(rgb[:, :, 2] + cracks, 0, 255)
        alpha = np.full((size, size), 150)
        return rgb, alpha
    if kind == "deepslate":
        return layered(size, seed, (58, 58, 64), horizontal=True), None
    if kind == "netherrack":
        return porous(size, seed, (148, 62, 52)), None
    if kind == "obsidian":
        rgb = tint(0.25 + detail * 0.18, (28, 22, 38), 0.8)
        sheen = np.clip((fine - 0.72) * 500, 0, 90)
        rgb[:, :, 0] += sheen * 0.4
        rgb[:, :, 2] += sheen
        return rgb, None
    if kind == "marble":
        return marble(size, seed), None
    if kind == "slate":
        return layered(size, seed, (70, 78, 88), horizontal=True), None
    if kind == "sandstone":
        rgb = layered(size, seed, (214, 196, 148), horizontal=True)
        return rgb * 0.92 + grains(name, size, (214, 196, 148), 10) * 0.08, None
    return stone(name, size), None


def classify(name: str) -> str:
    if name in ("marble",):
        return "marble"
    if name in ("slate", "deepslate", "polished_deepslate", "cobbled_deepslate"):
        return "deepslate"
    if name in PLANTS or "sapling" in name or name.endswith("_vine") or "mushroom" == name[-8:]:
        return "plant"
    if "leaves" in name:
        return "leaves"
    if name.endswith("_log_top") or name.endswith("_stem_top") or "log_top" in name:
        return "log_top"
    if "log" in name or name.endswith("_stem") or "bark" in name:
        return "log_side"
    if "planks" in name or name.endswith("_hyphae"):
        return "planks"
    if "cobble" in name or name in ("gravel",):
        return "cobble"
    if "brick" in name or name.endswith("_tiles") or "cut_" in name:
        return "bricks"
    if "sandstone" in name:
        return "sandstone"
    if "sand" in name:
        return "sand"
    if name in ("grass_block_top", "podzol_top", "mycelium_top"):
        return "grass_top"
    if name.endswith("_overlay"):
        return "overlay"
    if "grass_block_side" in name or name in ("podzol_side", "mycelium_side", "dirt_path_side"):
        return "grass_side"
    if "door" in name or "trapdoor" in name or "_fence" in name or "sign" in name:
        return "planks" if "iron" not in name else "metal"
    if "ore" in name or name.startswith("raw_"):
        return "ore"
    if any(token in name for token in ("iron_block", "gold_block", "diamond_block", "emerald_block", "netherite", "copper_block", "lapis_block", "redstone_block", "coal_block", "amethyst_block")):
        return "metal"
    if "wool" in name or "carpet" in name:
        return "wool"
    if "concrete" in name:
        return "concrete"
    if "terracotta" in name or name == "clay":
        return "terracotta"
    if "glass" in name or name == "ice" or "ice" in name and "packed" not in name:
        return "glass" if "glass" in name else "ice"
    if "obsidian" in name:
        return "obsidian"
    if "netherrack" in name or name == "netherrack":
        return "netherrack"
    if name in ("dirt", "coarse_dirt", "rooted_dirt", "mud", "farmland", "farmland_moist", "dirt_path_top"):
        return "dirt"
    if "sandstone" in name:
        return "sandstone"
    if "deepslate" in name:
        return "deepslate"
    return "stone"


def color_from_name(name: str, default: tuple[int, int, int]) -> tuple[int, int, int]:
    for color, rgb in COLORS.items():
        if color in name:
            return rgb
    return default


def leaf_color(name: str) -> tuple[int, int, int]:
    if "spruce" in name:
        return (28, 58, 38)
    if "birch" in name:
        return (92, 132, 62)
    if "cherry" in name:
        return (232, 168, 186)
    if "azalea" in name:
        return (78, 122, 58)
    if "mangrove" in name:
        return (58, 92, 42)
    if "acacia" in name:
        return (82, 122, 28)
    if "dark_oak" in name:
        return (32, 58, 18)
    if "jungle" in name:
        return (42, 110, 28)
    if "pale" in name:
        return (176, 186, 170)
    if "warped" in name:
        return (42, 130, 122)
    if "crimson" in name:
        return (148, 32, 52)
    return (62, 110, 42)


def brick_color(name: str) -> tuple[int, int, int]:
    if "nether" in name and "red" in name:
        return (92, 18, 22)
    if "nether" in name:
        return (48, 24, 32)
    if "mud" in name:
        return (142, 108, 82)
    if "deepslate" in name or "tile" in name:
        return (72, 72, 78)
    if "end" in name or "purpur" in name:
        return (168, 132, 168)
    if "prismarine" in name:
        return (78, 152, 142)
    if "sand" in name:
        return (214, 196, 148)
    return (168, 96, 78)


def sand_color(name: str) -> tuple[int, int, int]:
    if "red" in name:
        return (188, 102, 58)
    if "soul" in name:
        return (78, 62, 52)
    return (214, 202, 156)


def shade_color(shade: np.ndarray, color: tuple[int, int, int]) -> np.ndarray:
    """Paint a luminance map with one material color. Highlights warm slightly, they do not shift hue."""
    tone = np.array(color, dtype=np.float64)
    tone = tone / max(float(tone.mean()), 1.0)
    level = shade * float(np.mean(color))
    rgb = level[:, :, None] * tone
    warm = np.clip(shade - 0.92, 0, None)
    rgb[:, :, 0] += warm * 12
    rgb[:, :, 2] -= warm * 8
    return np.clip(rgb, 0, 255)


def stone(name: str, size: int) -> np.ndarray:
    seed = seed_of(name)
    detail = fbm(size, seed, 5, 3)
    fine = fbm(size, seed + 9, 3, 14)
    color = (148, 144, 136)
    if "granite" in name:
        color = (168, 122, 104)
    elif "diorite" in name:
        color = (214, 212, 206)
    elif "andesite" in name:
        color = (136, 136, 134)
    elif "tuff" in name:
        color = (128, 126, 112)
    elif "calcite" in name:
        color = (226, 224, 216)
    elif "basalt" in name:
        color = (72, 72, 76)
    elif "blackstone" in name:
        color = (46, 44, 48)
    elif "end_stone" in name:
        color = (214, 210, 156)
    elif "prismarine" in name:
        color = (88, 150, 140)
    elif "mossy" in name:
        color = (104, 118, 84)
    shade = 0.86 + (detail - 0.5) * 0.28 + (fine - 0.5) * 0.1
    crack = (np.abs(fbm(size, seed + 4, 4, 3) - 0.5) < 0.008) & (detail > 0.55)
    shade = np.where(crack, shade * 0.72, shade)
    return shade_color(shade, color)


def cobble(name: str, size: int, color: tuple[int, int, int]) -> np.ndarray:
    _, border, cell = worley(size, 5, seed_of(name))
    brightness = 0.78 + np.random.default_rng(seed_of(name) + 5).random(36) * 0.32
    grit = fbm(size, seed_of(name) + 2, 3, 10)
    shade = brightness[cell % 36] * (0.94 + (grit - 0.5) * 0.12)
    shade = np.where(border < 0.007, shade * 0.8, shade)
    return shade_color(shade, color)


def bricks(name: str, size: int, color: tuple[int, int, int]) -> np.ndarray:
    rows = 8
    rng = np.random.default_rng(seed_of(name))
    mortar = max(2, size // 28)
    row_h = size // rows
    ys = np.arange(size)
    xs = np.arange(size)
    row = ys // row_h
    local_y = ys % row_h
    shift = np.where(row % 2 == 0, 0, row_h // 2)
    local_x = (xs[None, :] + shift[:, None]) % (row_h * 2)
    brick = (local_y[:, None] > mortar) & (local_y[:, None] < row_h - 1) & (local_x > mortar) & (local_x < row_h * 2 - mortar)
    grain = fbm(size, seed_of(name), 4, 6)
    bright = 0.9 + rng.random((rows, 8)) * 0.16
    brick_row = np.clip(row, 0, rows - 1)
    brick_col = ((xs[None, :] + shift[:, None]) // (row_h * 2)) % 8
    shade = bright[brick_row[:, None], brick_col] * (0.94 + (grain - 0.5) * 0.12)
    shade = np.where(brick, shade, 0.42)
    return shade_color(shade, color)


def planks(name: str, size: int) -> np.ndarray:
    if "spruce" in name:
        color = (118, 88, 54)
    elif "birch" in name:
        color = (198, 176, 128)
    elif "jungle" in name:
        color = (156, 110, 72)
    elif "acacia" in name:
        color = (176, 102, 62)
    elif "dark_oak" in name:
        color = (78, 52, 30)
    elif "cherry" in name:
        color = (198, 150, 140)
    elif "mangrove" in name:
        color = (124, 64, 54)
    elif "crimson" in name:
        color = (124, 54, 74)
    elif "warped" in name:
        color = (58, 112, 102)
    elif "bamboo" in name:
        color = (186, 156, 78)
    elif "pale" in name:
        color = (188, 176, 162)
    else:
        color = (164, 122, 72)
    seed = seed_of(name)
    grain = fbm(size, seed, 4, 3)
    grain = np.repeat(grain.mean(axis=1)[:, None], size, axis=1)
    fine = fbm(size, seed + 2, 2, 12)
    ys = np.arange(size)
    boards = size // 4
    shade = 0.9 + (grain - 0.5) * 0.22 + (fine - 0.5) * 0.06
    shade = shade * (0.94 + ((ys // boards) % 2)[:, None] * 0.08)
    shade[(ys % boards) < max(1, size // 80)] *= 0.62
    return shade_color(shade, color)


def bark(name: str, size: int, vertical: bool) -> np.ndarray:
    if "spruce" in name:
        color = (92, 72, 46)
    elif "birch" in name:
        color = (214, 208, 196)
    elif "cherry" in name:
        color = (92, 58, 62)
    elif "dark_oak" in name:
        color = (58, 44, 30)
    elif "acacia" in name:
        color = (118, 108, 96)
    elif "jungle" in name:
        color = (102, 78, 46)
    elif "mangrove" in name:
        color = (86, 62, 48)
    elif "crimson" in name:
        color = (118, 52, 68)
    elif "warped" in name:
        color = (62, 98, 96)
    elif "pale" in name:
        color = (186, 178, 166)
    else:
        color = (108, 82, 52)
    seed = seed_of(name)
    coarse = fbm(size, seed, 4, 2)
    axis = 0 if vertical else 1
    ridges = np.repeat(coarse.mean(axis=axis, keepdims=True), size, axis=axis)
    fine = fbm(size, seed + 3, 2, 8)
    shade = 0.78 + (ridges - 0.5) * 0.4 + (fine - 0.5) * 0.1
    shade = np.where(ridges < np.quantile(ridges, 0.18), shade * 0.48, shade)
    return shade_color(shade, color)


def log_top(name: str, size: int) -> np.ndarray:
    color = (176, 140, 88)
    if "birch" in name:
        color = (206, 186, 142)
    if "spruce" in name:
        color = (132, 102, 64)
    if "dark_oak" in name:
        color = (98, 74, 46)
    if "cherry" in name:
        color = (186, 142, 128)
    if "crimson" in name:
        color = (142, 74, 88)
    if "warped" in name:
        color = (92, 138, 128)
    seed = seed_of(name)
    yy, xx = np.mgrid[0:size, 0:size]
    warp = fbm(size, seed, 3, 4)
    dist = np.sqrt((xx - size / 2) ** 2 + (yy - size / 2) ** 2) / (size / 2)
    dist = dist + (warp - 0.5) * 0.07
    rings = 0.5 + 0.5 * np.sin(dist * 13 + warp * 8)
    grain = fbm(size, seed + 2, 3, 6)
    shade = 0.9 + (rings - 0.5) * 0.07 + (grain - 0.5) * 0.14
    shade = np.where(dist > 0.92, shade * 0.7, shade)
    return shade_color(shade, color)


def grains(name: str, size: int, color: tuple[int, int, int], cells: int) -> np.ndarray:
    seed = seed_of(name)
    fine = fbm(size, seed, 3, max(8, cells))
    mid = fbm(size, seed + 1, 3, 4)
    shade = 0.9 + (fine - 0.5) * 0.16 + (mid - 0.5) * 0.08
    return shade_color(shade, color)


def dirt(name: str, size: int) -> np.ndarray:
    color = (126, 88, 58)
    if "mud" in name:
        color = (74, 62, 56)
    if "rooted" in name:
        color = (118, 86, 58)
    if "coarse" in name:
        color = (112, 80, 52)
    seed = seed_of(name)
    clump = fbm(size, seed, 5, 4)
    fine = fbm(size, seed + 2, 3, 12)
    shade = 0.78 + (clump - 0.5) * 0.36 + (fine - 0.5) * 0.12
    shade = np.where(fine > 0.78, shade * 0.7, shade)
    if "farmland" in name:
        ys = np.arange(size)
        shade = shade.copy()
        shade[(ys % (size // 4)) < 3] *= 0.55
    return shade_color(shade, color)


def grass_top(size: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    image = Image.new("RGB", (size, size), (62, 88, 38))
    draw = ImageDraw.Draw(image)
    for _ in range(size * 22):
        x = int(rng.integers(0, size))
        y = int(rng.integers(0, size))
        length = int(rng.integers(3, 11))
        angle = float(rng.uniform(0, np.pi * 2))
        x2 = x + int(np.cos(angle) * length)
        y2 = y + int(np.sin(angle) * length)
        green = int(rng.integers(78, 146))
        color = (int(green * 0.55), green, int(green * 0.3))
        draw.line((x, y, x2, y2), fill=color, width=1)
    shade = 0.9 + (fbm(size, seed, 3, 2) - 0.5) * 0.16
    return np.clip(np.asarray(image).astype(np.float64) * shade[:, :, None], 0, 255)


def leaf_texture(name: str, size: int) -> tuple[np.ndarray, np.ndarray]:
    color = np.array(leaf_color(name), dtype=np.float64)
    rng = np.random.default_rng(seed_of(name))
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    for _ in range(70):
        cx = float(rng.uniform(-4, size + 4))
        cy = float(rng.uniform(-4, size + 4))
        length = float(rng.uniform(size * 0.1, size * 0.22))
        width = length * float(rng.uniform(0.28, 0.42))
        angle = float(rng.uniform(0, np.pi * 2))
        tip = (cx + np.cos(angle) * length, cy + np.sin(angle) * length)
        base = (cx - np.cos(angle) * length * 0.35, cy - np.sin(angle) * length * 0.35)
        left = (cx + np.cos(angle + 1.6) * width, cy + np.sin(angle + 1.6) * width)
        right = (cx + np.cos(angle - 1.6) * width, cy + np.sin(angle - 1.6) * width)
        scale = float(rng.uniform(0.78, 1.15))
        fill = tuple(int(np.clip(channel * scale, 0, 255)) for channel in color)
        draw.polygon([tip, left, base, right], fill=fill + (210,))
    array = np.asarray(image).astype(np.float64)
    return array[:, :, :3], array[:, :, 3]


def overlay(size: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    fringe = np.clip(np.linspace(1, 0, size)[:, None] * 1.6, 0, 1) ** 1.4
    detail = fbm(size, seed, 3, 6)
    rgb = tint(0.75 + detail * 0.2, (210, 220, 200), 0.1)
    alpha = fringe * (180 + detail * 40)
    alpha = np.where(fringe < 0.08, 0, alpha)
    return rgb, alpha


def grass_side(size: int, seed: int) -> np.ndarray:
    soil = dirt("grass_side_soil", size)
    fringe = np.linspace(1, 0, size)[:, None]
    fringe = np.clip(fringe * 1.35, 0, 1) ** 0.65
    green = grass_top(size, seed)
    alpha = fringe[:, :, None]
    return soil * (1 - alpha) + green * alpha


def ore(name: str, size: int) -> np.ndarray:
    if "nether" in name and "gold" in name:
        host = porous(size, seed_of(name), (148, 62, 52))
    elif "deepslate" in name:
        host = layered(size, seed_of(name), (58, 58, 64), True)
    elif "nether" in name or "quartz" in name:
        host = porous(size, seed_of(name), (128, 68, 64))
    else:
        host = stone(name + "_host", size)
    if "diamond" in name:
        gem = (92, 232, 214)
    elif "emerald" in name:
        gem = (62, 214, 92)
    elif "gold" in name or "quartz" in name:
        gem = (232, 196, 72)
    elif "iron" in name:
        gem = (196, 168, 148)
    elif "copper" in name:
        gem = (196, 112, 72)
    elif "lapis" in name:
        gem = (48, 78, 196)
    elif "redstone" in name:
        gem = (176, 28, 28)
    elif "coal" in name or "debris" in name:
        gem = (42, 42, 46)
    else:
        gem = (220, 220, 220)
    fine = fbm(size, seed_of(name) + 19, 3, 7)
    clusters = fine > 0.78
    host = host.copy()
    host[clusters] = np.array(gem)
    spark = (fine > 0.86)
    host[spark] = np.clip(np.array(gem) + 40, 0, 255)
    return host


def metal(name: str, size: int) -> np.ndarray:
    if "gold" in name:
        color = (232, 186, 54)
    elif "diamond" in name:
        color = (92, 230, 214)
    elif "emerald" in name:
        color = (48, 196, 92)
    elif "netherite" in name:
        color = (62, 56, 64)
    elif "copper" in name and "oxidized" in name:
        color = (72, 142, 102)
    elif "copper" in name and "weathered" in name:
        color = (98, 148, 92)
    elif "exposed_copper" in name:
        color = (168, 122, 92)
    elif "copper" in name:
        color = (198, 118, 78)
    elif "lapis" in name:
        color = (42, 72, 176)
    elif "redstone" in name:
        color = (168, 28, 24)
    elif "coal" in name:
        color = (36, 36, 38)
    elif "amethyst" in name:
        color = (168, 122, 214)
    else:
        color = (196, 196, 198)
    detail = fbm(size, seed_of(name), 5, 3)
    brush = np.repeat(detail.mean(axis=1)[:, None], size, axis=1)
    fine = fbm(size, seed_of(name) + 2, 2, 12)
    fine = np.repeat(fine.mean(axis=1)[:, None], size, axis=1)
    shade = 0.82 + (brush - 0.5) * 0.2 + (fine - 0.5) * 0.06
    band = np.exp(-((np.linspace(-1, 1, size) - 0.2) ** 2) / 0.18)[:, None]
    shade = shade * (0.9 + 0.16 * band)
    return shade_color(shade, color)


def wool(name: str, size: int) -> np.ndarray:
    color = color_from_name(name, (236, 236, 236))
    fiber = fbm(size, seed_of(name), 4, 10)
    return tint(0.7 + fiber * 0.22, color, 0.25)


def glass(name: str, size: int) -> tuple[np.ndarray, np.ndarray]:
    color = color_from_name(name, (210, 224, 226)) if "stained" in name or any(c in name for c in COLORS) else (214, 228, 230)
    if name.startswith("glass") or name == "glass":
        color = (214, 228, 230)
    detail = fbm(size, seed_of(name), 3, 2)
    rgb = shade_color(0.9 + (detail - 0.5) * 0.08, color)
    alpha = np.full((size, size), 70) + (detail - 0.5) * 24
    return rgb, alpha


def marble(size: int, seed: int) -> np.ndarray:
    detail = fbm(size, seed, 5, 2)
    veins = np.abs(fbm(size, seed + 8, 4, 2) - 0.5) < 0.018
    shade = 0.96 + (detail - 0.5) * 0.08
    shade = np.where(veins, shade * 0.72, shade)
    return shade_color(shade, (228, 226, 220))


def layered(size: int, seed: int, color: tuple[int, int, int], horizontal: bool) -> np.ndarray:
    detail = fbm(size, seed, 4, 3)
    bands = fbm(size, seed + 7, 3, 2)
    axis = 1 if horizontal else 0
    bands = np.repeat(bands.mean(axis=axis, keepdims=True), size, axis=axis)
    shade = 0.74 + (detail - 0.5) * 0.22 + (bands - 0.5) * 0.16
    return shade_color(np.clip(shade, 0.35, 1.15), color)


def porous(size: int, seed: int, color: tuple[int, int, int]) -> np.ndarray:
    nearest, _, _ = worley(size, 16, seed)
    detail = fbm(size, seed, 3, 5)
    shade = 0.82 + (detail - 0.5) * 0.2
    shade = np.where(nearest < 0.016, shade * 0.64, shade)
    return shade_color(shade, color)


def plant_image(name: str, size: int) -> tuple[np.ndarray, np.ndarray]:
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    if "sapling" in name or "propagule" in name:
        draw_tree(draw, size, leaf_color(name), (92, 64, 36))
    elif "mushroom" in name and "red" in name:
        draw.ellipse((size * 0.2, size * 0.15, size * 0.8, size * 0.55), fill=(176, 42, 36, 255))
        draw.rectangle((size * 0.42, size * 0.45, size * 0.58, size * 0.9), fill=(230, 220, 200, 255))
        draw.ellipse((size * 0.32, size * 0.28, size * 0.42, size * 0.4), fill=(255, 246, 230, 255))
    elif "mushroom" in name:
        draw.ellipse((size * 0.22, size * 0.18, size * 0.78, size * 0.5), fill=(122, 92, 64, 255))
        draw.rectangle((size * 0.44, size * 0.42, size * 0.56, size * 0.88), fill=(214, 204, 184, 255))
    elif "lily_pad" in name:
        draw.ellipse((4, size * 0.25, size - 4, size * 0.8), fill=(48, 120, 58, 230))
        draw.polygon([(size * 0.5, size * 0.25), (size * 0.62, size * 0.52), (size * 0.5, size * 0.8)], fill=(0, 0, 0, 0))
    elif any(token in name for token in ("dandelion", "sunflower", "torchflower")):
        draw_flower(draw, size, (236, 196, 42), (72, 120, 48))
    elif any(token in name for token in ("poppy", "rose", "tulip", "wither")):
        petal = (168, 36, 42) if "wither" not in name else (42, 36, 42)
        if "orange" in name:
            petal = (214, 122, 36)
        if "pink" in name:
            petal = (232, 150, 176)
        if "white" in name:
            petal = (236, 236, 232)
        draw_flower(draw, size, petal, (62, 110, 52))
    elif any(token in name for token in ("orchid", "cornflower", "allium", "azure")):
        petal = (92, 122, 214) if "orchid" in name or "cornflower" in name else (196, 126, 214)
        if "azure" in name:
            petal = (236, 236, 236)
        draw_flower(draw, size, petal, (62, 110, 52))
    elif "fern" in name or "grass" in name or "bush" in name or "roots" in name or "vine" in name or "lichen" in name or "cane" in name:
        draw_blades(draw, size, (70, 120, 52) if "dead" not in name and "roots" not in name else (128, 104, 72))
    else:
        draw_blades(draw, size, (64, 112, 48))
        if "petal" in name or "blossom" in name or "lilac" in name or "peony" in name or "wild" in name:
            draw_flower(draw, size, (186, 142, 196), (64, 112, 48))
    array = np.asarray(image).astype(np.float64)
    return array[:, :, :3], array[:, :, 3]


def draw_blades(draw: ImageDraw.ImageDraw, size: int, color: tuple[int, int, int]) -> None:
    rng = np.random.default_rng(seed_of(str(color)))
    for index in range(14):
        x = int(size * (0.15 + 0.7 * rng.random()))
        width = max(2, size // 28)
        lean = int(rng.integers(-size // 6, size // 6))
        top = int(size * rng.uniform(0.05, 0.35))
        shade = tuple(int(channel * rng.uniform(0.75, 1.05)) for channel in color)
        draw.line((x, size - 2, x + lean, top), fill=shade + (255,), width=width)


def draw_flower(draw: ImageDraw.ImageDraw, size: int, petal: tuple[int, int, int], leaf: tuple[int, int, int]) -> None:
    draw.line((size // 2, size * 0.45, size // 2, size - 2), fill=leaf + (255,), width=max(2, size // 32))
    center = (size // 2, int(size * 0.38))
    radius = size // 7
    for angle in range(0, 360, 45):
        rad = np.deg2rad(angle)
        cx = center[0] + int(np.cos(rad) * radius * 1.5)
        cy = center[1] + int(np.sin(rad) * radius * 1.15)
        draw.ellipse((cx - radius, cy - radius // 1.2, cx + radius, cy + radius // 1.2), fill=petal + (255,))
    draw.ellipse((center[0] - radius // 2, center[1] - radius // 2, center[0] + radius // 2, center[1] + radius // 2), fill=(236, 196, 72, 255))


def draw_tree(draw: ImageDraw.ImageDraw, size: int, leaf: tuple[int, int, int], trunk: tuple[int, int, int]) -> None:
    draw.rectangle((size * 0.44, size * 0.55, size * 0.56, size * 0.95), fill=trunk + (255,))
    draw.ellipse((size * 0.18, size * 0.18, size * 0.82, size * 0.68), fill=leaf + (255,))
    draw.ellipse((size * 0.28, size * 0.08, size * 0.72, size * 0.48), fill=tuple(min(255, c + 20) for c in leaf) + (255,))


def material_texture(name: str) -> np.ndarray:
    lookup = {
        "stone": lambda: stone("stone", SIZE),
        "cobblestone": lambda: cobble("cobblestone", SIZE, (136, 134, 130)),
        "deepslate": lambda: layered(SIZE, seed_of("deepslate"), (64, 66, 72), True),
        "oak": lambda: planks("oak_planks", SIZE),
        "spruce": lambda: planks("spruce_planks", SIZE),
        "sandstone": lambda: layered(SIZE, seed_of("sandstone"), (214, 198, 150), True),
        "brick": lambda: bricks("bricks", SIZE, (168, 96, 78)),
        "dirt": lambda: dirt("dirt", SIZE),
        "marble": lambda: marble(SIZE, seed_of("marble")),
        "slate": lambda: layered(SIZE, seed_of("slate"), (62, 70, 82), True),
    }
    return lookup[name]()


def boxes_for(shape: str) -> list[tuple[int, int, int, int, int, int]]:
    if shape == "slope":
        return [(0, 0, i, 16, i + 1, i + 1) for i in range(16)]
    if shape == "steep_slope":
        return [(0, 0, i, 16, (i + 1) * 2, i + 1) for i in range(8)] + [(0, 0, 8, 16, 16, 16)]
    if shape == "wedge":
        return [(0, 0, i, 16, max(1, (i + 1) // 2), i + 1) for i in range(16)]
    if shape == "vertical_slab":
        return [(0, 0, 0, 16, 16, 8)]
    if shape == "pillar":
        return [(3, 0, 3, 13, 2, 13), (5, 2, 5, 11, 14, 11), (3, 14, 3, 13, 16, 13)]
    if shape == "beam":
        return [(5, 0, 5, 11, 16, 11)]
    if shape == "plate":
        return [(0, 0, 0, 16, 2, 16)]
    if shape == "arch":
        return [
            (0, 0, 0, 3, 10, 16),
            (13, 0, 0, 16, 10, 16),
            (3, 10, 0, 6, 13, 16),
            (10, 10, 0, 13, 13, 16),
            (6, 13, 0, 10, 16, 16),
            (2, 9, 0, 5, 12, 16),
            (11, 9, 0, 14, 12, 16),
        ]
    step = 2
    count = 16 // step
    boxes = []
    for gz in range(count):
        for gx in range(count):
            if shape == "inner_corner":
                height = min(16, (max(gx, gz) + 1) * step)
            else:
                height = min(16, (min(gx, gz) + 1) * step)
            boxes.append((gx * step, 0, gz * step, (gx + 1) * step, height, (gz + 1) * step))
    return boxes


def element(box: tuple[int, int, int, int, int, int]) -> dict:
    x0, y0, z0, x1, y1, z1 = box
    def uv_face(u0, v0, u1, v1):
        return [u0, v0, u1, v1]

    faces = {
        "down": {"uv": uv_face(x0, 16 - z1, x1, 16 - z0), "texture": "#all"},
        "up": {"uv": uv_face(x0, z0, x1, z1), "texture": "#all"},
        "north": {"uv": uv_face(16 - x1, 16 - y1, 16 - x0, 16 - y0), "texture": "#all"},
        "south": {"uv": uv_face(x0, 16 - y1, x1, 16 - y0), "texture": "#all"},
        "west": {"uv": uv_face(z0, 16 - y1, z1, 16 - y0), "texture": "#all"},
        "east": {"uv": uv_face(16 - z1, 16 - y1, 16 - z0, 16 - y0), "texture": "#all"},
    }
    culls = {
        "down": y0 == 0,
        "up": y1 == 16,
        "north": z0 == 0,
        "south": z1 == 16,
        "west": x0 == 0,
        "east": x1 == 16,
    }
    for face, enabled in culls.items():
        if enabled:
            faces[face]["cullface"] = face
    return {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n")


def block_model(shape: str, texture: str) -> dict:
    return {
        "ambientocclusion": True,
        "textures": {"all": texture, "particle": texture},
        "elements": [element(box) for box in boxes_for(shape)],
        "display": DISPLAY,
    }


def facing_blockstate(model: str) -> dict:
    return {
        "variants": {
            "facing=north": {"model": model},
            "facing=south": {"model": model, "y": 180},
            "facing=west": {"model": model, "y": 270},
            "facing=east": {"model": model, "y": 90},
        }
    }


def axis_blockstate(model: str) -> dict:
    return {
        "variants": {
            "axis=y": {"model": model},
            "axis=z": {"model": model, "x": 90},
            "axis=x": {"model": model, "x": 90, "y": 90},
        }
    }


def plate_blockstate(model: str) -> dict:
    # Rotations move the floor plate onto the support face. They match ShapeGeometry in Java.
    return {
        "variants": {
            "facing=up": {"model": model},
            "facing=down": {"model": model, "x": 180},
            "facing=north": {"model": model, "x": 90},
            "facing=south": {"model": model, "x": 270},
            "facing=west": {"model": model, "x": 90, "y": 270},
            "facing=east": {"model": model, "x": 90, "y": 90},
        }
    }


def shaped_recipe(pattern: list[str], ingredient: str, result: str, count: int) -> dict:
    return {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": pattern,
        "key": {"#": ingredient},
        "result": {"id": result, "count": count},
    }


def shapeless_recipe(ingredient: str, result: str, count: int) -> dict:
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "building",
        "ingredients": [ingredient],
        "result": {"id": result, "count": count},
    }


def loot(block_id: str) -> dict:
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1,
                "entries": [{"type": "minecraft:item", "name": block_id}],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }
        ],
    }


def title(name: str) -> str:
    return " ".join(part.capitalize() for part in name.split("_"))


def generate_mod_assets() -> None:
    lang = {}
    tags: dict[str, list[str]] = {"pickaxe": [], "axe": [], "shovel": []}
    buoyant = []
    for name, ingredient, tool in MATERIALS:
        texture_path = ASSETS / "assets" / "realism" / "textures" / "block" / f"{name}.png"
        save_rgb(texture_path, material_texture(name))
        texture = f"realism:block/{name}"
        if name in FULL_BLOCKS:
            block_id = f"realism:{name}"
            write_json(ASSETS / "assets" / "realism" / "models" / "block" / f"{name}.json", {
                "parent": "minecraft:block/cube_all",
                "textures": {"all": texture},
            })
            write_json(ASSETS / "assets" / "realism" / "blockstates" / f"{name}.json", {
                "variants": {"": {"model": f"realism:block/{name}"}},
            })
            write_json(ASSETS / "assets" / "realism" / "items" / f"{name}.json", {
                "model": {"type": "minecraft:model", "model": f"realism:block/{name}"},
            })
            write_json(ASSETS / "data" / "realism" / "loot_table" / "blocks" / f"{name}.json", loot(block_id))
            tags[tool].append(block_id)
            lang[f"block.realism.{name}"] = title(name)
        if name == "marble":
            write_json(ASSETS / "data" / "realism" / "recipe" / "marble.json", shaped_recipe(
                ["##", "##"], "minecraft:calcite", "realism:marble", 4
            ))
        if name == "slate":
            write_json(ASSETS / "data" / "realism" / "recipe" / "slate.json", shaped_recipe(
                ["##", "##"], "minecraft:cobbled_deepslate", "realism:slate", 4
            ))
        for shape in SHAPES:
            block = f"{name}_{shape}"
            block_id = f"realism:{block}"
            model = f"realism:block/{block}"
            write_json(ASSETS / "assets" / "realism" / "models" / "block" / f"{block}.json", block_model(shape, texture))
            if shape in ("pillar", "beam"):
                state = axis_blockstate(model)
            elif shape == "plate":
                state = plate_blockstate(model)
            else:
                state = facing_blockstate(model)
            write_json(ASSETS / "assets" / "realism" / "blockstates" / f"{block}.json", state)
            write_json(ASSETS / "assets" / "realism" / "items" / f"{block}.json", {
                "model": {"type": "minecraft:model", "model": model},
            })
            write_json(ASSETS / "data" / "realism" / "loot_table" / "blocks" / f"{block}.json", loot(block_id))
            tags[tool].append(block_id)
            lang[f"block.realism.{block}"] = f"{title(name)} {title(shape)}"
            if name in ("oak", "spruce"):
                buoyant.append(block_id)
            write_shape_recipe(name, shape, ingredient, block_id)
    for tool, values in tags.items():
        write_json(ASSETS / "data" / "minecraft" / "tags" / "block" / "mineable" / f"{tool}.json", {
            "replace": False,
            "values": values,
        })
    write_json(ASSETS / "data" / "realism" / "tags" / "block" / "buoyant.json", {
        "replace": False,
        "values": buoyant,
    })
    lang["itemGroup.realism"] = "Realism"
    write_json(ASSETS / "assets" / "realism" / "lang" / "en_us.json", lang)


def write_shape_recipe(name: str, shape: str, ingredient: str, block_id: str) -> None:
    path = ASSETS / "data" / "realism" / "recipe" / f"{name}_{shape}.json"
    if shape == "vertical_slab":
        payload = shaped_recipe(["#", "#", "#"], ingredient, block_id, 6)
    elif shape == "slope":
        payload = shaped_recipe(["# #", "###"], ingredient, block_id, 4)
    elif shape == "steep_slope":
        payload = shaped_recipe(["###", " # ", " # "], ingredient, block_id, 4)
    elif shape == "corner":
        payload = shaped_recipe(["#", "#", "##"], ingredient, block_id, 4)
    elif shape == "inner_corner":
        payload = shaped_recipe(["##", " #", " #"], ingredient, block_id, 4)
    elif shape == "pillar":
        payload = shaped_recipe(["# #", "# #"], ingredient, block_id, 4)
    elif shape == "beam":
        payload = shapeless_recipe(f"realism:{name}_pillar", block_id, 1)
    elif shape == "arch":
        payload = shaped_recipe(["###", "# #", "# #"], ingredient, block_id, 3)
    elif shape == "plate":
        payload = shapeless_recipe(f"realism:{name}_vertical_slab", block_id, 2)
    elif shape == "wedge":
        payload = shapeless_recipe(f"realism:{name}_slope", block_id, 2)
    else:
        return
    write_json(path, payload)


def vanilla_names() -> list[str]:
    jar_candidates = [
        Path.home() / ".gradle/caches/fabric-loom/26.3/minecraft-client.jar",
        Path("/home/ubuntu/.gradle/caches/fabric-loom/26.3/minecraft-client.jar"),
    ]
    for jar in jar_candidates:
        if not jar.exists():
            continue
        import zipfile
        with zipfile.ZipFile(jar) as archive:
            names = set(archive.namelist())
            prefix = "assets/minecraft/textures/block/"
            animated = set()
            for key in names:
                if not key.endswith(".png.mcmeta"):
                    continue
                meta = json.loads(archive.read(key))
                if "animation" in meta:
                    animated.add(key[:-len(".mcmeta")])
            found = []
            for key in names:
                if not key.startswith(prefix) or not key.endswith(".png"):
                    continue
                if key in animated:
                    continue
                found.append(key[len(prefix):-4])
        found.sort()
        print(f"vanilla block textures: {len(found)}")
        return found
    print("client jar unavailable; using built-in block names")
    return builtin_block_names()


def builtin_block_names() -> list[str]:
    names = [
        "stone", "cobblestone", "mossy_cobblestone", "stone_bricks", "mossy_stone_bricks",
        "cracked_stone_bricks", "chiseled_stone_bricks", "granite", "polished_granite",
        "diorite", "polished_diorite", "andesite", "polished_andesite", "deepslate",
        "cobbled_deepslate", "polished_deepslate", "deepslate_bricks", "deepslate_tiles",
        "tuff", "calcite", "dripstone_block", "sandstone", "smooth_sandstone", "cut_sandstone",
        "red_sandstone", "dirt", "coarse_dirt", "rooted_dirt", "mud", "packed_mud", "clay",
        "gravel", "sand", "red_sand", "soul_sand", "soul_soil", "grass_block_top",
        "grass_block_side", "grass_block_side_overlay", "podzol_top", "podzol_side",
        "mycelium_top", "mycelium_side", "farmland", "farmland_moist", "dirt_path_top",
        "dirt_path_side", "obsidian", "crying_obsidian", "netherrack", "basalt_side",
        "basalt_top", "blackstone", "gilded_blackstone", "polished_blackstone",
        "end_stone", "end_stone_bricks", "purpur_block", "prismarine", "dark_prismarine",
        "bricks", "nether_bricks", "red_nether_bricks", "mud_bricks", "iron_block",
        "gold_block", "diamond_block", "emerald_block", "copper_block", "exposed_copper",
        "weathered_copper", "oxidized_copper", "netherite_block", "lapis_block",
        "redstone_block", "coal_block", "amethyst_block", "raw_iron_block", "raw_gold_block",
        "raw_copper_block", "glowstone", "sea_lantern", "shroomlight", "moss_block",
        "snow", "packed_ice", "blue_ice", "honeycomb_block", "hay_block_side", "hay_block_top",
        "melon_side", "pumpkin_side", "pumpkin_top", "oak_leaves", "short_grass",
    ]
    for wood in WOODS:
        names += [f"{wood}_planks", f"{wood}_log", f"{wood}_log_top", f"stripped_{wood}_log", f"stripped_{wood}_log_top", f"{wood}_leaves"]
    ores = ("coal", "iron", "copper", "gold", "diamond", "emerald", "lapis", "redstone")
    for ore_name in ores:
        names += [f"{ore_name}_ore", f"deepslate_{ore_name}_ore"]
    for color in COLORS:
        names += [f"{color}_wool", f"{color}_concrete", f"{color}_concrete_powder", f"{color}_terracotta", f"{color}_stained_glass"]
    names += ["glass", "ice"]
    return names


def generate_vanilla() -> None:
    folder = ASSETS / "assets" / "minecraft" / "textures" / "block"
    for name in vanilla_names():
        rgb, alpha = style_array(name)
        save_rgb(folder / f"{name}.png", rgb, alpha)


def generate_items() -> None:
    folder = ASSETS / "assets" / "minecraft" / "textures" / "item"
    folder.mkdir(parents=True, exist_ok=True)
    specs = []
    for material, color in (
        ("wooden", (150, 112, 64)),
        ("stone", (128, 128, 128)),
        ("iron", (198, 198, 202)),
        ("golden", (232, 190, 64)),
        ("diamond", (96, 228, 216)),
        ("netherite", (72, 64, 72)),
        ("copper", (196, 118, 76)),
    ):
        for tool in ("sword", "pickaxe", "axe", "shovel", "hoe"):
            specs.append((f"{material}_{tool}", tool, color))
        if material != "copper":
            for armor in ("helmet", "chestplate", "leggings", "boots"):
                specs.append((f"{material}_{armor}", armor, color))
    for name, color in (
        ("iron_ingot", (198, 198, 202)),
        ("gold_ingot", (232, 190, 64)),
        ("copper_ingot", (196, 118, 76)),
        ("netherite_ingot", (72, 64, 72)),
        ("diamond", (96, 228, 216)),
        ("emerald", (54, 196, 92)),
        ("coal", (36, 36, 38)),
        ("charcoal", (48, 42, 40)),
        ("lapis_lazuli", (48, 82, 196)),
        ("amethyst_shard", (176, 132, 220)),
        ("quartz", (236, 232, 226)),
        ("raw_iron", (176, 150, 132)),
        ("raw_gold", (222, 176, 64)),
        ("raw_copper", (186, 112, 82)),
        ("apple", (176, 42, 36)),
        ("bread", (196, 148, 78)),
        ("carrot", (232, 142, 42)),
        ("potato", (196, 164, 96)),
        ("baked_potato", (176, 122, 62)),
        ("beef", (164, 72, 62)),
        ("cooked_beef", (122, 64, 42)),
        ("porkchop", (214, 156, 146)),
        ("cooked_porkchop", (168, 92, 62)),
        ("chicken", (232, 186, 170)),
        ("cooked_chicken", (176, 112, 64)),
        ("cod", (176, 140, 96)),
        ("salmon", (196, 92, 72)),
        ("cookie", (176, 122, 72)),
        ("stick", (150, 112, 64)),
    ):
        kind = "gem"
        if "ingot" in name:
            kind = "ingot"
        elif name in ("apple",):
            kind = "apple"
        elif name in ("bread", "cookie"):
            kind = "bread"
        elif name in ("carrot",):
            kind = "carrot"
        elif "potato" in name or name in ("beef", "cooked_beef", "porkchop", "cooked_porkchop", "chicken", "cooked_chicken", "cod", "salmon"):
            kind = "food"
        elif name == "stick":
            kind = "stick"
        elif name in ("coal", "charcoal", "raw_iron", "raw_gold", "raw_copper"):
            kind = "chunk"
        specs.append((name, kind, color))
    for name, kind, color in specs:
        image = draw_item(kind, color)
        image.save(folder / f"{name}.png", optimize=True)


def draw_item(kind: str, color: tuple[int, int, int]) -> Image.Image:
    image = Image.new("RGBA", (ITEM, ITEM), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    metal = color + (255,)
    dark = tuple(max(0, channel - 50) for channel in color) + (255,)
    if kind == "sword":
        draw.polygon([(32, 4), (40, 4), (38, 40), (34, 40)], fill=metal)
        draw.polygon([(24, 40), (40, 40), (40, 46), (24, 46)], fill=dark)
        draw.rectangle((30, 46, 34, 58), fill=(110, 78, 46, 255))
    elif kind == "pickaxe":
        draw.polygon([(8, 14), (56, 14), (50, 24), (14, 24)], fill=metal)
        draw.line((32, 22, 18, 58), fill=(110, 78, 46, 255), width=4)
    elif kind == "axe":
        draw.polygon([(30, 8), (52, 18), (48, 36), (28, 28)], fill=metal)
        draw.line((30, 24, 16, 58), fill=(110, 78, 46, 255), width=4)
    elif kind == "shovel":
        draw.polygon([(26, 6), (38, 6), (42, 22), (32, 30), (22, 22)], fill=metal)
        draw.line((32, 28, 32, 58), fill=(110, 78, 46, 255), width=4)
    elif kind == "hoe":
        draw.polygon([(18, 10), (46, 10), (46, 18), (28, 18)], fill=metal)
        draw.line((28, 16, 16, 58), fill=(110, 78, 46, 255), width=4)
    elif kind == "helmet":
        draw.pieslice((12, 8, 52, 48), 200, 340, fill=metal)
        draw.rectangle((16, 28, 48, 40), fill=metal)
    elif kind == "chestplate":
        draw.polygon([(12, 14), (52, 14), (48, 56), (16, 56)], fill=metal)
        draw.polygon([(12, 14), (4, 28), (14, 32), (18, 18)], fill=dark)
        draw.polygon([(52, 14), (60, 28), (50, 32), (46, 18)], fill=dark)
    elif kind == "leggings":
        draw.polygon([(16, 8), (48, 8), (44, 20), (20, 20)], fill=metal)
        draw.rectangle((18, 20, 28, 56), fill=metal)
        draw.rectangle((36, 20, 46, 56), fill=metal)
    elif kind == "boots":
        draw.polygon([(10, 28), (28, 28), (30, 48), (8, 48)], fill=metal)
        draw.polygon([(36, 28), (54, 28), (56, 48), (34, 48)], fill=metal)
    elif kind == "ingot":
        draw.polygon([(12, 24), (44, 16), (56, 28), (48, 48), (16, 44)], fill=metal)
        draw.polygon([(12, 24), (44, 16), (46, 22), (16, 30)], fill=dark)
    elif kind == "apple":
        draw.ellipse((14, 16, 50, 56), fill=metal)
        draw.line((32, 16, 36, 8), fill=(92, 64, 36, 255), width=3)
        draw.ellipse((36, 6, 48, 16), fill=(72, 140, 52, 255))
    elif kind == "bread":
        draw.rounded_rectangle((8, 22, 56, 46), radius=8, fill=metal)
    elif kind == "carrot":
        draw.polygon([(16, 40), (32, 8), (48, 40), (32, 56)], fill=metal)
        draw.line((32, 8, 24, 2), fill=(72, 140, 52, 255), width=3)
    elif kind == "stick":
        draw.line((18, 56, 46, 8), fill=metal, width=6)
    elif kind == "chunk":
        draw.polygon([(16, 20), (40, 12), (54, 28), (46, 52), (18, 48)], fill=metal)
    elif kind == "food":
        draw.ellipse((12, 20, 52, 52), fill=metal)
    else:
        draw.polygon([(32, 6), (54, 24), (46, 54), (18, 54), (10, 24)], fill=metal)
        draw.polygon([(32, 16), (44, 26), (38, 44), (26, 44), (20, 26)], fill=dark)
    return image.filter(ImageFilter.SMOOTH)


def preview() -> None:
    names = [
        "stone", "cobblestone", "oak_planks", "oak_log", "oak_log_top", "grass_block_top",
        "dirt", "sand", "bricks", "deepslate", "iron_block", "diamond_ore",
        "oak_leaves", "glass", "white_wool", "marble", "slate", "netherrack",
    ]
    tile = 96
    sheet = Image.new("RGB", (tile * 6, tile * 3), (20, 20, 20))
    folder = ASSETS / "assets" / "minecraft" / "textures" / "block"
    mod_folder = ASSETS / "assets" / "realism" / "textures" / "block"
    for index, name in enumerate(names):
        path = mod_folder / f"{name}.png"
        if not path.exists():
            path = folder / f"{name}.png"
        if not path.exists():
            continue
        image = Image.open(path).convert("RGBA")
        background = Image.new("RGBA", image.size, (40, 44, 48, 255))
        image = Image.alpha_composite(background, image).convert("RGB").resize((tile, tile), Image.Resampling.BOX)
        sheet.paste(image, ((index % 6) * tile, (index // 6) * tile))
    out = Path("/opt/cursor/artifacts/realism-preview.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, optimize=True)
    sheet.save(ROOT / "preview.png", optimize=True)


def main() -> None:
    generate_mod_assets()
    generate_vanilla()
    generate_items()
    preview()
    print("generated realism assets")


if __name__ == "__main__":
    main()
