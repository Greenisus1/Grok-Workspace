package dev.winniegaming.realism.mixin;

import dev.winniegaming.realism.RealismTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ItemEntity.class)
public class ItemEntityPhysicsMixin {
	@Unique
	private double realism$impactY;

	@Inject(
		method = "tick",
		at = @At(
			value = "INVOKE",
			target = "Lnet/minecraft/world/entity/item/ItemEntity;move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V"
		)
	)
	private void realism$captureImpact(CallbackInfo callback) {
		this.realism$impactY = ((ItemEntity) (Object) this).getDeltaMovement().y;
	}

	@Inject(method = "tick", at = @At("TAIL"))
	private void realism$bounceAndFloat(CallbackInfo callback) {
		ItemEntity self = (ItemEntity) (Object) this;
		if (self.onGround() && this.realism$impactY < -0.18) {
			Vec3 motion = self.getDeltaMovement();
			double bounce = -this.realism$impactY * 0.42;
			self.setDeltaMovement(motion.x * 0.72, Math.max(motion.y, bounce), motion.z * 0.72);
			if (bounce > 0.04) {
				self.setOnGround(false);
			}
		}
		if (self.isInWater() && buoyant(self.getItem())) {
			Vec3 motion = self.getDeltaMovement();
			self.setDeltaMovement(motion.x, motion.y + 0.045, motion.z);
		}
		if (!self.onGround()) {
			self.setYRot(self.getYRot() + (float) (self.getDeltaMovement().horizontalDistance() * 48.0));
		}
	}

	@Unique
	private static boolean buoyant(ItemStack stack) {
		if (!(stack.getItem() instanceof BlockItem blockItem)) {
			return false;
		}
		BlockState state = blockItem.getBlock().defaultBlockState();
		return state.is(RealismTags.BUOYANT) || state.is(BlockTags.LOGS) || state.is(BlockTags.PLANKS);
	}
}
