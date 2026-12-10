package dev.winniegaming.realism.mixin;

import dev.winniegaming.realism.physics.FluidPhysics;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(Entity.class)
public class FluidBodyMixin {
	@Unique
	private int realism$moveDepth;
	@Unique
	private boolean realism$fluidReady;
	@Unique
	private boolean realism$wasWater;
	@Unique
	private boolean realism$wasLava;

	@Inject(method = "move", at = @At("HEAD"))
	private void realism$enterMove(MoverType type, Vec3 movement, CallbackInfo callback) {
		this.realism$moveDepth++;
	}

	@Inject(method = "move", at = @At("TAIL"))
	private void realism$current(MoverType type, Vec3 movement, CallbackInfo callback) {
		this.realism$moveDepth--;
		if (this.realism$moveDepth != 0) {
			return;
		}
		Entity self = (Entity) (Object) this;
		boolean water = self.getFluidHeight(FluidTags.WATER) > 0.0;
		boolean lava = self.getFluidHeight(FluidTags.LAVA) > 0.0;
		if (!this.realism$fluidReady) {
			this.realism$wasWater = water;
			this.realism$wasLava = lava;
			this.realism$fluidReady = true;
		} else if (water && !this.realism$wasWater) {
			FluidPhysics.splash(self, true);
		} else if (lava && !this.realism$wasLava) {
			FluidPhysics.splash(self, false);
		}
		this.realism$wasWater = water;
		this.realism$wasLava = lava;
		FluidPhysics.push(self);
	}
}
