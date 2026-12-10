#!/usr/bin/env python3
"""Port CC0 photographs from Poly Haven onto Minecraft block textures.

The downloads are real photos (https://polyhaven.com, CC0). This script only
resizes, rolls, and lightly recolors them so each block keeps the photograph.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT
PHOTO_DIR = ROOT / "tools" / "photos"
MOD_TEXTURES = ROOT.parent / "mod" / "src" / "main" / "resources" / "assets" / "realism" / "textures" / "block"
SIZE = 128
JAR = Path.home() / ".gradle/caches/fabric-loom/26.3/minecraft-client.jar"

# Poly Haven asset ids. Diffuse 1K JPGs are tileable photographs.
SOURCES = {
    "stone": "rock_face",
    "cobble": "cobblestone_floor_001",
    "mossy_cobble": "mossy_cobblestone",
    "gravel": "gravel",
    "dirt": "dirt",
    "soil": "farm_soil",
    "mud": "brown_mud_rocks_01",
    "grass": "grass_ground",
    "foliage": "leafy_grass",
    "sand": "sand_01",
    "red_sand": "red_sand",
    "oak_planks": "oak_wood_planks",
    "spruce_planks": "wood_planks",
    "birch_planks": "white_planks_clean",
    "dark_planks": "dark_planks",
    "jungle_planks": "brown_planks_07",
    "acacia_planks": "weathered_brown_planks",
    "cherry_planks": "brown_planks_03",
    "mangrove_planks": "brown_planks_05",
    "oak_bark": "bark_brown_01",
    "spruce_bark": "pine_bark",
    "birch_bark": "bark_willow",
    "dark_bark": "bark_brown_02",
    "jungle_bark": "bark_platanus",
    "acacia_bark": "eucalyptus_bark",
    "bricks": "red_brick",
    "stone_bricks": "stone_brick_wall_001",
    "sandstone": "large_sandstone_blocks",
    "deepslate": "dark_rock",
    "blackstone": "rock_boulder_dry",
    "netherrack": "red_laterite_soil_stones",
    "obsidian": "dark_rock_02",
    "marble": "marble_01",
    "slate": "slate_floor",
    "iron": "metal_plate",
    "copper": "rusty_metal_02",
    "oxidized": "green_metal_rust",
    "concrete": "concrete_wall_001",
    "wool": "dirty_carpet",
    "snow": "snow_01",
    "granite": "granite_wall",
    "andesite": "gray_rocks",
    "diorite": "marble_tiles",
    "tuff": "rock_surface",
    "moss": "mossy_rock",
    "end_stone": "sandstone_blocks_05",
    "basalt": "rock_wall",
    "calcite": "beige_wall_001",
    "oak_face": "american_walnut_veneer",
    "spruce_face": "ash_veneer",
    "birch_face": "bamboo_veneer",
    "prismarine": "coast_sand_rocks_02",
}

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


def seed_of(name: str) -> int:
    value = 2166136261
    for char in name:
        value ^= ord(char)
        value = (value * 16777619) & 0xFFFFFFFF
    return value


def download(asset: str) -> Path:
    PHOTO_DIR.mkdir(parents=True, exist_ok=True)
    dest = PHOTO_DIR / f"{asset}.jpg"
    if dest.exists() and dest.stat().st_size > 1000:
        return dest
    url = f"https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{asset}/{asset}_diff_1k.jpg"
    request = urllib.request.Request(url, headers={"User-Agent": "realism-mod/1.0 (CC0 texture port)"})
    try:
        with urllib.request.urlopen(request, timeout=60) as handle:
            dest.write_bytes(handle.read())
    except urllib.error.HTTPError:
        api = urllib.request.Request(
            f"https://api.polyhaven.com/files/{asset}",
            headers={"User-Agent": "realism-mod/1.0"},
        )
        with urllib.request.urlopen(api, timeout=60) as handle:
            listing = json.load(handle)
        jpg = listing["Diffuse"]["1k"]["jpg"]["url"]
        photo = urllib.request.Request(jpg, headers={"User-Agent": "realism-mod/1.0"})
        with urllib.request.urlopen(photo, timeout=60) as handle:
            dest.write_bytes(handle.read())
    print("downloaded", asset)
    return dest


def load_photo(key: str) -> Image.Image:
    path = download(SOURCES[key])
    return Image.open(path).convert("RGB")


def fit(image: Image.Image, name: str) -> np.ndarray:
    image = image.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    array = np.asarray(image).astype(np.float64)
    shift = seed_of(name)
    array = np.roll(array, shift % SIZE, axis=0)
    array = np.roll(array, (shift // 3) % SIZE, axis=1)
    return array


def grade(array: np.ndarray, target: tuple[int, int, int], strength: float) -> np.ndarray:
    luminance = array.mean(axis=2, keepdims=True)
    mean = max(float(luminance.mean()), 1.0)
    painted = np.array(target, dtype=np.float64) * (luminance / mean)
    return np.clip(array * (1.0 - strength) + painted * strength, 0, 255)


def save(path: Path, array: np.ndarray, alpha: np.ndarray | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rgb = np.clip(array, 0, 255).astype(np.uint8)
    if alpha is None:
        Image.fromarray(rgb, "RGB").save(path, optimize=True)
        return
    image = np.dstack([rgb, np.clip(alpha, 0, 255).astype(np.uint8)])
    Image.fromarray(image, "RGBA").save(path, optimize=True)


def wood_key(name: str, kind: str) -> str:
    if "spruce" in name or "pale" in name:
        return f"spruce_{kind}"
    if "birch" in name or "bamboo" in name:
        return f"birch_{kind}"
    if "dark_oak" in name or "crimson" in name:
        return f"dark_{kind}"
    if "jungle" in name or "warped" in name:
        return f"jungle_{kind}"
    if "acacia" in name or "cherry" in name or "mangrove" in name:
        return "acacia_planks" if kind == "planks" else "acacia_bark"
    return f"oak_{kind}"


def dye(name: str) -> tuple[int, int, int] | None:
    for color, rgb in COLORS.items():
        if name.startswith(color + "_") or f"_{color}_" in name or name.startswith(color):
            return rgb
    return None


def ore_gem(name: str) -> tuple[int, int, int]:
    if "diamond" in name:
        return (80, 220, 210)
    if "emerald" in name:
        return (40, 180, 70)
    if "gold" in name or "quartz" in name:
        return (220, 180, 60)
    if "iron" in name:
        return (186, 160, 140)
    if "copper" in name:
        return (190, 110, 70)
    if "lapis" in name:
        return (40, 70, 180)
    if "redstone" in name:
        return (170, 30, 28)
    if "coal" in name or "debris" in name:
        return (30, 30, 32)
    return (210, 210, 210)


def with_ore(host: np.ndarray, gem: tuple[int, int, int]) -> np.ndarray:
    luminance = host.mean(axis=2)
    mask = luminance > np.quantile(luminance, 0.93)
    out = host.copy()
    out[mask] = host[mask] * 0.25 + np.array(gem) * 0.75
    return out


def grass_side(name: str) -> np.ndarray:
    soil = fit(load_photo("dirt"), name)
    grass = fit(load_photo("grass"), name + "_top")
    blend = np.linspace(1, 0, SIZE)[:, None, None]
    blend = np.clip(blend * 1.8, 0, 1) ** 1.2
    return soil * (1 - blend) + grass * blend


def leaf_color(name: str) -> tuple[int, int, int] | None:
    if "spruce" in name:
        return (46, 72, 48)
    if "birch" in name:
        return (150, 170, 70)
    if "cherry" in name:
        return (220, 150, 170)
    if "dark_oak" in name:
        return (40, 62, 28)
    if "jungle" in name or "mangrove" in name:
        return (40, 110, 40)
    if "azalea" in name:
        return (70, 120, 55)
    if "pale" in name:
        return (170, 176, 150)
    if name.startswith("oak") or "oak_leaves" in name:
        return None
    return None


def render(name: str) -> tuple[np.ndarray, np.ndarray | None]:
    if name in ("grass_block_side", "podzol_side", "mycelium_side", "dirt_path_side"):
        return grass_side(name), None
    if "overlay" in name:
        return np.zeros((SIZE, SIZE, 3)), np.zeros((SIZE, SIZE))
    if "leaves" in name or name in ("vine", "glow_lichen"):
        color = leaf_color(name)
        array = fit(load_photo("foliage"), name)
        if color is not None:
            array = grade(array, color, 0.55)
        alpha = np.where(array.mean(axis=2) < 28, 0, 255)
        return array, alpha
    if name in ("grass_block_top", "short_grass", "tall_grass_top", "tall_grass_bottom", "fern"):
        return fit(load_photo("grass"), name), None
    if "log_top" in name or name.endswith("_stem_top"):
        key = "birch_face" if "birch" in name else "spruce_face" if "spruce" in name or "dark" in name else "oak_face"
        return fit(load_photo(key), name), None
    if "log" in name or name.endswith("_stem") or "bark" in name or "wood" == name:
        key = wood_key(name, "bark")
        if key not in SOURCES:
            key = "oak_bark"
        return fit(load_photo(key), name), None
    if "planks" in name or "door" in name or "trapdoor" in name or "sign" in name or "hyphae" in name:
        key = wood_key(name, "planks")
        if key not in SOURCES:
            key = "oak_planks"
        array = fit(load_photo(key), name)
        if "crimson" in name:
            array = grade(array, (130, 54, 74), 0.45)
        elif "warped" in name:
            array = grade(array, (54, 120, 112), 0.45)
        elif "cherry" in name:
            array = grade(array, (198, 150, 150), 0.35)
        return array, None
    if "ore" in name or name.startswith("raw_"):
        host = "deepslate" if "deepslate" in name else "netherrack" if "nether" in name else "stone"
        return with_ore(fit(load_photo(host), name), ore_gem(name)), None
    if "cobble" in name or name == "gravel":
        key = "mossy_cobble" if "moss" in name else "gravel" if name == "gravel" else "cobble"
        return fit(load_photo(key), name), None
    if "brick" in name:
        array = fit(load_photo("bricks"), name)
        if "nether" in name:
            array = grade(array, (70, 28, 36), 0.5)
        elif "mud" in name:
            array = grade(array, (140, 110, 80), 0.45)
        elif "stone" in name or "deepslate" in name or "end" in name:
            array = fit(load_photo("stone_bricks"), name)
        return array, None
    if "sandstone" in name:
        return fit(load_photo("sandstone"), name), None
    if "red_sand" in name:
        return fit(load_photo("red_sand"), name), None
    if "sand" in name:
        return fit(load_photo("sand"), name), None
    if name in ("dirt", "coarse_dirt", "rooted_dirt", "farmland", "farmland_moist", "dirt_path_top", "podzol_top"):
        key = "soil" if "farm" in name or "coarse" in name or "podzol" in name else "dirt"
        return fit(load_photo(key), name), None
    if "mud" in name:
        return fit(load_photo("mud"), name), None
    if "mycelium" in name:
        return grade(fit(load_photo("dirt"), name), (150, 140, 150), 0.35), None
    if "moss" in name:
        return fit(load_photo("moss"), name), None
    if "deepslate" in name or name == "slate":
        return fit(load_photo("deepslate" if "deepslate" in name else "slate"), name), None
    if "blackstone" in name:
        return fit(load_photo("blackstone"), name), None
    if "netherrack" in name or "crimson_nylium" in name:
        return fit(load_photo("netherrack"), name), None
    if "obsidian" in name or "netherite" in name or "coal_block" in name:
        return fit(load_photo("obsidian"), name), None
    if "marble" in name or "diorite" in name or "calcite" in name:
        key = "diorite" if "diorite" in name else "calcite" if "calcite" in name else "marble"
        return fit(load_photo(key), name), None
    if "granite" in name:
        return fit(load_photo("granite"), name), None
    if "andesite" in name or "tuff" in name:
        return fit(load_photo("andesite" if "andesite" in name else "tuff"), name), None
    if "basalt" in name:
        return fit(load_photo("basalt"), name), None
    if "end_stone" in name or "purpur" in name:
        return fit(load_photo("end_stone"), name), None
    if "prismarine" in name:
        return fit(load_photo("prismarine"), name), None
    if "snow" in name:
        return fit(load_photo("snow"), name), None
    if "ice" in name:
        array = grade(fit(load_photo("snow"), name), (190, 220, 230), 0.55)
        alpha = np.full((SIZE, SIZE), 170 if "packed" in name else 120)
        return array, alpha
    if "glass" in name:
        color = dye(name) or (220, 230, 232)
        array = grade(fit(load_photo("calcite"), name), color, 0.35 if dye(name) else 0.15)
        return array, np.full((SIZE, SIZE), 80)
    if "wool" in name or "carpet" in name:
        color = dye(name) or (230, 230, 230)
        return grade(fit(load_photo("wool"), name), color, 0.72), None
    if "concrete" in name or "terracotta" in name:
        color = dye(name) or (150, 150, 150)
        base = "concrete" if "concrete" in name else "soil"
        return grade(fit(load_photo(base), name), color, 0.62), None
    if any(token in name for token in ("iron_block", "gold_block", "diamond_block", "emerald_block", "copper_block", "lapis_block", "redstone_block", "amethyst_block")):
        if "gold" in name:
            return grade(fit(load_photo("iron"), name), (214, 170, 48), 0.72), None
        if "diamond" in name:
            return grade(fit(load_photo("marble"), name), (90, 210, 200), 0.55), None
        if "emerald" in name:
            return grade(fit(load_photo("marble"), name), (40, 160, 70), 0.55), None
        if "oxidized" in name:
            return fit(load_photo("oxidized"), name), None
        if "copper" in name:
            return fit(load_photo("copper"), name), None
        if "lapis" in name:
            return grade(fit(load_photo("stone"), name), (36, 70, 170), 0.6), None
        if "redstone" in name:
            return grade(fit(load_photo("stone"), name), (150, 28, 24), 0.6), None
        if "amethyst" in name:
            return grade(fit(load_photo("marble"), name), (170, 120, 210), 0.5), None
        return fit(load_photo("iron"), name), None
    if name in ("stone", "smooth_stone"):
        return fit(load_photo("stone"), name), None
    return fit(load_photo("stone"), name), None


def block_names() -> list[str]:
    with zipfile.ZipFile(JAR) as archive:
        names = set(archive.namelist())
        prefix = "assets/minecraft/textures/block/"
        animated = set()
        for key in names:
            if key.startswith(prefix) and key.endswith(".png.mcmeta"):
                meta = json.loads(archive.read(key))
                if "animation" in meta:
                    animated.add(key[: -len(".mcmeta")])
        found = []
        for key in names:
            if key.startswith(prefix) and key.endswith(".png") and key not in animated:
                found.append(key[len(prefix):-4])
    return sorted(found)


def strip_tints() -> None:
    wanted = {"grass_block.json", "leaves.json", "podzol.json", "mycelium.json"}
    with zipfile.ZipFile(JAR) as archive:
        for name in archive.namelist():
            if not name.startswith("assets/minecraft/models/block/") or not name.endswith(".json"):
                continue
            if Path(name).name not in wanted:
                continue
            text = archive.read(name).decode()
            text = text.replace(', "tintindex": 0', "").replace('"tintindex": 0, ', "").replace('"tintindex": 0', "")
            dest = ASSETS / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)


def credits() -> None:
    lines = [
        "# Photograph credits",
        "",
        "Block textures are photographs from [Poly Haven](https://polyhaven.com), used under CC0.",
        "The mod resizes each photo onto a block. It does not redraw it.",
        "",
    ]
    for key, asset in sorted(SOURCES.items(), key=lambda item: item[1]):
        lines.append(f"- `{asset}` ({key}): https://polyhaven.com/a/{asset}")
    lines.append("")
    (ROOT / "PHOTO_CREDITS.md").write_text("\n".join(lines))


def preview() -> None:
    names = [
        "stone", "cobblestone", "oak_planks", "oak_log", "oak_log_top", "grass_block_top",
        "dirt", "sand", "bricks", "deepslate", "iron_block", "diamond_ore",
        "oak_leaves", "glass", "white_wool", "marble", "slate", "netherrack",
    ]
    tile = 128
    sheet = Image.new("RGB", (tile * 6, tile * 3), (24, 26, 28))
    folder = ASSETS / "assets" / "minecraft" / "textures" / "block"
    mod_folder = MOD_TEXTURES
    for index, name in enumerate(names):
        path = mod_folder / f"{name}.png"
        if not path.exists():
            path = folder / f"{name}.png"
        image = Image.open(path).convert("RGBA")
        background = Image.new("RGBA", image.size, (24, 26, 28, 255))
        image = Image.alpha_composite(background, image).convert("RGB").resize((tile, tile), Image.Resampling.BOX)
        sheet.paste(image, ((index % 6) * tile, (index // 6) * tile))
    out = Path("/opt/cursor/artifacts/realism-preview.png")
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out, optimize=True)
    sheet.save(ROOT / "preview.png", optimize=True)


def main() -> None:
    cache: dict[str, Image.Image] = {}
    original_load = load_photo

    def cached(key: str) -> Image.Image:
        if key not in cache:
            cache[key] = original_load(key)
        return cache[key]

    globals()["load_photo"] = cached
    folder = ASSETS / "assets" / "minecraft" / "textures" / "block"
    names = block_names()
    print("porting", len(names), "block textures")
    for name in names:
        rgb, alpha = render(name)
        save(folder / f"{name}.png", rgb, alpha)
    mod_folder = MOD_TEXTURES
    for name, key in (("marble", "marble"), ("slate", "slate"), ("stone", "stone"), ("cobblestone", "cobble"),
                      ("deepslate", "deepslate"), ("oak", "oak_planks"), ("spruce", "spruce_planks"),
                      ("sandstone", "sandstone"), ("brick", "bricks"), ("dirt", "dirt")):
        save(mod_folder / f"{name}.png", fit(cached(key), "realism_" + name))
    strip_tints()
    credits()
    preview()
    print("ported photographs")


if __name__ == "__main__":
    main()
