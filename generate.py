from pathlib import Path
import zipfile,json,re,collections
F='flavor_immersed_daily'
P=F+'_potus'
z=zipfile.ZipFile(next(Path('..').glob('*Fruit*/*.jar')))
roots=[Path('../Flavor-Immersed-Daily'+s+'-1.21.1/src/main/resources') for s in ('','-Argo')]
items={};recipes=[]
for root in roots+[None]:
 if root:
  lang=json.loads(next(root.glob('assets/*/lang/zh_cn.json')).read_text('utf-8-sig'))
  recipes.extend(json.loads(x.read_text('utf-8-sig')) for x in root.glob('data/*/recipe/**/*.json'))
 else:
  lang=json.loads(z.read('assets/'+F+'_fruit/lang/zh_cn.json'))
  recipes.extend(json.loads(z.read(x)) for x in z.namelist() if '/recipe/' in x and x.endswith('.json'))
 for k,v in lang.items():
  if k.startswith(('item.','block.')) and k.count('.')==2:items[v]=k[5 if k.startswith('item.') else 6:].replace('.',':')
rows=[(i,[x.strip() for x in l.strip('|').split('|')]) for i,l in enumerate(Path('design.md').read_text('utf8').splitlines(),1) if l.startswith('|')]
import os
mods=Path(os.environ['FID_MODS'])
jars={F+s:zipfile.ZipFile(next(mods.glob(F+s+'-*.jar'))) for s in ('','_argo')}
jars[F+'_fruit']=z
for ns,jar in jars.items():
 for k,v in json.loads(jar.read('assets/'+ns+'/lang/zh_cn.json')).items():
  if k.startswith('item.'+ns+'.'):items[v]=ns+':'+k.split('.')[-1]
for n,k in list(items.items()):items[re.sub('§.','',n)]=k
for ns,j in jars.items():
 if j!=z:recipes.extend(json.loads(j.read(x).decode('utf-8-sig')) for x in j.namelist() if '/recipe/' in x and x.endswith('.json'))
items.update({k:'minecraft:'+v for k,v in dict(冰块='ice',糖='sugar',蜂蜜='honey_bottle',西瓜='melon_slice',鸡蛋='egg',饼干='cookie',蛋糕='cake',骨粉='bone_meal',小麦种子='wheat_seeds',甜浆果='sweet_berries').items()})
aliases=dict(羊角蜜='羊角蜜甜瓜',鲜奶='新鲜牛奶',水='纯净水',净水='纯净水',冰='碎冰',碎冰='冰沙',豆乳='豆浆',椰子水='椰子果汁',椰肉='椰子肉',酸奶='原味酸奶',木薯淀粉='木薯粉',白玉珍珠='木薯珍珠',黑糖='红糖',黑糖糖浆='糖浆',熟糯米='熟糯米团',盐='食用盐',黑巧克力='巧克力',经典绿茶='绿茶',经典红茶='红茶',绿茶拿铁='清新奶绿',鲜奶拿铁='拿铁咖啡',摩卡='摩卡咖啡',美式咖啡基底='美式咖啡',原有绿茶叶='干绿茶叶',原有红茶叶='干红茶叶',乌龙茶叶='四季春茶叶',四季春茶='四季春',食用山茶花='山茶花',玫瑰花瓣='食用玫瑰',桃花='白桃花',梨块='梨',桃汁='水蜜桃果汁',咖啡液='浓缩咖啡',奶茶='阿萨姆奶茶',小黄油='黄油')
for n,v in aliases.items():
 if v in items:items[n]=items[v]
items.update(抹茶粉=items['绿茶粉'],葡萄=F+':grape',苹果='minecraft:apple');items['糖浆']=items['清糖浆']
groups={};spec={};plants={};tags=collections.defaultdict(list)
def add(n,s,m='teapot',g='配料'):
 if n in spec:return
 spec[n]=(s.split('＋'),m);groups[n]=g
def plant(n,seed,base,index):
 plants[seed]=n
 add(seed,base+'＋'+['骨粉','糖','小麦种子','甜浆果','蜂蜜','水','绿茶叶','红茶叶','黄豆','芝麻','燕麦','红豆'][index],'craft','种植')
 groups[n]='鲜叶' if n.endswith('鲜叶') else '收获'
for i,x in rows:
 if 104<=i<=111:
  seed,leaf,out=x
  plant(leaf,seed,'绿茶种子' if i<110 else '红茶种子',i-104)
  tags['tea_seedlings'].append(seed);tags['fresh_tea_leaves'].append(leaf)
  for j,t in enumerate(out.split('、')):
   add(t,out.split('、')[0] if j else leaf,'wok' if j or i<106 else 'dryer','制茶')
   tags['tea_leaves/'+('green' if i<106 else 'black' if i>=110 else 'oolong')].append(t)
 if 119<=i<=130:
  n=x[0];tags['edible_flowers'].append(n)
  if n not in items:plant(n,n+'种子','花种',i-119)
items['花种']='minecraft:pink_petals'
for i,n in enumerate('香草 芋头 仙草 杨梅 羽衣甘蓝 紫米 黑芝麻'.split()):
 if n not in items:plant(n,n+'种子',['兰花','马铃薯','蕨','甜浆果','甘蓝','糯米','芝麻'][i],i)
items.update(兰花='minecraft:blue_orchid',马铃薯='minecraft:potato',蕨='minecraft:fern',甘蓝='minecraft:beetroot')
for i,x in rows:
 if 156<=i<=183:
  _,n,s=x
  if 168<=i<=179:
   a,b,_=s.split('＋')
   leaf=n+'叶'
   add(leaf,{'绿茶叶':'干绿茶叶','红茶叶':'干红茶叶'}.get(a,a)+'＋'+b,'jar','制茶')
   tags['tea_leaves/scented'].append(leaf);s=leaf+'＋水'
  add(n,s,'teapot','底茶')
  tags['tea_bases/'+('green' if i<159 else 'black' if i<162 else 'oolong' if i<168 else 'floral')].append(n)
