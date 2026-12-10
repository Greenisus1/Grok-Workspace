package dev.winniegaming.realism.block;

import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.InsideBlockEffectApplier;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.redstone.Orientation;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jspecify.annotations.Nullable;

public class FacingShapeBlock extends Block {
	public static final EnumProperty<Direction> FACING = BlockStateProperties.HORIZONTAL_FACING;
	private final ShapeGeometry.Kind kind;
	private final Map<Direction, VoxelShape> shapes = new EnumMap<>(Direction.class);

	public FacingShapeBlock(Properties properties, ShapeGeometry.Kind kind) {
		super(properties);
		this.kind = kind;
		for (Direction direction : Direction.Plane.HORIZONTAL) {
			this.shapes.put(direction, ShapeGeometry.facing(kind, direction));
		}
		this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.NORTH));
	}

	@Override
	protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
		builder.add(FACING);
	}

	@Override
	public BlockState getStateForPlacement(BlockPlaceContext context) {
		return this.defaultBlockState().setValue(FACING, context.getHorizontalDirection());
	}

	@Override
	protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
		return this.shapes.get(state.getValue(FACING));
	}

	@Override
	protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
		return this.getShape(state, level, pos, context);
	}

	@Override
	protected void onPlace(BlockState state, Level level, BlockPos pos, BlockState oldState, boolean movedByPiston) {
		level.scheduleTick(pos, this, 2);
	}

	@Override
	protected void neighborChanged(BlockState state, Level level, BlockPos pos, Block block, @Nullable Orientation orientation, boolean movedByPiston) {
		level.scheduleTick(pos, this, 2);
	}

	@Override
	protected void tick(BlockState state, ServerLevel level, BlockPos pos, RandomSource random) {
		if (!supported(this.kind, state, level, pos)) {
			net.minecraft.world.entity.item.FallingBlockEntity.fall(level, pos, state);
		}
	}

	@Override
	protected void entityInside(BlockState state, Level level, BlockPos pos, Entity entity, InsideBlockEffectApplier effectApplier, boolean isPrecise) {
		if (entity.isShiftKeyDown()) {
			return;
		}
		if (this.kind != ShapeGeometry.Kind.SLOPE && this.kind != ShapeGeometry.Kind.STEEP_SLOPE && this.kind != ShapeGeometry.Kind.WEDGE && this.kind != ShapeGeometry.Kind.CORNER && this.kind != ShapeGeometry.Kind.INNER_CORNER) {
			return;
		}
		Direction downhill = state.getValue(FACING);
		double push = this.kind == ShapeGeometry.Kind.STEEP_SLOPE ? 0.06 : 0.035;
		Vec3 motion = entity.getDeltaMovement();
		entity.setDeltaMovement(motion.x + downhill.getStepX() * push, motion.y, motion.z + downhill.getStepZ() * push);
	}

	public static boolean supported(ShapeGeometry.Kind kind, BlockState state, LevelReader level, BlockPos pos) {
		Direction facing = state.getValue(FACING);
		if (kind == ShapeGeometry.Kind.ARCH) {
			Direction side = facing.getClockWise();
			return face(level, pos.relative(side), side.getOpposite())
				|| face(level, pos.relative(side.getOpposite()), side)
				|| face(level, pos.below(), Direction.UP);
		}
		if (kind == ShapeGeometry.Kind.VERTICAL_SLAB) {
			return face(level, pos.below(), Direction.UP) || face(level, pos.relative(facing), facing.getOpposite());
		}
		Direction uphill = facing.getOpposite();
		return face(level, pos.below(), Direction.UP) || face(level, pos.relative(uphill), facing);
	}

	public static boolean face(LevelReader level, BlockPos pos, Direction face) {
		BlockState state = level.getBlockState(pos);
		return state.isFaceSturdy(level, pos, face);
	}
}
