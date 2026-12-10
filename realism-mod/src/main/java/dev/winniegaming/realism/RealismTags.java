package dev.winniegaming.realism;

import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.world.level.block.Block;

public final class RealismTags {
	public static final TagKey<Block> BUOYANT = TagKey.create(Registries.BLOCK, RealismMod.id("buoyant"));

	private RealismTags() {}
}
