"""Potus specialty flavors and optional addon resource links."""
import json, re, base64, subprocess
from pathlib import Path

FLAVORS = [
 ('rose','玫瑰','玫瑰酱','食用玫瑰','d74469'),
 ('honey_pomelo','蜂蜜柚子','蜂蜜柚子酱','柚子','ffa52e'),
 ('black_sesame','黑芝麻','黑芝麻酱','黑芝麻','504458'),
 ('grass_jelly','仙草','仙草汁','仙草','3e4b34'),
 ('smoked_plum','乌梅','乌梅风味酱','乌梅','692e43'),
 ('green_apple','青苹果','青苹果果酱','青苹果','93cc39'),
 ('red_date','红枣','红枣果酱','红枣','ac321e'),
 ('bayberry','杨梅','杨梅果酱','杨梅','b61048')]
CATEGORIES = dict(popsicle='棒冰',ice_cream='冰淇淋',soda='汽水',milk_drink='乳饮料',
 yogurt='酸奶',fried_yogurt='炒酸奶',rice='饭',fruit_tea='果茶',jelly='果冻',
 hard_candy='硬糖',gummy_candy='橡皮糖',preserved_fruit='果脯',sorbet='刨冰')

# Preserve whole fruit only. Use seeds and herbs for suitable desserts.
OMIT = {
 'rose': {'preserved_fruit'},
 'black_sesame': {'preserved_fruit','soda','fruit_tea','gummy_candy'},
 'grass_jelly': {'preserved_fruit','rice','hard_candy','gummy_candy','fried_yogurt'},
 'honey_pomelo': {'rice'},
 'smoked_plum': {'rice'},
 'green_apple': {'rice'},
 'bayberry': {'rice'},
}