for line in """teapot 浓缩咖啡 咖啡粉＋水
craft 冷萃咖啡 咖啡粉＋水＋碎冰
craft 轻乳 鲜奶＋奶油
pot 炼乳 鲜奶＋糖
craft 丝绒乳 鲜奶＋奶油＋炼乳
craft 奶沫 鲜奶＋玻璃瓶
craft 奶盖 奶油＋鲜奶＋糖
jar 芝士 鲜奶＋盐＋柠檬
craft 芝士奶盖 奶盖＋芝士
craft 海盐奶盖 奶盖＋盐
pot 燕麦乳 燕麦＋水
teapot 椰乳 椰肉＋水
pot 厚椰乳 椰乳＋椰肉
pressurecooker 气泡基底 水＋食用小苏打
jar 乳酸菌饮料 酸奶＋鲜奶＋糖
pot 焦糖 糖
pot 焦糖糖浆 焦糖＋水
pot 香草糖浆 香草＋糖浆
pot 桂花糖浆 桂花＋糖浆
pot 玫瑰糖浆 食用玫瑰＋糖浆
pot 茉莉糖浆 茉莉花＋糖浆
pot 玫瑰酱 食用玫瑰＋糖
pot 蜂蜜柚子酱 柚子＋蜂蜜
mortar 抹茶粉 干绿茶叶
mortar 黑芝麻粉 黑芝麻
craft 黑芝麻酱 黑芝麻粉＋糖浆
mortar 花生碎 烤花生
pot 白巧克力 黄油＋炼乳＋糖
pot 肉桂糖浆 桂皮粉＋糖浆
pot 芋泥 芋头＋鲜奶＋糖
mortar 椰蓉 椰子脆片
dryer 椰子脆片 椰肉
pot 黑糖珍珠 木薯珍珠＋黑糖糖浆
pot 西米 木薯淀粉＋水
pot 芋圆 芋泥＋木薯淀粉
pot 红薯圆 红薯＋木薯淀粉
pot 紫薯圆 紫薯＋木薯淀粉
pot 麻薯 糯米粉＋鲜奶＋糖
pot 糯米小丸子 糯米粉＋水
jar 酒酿 熟糯米＋糖
pot 熟紫米 紫米＋水
pot 布丁 鲜奶＋鸡蛋＋糖
pot 布蕾 奶油＋鸡蛋＋焦糖
pot 蜜红豆 红豆＋糖＋水
pot 桃胶 蜜桃树苗＋水＋糖
jar 椰果 椰子水＋糖
craft 椰奶冻 椰乳＋食用明胶
craft 清凉冻 白糖果冻＋碎冰
dryer 干仙草 仙草
pot 仙草汁 干仙草＋水
pot 仙草冻 仙草汁＋红薯淀粉
craft 脆啵啵 糖浆＋清凉冻
craft 芝士蛋糕块 芝士＋蛋糕
craft 巧克力夹心饼干碎 饼干＋巧克力
wok 乌梅 青梅
pot 乌梅风味酱 乌梅＋糖浆
craft 香草冰淇淋 牛奶冰淇淋＋香草
pot 热鲜奶 鲜奶
pot 柚子风味糖浆 柚子果汁＋糖浆
pot 柠檬风味糖浆 柠檬果汁＋糖浆""".splitlines():
 m,n,s=line.split()
 if n not in items:add(n,s,m)
items['玻璃瓶']='minecraft:glass_bottle'
fruits=[x for i,x in rows if 208<=i<=253]
for n in items.copy():
 if n.endswith('汽水') and items[n].startswith(F+'_fruit:') and n[:-2] not in [x[0] for x in fruits]:
  f=n[:-2];fruits.append([f]+[f+t for t in ['拿铁','美式','冰沙','气泡水']])
for f,*names in fruits:
 base={'杏子':'杏','甜瓜':'香瓜'}.get(f,f)
 jam=base+'果酱';juice=base+'果汁'
 if jam not in items:add(jam,f,'squeezingmachine')
 if juice not in items:add(juice,jam+'＋水','craft')
 aliases.update({f+'汁':juice,f+'果浆':jam,f+'风味酱':jam,f+'果肉':f})
 tags['fruit_pulp'].append(f)
 for n,g,s in zip(names,['水果拿铁','水果美式','冰沙','气泡水'],[jam+'＋鲜奶＋浓缩咖啡',juice+'＋浓缩咖啡＋水',f+'＋碎冰＋糖浆',juice+'＋气泡基底']):
  if n=='生椰拿铁':s='厚椰乳＋浓缩咖啡'
  if n=='椰青冰萃美式':s='椰子水＋冷萃咖啡'
  add(n,s,'craft' if g in ['冰沙','气泡水'] else 'teapot',g)
for i,x in rows:
 if 265<=i<=567 and x[0] not in ('饮品','序号') and not x[0].startswith('-'):
  n,s=x[-2:]
  g=next(g for end,g in [(297,'咖啡'),(336,'奶茶'),(360,'甜品饮'),(392,'果茶'),(408,'星冰乐'),(445,'轻乳茶'),(470,'鲜奶茶'),(517,'多肉水果茶'),(544,'烧仙草'),(569,'椰乳')] if i<end)
  add(n,s,'pot' if s.count('＋')>3 else 'craft' if g in ('星冰乐','多肉水果茶','烧仙草','椰乳') else 'teapot',g)
