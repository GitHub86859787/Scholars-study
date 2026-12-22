import json,re,shutil,sys
R='/home/user/Scholars-study/'; f=R+'history.html'; s=open('base.html',encoding='utf8').read()
def r(a,b,t=None):
    global s
    if b in s and a not in s: return
    assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
E=['3000bce','500bce','200ce','1000ce','1400ce','1800ce','modern']
PAL=['#5dd9d0','#e0a83e','#c86b52','#8fb26a','#9b7fb0','#6f97c4','#d98a4a']
js=lambda x:json.dumps(x,ensure_ascii=False)
hd=s.index('const hotspotsData'); ed=s.index('const eraDetail'); hot=s[hd:ed]
i=hot.index("\n  '3000bce': ["); tail=hot[hot.rindex('\n};'):]
o=hot[:i]; D={}
for e in E:
    d=json.load(open(f'era/{e}_out.json')); D[e]=d; L=[]
    for n,(id_,zh,desc,ly,rg,en) in enumerate(d['hs']):
        P=lambda q:'['+','.join('{x:%g,y:%g}'%tuple(p) for p in q)+']'
        L.append(f"    {{ type:'poly', id:{js(id_)}, name:{js(zh)}, en:{js(en)}, points:{P(rg[0])}, "+(f"rings:[{','.join(P(q) for q in rg[1:])}], " if len(rg)>1 else '')+f"color:'{PAL[n%7]}', "+(f"layer:'{ly}', " if ly else '')+f"desc:{js(desc)} }}")
    o+=f"\n  {js(e)}: [\n"+',\n'.join(L)+'\n  ]'+(',' if e!=E[-1] else '')
