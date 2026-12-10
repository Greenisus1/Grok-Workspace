package dev.winniegaming.realism.physics;

import java.util.ArrayDeque;
import java.util.Set;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.FallingBlock;
import net.minecraft.world.level.block.state.BlockState;
import dev.winniegaming.realism.block.FacingShapeBlock;

/**
 * Soil, clay, mud, and moss drop when the block holding them up is removed.
 * Sand and gravel already do this on their own.
 */
public final class LooseBlockPhysics {
	private static final Set<Block> LOOSE = Set.of(
		Blocks.DIRT,
		Blocks.GRASS_BLOCK,
		Blocks.COARSE_DIRT,
		Blocks.ROOTED_DIRT,
		Blocks.PODZOL,
		Blocks.MYCELIUM,
		Blocks.DIRT_PATH,
		Blocks.FARMLAND,
		Blocks.MUD,
		Blocks.CLAY,
		Blocks.MOSS_BLOCK,
		Blocks.SNOW_BLOCK,
		Blocks.SOUL_SAND,
		Blocks.SOUL_SOIL
	);
	private static final ArrayDeque<Job> QUEUE = new ArrayDeque<>();
	private static final int PER_TICK = 48;

	private LooseBlockPhysics() {}

	public static void initialize() {
		ServerTickEvents.END_LEVEL_TICK.register(LooseBlockPhysics::drain);
	}

	public static void enqueue(ServerLevel level, BlockPos pos) {
		if (QUEUE.size() > 8000) {
			return;
		}
		QUEUE.add(new Job(level, pos.immutable()));
		BlockPos above = pos.above();
		if (above.getY() < level.getMaxY()) {
			QUEUE.add(new Job(level, above.immutable()));
		}
	}

	private static void drain(ServerLevel level) {
		int budget = PER_TICK;
		int seen = QUEUE.size();
		for (int i = 0; i < seen && budget > 0; i++) {
			Job job = QUEUE.poll();
			if (job == null) {
				break;
			}
			if (job.level != level) {
				QUEUE.add(job);
				continue;
			}
			if (!level.isLoaded(job.pos)) {
				continue;
			}
			if (tryFall(level, job.pos)) {
				budget--;
			}
		}
	}

	private static boolean tryFall(ServerLevel level, BlockPos pos) {
		BlockState state = level.getBlockState(pos);
		Block block = state.getBlock();
		if (block instanceof FallingBlock || !LOOSE.contains(block)) {
			return false;
		}
		if (FacingShapeBlock.face(level, pos.below(), Direction.UP)) {
			return false;
		}
		FallingBlockEntity.fall(level, pos, state);
		return true;
	}

	private record Job(ServerLevel level, BlockPos pos) {}
}
