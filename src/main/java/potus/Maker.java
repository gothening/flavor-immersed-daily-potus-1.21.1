package potus;

import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.*;
import net.neoforged.neoforge.items.wrapper.SidedInvWrapper;
import net.neoforged.neoforge.registries.*;
import java.util.function.Supplier;

public class Maker extends Block implements EntityBlock {
    static final String NAME = "beverage_maker";
    static final ResourceLocation ID = ResourceLocation.fromNamespaceAndPath(Potus.ID, NAME);
    static final DeferredBlock<Maker> BLOCK = Potus.BLOCKS.register(NAME, Maker::new);
    static final DeferredRegister<BlockEntityType<?>> ENTITIES = DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, Potus.ID);
    static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, Potus.ID);
    static final DeferredRegister<RecipeType<?>> TYPES = DeferredRegister.create(Registries.RECIPE_TYPE, Potus.ID);
    static final DeferredRegister<RecipeSerializer<?>> SERIALS = DeferredRegister.create(Registries.RECIPE_SERIALIZER, Potus.ID);
    static final Supplier<BlockEntityType<Tank>> ENTITY = ENTITIES.register(NAME,
            () -> BlockEntityType.Builder.of(Tank::new, BLOCK.get()).build(null));
    static final Supplier<MenuType<MakerMenu>> MENU = MENUS.register(NAME, () ->
            new MenuType<>(MakerMenu::new, net.minecraft.world.flag.FeatureFlags.DEFAULT_FLAGS));
    static final Supplier<RecipeType<Mix>> TYPE = TYPES.register(NAME, () -> RecipeType.simple(ID));
    static final Supplier<Mix.Serializer> SERIAL = SERIALS.register(NAME, Mix.Serializer::new);

    static void register(IEventBus bus) {
        Potus.catalog.put(NAME, Potus.ITEMS.register(NAME, () -> new BlockItem(BLOCK.get(), new Item.Properties())));
        ENTITIES.register(bus);
        MENUS.register(bus);
        TYPES.register(bus);
        SERIALS.register(bus);
        bus.addListener(Maker::capabilities);
    }
    static void capabilities(RegisterCapabilitiesEvent e) {
        e.registerBlockEntity(Capabilities.ItemHandler.BLOCK, ENTITY.get(), SidedInvWrapper::new);
    }
    private static final net.minecraft.world.level.block.state.properties.DirectionProperty FACING =
            HorizontalDirectionalBlock.FACING;
    Maker() {
        super(Properties.ofFullCopy(Blocks.IRON_BLOCK).strength(2).noOcclusion());
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }
    protected void createBlockStateDefinition(net.minecraft.world.level.block.state.StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING);
    }
    public BlockState getStateForPlacement(net.minecraft.world.item.context.BlockPlaceContext ctx) {
        return defaultBlockState().setValue(FACING, ctx.getHorizontalDirection().getOpposite());
    }
    protected BlockState rotate(BlockState s, Rotation rot) { return s.setValue(FACING,rot.rotate(s.getValue(FACING))); }
    protected BlockState mirror(BlockState s, Mirror mirror) { return rotate(s,mirror.getRotation(s.getValue(FACING))); }
    public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new Tank(pos, state); }
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level level, BlockState state, BlockEntityType<T> type) {
        return level.isClientSide || type != ENTITY.get() ? null : (l,p,s,b) -> ((Tank)b).tick(l);
    }
    protected InteractionResult useWithoutItem(BlockState state, Level level, BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof Tank tank) player.openMenu(tank);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }
    protected void onRemove(BlockState state, Level level, BlockPos pos, BlockState next, boolean moving) {
        if (!next.is(this) && !level.isClientSide && level.getBlockEntity(pos) instanceof Tank tank)
            Containers.dropContents(level, pos, tank);
        super.onRemove(state, level, pos, next, moving);
    }

    static class Tank extends BaseContainerBlockEntity implements WorldlyContainer {
        private NonNullList<ItemStack> stacks = NonNullList.withSize(7, ItemStack.EMPTY);
        private final SimpleContainerData data = new SimpleContainerData(2);
        private final Mix.Input input = new Mix.Input(this);
        private String active = "";
        private static final int[] IN = {0,1,2,3,4,5}, OUT = {6}, ALL = {0,1,2,3,4,5,6};
        Tank(BlockPos pos, BlockState state) { super(ENTITY.get(), pos, state); }
        protected Component getDefaultName() { return BLOCK.get().getName(); }
        protected NonNullList<ItemStack> getItems() { return stacks; }
        protected void setItems(NonNullList<ItemStack> items) { stacks = items; }
        public int getContainerSize() { return 7; }
        public int[] getSlotsForFace(Direction face) { return face == null ? ALL : face == Direction.DOWN ? OUT : IN; }
        public boolean canPlaceItem(int slot, ItemStack stack) { return slot < 6; }
        public boolean canPlaceItemThroughFace(int slot, ItemStack stack, Direction face) { return slot < 6; }
        public boolean canTakeItemThroughFace(int slot, ItemStack stack, Direction face) { return slot == 6; }
        protected AbstractContainerMenu createMenu(int id, Inventory inv) { return new MakerMenu(id, inv, this, data); }
        protected void saveAdditional(CompoundTag tag, HolderLookup.Provider lookup) {
            super.saveAdditional(tag, lookup);
            ContainerHelper.saveAllItems(tag, stacks, lookup);
            tag.putInt("Progress", data.get(0));
            tag.putString("Recipe", active);
        }
        protected void loadAdditional(CompoundTag tag, HolderLookup.Provider lookup) {
            super.loadAdditional(tag, lookup);
            stacks.clear();
            ContainerHelper.loadAllItems(tag, stacks, lookup);
            data.set(0, tag.getInt("Progress"));
            active = tag.getString("Recipe");
        }

        private boolean dirty = true;
        @Override public void setChanged() {
            dirty = true;
            super.setChanged();
        }
        private final RecipeManager.CachedCheck<Mix.Input, Mix> check = RecipeManager.createCheck(TYPE.get());
        void tick(Level level) {
            if (!dirty && active.isEmpty() && level.getGameTime()%20 != 0) return;
            dirty = false;
            if (input.isEmpty() && active.isEmpty()) return;
            var holder = check.getRecipeFor(input, level).orElse(null);
            if (holder == null) {
                if (!active.isEmpty()) { active = ""; data.set(0,0); setChanged(); }
                return;
            }
            Mix mix = holder.value();
            if (!active.equals(holder.id().toString())) {
                active = holder.id().toString();
                data.set(0,0);
                setChanged();
            }
            data.set(1, mix.cookingTime());
            ItemStack out = stacks.get(6), result = mix.result();
            if (!out.isEmpty() && (!ItemStack.isSameItemSameComponents(out, result)
                    || out.getCount()+result.getCount() > getMaxStackSize(out))) return;
            data.set(0, data.get(0)+1);
            level.blockEntityChanged(worldPosition);
            if (data.get(0)<mix.cookingTime()) return;
            int[] used = mix.plan(input);
            if (used == null) return;
            for (int i=0;i<6;i++) {
                ItemStack stack = stacks.get(i);
                for (int j=0;j<used[i];j++) {
                    ItemStack rest = stack.getCraftingRemainingItem();
                    stack.shrink(1);
                    if (!rest.isEmpty()) Containers.dropItemStack(level, worldPosition.getX()+0.5,
                            worldPosition.getY()+1, worldPosition.getZ()+0.5, rest);
                }
            }
            if (out.isEmpty()) stacks.set(6,result.copy()); else out.grow(result.getCount());
            data.set(0,0);
            active = "";
            setChanged();
        }
    }
}
