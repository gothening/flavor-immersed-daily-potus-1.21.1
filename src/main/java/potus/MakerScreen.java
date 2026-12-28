package potus;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.player.Inventory;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

@EventBusSubscriber(modid=Potus.ID, value=Dist.CLIENT, bus=EventBusSubscriber.Bus.MOD)
public class MakerScreen extends AbstractContainerScreen<MakerMenu> {
    static final ResourceLocation GUI = Maker.ID.withPath("textures/gui/beverage_maker.png");
    static final ResourceLocation ARROW = ResourceLocation.fromNamespaceAndPath("fidworkblock","textures/gui/container/pot_progress.png");
    @SubscribeEvent public static void register(RegisterMenuScreensEvent e) { e.register(Maker.MENU.get(), MakerScreen::new); }
    MakerScreen(MakerMenu menu, Inventory inv, Component name) { super(menu, inv, name); }
    protected void renderBg(GuiGraphics g, float partial, int mx, int my) {
        g.blit(GUI,leftPos,topPos,0,0,176,166,176,166);
        int w = 24 * menu.data.get(0) / Math.max(1,menu.data.get(1));
        if (w>0) g.blit(ARROW,leftPos+96,topPos+28,0,0,Math.min(w,24),17,24,17);
    }
    public void render(GuiGraphics g,int x,int y,float partial) {
        super.render(g,x,y,partial);
        renderTooltip(g,x,y);
    }
}
