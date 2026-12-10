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
		int branches = 2 + random.nextInt(2 + Math.min(height, 6));
		for (int branch = 0; branch < branches; branch++) {
			Direction direction = Direction.from2DDataValue(random.nextInt(4));
			int start = 2 + random.nextInt(Math.max(1, height - 1));
			BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(base.getX(), base.getY() + start, base.getZ());
			int length = 2 + random.nextInt(2 + height / 3);
			BlockPos tip = pos;
			for (int step = 0; step < length; step++) {
				int beforeY = pos.getY();
				pos.move(direction);
				if (random.nextFloat() < 0.55F) {
					pos.move(Direction.UP);
				} else if (random.nextFloat() < 0.15F) {
					pos.move(Direction.DOWN);
				}
				if (random.nextFloat() < 0.25F) {
					pos.move(Direction.from2DDataValue(random.nextInt(4)));
				}
				if (!TreeFeature.validTreePos(level, pos)) {
					break;
				}
				trunkSetter.accept(pos, oriented(log, direction, pos.getY() != beforeY));
				tip = pos.immutable();
				if (step == length / 2 && random.nextFloat() < 0.45F) {
					BlockPos twig = twig(level, trunkSetter, random, log, tip, direction);
					if (twig != null) {
						grown.add(new FoliagePlacer.FoliageAttachment(twig.above(), 0, false));
					}
				}
			}
			grown.add(new FoliagePlacer.FoliageAttachment(tip.above(), 0, random.nextFloat() < 0.25F));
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
		BlockPos pos = from.relative(side);
		if (random.nextBoolean()) {
			pos = pos.above();
		}
		if (!TreeFeature.validTreePos(level, pos)) {
			return null;
		}
		trunkSetter.accept(pos, oriented(log, side, false));
		return pos;
	}

	private static BlockState oriented(BlockState log, Direction direction, boolean vertical) {
		if (!log.hasProperty(BlockStateProperties.AXIS)) {
			return log;
		}
		Direction.Axis axis = vertical ? Direction.Axis.Y : direction.getAxis();
		return log.setValue(BlockStateProperties.AXIS, axis);
	}
}
