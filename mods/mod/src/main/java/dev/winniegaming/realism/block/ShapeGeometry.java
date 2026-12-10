package dev.winniegaming.realism.block;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Block outlines. Rotations match the blockstate x/y values in the generated models,
 * using the same axis turns as Minecraft's block model rotations.
 */
public final class ShapeGeometry {
	private ShapeGeometry() {}

	public static VoxelShape facing(Kind kind, Direction facing) {
		return rotate(boxes(kind), 0, yRotation(facing));
	}

	public static VoxelShape axis(Kind kind, Direction.Axis axis) {
		int xRot = axis == Direction.Axis.Y ? 0 : 90;
		int yRot = axis == Direction.Axis.X ? 90 : 0;
		return rotate(boxes(kind), xRot, yRot);
	}

	public static VoxelShape plate(Direction facing) {
		int xRot = switch (facing) {
			case DOWN -> 180;
			case NORTH, EAST, WEST -> 90;
			case SOUTH -> 270;
			default -> 0;
		};
		int yRot = switch (facing) {
			case EAST -> 90;
			case WEST -> 270;
			default -> 0;
		};
		return rotate(boxes(Kind.PLATE), xRot, yRot);
	}

	public static int yRotation(Direction facing) {
		return switch (facing) {
			case EAST -> 90;
			case SOUTH -> 180;
			case WEST -> 270;
			default -> 0;
		};
	}

	private static int[][] boxes(Kind kind) {
		return switch (kind) {
			case SLOPE -> ramp(16, 1);
			case STEEP_SLOPE -> steep();
			case WEDGE -> wedge();
			case VERTICAL_SLAB -> new int[][] {{0, 0, 0, 16, 16, 8}};
			case PILLAR -> new int[][] {{3, 0, 3, 13, 2, 13}, {5, 2, 5, 11, 14, 11}, {3, 14, 3, 13, 16, 13}};
			case BEAM -> new int[][] {{5, 0, 5, 11, 16, 11}};
			case PLATE -> new int[][] {{0, 0, 0, 16, 2, 16}};
			case ARCH -> new int[][] {
				{0, 0, 0, 3, 10, 16},
				{13, 0, 0, 16, 10, 16},
				{3, 10, 0, 6, 13, 16},
				{10, 10, 0, 13, 13, 16},
				{6, 13, 0, 10, 16, 16},
				{2, 9, 0, 5, 12, 16},
				{11, 9, 0, 14, 12, 16}
			};
			case CORNER -> corner(false);
			case INNER_CORNER -> corner(true);
		};
	}

	private static int[][] ramp(int slices, int ignored) {
		int[][] boxes = new int[slices][];
		for (int i = 0; i < slices; i++) {
			boxes[i] = new int[] {0, 0, i, 16, i + 1, i + 1};
		}
		return boxes;
	}

	private static int[][] steep() {
		int[][] boxes = new int[9][];
		for (int i = 0; i < 8; i++) {
			boxes[i] = new int[] {0, 0, i, 16, (i + 1) * 2, i + 1};
		}
		boxes[8] = new int[] {0, 0, 8, 16, 16, 16};
		return boxes;
	}

	private static int[][] wedge() {
		int[][] boxes = new int[16][];
		for (int i = 0; i < 16; i++) {
			boxes[i] = new int[] {0, 0, i, 16, Math.max(1, (i + 1) / 2), i + 1};
		}
		return boxes;
	}

	private static int[][] corner(boolean inner) {
		int step = 2;
		int count = 16 / step;
		int[][] boxes = new int[count * count][];
		int index = 0;
		for (int gz = 0; gz < count; gz++) {
			for (int gx = 0; gx < count; gx++) {
				int height = inner ? (Math.max(gx, gz) + 1) * step : (Math.min(gx, gz) + 1) * step;
				height = Math.min(16, height);
				boxes[index++] = new int[] {gx * step, 0, gz * step, (gx + 1) * step, height, (gz + 1) * step};
			}
		}
		return boxes;
	}

	private static VoxelShape rotate(int[][] boxes, int xRot, int yRot) {
		VoxelShape shape = Shapes.empty();
		for (int[] box : boxes) {
			shape = Shapes.or(shape, rotateBox(box[0], box[1], box[2], box[3], box[4], box[5], xRot, yRot));
		}
		return shape.optimize();
	}

	private static VoxelShape rotateBox(int x0, int y0, int z0, int x1, int y1, int z1, int xRot, int yRot) {
		double minX = 1;
		double minY = 1;
		double minZ = 1;
		double maxX = 0;
		double maxY = 0;
		double maxZ = 0;
		for (int x : new int[] {x0, x1}) {
			for (int y : new int[] {y0, y1}) {
				for (int z : new int[] {z0, z1}) {
					double[] point = rotatePoint(x / 16.0, y / 16.0, z / 16.0, xRot, yRot);
					minX = Math.min(minX, point[0]);
					minY = Math.min(minY, point[1]);
					minZ = Math.min(minZ, point[2]);
					maxX = Math.max(maxX, point[0]);
					maxY = Math.max(maxY, point[1]);
					maxZ = Math.max(maxZ, point[2]);
				}
			}
		}
		return Block.box(
			clamp(minX) * 16.0,
			clamp(minY) * 16.0,
			clamp(minZ) * 16.0,
			clamp(maxX) * 16.0,
			clamp(maxY) * 16.0,
			clamp(maxZ) * 16.0
		);
	}

	private static double clamp(double value) {
		return Math.max(0.0, Math.min(1.0, value));
	}

	private static double[] rotatePoint(double x, double y, double z, int xRot, int yRot) {
		double rx = x - 0.5;
		double ry = y - 0.5;
		double rz = z - 0.5;
		double[] spun = applyX(rx, ry, rz, xRot);
		spun = applyY(spun[0], spun[1], spun[2], yRot);
		return new double[] {spun[0] + 0.5, spun[1] + 0.5, spun[2] + 0.5};
	}

	/** x:90 sends model-up to north. x:270 sends model-down to north. */
	private static double[] applyX(double x, double y, double z, int rot) {
		return switch (rot) {
			case 90 -> new double[] {x, z, -y};
			case 180 -> new double[] {x, -y, -z};
			case 270 -> new double[] {x, -z, y};
			default -> new double[] {x, y, z};
		};
	}

	/** y:90 sends north to east. */
	private static double[] applyY(double x, double y, double z, int rot) {
		return switch (rot) {
			case 90 -> new double[] {-z, y, x};
			case 180 -> new double[] {-x, y, -z};
			case 270 -> new double[] {z, y, -x};
			default -> new double[] {x, y, z};
		};
	}

	public enum Kind {
		VERTICAL_SLAB,
		SLOPE,
		STEEP_SLOPE,
		WEDGE,
		CORNER,
		INNER_CORNER,
		PILLAR,
		BEAM,
		ARCH,
		PLATE
	}
}
