package dev.winniegaming.realism.physics;

import dev.winniegaming.realism.RealismTags;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.Vec3;

/**
 * Water carries things and lifts them on a moving wave. Lava is heavy, so it drags and sinks.
 */
public final class FluidPhysics {
	private FluidPhysics() {}

	public static void splash(Entity entity, boolean water) {
		if (entity.noPhysics || entity.isSpectator()) {
			return;
		}
		if (entity instanceof Player player && player.getAbilities().flying) {
			return;
		}
		if (!(entity.level() instanceof ServerLevel level)) {
			return;
		}
		Vec3 motion = entity.getDeltaMovement();
		double impact = Math.max(-motion.y, Math.hypot(motion.x, motion.z) * 0.55);
		if (impact < 0.15) {
			return;
		}
		BlockPos pos = entity.blockPosition();
		FluidState state = level.getFluidState(pos);
		if (state.isEmpty()) {
			pos = pos.below();
			state = level.getFluidState(pos);
		}
		double surface = pos.getY() + (state.isEmpty() ? 0.85 : state.getHeight(level, pos));
		double spread = 0.12 + Math.min(impact, 1.4) * 0.4;
		int count = (int) Math.min(56, 10 + impact * 26);
		if (water) {
			level.sendParticles(ParticleTypes.SPLASH, entity.getX(), surface, entity.getZ(), count, spread, 0.12, spread, impact * 0.4);
			level.sendParticles(ParticleTypes.BUBBLE, entity.getX(), surface - 0.25, entity.getZ(), Math.max(4, count / 2), spread * 0.55, 0.3, spread * 0.55, 0.02);
			float volume = (float) Math.min(1.0, 0.3 + impact * 0.45);
			float pitch = (float) Math.max(0.55, 1.2 - impact * 0.22);
			level.playSound(
				null,
				entity.getX(),
				surface,
				entity.getZ(),
				impact > 0.85 ? SoundEvents.PLAYER_SPLASH_HIGH_SPEED : SoundEvents.GENERIC_SPLASH,
				SoundSource.NEUTRAL,
				volume,
				pitch
			);
		} else {
			level.sendParticles(ParticleTypes.LAVA, entity.getX(), surface, entity.getZ(), Math.max(4, count / 3), spread * 0.4, 0.2, spread * 0.4, 0.0);
		}
	}

	public static void push(Entity entity) {
		if (entity.noPhysics || entity.isSpectator()) {
			return;
		}
		if (entity instanceof Player player && player.getAbilities().flying) {
			return;
		}
		double water = entity.getFluidHeight(FluidTags.WATER);
		double lava = entity.getFluidHeight(FluidTags.LAVA);
		if (water <= 0.0 && lava <= 0.0) {
			return;
		}
		boolean inLava = lava > water;
		Level level = entity.level();
		BlockPos pos = entity.blockPosition();
		FluidState state = level.getFluidState(pos);
		if (state.isEmpty()) {
			pos = BlockPos.containing(entity.getX(), entity.getY() + Math.max(water, lava) * 0.5, entity.getZ());
			state = level.getFluidState(pos);
		}
		Vec3 flow = state.isEmpty() ? Vec3.ZERO : state.getFlow(level, pos);
		double density = density(entity);
		double fluidDensity = inLava ? 2.7 : 1.0;
		double time = level.getGameTime() / 20.0;
		double wave = inLava ? 0.0 : wave(entity.getX(), entity.getZ(), time);
		double depth = inLava ? lava : water;
		double bob = depth > entity.getBbHeight() * 0.9 ? wave * 0.08 : wave * 0.55;
		Vec3 motion = entity.getDeltaMovement();
		double drag = inLava ? 0.55 : 0.9;
		double current = inLava ? 0.012 : 0.05;
		double lift = (fluidDensity - density) * (inLava ? 0.02 : 0.04);
		entity.setDeltaMovement(
			motion.x * drag + flow.x * current,
			motion.y * drag + lift + bob,
			motion.z * drag + flow.z * current
		);
	}

	public static double wave(double x, double z, double time) {
		double swell = Math.sin(x * 0.85 + z * 1.15 + time * 1.3) * 0.08
			+ Math.sin(-x * 1.25 + z * 0.45 - time * 1.05) * 0.05
			+ Math.sin(x * 0.35 - z * 0.70 + time * 0.8) * 0.035;
		double ripple = Math.sin(x * 3.2 + z * 2.4 - time * 2.4) * 0.016
			+ Math.sin(-x * 2.1 + z * 4.6 + time * 2.8) * 0.012
			+ Math.sin(x * 5.4 - z * 1.3 + time * 3.2) * 0.008;
		return swell + ripple;
	}

	private static double density(Entity entity) {
		if (entity.getClass().getSimpleName().contains("Boat")) {
			return 0.55;
		}
		if (entity instanceof ItemEntity item) {
			return itemDensity(item.getItem());
		}
		if (entity instanceof FallingBlockEntity falling) {
			return blockDensity(falling.getBlockState());
		}
		return 0.96;
	}

	private static double itemDensity(ItemStack stack) {
		if (stack.getItem() instanceof BlockItem blockItem) {
			return blockDensity(blockItem.getBlock().defaultBlockState());
		}
		return 0.8;
	}

	private static double blockDensity(BlockState state) {
		if (state.is(RealismTags.BUOYANT) || state.is(BlockTags.LOGS) || state.is(BlockTags.PLANKS) || state.is(BlockTags.LEAVES)) {
			return 0.45;
		}
		return 1.8;
	}
}
