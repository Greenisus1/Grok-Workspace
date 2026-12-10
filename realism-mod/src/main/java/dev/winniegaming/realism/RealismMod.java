package dev.winniegaming.realism;

import dev.winniegaming.realism.block.RealismBlocks;
import dev.winniegaming.realism.physics.LooseBlockPhysics;
import net.fabricmc.api.ModInitializer;
import net.minecraft.resources.Identifier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class RealismMod implements ModInitializer {
	public static final String MOD_ID = "realism";
	public static final Logger LOGGER = LoggerFactory.getLogger(MOD_ID);

	@Override
	public void onInitialize() {
		RealismBlocks.initialize();
		LooseBlockPhysics.initialize();
		LOGGER.info("Realism loaded: photoreal textures, extra shapes, loose-ground physics");
	}

	public static Identifier id(String path) {
		return Identifier.fromNamespaceAndPath(MOD_ID, path);
	}
}
