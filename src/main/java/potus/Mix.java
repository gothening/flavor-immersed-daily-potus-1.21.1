package potus;

import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.*;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.*;
import net.minecraft.world.Container;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.*;
import net.minecraft.world.level.Level;
import java.util.List;

public record Mix(List<Ingredient> ingredients, ItemStack result, int cookingTime) implements Recipe<Mix.Input> {
    public record Input(Container inventory) implements RecipeInput {
        public ItemStack getItem(int i) { return inventory.getItem(i); }
        public int size() { return 6; }
    }

    public static final class Serializer implements RecipeSerializer<Mix> {
        private static final MapCodec<Mix> CODEC = RecordCodecBuilder.mapCodec(b -> b.group(
                Ingredient.CODEC_NONEMPTY.listOf().validate(list -> list.isEmpty() || list.size()>6 ? DataResult.error(() -> "Expected 1 to 6 ingredients") : DataResult.success(list)).fieldOf("ingredients").forGetter(Mix::ingredients),
                ItemStack.CODEC.fieldOf("result").forGetter(Mix::result),
                Codec.intRange(1, 32767).optionalFieldOf("cookingTime", 40).forGetter(Mix::cookingTime)
        ).apply(b, Mix::new));
        public MapCodec<Mix> codec() { return CODEC; }
        public StreamCodec<RegistryFriendlyByteBuf, Mix> streamCodec() {
            return ByteBufCodecs.fromCodecWithRegistries(CODEC.codec());
        }
    }

    // Repeated ingredients can share a stack. Backtrack for overlapping tags.
    int[] plan(Input in) {
        int[] used = new int[6];
        return assign(in, used, 0) ? used : null;
    }
    private boolean assign(Input in, int[] used, int index) {
        if (index == ingredients.size()) {
            for (int i=0; i<6; i++) if (used[i]==0 && !in.getItem(i).isEmpty()) return false;
            return true;
        }
        for (int i=0; i<6; i++) {
            ItemStack stack = in.getItem(i);
            if (used[i] >= stack.getCount() || !ingredients.get(index).test(stack)) continue;
            used[i]++;
            if (assign(in, used, index+1)) return true;
            used[i]--;
        }
        return false;
    }
    public boolean matches(Input in, Level level) { return plan(in)!=null; }
    public ItemStack assemble(Input in, HolderLookup.Provider lookup) { return result.copy(); }
    public ItemStack getResultItem(HolderLookup.Provider lookup) { return result; }
    public NonNullList<Ingredient> getIngredients() { return NonNullList.copyOf(ingredients); }
    public boolean canCraftInDimensions(int w, int h) { return w*h >= ingredients.size(); }
    public boolean isSpecial() { return true; }
    public RecipeType<?> getType() { return Maker.TYPE.get(); }
    public RecipeSerializer<?> getSerializer() { return Maker.SERIAL.get(); }
}