spec['浓厚芝士拿铁']=(['浓缩咖啡','鲜奶','芝士奶盖'],'teapot')
spec['海盐岩茶轻乳茶']=(['炭焙岩茶','海盐奶盖','轻乳'],'teapot')
spec['桂花轻乳茶'][0].append('桂花糖浆')
spec['芋圆烧仙草'][0].extend(['红薯圆','紫薯圆'])
spec['芋圆烧仙草']=(spec['芋圆烧仙草'][0],'pot')
spec['双重椰椰'][0].append('椰蓉')
spec['茉莉清茶']=(['茉莉绿茶','茉莉花','碎冰'],'craft')
spec['抹茶芝士奶盖']=(['抹茶粉','芝士奶盖','轻乳'],'craft')
vocab=dict(奶油='cream',丝绒='velvet',乳酸菌='cultured_milk',燕麦='oat',蛋糕='cake',冰鲜='chilled')
for line in """苹果 青苹果 香蕉 杨桃 火龙果 哈密瓜 山楂 水蜜桃 猕猴桃 柠檬 枇杷 荔枝 山竹 油桃 橙子 梨 菠萝 李子 石榴 红枣 冬枣 甜瓜 橘子 蓝莓 葡萄 青提 桑葚 草莓 杏子 樱桃 椰子 榴莲 芒果 木瓜 青梅 西瓜 血橙 枳 丑橘 羊角蜜 福寿蟠桃 青芒果 黄桃 柚子 番石榴 杨梅 甜浆果
apple green_apple banana starfruit dragon_fruit hami_melon hawthorn honey_peach kiwi lemon loquat lychee mangosteen nectarine orange pear pineapple plum pomegranate jujube winter_jujube melon tangerine blueberry grape green_grape mulberry strawberry apricot cherry coconut durian mango papaya green_plum watermelon blood_orange trifoliate_orange dekopon horn_melon flat_peach green_mango yellow_peach pomelo guava bayberry sweet_berry
龙井 碧螺春 铁观音 炭焙 四季春 金萱 乌龙 大红袍 岩茶 锡兰 阿萨姆 茉莉 桂花 栀子 白兰 玫瑰 菊花 白桃花 金银花 山茶花 洛神 薰衣草 蝶豆花 香草 芋头 仙草 羽衣甘蓝 紫米 黑芝麻 茶苗 鲜叶 叶 种子 绿茶 红茶 茶 花 食用 桃花
longjing biluochun tieguanyin roasted four_seasons jin_xuan oolong da_hong_pao rock_tea ceylon assam jasmine osmanthus gardenia magnolia rose chrysanthemum peach_blossom honeysuckle camellia hibiscus lavender butterfly_pea vanilla taro grass_jelly kale purple_rice black_sesame tea_seedling fresh_leaves leaves seeds green_tea black_tea tea flower edible peach_blossom
浓缩咖啡 冷萃咖啡 轻乳 炼乳 丝绒乳 奶沫 奶盖 芝士 海盐 燕麦乳 椰乳 厚椰乳 气泡基底 乳酸菌饮料 焦糖 糖浆 酱 蜂蜜 抹茶 粉 花生 碎 白巧克力 巧克力 肉桂 芋泥 椰蓉 椰子脆片 黑糖 珍珠 西米 芋圆 红薯圆 紫薯圆 麻薯 糯米 小丸子 酒酿 熟 布丁 布蕾 蜜红豆 桃胶 椰果 椰奶冻 清凉冻 干 汁 冻 脆啵啵 蛋糕块 夹心饼干 乌梅 风味 冰淇淋 热 鲜奶 果酱 果汁
espresso cold_brew light_milk condensed_milk velvet_milk milk_froth foam cheese sea_salt oat_milk coconut_milk rich_coconut_milk soda_base cultured_milk caramel syrup sauce honey matcha powder peanut bits white_chocolate chocolate cinnamon taro_paste shredded_coconut coconut_chips brown_sugar pearls sago taro_balls sweet_potato_balls purple_yam_balls mochi sticky_rice dumplings fermented_rice cooked pudding creme_brulee candied_beans peach_gum nata_de_coco coconut_jelly crystal_jelly dried juice jelly popping_boba cake_bites sandwich_cookie smoked_plum flavored ice_cream hot fresh_milk jam juice
拿铁 美式 冰沙 气泡水 橙C 柚C 雪梨 柑橘 生椰 椰青 冰萃 枳香 蟠桃 青芒 冰 豆乳 小黄油 黑巧 白巧 法式欧蕾 玛奇朵 浓厚 奶绿 奶茶 奥利奥 红豆 奶 牛乳 杨枝甘露 酸奶 露 可可 饮 清茶 啵啵 果蔬 蜜桃 水 百香 桃桃 星冰乐 咖啡 轻乳茶 岩韵 雪顶 柚香 椰香 白桃 糊 核桃 乳 银耳 多肉 原味 烧仙草 椰奶 招牌 全家福 双重 椰椰 全椰 大满贯
latte americano smoothie sparkling_water orange_c pomelo_c snow_pear mandarin fresh_coconut young_coconut cold_brew citrus flat_peach green_mango iced soy_milk butter dark_chocolate white_chocolate cafe_au_lait macchiato rich green_milk_tea milk_tea cookie red_bean milk whole_milk mango_pomelo_sago yogurt nectar cocoa drink pure_tea boba garden peach water passionfruit double_peach frappe coffee light_milk_tea rock_oolong snow_cap pomelo coconut white_peach paste walnut milk snow_fungus pulpy original grass_jelly_drink coconut_milk signature deluxe double coconut all_coconut supreme""".splitlines():
 if line.isascii():vocab.update(zip(keys,line.split(),strict=True))
 else:keys=line.split()
