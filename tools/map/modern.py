import nemask,re,json
PAL=dict(zip(range(1,8),['pink','green','gold','purple','blue','orange','teal']))
FIX={'CHN':'red','TWN':'red','HKG':'red','MAC':'red','RUS':'pink','USA':'orange','CAN':'green','BRA':'green','AUS':'orange','IND':'green','GRL':'grey','MNG':'gold','KAZ':'olive','JPN':'orange','PRK':'green','KOR':'blue'}
ID={'usa':'USA','canada':'CAN','mexico':'MEX','cuba':'CUB','guatemala':'GTM','colombia':'COL','peru':'PER','brazil':'BRA','bolivia':'BOL','chile':'CHL','argentina':'ARG','russia':'RUS','china':'CHN','mongolia':'MNG','kazakhstan':'KAZ','india':'IND','japan':'JPN','south_korea':'KOR','myanmar':'MMR','thailand':'THA','vietnam':'VNM','malaysia':'MYS','indonesia':'IDN','australia':'AUS','new_zealand':'NZL','uk':'GBR','ireland':'IRL','france':'FRA','spain':'ESP','portugal':'PRT','germany':'DEU','italy':'ITA','poland':'POL','ukraine':'UKR','turkey':'TUR','iran':'IRN','iraq':'IRQ','saudi_arabia':'SAU','egypt':'EGY','algeria':'DZA','libya':'LBY','sudan':'SDN','ethiopia':'ETH','dr_congo':'COD','tanzania':'TZA','madagascar':'MDG','greenland':'GRL','finland':'FIN','sweden':'SWE','norway':'NOR','south_africa':'ZAF','namibia':'NAM','botswana':'BWA','zimbabwe':'ZWE','zambia':'ZMB','kenya':'KEN','angola':'AGO','nigeria':'NGA','chad':'TCD','niger':'NER','mali':'MLI','ghana':'GHA','yemen':'YEM','senegal':'SEN','mauritania':'MRT','morocco':'MAR','south_sudan':'SDS','car':'CAF','singapore':'SGP','belarus':'BLR','netherlands':'NLD','belgium':'BEL','denmark':'DNK','iceland':'ISL','romania':'ROU','greece':'GRC','switzerland':'CHE'}
NEW={'PAK':('巴基斯坦','印度河流域的人口大国，1947年与印度分治后建国。'),'AFG':('阿富汗','亚洲腹地的山地国家，几十年战乱不断，2021年塔利班重新掌权。'),'BGD':('孟加拉国','恒河三角洲上人口稠密的国家，成衣出口大国，常受洪水威胁。'),'PHL':('菲律宾','七千多个岛屿组成的国家，海外务工人员的汇款是重要收入。'),'PRK':('朝鲜','朝鲜半岛北部国家，长期对外封闭，拥有核武器。'),'UZB':('乌兹别克斯坦','中亚人口最多的国家，撒马尔罕与布哈拉是丝绸之路古城。'),'TKM':('土库曼斯坦','大部分是沙漠，天然气储量丰富。'),'SYR':('叙利亚','古老的文明之地，2011年起内战使数百万人流离失所。'),'VEN':('委内瑞拉','石油储量居世界前列，近年经济危机使数百万人外迁。'),'ECU':('厄瓜多尔','赤道穿过的国家，加拉帕戈斯群岛启发了达尔文。'),'PRY':('巴拉圭','南美内陆国，西班牙语和瓜拉尼语并用。'),'URY':('乌拉圭','南美小国，畜牧业发达，1930年主办了首届世界杯。'),'MOZ':('莫桑比克','非洲东南部沿海国家，官方语言是葡萄牙语。'),'SOM':('索马里','位于“非洲之角”，长期动荡，海岸线漫长。'),'CMR':('喀麦隆','地貌丰富，有“非洲缩影”之称。'),'PNG':('巴布亚新几内亚','有八百多种语言，是世界上语言最多样的国家。'),'NPL':('尼泊尔','喜马拉雅山南麓的国家，珠穆朗玛峰在它与中国的边界上。'),'LAO':('老挝','东南亚内陆国，湄公河流经全境。'),'KHM':('柬埔寨','吴哥窟所在的国家，洞里萨湖盛产鱼。'),'LKA':('斯里兰卡','印度洋岛国，以锡兰红茶闻名。'),'OMN':('阿曼','阿拉伯半岛东南的君主国，历史上的航海强国。'),'COG':('刚果（布）','首都布拉柴维尔与金沙萨隔河相望。'),'GAB':('加蓬','国土大部分被雨林覆盖。'),'CIV':('科特迪瓦','世界最大的可可生产国。'),'SRB':('塞尔维亚','巴尔干内陆国，首都贝尔格莱德位于多瑙河畔。'),'BGR':('保加利亚','巴尔干国家，玫瑰油闻名，使用基里尔字母。'),'HUN':('匈牙利','中欧内陆国，首都布达佩斯横跨多瑙河。'),'AUT':('奥地利','阿尔卑斯山国，维也纳是音乐之都。'),'CZE':('捷克','中欧国家，工业发达，首都布拉格保存完好。'),'TUN':('突尼斯','北非国家，古城迦太基所在地。')}
BIG={'RUS':22,'CHN':21,'USA':20,'CAN':19,'BRA':19,'AUS':19,'IND':16,'KAZ':13,'ARG':12,'MNG':12,'DZA':12,'GRL':14,'MEX':12,'IDN':12,'SAU':12,'IRN':11,'LBY':11,'SDN':11,'COD':11,'ZAF':11,'EGY':11,'PER':10.5,'COL':10.5,'JPN':12,'TCD':10.5,'NER':10.5,'MLI':10.5,'ETH':10.5,'AGO':10.5,'TUR':10.5}
AT={'JPN':(145,35),'IDN':(105,-11.5),'USA':(-99,40.5),'CAN':(-108,57.5),'RUS':(100,63),'CHN':(103,35),'GRL':(-41,72)}
SHORT={'CHN':'China','USA':'United States','COD':'DR Congo'}
from more_modern import NEW2,DOT
NEW.update(NEW2)
def ents():
    s=open('base.html',encoding='utf8').read(); s=s[s.index('  modern: ['):s.index('const eraDetail')]
    old={}
    for i,n,d in re.findall(r"id:'(\w+)', name:'([^']*)'.*?desc:'([^']*)'",s): old.setdefault(i,(n,d))
    rev={v:k for k,v in ID.items()}; o=[]
    ex={'china':[c['geometry'] for c in nemask.CO if c['properties']['ADM0_A3'] in('TWN','HKG','MAC')],'cyp':[c['geometry'] for c in nemask.CO if c['properties']['ADM0_A3']=='CYN'],'som':[c['geometry'] for c in nemask.CO if c['properties']['ADM0_A3']=='SOL']}
    D={'argentina':'探戈与潘帕斯之国，农业出口大国，经济起伏剧烈。','nigeria':'非洲人口最多的国家，石油大国，电影业“诺莱坞”产量惊人。'}
    for c in sorted(nemask.CO,key=lambda c:-c['properties'].get('POP_EST',0) if 0 else c['properties']['ADM0_A3']):
        p=c['properties']; a=p['ADM0_A3']
        if a in('ATA','TWN','HKG','MAC','CYN','SOL'): continue
        col=FIX.get(a) or PAL.get(p.get('MAPCOLOR7',1),'olive')
        if a in rev: i=rev[a]; zh,d=old[i]; d=D.get(i,d)
        elif a in NEW: i=a.lower(); zh,d=NEW[a]
        else: i='~'+a.lower(); zh,d='',''
        zh='阿根廷' if a=='ARG' else zh
        o.append((i,zh,SHORT.get(a,p['NAME_EN']),col,'s',BIG.get(a,0),None,d,AT.get(a) or DOT.get(a),[c['geometry']]+ex.get(i,[]),DOT.get(a)))
    o.sort(key=lambda e:e[0]=='singapore'); return o
