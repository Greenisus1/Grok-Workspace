package dev.winniegaming.realism.mixin;

import dev.winniegaming.realism.RealismTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.item.FallingBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(FallingBlockEntity.class)
public class FallingBlockPhysicsMixin {
	@Unique
	private double realism$impactY;
	@Unique
	private int realism$bounces;

	@Inject(
		method = "tick",
		at = @At(
			value = "INVOKE",
			target = "Lnet/minecraft/world/entity/item/FallingBlockEntity;move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V"
		)
	)
	private void realism$captureImpact(CallbackInfo callback) {
		this.realism$impactY = ((FallingBlockEntity) (Object) this).getDeltaMovement().y;
	}

	@Inject(
		method = "tick",
		at = @At(
			value = "INVOKE",
			target = "Lnet/minecraft/world/entity/item/FallingBlockEntity;move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V",
			shift = At.Shift.AFTER
		)
	)
	private void realism$bounce(CallbackInfo callback) {
		FallingBlockEntity self = (FallingBlockEntity) (Object) this;
		if (self.onGround() && this.realism$impactY < -0.45 && this.realism$bounces < 2) {
			Vec3 motion = self.getDeltaMovement();
			self.setDeltaMovement(motion.x * 0.55, -this.realism$impactY * 0.38, motion.z * 0.55);
			self.setOnGround(false);
			this.realism$bounces++;
		}
	}

	@Inject(method = "tick", at = @At("TAIL"))
	private void realism$floatWood(CallbackInfo callback) {
		FallingBlockEntity self = (FallingBlockEntity) (Object) this;
		if (!self.isInWater() || !buoyant(self.getBlockState())) {
			return;
		}
		Vec3 motion = self.getDeltaMovement();
		self.setDeltaMovement(motion.x * 0.85, Math.min(0.05, motion.y + 0.07), motion.z * 0.85);
	}

	@Unique
	private static boolean buoyant(BlockState state) {
		return state.is(RealismTags.BUOYANT) || state.is(BlockTags.LOGS) || state.is(BlockTags.PLANKS);
	}
}