def slug(n):
 result=[]
 while n:
  key=max((k for k in vocab if n.startswith(k)),key=len,default=n[0])
  if key not in vocab:print('translate',n)
  result.append(vocab.get(key,key));n=n[len(key):]
 return '_'.join(result)
ids={n:slug(n) for n in groups if n not in items}
for n,k in ids.items():items[n]=P+':'+k
for n,k in aliases.items():
 if n not in items:items[n]=items[k]
assert len(set(ids.values()))==len(ids)
import io
work=zipfile.ZipFile(io.BytesIO(jars[F].read('META-INF/jarjar/com.fidtest.fidworkblock-1.0.0.jar')))
recipes.extend(json.loads(work.read(x)) for x in work.namelist() if '/recipe/' in x and x.endswith('.json'))
# Maker recipes share identity and labels with the upstream catalog.
maker='beverage_maker'
additional=['多肉蓝莓','多肉火龙果','多肉菠萝','桂花多肉葡萄']
for n in additional:
 ids[n]=slug(n)
 items[n]=P+':'+ids[n]
 groups[n]='多肉水果茶'
def blend(n,*parts):
 spec[n]=(list(parts),maker)
for n,(a,m) in list(spec.items()):
 if groups[n] not in ('底茶','制茶','种植','配料') and n not in ('鲜奶拿铁','法式欧蕾','桂花桃胶露','红枣桃胶露','蜂蜜桃胶饮'):
  blend(n,*a)
 if groups[n]=='咖啡' and a[:2]==['浓缩咖啡','鲜奶'] and len(a)>2:
  blend(n,'拿铁咖啡',*a[2:])
 if n.endswith('美式') and a[:2]==['浓缩咖啡','水']:
  blend(n,'美式咖啡',*a[2:])
for f,latte,americano,_,sparkling in fruits:
 juice={'甜瓜':'香瓜','杏子':'杏'}.get(f,f)+'果汁'
 if f!='椰子':
  blend(latte,juice,'拿铁咖啡')
  blend(americano,juice,'美式咖啡')
 blend(sparkling,juice,'气泡基底')
 tea=f+'果茶'
 if tea in items and items[tea].startswith(F+'_fruit:'):
  base={'葡萄':'茉莉绿茶','青提':'四季春','芒果':'茉莉绿茶','荔枝':'茉莉绿茶','桑葚':'四季春','火龙果':'茉莉绿茶','菠萝':'四季春'}.get(f,'绿茶')
  groups[tea]='果茶'
  blend(tea,juice,base)
blend('生椰抹茶拿铁','生椰拿铁','抹茶粉')
blend('焦糖玛奇朵','香草拿铁','焦糖')
blend('苹果肉桂美式','苹果美式','肉桂糖浆')
blend('红豆珍珠奶茶','红豆奶茶','黑糖珍珠')
blend('芋圆珍珠奶茶','芋圆奶茶','黑糖珍珠')
blend('茉莉雪顶轻乳茶','茉莉轻乳茶','奶沫')
blend('蜜桃四季春','水蜜桃果汁','四季春')
blend('芝士芋圆葡萄','葡萄果茶','芋圆','芝士奶盖')
for n,(a,m) in list(spec.items()):
 if groups[n]=='果茶' and n not in ['芝士芋圆葡萄','蜜桃四季春']:
  blend(n,*[t+'果汁' if t in ('柠檬','柚子','苹果','杨桃','菠萝','梨','水蜜桃','芒果') else t for t in a])
for n,g in groups.items():
 if g!='多肉水果茶':continue
 prefix,f=n.split('多肉')
 f={'蜜桃':'水蜜桃','雪梨':'梨'}.get(f,f)
 if '芝士' in prefix:
  blend(n,n.replace('芝士',''),'芝士奶盖')
 elif prefix:
  a=spec[n][0] if n in spec else ['桂花乌龙','葡萄','桂花']
  blend(n,f+'果汁',a[0],a[1],*a[2:])
 elif f=='水蜜桃':blend(n,'蜜桃四季春',f)
 elif f+'果茶' in groups:blend(n,f+'果茶',f)
for n in ('轻乳','丝绒乳','奶沫','奶盖','海盐奶盖','芝士奶盖','冷萃咖啡'):
 blend(n,*spec[n][0])
# Mirror Fruit's exact ingredient lists, including repeated milk bottles.
fruit_counts={}
fruit_groups={}
by_id={v:k for k,v in items.items()}
for path in sorted(z.namelist()):
 if '/recipe/' not in path or not path.endswith('.json'):continue
 entry=json.loads(z.read(path))
 result=entry.get('result',{})
 if not isinstance(result,dict):continue
 key=result.get('id','')
 if not key.startswith(F+'_fruit:') or key.endswith('_fried_yogurt'):continue
 for suffix,category in [('_soda','汽水'),('_yogurt','酸奶'),('_milk_drink','乳饮料')]:
  if not key.endswith(suffix):continue
  name=by_id[key]
  assert name not in spec
  blend(name,*(by_id[t['item']] for t in entry['ingredients']))
  fruit_counts[name]=result.get('count',1)
  fruit_groups[name]=category
seen={}
for r in recipes:
 a=r.get('ingredients',[])
 if r.get('type') in ('minecraft:crafting_shapeless','fidworkblock:cooking') and all(isinstance(t,dict) and 'item' in t for t in a):
  seen[r.get('appliance','craft'),tuple(sorted(t['item'] for t in a))]=r.get('result')
for n,(a,m) in spec.items():
 sig=m,tuple(sorted(items[t] for t in a))
 assert sig not in seen,(n,a,seen.get(sig))
 seen[sig]=n
