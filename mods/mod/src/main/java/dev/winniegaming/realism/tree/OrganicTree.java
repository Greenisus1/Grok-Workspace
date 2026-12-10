package dev.winniegaming.realism.tree;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.tags.BlockTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;

/**
 * After a vanilla trunk exists, grow a random set of limbs and a thicker round base on tall trees.
 * Leaf clusters are attached at the branch tips so the crown is not one repeated blob.
 */
public final class OrganicTree {
	private OrganicTree() {}

	public static List<FoliagePlacer.FoliageAttachment> grow(
		TreeFeature tree,
		List<FoliagePlacer.FoliageAttachment> attachments,
		WorldGenLevel level,
		RandomSource random,
		BiConsumer<BlockPos, BlockState> trunkSetter
	) {
		if (attachments.isEmpty()) {
			return attachments;
		}
		BlockPos crown = attachments.getFirst().pos();
		for (FoliagePlacer.FoliageAttachment attachment : attachments) {
			if (attachment.pos().getY() > crown.getY()) {
				crown = attachment.pos();
			}
		}
		BlockState log = tree.trunkProvider().value().getState(level, random, crown);
		if (!log.is(BlockTags.LOGS)) {
			return attachments;
		}
		BlockPos base = crown;
		for (int guard = 0; guard < 48 && level.getBlockState(base.below()).is(BlockTags.LOGS); guard++) {
			base = base.below();
		}
		int height = crown.getY() - base.getY();
		if (height < 3) {
			return attachments;
		}
		List<FoliagePlacer.FoliageAttachment> grown = new ArrayList<>(attachments);
		if (height >= 11) {
			thicken(level, trunkSetter, log, base, height);
		}
		int branches = 3 + random.nextInt(2 + Math.min(height, 5));
		for (int branch = 0; branch < branches; branch++) {
			Direction direction = Direction.from2DDataValue(random.nextInt(4));
			int start = 2 + random.nextInt(Math.max(1, height - 1));
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(base.getX(), base.getY() + start, base.getZ());
			int length = 3 + random.nextInt(2 + height / 3);
			BlockPos tip = pos;
			BlockPos forkAt = null;
			for (int step = 0; step < length; step++) {
				// One neighbor per step, so the limb stays one connected piece.
				// It leaves the trunk sideways, then turns upward.
				boolean climb = random.nextFloat() < (step + 1) / (float) length;
				pos.move(climb ? Direction.UP : direction);
				if (!TreeFeature.validTreePos(level, pos)) {
					break;
				}
				trunkSetter.accept(pos, oriented(log, direction, climb));
				tip = pos.immutable();
				if (step == length / 2) {
					forkAt = tip;
				}
			}
			if (forkAt != null && random.nextFloat() < 0.55F) {
				BlockPos twig = twig(level, trunkSetter, random, log, forkAt, direction);
				if (twig != null) {
					grown.add(new FoliagePlacer.FoliageAttachment(twig.above(), 0, false));
				}
			}
			grown.add(new FoliagePlacer.FoliageAttachment(tip.above(), 0, false));
		}
		if (random.nextBoolean()) {
			BlockPos offset = crown.offset(random.nextInt(5) - 2, random.nextInt(3) - 1, random.nextInt(5) - 2);
			grown.add(new FoliagePlacer.FoliageAttachment(offset, 0, false));
		}
		return grown;
	}

	private static void thicken(WorldGenLevel level, BiConsumer<BlockPos, BlockState> trunkSetter, BlockState log, BlockPos base, int height) {
		int rings = Math.min(4, height / 3);
		BlockState upright = oriented(log, Direction.UP, true);
		for (int y = 0; y < rings; y++) {
			for (Direction direction : Direction.Plane.HORIZONTAL) {
				BlockPos pos = base.above(y).relative(direction);
				if (TreeFeature.validTreePos(level, pos)) {
					trunkSetter.accept(pos, upright);
				}
			}
		}
	}

	private static BlockPos twig(
		WorldGenLevel level,
		BiConsumer<BlockPos, BlockState> trunkSetter,
		RandomSource random,
		BlockState log,
		BlockPos from,
		Direction away
	) {
		Direction side = random.nextBoolean() ? away.getClockWise() : away.getCounterClockWise();
		BlockPos.MutableBlockPos pos = from.mutable();
		BlockPos tip = null;
		int reach = 2 + random.nextInt(2);
		for (int step = 0; step < reach; step++) {
			pos.move(step == reach - 1 ? Direction.UP : side);
			if (!TreeFeature.validTreePos(level, pos)) {
				break;
			}
			trunkSetter.accept(pos, oriented(log, side, step == reach - 1));
			tip = pos.immutable();
		}
		return tip;
	}

	private static BlockState oriented(BlockState log, Direction direction, boolean vertical) {
		if (!log.hasProperty(BlockStateProperties.AXIS)) {
			return log;
		}
		Direction.Axis axis = vertical ? Direction.Axis.Y : direction.getAxis();
		return log.setValue(BlockStateProperties.AXIS, axis);
	}
}
