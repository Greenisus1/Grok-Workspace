package dev.winniegaming.realism.mixin;

import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.material.LavaFluid;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(LavaFluid.class)
public class LavaFlowMixin {
	@Inject(method = "getSlopeFindDistance", at = @At("RETURN"), cancellable = true)
	private void realism$reach(LevelReader level, CallbackInfoReturnable<Integer> callback) {
		callback.setReturnValue(level.dimensionType().hasSkyLight() ? 3 : 5);
	}

	@Inject(method = "getTickDelay", at = @At("RETURN"), cancellable = true)
	private void realism$pace(LevelReader level, CallbackInfoReturnable<Integer> callback) {
		callback.setReturnValue(level.dimensionType().hasSkyLight() ? 50 : 14);
	}
}
