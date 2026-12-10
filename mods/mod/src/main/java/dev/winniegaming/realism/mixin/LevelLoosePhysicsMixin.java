package dev.winniegaming.realism.mixin;

import dev.winniegaming.realism.physics.LooseBlockPhysics;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Level.class)
public class LevelLoosePhysicsMixin {
	@Inject(method = "setBlock(Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;II)Z", at = @At("RETURN"))
	private void realism$looseSupport(BlockPos pos, BlockState state, int flags, int updateLimit, CallbackInfoReturnable<Boolean> callback) {
		if (!Boolean.TRUE.equals(callback.getReturnValue())) {
			return;
		}
		if ((Object) this instanceof ServerLevel server) {
			LooseBlockPhysics.enqueue(server, pos);
		}
	}
}
