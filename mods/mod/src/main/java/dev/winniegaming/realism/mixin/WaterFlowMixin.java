package dev.winniegaming.realism.mixin;

import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.material.WaterFluid;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(WaterFluid.class)
public class WaterFlowMixin {
	@Inject(method = "getSlopeFindDistance", at = @At("RETURN"), cancellable = true)
	private void realism$reach(LevelReader level, CallbackInfoReturnable<Integer> callback) {
		callback.setReturnValue(8);
	}

	@Inject(method = "getTickDelay", at = @At("RETURN"), cancellable = true)
	private void realism$pace(LevelReader level, CallbackInfoReturnable<Integer> callback) {
		callback.setReturnValue(3);
	}
}
