package dev.winniegaming.realism.mixin;

import dev.winniegaming.realism.tree.RoundLogs;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(BlockBehaviour.class)
public class RoundLogMixin {
	@Inject(method = "getShape", at = @At("HEAD"), cancellable = true)
	private void realism$roundTrunk(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context, CallbackInfoReturnable<VoxelShape> callback) {
		if (state.is(BlockTags.LOGS) && state.hasProperty(BlockStateProperties.AXIS)) {
			callback.setReturnValue(RoundLogs.shape(state.getValue(BlockStateProperties.AXIS)));
		}
	}
}
