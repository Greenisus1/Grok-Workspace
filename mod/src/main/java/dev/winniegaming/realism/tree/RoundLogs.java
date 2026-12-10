package dev.winniegaming.realism.tree;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** A round trunk. The cross-section is an octagon, so the log reads as a cylinder. */
public final class RoundLogs {
	private static final VoxelShape Y = column(Direction.Axis.Y);
	private static final VoxelShape X = column(Direction.Axis.X);
	private static final VoxelShape Z = column(Direction.Axis.Z);

	private RoundLogs() {}

	public static VoxelShape shape(Direction.Axis axis) {
		return switch (axis) {
			case X -> X;
			case Z -> Z;
			case Y -> Y;
		};
	}

	private static VoxelShape column(Direction.Axis axis) {
		int[][] boxes = {
			{2, 5, 14, 11},
			{5, 2, 11, 14},
			{3, 3, 13, 13},
			{4, 4, 12, 12},
			{1, 6, 15, 10},
			{6, 1, 10, 15}
		};
		VoxelShape shape = Shapes.empty();
		for (int[] box : boxes) {
			shape = Shapes.or(shape, switch (axis) {
				case Y -> Block.box(box[0], 0, box[1], box[2], 16, box[3]);
				case X -> Block.box(0, box[0], box[1], 16, box[2], box[3]);
				case Z -> Block.box(box[1], box[0], 0, box[3], box[2], 16);
			});
		}
		return shape.optimize();
	}
}
