# 地图生成脚本（史前 / 约2万年前）

网页运行不需要这个文件夹，只有重画地图时才用。

1. `pip install numpy scipy pillow bpy opencv-python-headless`（bpy 5.2 需要 Python 3.13）
2. 高程数据：把 `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/4/{x}/{y}.png`（x、y 均为 0–15）存为 `tiles/{x}_{y}.png`
3. 字体：Google Fonts 的 Noto Serif SC、Cormorant Garamond（含 Italic），存为 `fonts/NotoSerifSC.ttf`、`Cormorant.ttf`、`CormorantI.ttf`
4. 在本文件夹依次运行：
   - `python prep.py`：海平面降 120 米、冰盖、配色
   - `python render.py 96 100 r.png`：Blender 立体光影
   - `python page.py && node shot.js`：路线、地名、图例，输出 `map.png`
   - `python hs.py`：输出网页点击区域 `hs.json`

海岸线由真实高程推算；冰盖边界与气候配色是手工近似，迁徙路线与年代为示意。

## 两个版本

- **立体版（备用）**：上面的步骤，成品是 `images/map_prehistoric_3d.png`，点击区域在 `history.html` 的 `prehistoric_3d`。
- **羊皮纸版（正在使用）**：成品是 `images/map_prehistoric.png`，点击区域在 `prehistoric`。
  1. 准备好 `tiles/`，字体另需 `KaiB.ttf`（LXGW WenKai TC Bold）和 `EBG.ttf`（EB Garamond）
  2. 取出最初的原图当纸张底：`git show cdbc807:images/map_prehistoric.png > orig.jpg`
  3. `python paint.py && python page2.py && node shot2.js`，输出 `map2.png`；`python hs2.py` 输出点击区域

## 放大用的高清细节图（`images/map_prehistoric_detail.jpg`）

1. 高程换成第 5 级：`terrarium/5/{x}/{y}.png`（0–31）存为 `tiles5/{x}_{y}.png`；河湖用 Natural Earth 的 `ne_50m_rivers_lake_centerlines`、`ne_50m_lakes`（geojson）存为 `ne/*.json`
2. 先跑完 `paint.py` 和 `page2.py`，再 `python paint_hi.py`
3. `sed 's#src=p_base.png style="#src=p_hi.png width=2172 height=1629 style="#' map2.html > map3.html && node shot3.js`
4. `python labels.py` 输出放大后显示的地名 `labels.json`，对应 `history.html` 里的 `eraDetail`

河流、湖泊是今天的位置，冰盖下的不画。另手工加了当时的邦纳维尔湖与卡奔塔利亚湖。
植被分区在 `biome.py`，依据通行的末次冰盛期重建手工近似；环境说明在 `labels.py`，不写当时不存在的地名。

## 公元前3000年 — 现代（七张）

原则：只画、只写那个时期真正有的东西。

顺序：`paint_now.py`（今日海岸线底图与山峰）→ `paint_era.py`（植被、农田、湖泊河道、疆界）→ `page_era.py`（文字排版与热点）→ `shot_era.js`（出图）→ `inject.py`（写入 history.html）→ `fix_pan.py`（拖动边界、换图不闪黑；必须接在 inject 之后）→ `test_eras.js`（逐个区域测试）、`test_pan.js`（拖动测试）。

- 政权、城市、说明：`eras_a.py`、`eras_b.py`；文化圈与商路：`layers.py`；现代国家：`modern.py`；国名位置微调：`at.py`。
- 历史疆界是手工近似，不是测绘数据。海岸线用今天的，未还原古代海岸变化。
- 现代国界、河湖、冰川来自 Natural Earth（公有领域），按其默认的实际控制线绘制；台湾沿用原图做法，与中国同色。
- 历史时期不画水库；咸海画成干涸前的大小；1194—1855 年黄河走夺淮入黄海的河道。
- `inject.py` 与 `modern.py` 读取 `base.html`，即改动前的页面：`git show 4e1dc90:history.html > base.html`。

### 补全（现代 193 个联合国会员国 + 各时期遗漏的政权）

- `more_modern.py`：其余会员国、两个观察员国，以及科索沃、西撒哈拉、库克群岛、纽埃。海外领地画了颜色但不单独标名。
- `more_eras.py`：各历史时期补充的政权与人群；默认只填空白处，id 前加 `!` 才盖在大国之上。
- 国名必须落在本国范围内；放不下时用圆点标在原位、文字引到旁边。现代与历史各图最多放大 12 倍。
- `test_all_regions.js`：逐个检查每个区域能否点到、内容对不对，并在各放大倍数下检查文字重叠。
