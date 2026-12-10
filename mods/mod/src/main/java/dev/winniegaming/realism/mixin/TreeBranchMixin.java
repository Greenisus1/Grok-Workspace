package dev.winniegaming.realism.mixin;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import dev.winniegaming.realism.tree.OrganicTree;
import java.util.List;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.foliageplacers.FoliagePlacer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(TreeFeature.class)
public class TreeBranchMixin {
	@ModifyExpressionValue(
		method = "doPlace",
		at = @At(
			value = "INVOKE",
			target = "Lnet/minecraft/world/level/levelgen/feature/trunkplacers/TrunkPlacer;placeTrunk(Lnet/minecraft/world/level/WorldGenLevel;Ljava/util/function/BiConsumer;Lnet/minecraft/util/RandomSource;ILnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/levelgen/feature/TreeFeature;)Ljava/util/List;"
		)
	)
	private List<FoliagePlacer.FoliageAttachment> realism$branches(
		List<FoliagePlacer.FoliageAttachment> attachments,
		@Local WorldGenLevel level,
		@Local RandomSource random,
		@Local(ordinal = 1) BiConsumer<BlockPos, BlockState> trunkSetter
	) {
		return OrganicTree.grow((TreeFeature) (Object) this, attachments, level, random, trunkSetter);
	}
}
