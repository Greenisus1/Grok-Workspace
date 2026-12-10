package dev.winniegaming.realism.block;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.references.BlockItemId;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockBehaviour;
import dev.winniegaming.realism.RealismMod;

public final class RealismBlocks {
	public static final ResourceKey<CreativeModeTab> TAB = ResourceKey.create(Registries.CREATIVE_MODE_TAB, RealismMod.id("realism"));
	private static final List<Block> ALL = new ArrayList<>();
	private static Block icon = Blocks.STONE;

	private RealismBlocks() {}

	public static void initialize() {
		registerFull("marble", Blocks.CALCITE);
		registerFull("slate", Blocks.DEEPSLATE);
		registerShapes("stone", Blocks.STONE);
		registerShapes("cobblestone", Blocks.COBBLESTONE);
		registerShapes("deepslate", Blocks.COBBLED_DEEPSLATE);
		registerShapes("oak", Blocks.OAK_PLANKS);
		registerShapes("spruce", Blocks.SPRUCE_PLANKS);
		registerShapes("sandstone", Blocks.SANDSTONE);
		registerShapes("brick", Blocks.BRICKS);
		registerShapes("dirt", Blocks.DIRT);
		registerShapes("marble", Blocks.CALCITE);
		registerShapes("slate", Blocks.DEEPSLATE);

		Registry.register(
			BuiltInRegistries.CREATIVE_MODE_TAB,
			TAB,
			FabricCreativeModeTab.builder()
				.title(Component.translatable("itemGroup.realism"))
				.icon(() -> new ItemStack(icon))
				.displayItems((parameters, output) -> {
					for (Block block : ALL) {
						output.accept(block.asItem());
					}
				})
				.build()
		);
	}

	public static List<Block> all() {
		return ALL;
	}

	private static void registerFull(String name, Block base) {
		icon = register(name, Block::new, base);
	}

	private static void registerShapes(String name, Block base) {
		register(name + "_vertical_slab", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.VERTICAL_SLAB), base);
		register(name + "_slope", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.SLOPE), base);
		register(name + "_steep_slope", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.STEEP_SLOPE), base);
		register(name + "_wedge", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.WEDGE), base);
		register(name + "_corner", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.CORNER), base);
		register(name + "_inner_corner", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.INNER_CORNER), base);
		register(name + "_arch", properties -> new FacingShapeBlock(properties, ShapeGeometry.Kind.ARCH), base);
		register(name + "_pillar", properties -> new AxisShapeBlock(properties, ShapeGeometry.Kind.PILLAR), base);
		register(name + "_beam", properties -> new AxisShapeBlock(properties, ShapeGeometry.Kind.BEAM), base);
		register(name + "_plate", PlateBlock::new, base);
	}

	private static Block register(String name, Function<BlockBehaviour.Properties, Block> factory, Block base) {
		BlockItemId ids = BlockItemId.create(RealismMod.id(name), RealismMod.id(name));
		Block block = factory.apply(BlockBehaviour.Properties.ofFullCopy(base).setId(ids.block()));
		Registry.register(BuiltInRegistries.BLOCK, ids.block(), block);
		Registry.register(
			BuiltInRegistries.ITEM,
			ids.item(),
			new BlockItem(block, new Item.Properties().useBlockDescriptionPrefix().setId(ids.item()))
		);
		ALL.add(block);
		return block;
	}
}
