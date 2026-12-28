package potus;

import mezz.jei.api.*;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.recipe.*;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.registration.*;
import net.minecraft.client.Minecraft;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.RecipeHolder;

@JeiPlugin
public class MakerJei implements IModPlugin {
    @SuppressWarnings("unchecked")
    private static final RecipeType<RecipeHolder<Mix>> TYPE = RecipeType.create(Potus.ID, Maker.NAME,
            (Class<RecipeHolder<Mix>>)(Class<?>)RecipeHolder.class);
    public ResourceLocation getPluginUid() { return Maker.ID; }
    public void registerCategories(IRecipeCategoryRegistration r) {
        var gui = r.getJeiHelpers().getGuiHelper();
        var bg = gui.drawableBuilder(MakerScreen.GUI,26,15,126,42).setTextureSize(176,166).build();
        r.addRecipeCategories(new IRecipeCategory<RecipeHolder<Mix>>() {
            public RecipeType<RecipeHolder<Mix>> getRecipeType() { return TYPE; }
            public Component getTitle() { return Maker.BLOCK.get().getName(); }
            public IDrawable getIcon() { return gui.createDrawableItemStack(new ItemStack(Maker.BLOCK.get())); }
            public IDrawable getBackground() { return bg; }
            public int getWidth() { return 126; }
            public int getHeight() { return 42; }
            public void setRecipe(IRecipeLayoutBuilder b, RecipeHolder<Mix> h, IFocusGroup focus) {
                int i=0;
                for (var ingredient : h.value().ingredients()) {
                    b.addSlot(RecipeIngredientRole.INPUT,9+i%3*19,3+i/3*19).addIngredients(ingredient);
                    i++;
                }
                b.addSlot(RecipeIngredientRole.OUTPUT,102,13).addItemStack(h.value().result());
            }
        });
    }
    public void registerRecipes(IRecipeRegistration r) {
        var level = Minecraft.getInstance().level;
        if (level!=null) r.addRecipes(TYPE,level.getRecipeManager().getAllRecipesFor(Maker.TYPE.get()));
    }
    public void registerRecipeCatalysts(IRecipeCatalystRegistration r) {
        r.addRecipeCatalyst(new ItemStack(Maker.BLOCK.get()), TYPE);
    }
    public void registerRecipeTransferHandlers(IRecipeTransferRegistration r) {
        r.addRecipeTransferHandler(MakerMenu.class,Maker.MENU.get(),TYPE,0,6,7,36);
    }
}