s=s[:hd]+o+tail+s[ed:]
# 细节图与文字
a=s.index('const eraDetail'); b=s.index('\n};',a); blk=s[a:b]; k=blk.find("\n  '3000bce'") if "\n  '3000bce'" in blk else blk.find('\n  "3000bce"')
if k>0: blk=blk[:k].rstrip(',')
for e in E: blk+=f",\n  {js(e)}: {{ src: 'images/map_{e}_detail.jpg', labels: [\n"+',\n'.join('    '+js(l) for l in D[e]['labels'])+'\n  ] }'
s=s[:a]+blk+s[b:]
# 页面逻辑
r("return eraDetail[currentEraId] ? 8 : 5;","return currentEraId.startsWith('prehistoric') ? (eraDetail[currentEraId] ? 8 : 5) : 12; /* 小国多，要放得更大才排得下 */")
r("  const info = regionDetails[regionId];\n","  // 各时期用自己的说明，避免把后世的内容写进早期地图；史前沿用 regionDetails\n  const spot = (hotspotsData[currentEraId] || []).find(h => h.id === regionId);\n  const info = spot && spot.en ? { title: spot.name, titleEn: spot.en, desc: spot.desc } : regionDetails[regionId];\n")
r("      const pts = h.points.map(p => p.x + ',' + p.y).join(' ');\n","")
a=s.index("      // Polygon hotspot\n"); b=s.index("      svg.appendChild(polygon);\n",a)+len("      svg.appendChild(polygon);\n")
s=s[:a]+'''      // Polygon hotspot（一个区域可由几块组成，例如本土与岛屿）
      [h.points, ...(h.rings || [])].forEach(ring => {
        const polygon = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
        polygon.setAttribute('points', ring.map(p => p.x + ',' + p.y).join(' '));
        polygon.setAttribute('class', 'hotspot-poly' + (h.id === selectedRegionId ? ' selected' : ''));
        polygon.setAttribute('data-id', h.id);
        polygon.addEventListener('click', (e) => { e.stopPropagation(); openPanel(h.id); });
        svg.appendChild(polygon);
      });
'''+s[b:]
r("  document.querySelectorAll('.hotspot').forEach(h => {\n    const isSelected","  document.querySelectorAll('.hotspot-poly').forEach(p => p.classList.toggle('selected', p.getAttribute('data-id') === regionId));\n  document.querySelectorAll('.hotspot').forEach(h => {\n    const isSelected")
r(".geo-label.m { color:#5a2f12; }",'''.geo-label.cru { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(50% + 5px),-6px); }
.geo-label.crd { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(50% + 5px),6px); }
.geo-label.clu { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(-50% - 5px),-6px); }
.geo-label.cld { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(-50% - 5px),6px); }
.geo-label.cru::before { left:-5px!important; top:calc(50% + 6px)!important; }
.geo-label.crd::before { left:-5px!important; top:calc(50% - 6px)!important; }
.geo-label.clu::before { left:calc(100% + 5px)!important; top:calc(50% + 6px)!important; }
.geo-label.cld::before { left:calc(100% + 5px)!important; top:calc(50% - 6px)!important; }
.geo-label.t { font-size:11px!important; font-weight:700; color:#33200f!important; letter-spacing:0.05em; }
.geo-label.t::before { background:#f0d9a4!important; box-shadow:0 0 0 1.5px #5a2d14!important; }
.geo-label.S { font-size:14px; font-weight:700; color:#24150a; letter-spacing:0.1em; transform:translate(-50%,-50%) scale(calc(var(--inv) * var(--k, 1))); }
.geo-label.s { font-size:11.5px; font-weight:700; color:#33200f; }
/* 城市：圆点在真实位置，文字放在下/上/右/左 */
.geo-label[class*=" c"] { font-size:10px; letter-spacing:0.04em; color:#3b1d10; }
.geo-label.c { transform:translate(-50%,-50%) scale(var(--inv)) translate(0,9px); }
.geo-label.cu { transform:translate(-50%,-50%) scale(var(--inv)) translate(0,-9px); }
.geo-label.cr { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(50% + 5px),0); }
.geo-label.cl { transform:translate(-50%,-50%) scale(var(--inv)) translate(calc(-50% - 5px),0); }
.geo-label[class*=" c"]::before { content:''; position:absolute; width:5px; height:5px; margin:-2.5px; border-radius:50%; background:#7a1f12; box-shadow:0 0 0 1px #f0d9a4; left:50%; top:50%; }
.geo-label.c::before { top:calc(50% - 9px); }
.geo-label.cu::before { top:calc(50% + 9px); }
.geo-label.cr::before { left:-5px; }
.geo-label.cl::before { left:calc(100% + 5px); }
.geo-label.m { color:#5a2f12; }''')
r("data-nz=\"${l[6] || ''}\" style=","data-nz=\"${l[6] || ''}\" ${l[4] === 'S' ? `data-s=\"${l[5]}\"` : ''} style=")
r("${l[5] ? `<small>","${l[4] === 'e' && l[5] ? `<small>")
r("    el.classList.toggle('show', scale >= +el.dataset.z);\n",'''    // 国名（S）先跟着地图一起变大，到 14px 为止；细节图没加载好时，图上本来就印着国名，不重复显示
    const big = el.dataset.s;
    if (big) el.style.setProperty('--k', Math.min(1, big * mapW / 1448 * scale / 14));
    el.classList.toggle('show', scale >= +el.dataset.z && (!big || !!detail.ready));
''')
r("  box.style.setProperty('--inv', 1 / scale);\n","  box.style.setProperty('--inv', 1 / scale);\n  const mapW = document.getElementById('map-image').offsetWidth;\n")
r("逐级出现的环境说明与山川名：[名称, 左%, 上%, 从几倍开始显示, 类别 e环境/m山/w水, 说明, 说明从几倍开始显示]","逐级出现的文字：[名称, 左%, 上%, 从几倍开始显示, 类别, 说明, 说明从几倍开始显示]\n// 类别：S国名(第6项是图上字号) s小国 c/cu/cr/cl城市(字在点的下/上/右/左) e环境 m山 w水。只写当时存在的，由 tools/map 生成")
for a,b in (('时：人类','时：人类'),): pass
r("古典时代：波斯、希腊、春秋、印度列国","古典时代：波斯、希腊城邦、春秋诸侯、印度列国")
r("中世纪：宋、拜占庭、阿拉伯、维京","中世纪：宋、辽、拜占庭、伊斯兰诸国、维京")
r("殖民时代：大英帝国、美国、大清、俄罗斯","革命与殖民时代：大清、俄罗斯、英国、法国、美国")
open(f,'w',encoding='utf8').write(s)