def expand(ctx):
 globals().update({k:v for k,v in ctx.items() if not k.startswith('_')})
 fruit=F+'_fruit'
 argo=F+'_argo'
 prefix=P+':'
 def read(p):return json.loads(p.read_bytes())
 lang={k:read(A/f'lang/{k}.json') for k in ('zh_cn','en_us')}
 lines=(R/'potus.tsv').read_text().splitlines()
 names={v:k for k,v in items.items()}
 names.update({'minecraft:stick':'木棍','minecraft:ice':'冰块','minecraft:apple':'苹果','minecraft:glass':'玻璃'})
 samples={}
 for path in z.namelist():
  if '/recipe/' in path and '/apple_' in path and path.endswith('.json'):
   samples[Path(path).stem[6:]]=json.loads(z.read(path))
 for cat,suffix in [('ice_cream','icecream'),('popsicle','popsicle')]:
  samples[cat]=next(r for r in recipes if isinstance(r.get('result'),dict) and r['result'].get('id')==F+':apple'+suffix)
 info={}; req={}; render=[]
 for cat,title in CATEGORIES.items():
  source=F if cat in ('ice_cream','popsicle') else fruit
  family=['strawberry','orange','coconut','blueberry','plum','apple','winterjujube','mulberry']
  for i,(fl,cn,sauce,raw,color) in enumerate(FLAVORS):
   flavor=family[i]
   if cat=='popsicle':flavor=['strawberry','orange','','coffee','plum','apple','winterjujube','mulberry'][i]
   if cat=='ice_cream' and i in (2,3):flavor='milk' if i==2 else 'coffee'
   prototype=external(source,flavor+(cat.replace('_','') if source==F else '_'+cat))
   k=fl+'_'+cat
   if cat in OMIT.get(fl,()):continue
   key=prefix+k
   if k in (ids['仙草冻'],'honey_pomelo_fruit_tea'):continue
   assert k not in ids.values() and cn+title not in items
   label='item.'+P+'.'+k
   display={'rose_fruit_tea':'玫瑰花茶','grass_jelly_fruit_tea':'仙草茶','honey_pomelo_preserved_fruit':'蜂蜜柚子蜜饯','smoked_plum_preserved_fruit':'蜜饯乌梅','rose_rice':'玫瑰花饭'}.get(k,cn+title)
   names[key]=lang['zh_cn'][label]=display
   lang['en_us'][label]=k.replace('_',' ').title()
   req[key]=set() if source==F else {fruit}
   if fl=='honey_pomelo':req[key].add(argo)
   kind='drink' if cat in ('milk_drink','fruit_tea','soda') else 'food'
   lines.append(k+'\t'+kind+'\t'+str(6 if cat=='rice' else 2 if cat in ('gummy_candy','hard_candy','popsicle') else 4))
   write(A/f'models/item/{k}.json',dict(parent='minecraft:item/generated',textures=dict(layer0=P+':item/'+k)))
   render.append([k,color,i,base64.b64encode(prototype).decode()])
   obj=json.loads(json.dumps(samples[cat]).replace('minecraft:apple',items[raw]).replace(F+':applejam',items[sauce]))
   result=obj.get('result') or obj['results'][0]
   result['id']=key
   if cat=='preserved_fruit' and fl in ('smoked_plum','honey_pomelo'):
    obj=dict(type='fidworkblock:cooking',appliance='jar',ingredients=[dict(item=items[raw]),dict(item=items[sauce]),dict(item=items['糖浆'])],result=result,cookingTime=120)
   if cat in ('milk_drink','soda','yogurt','fruit_tea'):
    if cat=='fruit_tea':obj['ingredients']=[dict(item=items[sauce]),dict(item=items['绿茶'])]
    obj=dict(type=prefix+maker,ingredients=obj['ingredients'],result=result,cookingTime=40)
   write(D/f'recipe/{k}.json',obj)
   info[key]=(cn,title,prototype,obj,result['count'])
 assert len(info)==len(FLAVORS)*len(CATEGORIES)-2-sum(map(len,OMIT.values()))
 jobs=Path('build/flavors.json')
 jobs.parent.mkdir(exist_ok=True)
 tea_colors='92b83a b2c951 b74620 993514 c6a442 99551f daaf4e e7bc56 b44e20 8a3916 bccb54 c8d875 d9da8a e6bd42 c1c765 c94d49 d3722a c97642 e4a533 e8c476 eb9277 d9be6b f3cf4e d6c54a c22c55 5850c8'.split()
 tea_ids=[k for n,k in ids.items() if groups[n]=='底茶']
 assert len(tea_colors)==len(tea_ids)
 encode=lambda b:base64.b64encode(b).decode()
 for k,c in zip(tea_ids,tea_colors):
  render.append([k,c,-1,encode(external(F,'greentea')),encode(external(F,'redtea'))])
 old=Path('potus_preview.html').read_text('utf8')
 cup=re.search(r'title="塑料杯模板" src="data:image/png;base64,([^"]+)',old)[1]
 for n,k in ids.items():
  if groups[n] in ('果茶','多肉水果茶'):
   render.append([k,'',-2,encode((A/f'textures/item/{k}.png').read_bytes()),cup])
 write(jobs,render)
 subprocess.run(['pwsh','-NoProfile','-File','pixels.ps1'],check=True)
 for code,data in lang.items():write(A/f'lang/{code}.json',data)
 # Resolve optional dependencies transitively, including existing Fruit teas.
 data={}
 for path in (D/'recipe').glob('*.json'):
  obj=read(path)
  out=(obj.get('result') or obj['results'][0])['id']
  assert out not in data
  data[out]=(path,obj)
  req.setdefault(out,set())
 for _ in range(len(data)):
  changed=False
  for out,(path,obj) in data.items():
   before=len(req[out])
   for id in [out]+[x['item'] for x in obj.get('ingredients',[]) if 'item' in x]:
    ns=id.split(':')[0]
    if ns in (argo,fruit):req[out].add(ns)
    req[out].update(req.get(id,()))
   changed |= before!=len(req[out])
  if not changed:break
 signatures={}
 for out,(path,obj) in data.items():
  if req[out]:obj['neoforge:conditions']=[dict(type='neoforge:mod_loaded',modid=m) for m in sorted(req[out])]
  else:obj.pop('neoforge:conditions',None)
  write(path,obj)
  sig=(obj['type'],obj.get('appliance'),obj.get('mode','dry'),tuple(sorted(json.dumps(t) for t in obj.get('ingredients',[]))))
  assert sig not in signatures,(out,signatures.get(sig))
  signatures[sig]=out
 for i,line in enumerate(lines):
  fields=line.split('\t')
  mods=req.get(prefix+fields[0])
  if mods:lines[i]='\t'.join((fields+[''])[:3]+[','.join(sorted(mods))])
 write(R/'potus.tsv','\n'.join(lines)+'\n')
 for path in (D/'tags/item').rglob('*.json'):
  obj=read(path)
  values=[v if isinstance(v,str) else v['id'] for v in obj['values']]
  if path.name=='drinks.json':values.extend(key for key in info if key.endswith(('_soda','_milk_drink','_fruit_tea')))
  obj['values']=[dict(id=v,required=False) if req.get(v) or v.startswith((argo+':',fruit+':')) else v for v in dict.fromkeys(values)]
  write(path,obj)
 page=Path('potus_preview.html')
 html=page.read_text('utf8')
 for k,_,i,*_ in render:
  if i<0:
   raw=encode((A/f'textures/item/{k}.png').read_bytes())
   html=re.sub(r'(<article [^>]+><header><img src="data:image/png;base64,)[^"]+(?="[^\n]*?:'+k+r'</code>)',lambda m:m[1]+raw,html)
 write(page,html)
 preview_flavors(info,lang['en_us'],names,req)

