package potus;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.*;

@Mod(Potus.ID)
public class Potus {
    static final String ID = "flavor_immersed_daily_potus";
    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
    static final Map<String, DeferredItem<Item>> catalog = new LinkedHashMap<>();

    public Potus(IEventBus bus) {
        try (var reader = new BufferedReader(new InputStreamReader(
                Objects.requireNonNull(Potus.class.getResourceAsStream("/potus.tsv")), StandardCharsets.UTF_8))) {
            reader.lines().forEach(line -> {
                String[] row = line.split("\t");
                String id = row[0];
                if (row.length > 3 && Arrays.stream(row[3].split(","))
                        .anyMatch(mod -> !net.neoforged.fml.ModList.get().isLoaded(mod))) return;
                if (row[1].equals("food")) {
                    int hunger = Integer.parseInt(row[2]);
                    catalog.put(id, ITEMS.register(id, () -> new Item(new Item.Properties().food(
                            new FoodProperties.Builder().nutrition(hunger).saturationModifier(0.3F).alwaysEdible().build()))));
                } else if (row[1].equals("seed")) {
                    var crop = BLOCKS.register(id, () -> new GardenCrop(row[2]));
                    catalog.put(id, ITEMS.register(id, () -> new BlockItem(crop.get(), new Item.Properties())));
                } else {
                    catalog.put(id, ITEMS.register(id, () -> row[1].equals("drink")
                            ? new Beverage() : new Item(new Item.Properties())));
                }
            });
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
        Maker.register(bus);
        TABS.register("potus", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup." + ID))
                .icon(() -> catalog.get("jasmine_light_milk_tea").get().getDefaultInstance())
                .displayItems((params, out) -> catalog.values().forEach(item -> out.accept(item.get()))).build());
        BLOCKS.register(bus);
        ITEMS.register(bus);
        TABS.register(bus);
    }

    static class Beverage extends Item {
        Beverage() {
            super(new Item.Properties().food(new FoodProperties.Builder()
                    .nutrition(4).saturationModifier(0.3F).alwaysEdible().build()));
        }
        @Override public net.minecraft.sounds.SoundEvent getEatingSound() {
            return net.minecraft.sounds.SoundEvents.GENERIC_DRINK;
        }
        @Override public UseAnim getUseAnimation(ItemStack stack) { return UseAnim.DRINK; }
    }

    static class GardenCrop extends CropBlock {
        private final String produce;
        GardenCrop(String produce) {
            super(BlockBehaviour.Properties.ofFullCopy(Blocks.WHEAT));
            this.produce = produce;
        }
        @Override protected Item getBaseSeedId() { return asItem(); }

        @Override protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos,
                                                             Player player, BlockHitResult hit) {
            if (!isMaxAge(state)) return InteractionResult.PASS;
            if (!level.isClientSide) {
                popResource(level, pos, new ItemStack(catalog.get(produce).get(), 1 + level.random.nextInt(2)));
                level.setBlockAndUpdate(pos, getStateForAge(3));
            }
            return InteractionResult.sidedSuccess(level.isClientSide);
        }
    }
}