for n in {t for a,m in spec.values() for t in a}|groups.keys():
 ns,k=items[n].split(':')
 assert ns not in jars or f'assets/{ns}/models/item/{k}.json' in jars[ns].namelist(),(n,k)
print(len(ids),len(spec))
from PIL import Image,ImageDraw,ImageColor
import random,base64,hashlib
R=Path('src/main/resources')
A=R/'assets'/P
D=R/'data'/P
def write(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 content=s if isinstance(s,str) else json.dumps(s,ensure_ascii=False,indent=2)
 if not p.exists() or p.read_text('utf8')!=content:p.write_text(content,encoding='utf8')
def save(im,p):
 p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
def external(ns,k):
 return jars[ns].read(f'assets/{ns}/textures/item/{k}.png')
def rgb(hex):return ImageColor.getrgb('#'+hex)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(a,b))
cream=rgb('fff3d8');dark=rgb('372032')
palette=dict(zip([x[0] for x in fruits],('db4146 97c748 eed75a c3ce55 ec4585 f5ab57 bb2b3c fba68f 87ad37 f9d842 f8aa29 f6b3ac 893984 f27c51 ff9224 eeda84 ffd052 b43563 b50e3e 9b392c a7b459 b4db7c f97d26 475fac 8b4fad 60316c f54459 f9ae49 d42145 efe2c2 ebca5b ffa222 f48b35 8ca643 ee5156 d64028 b1bb39 f78627 cce27a ffaaac a5c535 ffaf44 f5a392 f8bc82 d2e677 b42551 c13545').split(),strict=True))
palette.update(dict(蝶豆花='6067eb',薰衣草='aa78d9',茉莉='accc70',桂花='ffc252',白兰='fff9cf',栀子='fff4af',玫瑰='ec6280',菊花='ffbd31',桃花='ffa0bd',金银花='efcd77',山茶花='e56862',洛神='bf2451',龙井='7cad56',碧螺春='68a755',铁观音='aa9239',四季春='9db654',金萱='d2bb50',大红袍='ba552a',锡兰='b66438',阿萨姆='8d4532',芋='af7ed0',紫='754e93',抹茶='81ad4c',红豆='a94448',芝麻='494051',仙草='382437',椰='e5ede8',奶='f2ce99',巧='784333',青芒='adc740',雪梨='ead474',蜜桃='ffa28f',橙='ffa028',柚='f38e75',蟠桃='f68094',香草='eaca87',绿茶='8bac57',红茶='bc6835',珍珠='6a3931',焦糖='bc622c',花生='d99455',芝士='ffe9a4'))
def pigment(n):
 rng=random.Random(n)
 key=next((k for k in sorted(palette,key=len,reverse=True) if k in n),None)
 return mix(rgb(palette[key] if key else rng.choice('d18347 dcad76 b55843 e7bb62 73ad76'.split())),rng.choice([cream,dark]),rng.uniform(.03,.2))