def preview_flavors(info,en,names,req):
 def uri(b):return 'data:image/png;base64,'+base64.b64encode(b).decode()
 page=Path('potus_preview.html')
 html=page.read_text('utf8')
 cards=[]
 devices={'dryer':'烘干机','pot':'锅','jar':'罐子','wok':'炒锅','egg_breaking':'打蛋器','crafting_shapeless':'工作台','beverage_maker':'饮料制作机'}
 for key,(fl,title,prototype,obj,count) in info.items():
  k=key.split(':')[1]
  img=uri((A/f'textures/item/{k}.png').read_bytes())
  device=devices[obj.get('appliance',obj['type'].split(':')[1])]
  if obj.get('mode')=='oven':device+='（烘烤）'
  ingredients=' ＋ '.join(names[t['item']] for t in obj['ingredients'])
  mods=' + '.join('Fruit' if m.endswith('_fruit') else 'FIDA' for m in sorted(req[key])) or '仅 FID'
  cards.append(f'<article data-g="{title}" data-fl="{fl}" data-mod="{mods}"><header><img src="{img}"><img title="参考原型" src="{uri(prototype)}"></header><b>{names[key]}</b> · {title}<br>{en["item."+P+"."+k]}<code>{key}</code><em>{device}</em> {ingredients} → {names[key]} × {count}<br>{fl} · {mods}</article>')
 for key,fl,title in [('honey_pomelo_tea','蜂蜜柚子','果茶'),('grass_jelly_jelly','仙草','果冻')]:
  entry=re.search(r'<article [^>]*>(?:(?!</article>).)*<code>'+P+':'+key+r'</code>.*?</article>',html)[0]
  mod='FIDA' if key=='honey_pomelo_tea' else '仅 FID'
  updated=entry.replace('<article ',f'<article data-fl="{fl}" data-mod="{mod}" data-extra="{title}" ').replace('</article>',f'<br>{fl} · {title} · {mod} · 复用已有成品</article>')
  html=html.replace(entry,updated)
 html=html.replace('<main>','<main>\n'+'\n'.join(cards)+'\n').replace('</select> <output>', '</select> <select id="fl"><option value="">全部风味</option></select> <select id="dep"><option value="">全部附属</option></select> <output>')
 html=html.replace('a.dataset.g!=s.value','a.dataset.g!=s.value&&a.dataset.extra!=s.value')
 html=html.replace('function filter()',"""const flavor=document.querySelector('#fl'),dep=document.querySelector('#dep');
for(const [sel,key] of [[flavor,'fl'],[dep,'mod']])for(const v of new Set(list.map(a=>a.dataset[key]).filter(Boolean)))sel.add(new Option(v,v));
flavor.onchange=dep.onchange=()=>filter();
function filter()""").replace('a.hidden=!!(','a.hidden=!!((flavor.value&&a.dataset.fl!==flavor.value)||(dep.value&&a.dataset.mod!==dep.value)||')
 write(page,html)
