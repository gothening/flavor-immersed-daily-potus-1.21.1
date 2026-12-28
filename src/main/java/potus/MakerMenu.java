package potus;

import net.minecraft.world.*;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.ItemStack;

public class MakerMenu extends AbstractContainerMenu {
    final ContainerData data;
    final Container tank;
    MakerMenu(int id, Inventory inv) { this(id, inv, new SimpleContainer(7), new SimpleContainerData(2)); }
    MakerMenu(int id, Inventory inv, Container tank, ContainerData data) {
        super(Maker.MENU.get(), id);
        this.data = data;
        this.tank = tank;
        addDataSlots(data);
        for (int i=0;i<6;i++) addSlot(new Slot(tank,i,35+i%3*19,18+i/3*19));
        addSlot(new Slot(tank,6,128,28) {
            public boolean mayPlace(ItemStack stack) { return false; }
        });
        for (int i=0;i<27;i++) addSlot(new Slot(inv,i+9,8+i%9*18,84+i/9*18));
        for (int i=0;i<9;i++) addSlot(new Slot(inv,i,8+i*18,142));
    }
    public boolean stillValid(Player player) { return tank.stillValid(player); }
    public ItemStack quickMoveStack(Player player, int index) {
        Slot slot = getSlot(index);
        if (!slot.hasItem()) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem(), copy = stack.copy();
        if (!(index<7 ? moveItemStackTo(stack,7,43,true) : moveItemStackTo(stack,0,6,false))) return ItemStack.EMPTY;
        if (stack.isEmpty()) slot.setByPlayer(ItemStack.EMPTY); else slot.setChanged();
        slot.onTake(player, stack);
        return copy;
    }
}