def crop(n,i):
 im=Image.new('RGBA',(16,16));d=ImageDraw.Draw(im)
 rng=random.Random(n);c=pigment(n);green=mix(rgb('46803c'),c,.25)
 for x in (3,8,13):
  top=13-i*3-rng.randrange(2)
  d.line((x,15,x,top),fill=rgb('476432'))
  for y in range(14,top,-2):
   dx=(2+i//2)*rng.choice([-1,1])
   d.line((x,y,x+dx,y-2),fill=green,width=2);d.point((x+dx,y-3),mix(green,cream,.35))
  if i==3:
   if n in tags['edible_flowers']:
    d.ellipse((x-2,top-2,x+2,top+2),fill=mix(c,cream,.25),outline=c);d.point((x,top),rgb('e59930'))
   else:d.polygon([(x,top+2),(x-2,top),(x+1,top-3),(x+1,top)],fill=mix(c,cream,.24))
 return im
drinks={n for n,g in groups.items() if g not in ('制茶','种植','鲜叶','收获','配料')}
refs={}
def icon(n):
 g=groups[n];rng=random.Random(n);a=''.join(spec.get(n,([],''))[0])
 key={'水果拿铁':'cafelatte','水果美式':'cafe_americano','气泡水':'apple_soda','冰沙':'apple_sorbet','星冰乐':'apple_sorbet','多肉水果茶':'apple_fruit_tea','咖啡':'cappuccino','奶茶':'assammilk_tea','椰乳':'apple_milk_drink','烧仙草':'apple_yogurt','轻乳茶':'green_tea_lattes','底茶':'greentea','鲜奶茶':'redteamilkwithpearl','果茶':'apple_fruit_tea','甜品饮':'apple_milk_drink','种植':'greentealeavesseed','鲜叶':'greentealeaves','制茶':'drygreentea','收获':'greentealeaves'}.get(g,'applejam' if n.endswith(('酱','泥')) else 'applejuice' if n.endswith(('汁','浆','乳','奶','咖啡','基底','饮料')) else 'cassavapearl')
 if g=='配料':
  for words,prototype in [('奶盖|奶沫|奶油','cream'),('糖浆','whitesugarsyrup'),('咖啡','cafe_americano'),('奶冻|清凉冻|仙草冻|布丁|布蕾|椰果|桃胶','jelly'),('椰蓉|椰子脆片','coconutmeat'),('芝士|焦糖','butter'),('白巧克力','chocolate'),('芋泥|芝麻酱|蜜红豆','redbeanpaste'),('粉|花生碎|饼干碎','tapiocaflour'),('酒酿|熟紫米|麻薯','cookedglutinousrice'),('乳|奶|饮料','milkbottle'),('冰淇淋','milkicecream'),('干仙草','drygreentea'),('乌梅$','lychee'),('果汁|气泡基底','apple_soda')]:
   if re.search(words,n):key=prototype;break
 if '美式' in n:key='cafe_americano'
 if '拿铁' in n:key='cafelatte'
 ns=F+'_fruit' if key.startswith('apple_') else F
 refs[n]=external(ns,key)
 im=Image.open(io.BytesIO(refs[n])).convert('RGBA')
 c=pigment(n);light=mix(c,cream,.62)
 if g=='底茶' and ('红茶' in n or '焙' in n):c=rgb('ba622a')
 if g=='种植':c=mix(c,rgb('599043'),.42)
 if g in ('鲜叶','制茶'):c=mix(c,rgb('618b36'),.46)
 if g=='收获' and n in tags['edible_flowers']:
  im=Image.new('RGBA',(16,16));d=ImageDraw.Draw(im)
  d.line((4,14,10,4),fill=rgb('508840'),width=2)
  d.polygon([(6,12),(6,8),(2,6),(3,10)],fill=rgb('6b9e39'))
  for x,y in [(7,4),(10,3),(12,6),(9,8),(6,7)]:
   d.ellipse((x-2,y-2,x+2,y+2),fill=c,outline=mix(c,dark,.35));d.point((x,y-1),light)
  d.rectangle((8,5,10,6),fill=rgb('f6b442'));return im
 if g=='收获' and n in ('芋头','杨梅','黑芝麻','紫米'):
  refs[n]=external(F,'lychee' if n=='杨梅' else 'sweetpotato' if n=='芋头' else 'sesame')
  im=Image.open(io.BytesIO(refs[n])).convert('RGBA')
 assert im.size==(16,16)
 pix=im.load();inside=[]
 for y in range(1,15):
  for x in range(1,15):
   r,b,h,alpha=pix[x,y]
   if not alpha or not all(pix[u,v][3] for u,v in [(x-1,y),(x+1,y),(x,y-1),(x,y+1)]):continue
   lum=(r+b+h)/765
   if lum>.94:continue
   tone=c
   if n in drinks:
    if '美式' in n:tone=mix(c,rgb('70351e'),.68 if y<10 else .26)
    if '拿铁' in n:tone=rgb('98512a') if y<6 else cream if y<10 else c
    if g in ('轻乳茶','鲜奶茶','奶茶'):tone=mix(c,cream,.58 if y<10 else .32)
    if g=='椰乳':tone=mix(c,rgb('eafffa') if '椰青' in n else cream,.72)
    if g=='烧仙草':tone=rgb('392336') if y>9 else mix(cream,c,.25)
    if '蝶豆花' in n:tone=mix(rgb('465ee8'),rgb('bb67ce'),y/15)
    if ('奶盖' in a or '芝士' in n or '雪顶' in n) and y<7:tone=cream
   pix[x,y]=mix(mix(dark,tone,min(1,lum*1.7)),cream,max(0,lum-.55))
   inside.append((x,y))
 for x,y in rng.sample(inside,min(len(inside),8 if n in drinks else 4)):
  if y>9 and g=='烧仙草':pix[x,y]=rng.choice([dark,pigment(a.replace('仙草','')),cream])
  elif g=='气泡水':pix[x,y]=cream
  elif g in ('多肉水果茶','星冰乐','冰沙') or n not in drinks:pix[x,y]=rng.choice([c,light])
  elif y>9 and re.search('珍珠|红豆|芋圆|布丁|椰果',a):pix[x,y]=pigment(a.split('鲜奶')[-1])
  else:pix[x,y]=mix(pix[x,y][:3],light,.33)
 if n in drinks and g in ('水果拿铁','水果美式','多肉水果茶','果茶','气泡水','冰沙','星冰乐','轻乳茶'):
  d=ImageDraw.Draw(im);x=rng.choice([3,11]);y=rng.randint(2,4)
  d.ellipse((x-2,y-2,x+2,y+2),fill=c,outline=mix(c,dark,.42))
  d.point((x-1,y),light);d.line((x,y-1,x+1,y-2),fill=rgb('608d3c'))
 return im
def appliance(zh,en):
 key='block.'+P+'.'+maker
 zh[key]='饮料制作机'
 en[key]='Beverage Maker'
 loc=P+':block/'+maker
 write(A/f'blockstates/{maker}.json',dict(variants={'facing='+d:dict(model=loc,y=i*90) for i,d in enumerate(['north','east','south','west'])}))
 write(A/f'models/item/{maker}.json',dict(parent=loc))
 def box(lo,hi,front=None,side=[0,0,16,16]):
  faces={d:dict(texture='#case',uv=side) for d in 'north south east west up down'.split()}
  if front:faces['north']=dict(texture='#face',uv=front)
  for d in ['up','down']:faces[d]['uv']=[1,9,15,14]
  return {'from':lo,'to':hi,'faces':faces}
 elements=[box([1,0,1],[15,2,15],[0,14,16,16],[0,14,16,16]),
           box([1,2,6],[15,5,15],[0,11,16,14],[0,11,16,14]),
           box([1,5,1],[15,16,15],[0,0,16,11],[0,0,16,11]),
           box([7,4,2],[9,5,4],[7,10,9,11],[0,0,1,1]),
           box([6,2,2],[10,4,5],[5,12,11,14],[5,4,9,7])]
 write(A/f'models/block/{maker}.json',dict(parent='minecraft:block/block',textures={'particle':loc,'face':loc,'case':P+':block/casing'},elements=elements))
 write(D/f'loot_table/blocks/{maker}.json',dict(type='minecraft:block',pools=[dict(rolls=1,entries=[dict(type='minecraft:item',name=P+':'+maker)],conditions=[dict(condition='minecraft:survives_explosion')])]))
 write(R/'data/minecraft/tags/block/mineable/pickaxe.json',dict(values=[P+':'+maker]))
 write(D/f'recipe/{maker}.json',dict(type='minecraft:crafting_shaped',category='misc',pattern=['III','GTG',' I '],key=dict(I=dict(item='minecraft:iron_ingot'),G=dict(item='minecraft:glass'),T=dict(item='fidworkblock:teapot')),result=dict(id=P+':'+maker,count=1)))

def build():
 zh={'itemGroup.'+P:'烟火南山：细乳戏分茶'};en={'itemGroup.'+P:'Flavor Immersed Daily: Potus'}
 lines=[];paths={};images=set()
 for n,k in ids.items():
  kind='seed\t'+ids[plants[n]] if n in plants else 'drink' if n in drinks or n in ('冷萃咖啡','浓缩咖啡','燕麦乳','椰乳','厚椰乳','乳酸菌饮料','热鲜奶') else 'item'
  lines.append(k+'\t'+kind)
  for prefix in (['item','block'] if n in plants else ['item']):
   key=prefix+'.'+P+'.'+k;zh[key]=n;en[key]=k.replace('_',' ').title()
  write(A/f'models/item/{k}.json',dict(parent='minecraft:item/generated',textures=dict(layer0=P+':item/'+k)))
  image_path=A/f'textures/item/{k}.png'
  if not image_path.exists():save(icon(n),image_path)
  with Image.open(image_path) as im:
   assert im.size==(16,16)
   images.add(im.convert('RGBA').tobytes())
  if n in plants:
   variants={}
   for i in range(4):
    path='block/'+k+'_'+str(i)
    if not (A/('textures/'+path+'.png')).exists():save(crop(plants[n],i),A/('textures/'+path+'.png'))
    write(A/('models/'+path+'.json'),dict(parent='minecraft:block/crop',render_type='minecraft:cutout',textures=dict(crop=P+':'+path)))
    for age in (i*2,i*2+1):variants['age='+str(age)]=dict(model=P+':'+path)
   write(A/f'blockstates/{k}.json',dict(variants=variants))
   def drop(name):return dict(rolls=1,entries=[dict(type='minecraft:item',name=items[name])])
   mature=drop(plants[n]);mature['conditions']=[dict(condition='minecraft:block_state_property',block=items[n],properties=dict(age='7'))]
   write(D/f'loot_table/blocks/{k}.json',dict(type='minecraft:block',pools=[drop(n),mature]))
 assert len(images)==len(ids)
 write(R/'potus.tsv','\n'.join(lines)+'\n')
 appliance(zh,en)
 write(A/'lang/zh_cn.json',zh);write(A/'lang/en_us.json',en)
 for n,(a,m) in spec.items():
  obj=dict(ingredients=[dict(item=items[t]) for t in a],result=dict(id=items[n],count=fruit_counts.get(n,1)))
  if m==maker:obj.update(type=P+':'+maker,cookingTime=40)
  elif m=='craft':obj.update(type='minecraft:crafting_shapeless',category='misc')
  else:obj.update(type='fidworkblock:cooking',appliance=m,cookingTime=0 if m=='mortar' else 40 if m=='teapot' else 160)
  paths[n]=D/('recipe/'+items[n].split(':')[1]+'.json')
  write(paths[n],obj)
 for n in groups:
  if n in drinks:
   tags['drinks'].append(n)
   for word,tag in zip('拿铁 美式 奶茶 多肉 轻乳茶 冰沙 气泡水 星冰乐 烧仙草 椰'.split(),'latte americano milk_tea fruit_tea light_milk_tea smoothie sparkling_water frappuccino grass_jelly coconut'.split()):
    if word in n or (tag=='fruit_tea' and g=='果茶'):tags['drinks/'+tag].append(n)
  if groups[n]=='制茶':tags['tea_leaves'].append(n)
  if groups[n]=='底茶':tags['tea_bases'].append(n)
  if n.endswith('糖浆'):tags['drink_syrups'].append(n)
  if groups[n]=='配料' and re.search('冻|圆|豆|珍珠|西米|奶盖|布丁|布蕾|麻薯|椰果|啵啵|桃胶',n):tags['drink_toppings'].append(n)
 tags['tea_leaves/green'].append('干绿茶叶');tags['tea_leaves/black'].append('干红茶叶')
 tags['tea_leaves']+=['干绿茶叶','干红茶叶']
 tags['coffee_bases']=['浓缩咖啡','冷萃咖啡','美式咖啡基底']
 tags['milk_bases']=['鲜奶','轻乳','丝绒乳'];tags['plant_milks']=['豆乳','燕麦乳','椰乳','厚椰乳']
 tags['drink_syrups']+=['糖浆','黑糖糖浆']
 for path,names in tags.items():write(D/f'tags/item/{path}.json',dict(values=sorted(set(items[n] for n in names))))
 write(R/'data/minecraft/tags/block/crops.json',dict(values=[items[n] for n in plants]))
 preview(paths)
def preview(paths):
 def data(raw):return 'data:image/png;base64,'+base64.b64encode(raw).decode()
 def read(p):return json.loads(p.read_text('utf8'))
 zh=read(A/'lang/zh_cn.json')
 labels={'minecraft:pink_petals':'粉红色花簇','minecraft:beetroot':'甜菜根','minecraft:blue_orchid':'兰花','minecraft:melon_slice':'西瓜片',F+':brownsugarsyrup':'黑糖糖浆',F+':whitesugarsyrup':'清糖浆',F+':red_bean_block':'红豆'}
 for n,k in items.items():labels.setdefault(k,n)
 for k,v in zh.items():labels[k[5:].replace('.',':')]=v
 devices=dict(craft='工作台',teapot='茶壶',pot='锅',dryer='烘干机',jar='罐子',pressurecooker='高压锅',wok='炒锅',mortar='研钵',squeezingmachine='榨汁机')
 old=Path('potus_preview.html').read_text('utf8') if Path('potus_preview.html').exists() else ''
 prior={name:refs for refs,name in re.findall(r'<header><img src="[^"]+">(.*?)</header><b>([^<]+)</b>',old)}
 template=next((m.group(0) for m in re.finditer(r'<img title="塑料杯模板" src="[^"]+">',old)),'')
 machine=read(D/f'recipe/{maker}.json')
 costs=collections.Counter(''.join(machine['pattern']).replace(' ',''))
 labels.update({'minecraft:iron_ingot':'铁锭','minecraft:glass':'玻璃','fidworkblock:teapot':'茶壶'})
 cost=' ＋ '.join(labels[machine['key'][k]['item']]+' × '+str(v) for k,v in costs.items())
 art=data((A/f'textures/block/{maker}.png').read_bytes())
 gui=data((A/f'textures/gui/{maker}.png').read_bytes())
 cards=[f'<article data-g="设备"><header><img src="{art}" title="正面贴图"></header><b>饮料制作机</b> · Beverage Maker<code>{machine["result"]["id"]}</code><em>工作台</em> {cost}<p>6 个原料槽 · 1 个产物槽 · 默认 40 tick</p><img style="width:352px;max-width:100%" src="{gui}" alt="饮料制作机 GUI"></article>']
 for n,g in sorted(groups.items(),key=lambda pair:pair[0] not in drinks)+list(fruit_groups.items()):
  ns,k=items[n].split(':')
  if n in paths:
   obj=read(paths[n]);assert obj['result']['id']==items[n]
   how='饮料制作机' if obj['type']==P+':'+maker else devices[obj.get('appliance','craft')]
   desc=' ＋ '.join(labels[t['item']] for t in obj['ingredients'])
   if n in fruit_counts:desc+=f" · 产出 ×{obj['result']['count']}"
  else:
   seed=next(s for s in plants if plants[s]==n)
   how='耕地采收';desc=seed+' · 成熟后右键采摘，保留植株'
  if n in ids:
   raw=(A/f'textures/item/{k}.png').read_bytes()
   ref=prior.get(n,'')
   if n in additional or '酸奶' in n or n=='乳酸菌饮料':ref=template
   if n=='白巧克力':ref='<img title="FID 巧克力" src="'+data(external(F,'chocolate'))+'">'
  else:
   raw=external(ns,k);ref='<small>复用 · '+labels[items[n]]+'</small>'
  cards.append(f'<article data-g="{g}"><header><img src="{data(raw)}">{ref}</header><b>{n}</b> · {g}<code>{items[n]}</code><em>{how}</em> {desc}</article>')
 write(Path('potus_preview.html'),"""<!doctype html><html lang=zh-CN><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Potus · 细乳戏分茶</title>
<style>body{background:#f6f3e9;color:#253c34;font:15px/1.6 system-ui;margin:4vw}h1{font: bold 34px serif}nav{position:sticky;top:0;padding:14px 0;background:#f6f3e9}input,select{font:inherit;border:1px solid #cbcbbb;border-radius:8px;padding:8px;max-width:44%}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(280px,100%),1fr));gap:14px}article{padding:18px;background:#fffefa;border-radius:14px}header{display:flex;align-items:end;justify-content:space-between;background:#edf0e5;padding:16px;margin-bottom:16px;border-radius:9px}img{width:98px;image-rendering:pixelated}img+img{width:48px}b{font-size:19px}code{display:block;overflow-wrap:anywhere;color:#727970;font-size:12px;min-height:46px}em{font-style:normal;color:#9a5428;font-weight:bold}</style>
<h1>烟火南山 · 细乳戏分茶</h1>Flavor Immersed Daily: Potus　 /　左侧为成品，右侧为参考原型或复用名称
<nav><input type=search placeholder="搜索名称、ID、原料或设备"><select><option value="">全部分类</option></select> <output></output></nav>
<main>"""+'\n'.join(cards)+"""</main><script>
const list=[...document.querySelectorAll('article')],q=document.querySelector('input'),s=document.querySelector('select');
for(const g of new Set(list.map(a=>a.dataset.g)))s.add(new Option(g,g));
function filter(){let count=0;for(const a of list){a.hidden=!!((s.value&&a.dataset.g!=s.value)||!a.textContent.toLowerCase().includes(q.value.toLowerCase().trim()));if(!a.hidden)count++}document.querySelector('output').value=count+' 项'}
q.oninput=s.onchange=filter;filter()</script></html>""")
def verify():
 available={k for k in items.values() if not k.startswith(P+':')}
 for _ in range(len(groups)):
  before=len(available)
  available.update(items[n] for n,(a,m) in spec.items() if all(items[t] in available for t in a))
  available.update(items[n] for seed,n in plants.items() if items[seed] in available)
  if len(available)==before:break
 assert not set(items.values())-available
 assert len([n for n in drinks if groups[n] in ('轻乳茶','鲜奶茶','多肉水果茶','烧仙草','椰乳') if n not in additional])==120
 assert all(x[-2] in drinks for i,x in rows if 414<=i<=567 and x[0].isdigit())
 assert all(len(a)<={maker:6,'teapot':4,'wok':4,'pot':6,'craft':9,'jar':4,'pressurecooker':3}.get(m,1) for a,m in spec.values())
 assert all(re.fullmatch('[a-z0-9_]+',k) for k in ids.values())
if __name__=='__main__':
 verify()
 build()
 from flavors import expand
 expand(globals())
