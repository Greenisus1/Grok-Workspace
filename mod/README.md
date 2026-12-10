# Realism

A Fabric mod for Minecraft 26.3. It adds building shapes, loose-ground physics, and trees with round trunks and random branches. The photographs live in the `Resource-Pack` folder next to this one.

## Install

1. Install Minecraft **26.3** with **Java 25**.
2. Install Fabric Loader **0.20.1** and Fabric API **0.169.0+26.3**.
3. The built jar is in the `mods` folder next to this one. Copy `mods/realism-1.0.0.jar` into Minecraft's `mods` folder.
4. Copy `Resource-Pack` into `resourcepacks` and turn it on.

New blocks are in the **Realism** creative tab.

## Shapes

Each of stone, cobblestone, deepslate, oak, spruce, sandstone, brick, dirt, marble, and slate has:

- vertical slabs
- slopes, steep slopes, and wedges
- outer and inner corners
- pillars and beams
- arches
- plates that stick to the face you click

Marble is crafted from calcite. Slate is crafted from cobbled deepslate. The other shapes craft from the vanilla block. Slopes slide you downhill unless you sneak. Plates, beams, arches, and pillars fall when nothing is holding them up. Wood shapes float.

Logs are round. Trees grown by the world or by saplings pick a random branch count, then run those limbs out and up, with a leaf cluster at each tip. Tall trunks also get a thicker round base.

## Physics

Dirt, grass, coarse dirt, rooted dirt, podzol, mycelium, paths, farmland, mud, clay, moss, snow, soul sand, and soul soil fall when the block under them is removed. Sand and gravel already fall in vanilla. Falling blocks bounce once or twice before they settle. Dropped items bounce and tumble. Logs and planks float.

## Textures

The photos are the `Resource-Pack` folder. `Resource-Pack/tools/port_photos.py` downloads the CC0 Poly Haven pictures and ports them. Animated strips such as water and lava stay vanilla.
