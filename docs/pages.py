# Additional numerical experiments. Each printed figure reads the same data as the site.
from article import anchors,chapters,sources,repo
from statistics import median
trials,survey,rays,ins=[json.loads(Path('docs/'+q+'.json').read_text()) for q in ['trials','survey','rays','inertial']]
mm=A('mm','мм','毫米')
ms=A('ms','мс','毫秒')
def dec(v,n=2):
 s=f'{v:.{n}f}'
 return s.replace('.',',') if lang=='RU' else s
def chapter(i):
 global block
 block=[A(*s.split('|')) for s in chapters[i]]
 page(*block[:2],A('Comparative studies','Сравнительные опыты','对照实验'))
 assert pg==37+i
def finish(y=508,src=None):
 body(y,[(block[2],block[3]),(block[4],block[5])],end=747)
 studyLink(anchors[pg-37],A('Open the experiment','Перейти к опыту','打开实验')+'   ↗' if pg<48 else A('Study index','К списку опытов','实验目录'))
 if src:
  text(552,770,src,10.5,M,'s','r')
  c.linkURL(repo+src,(405,H-780,552,H-753),thickness=0)
def key(x,y,lab,col):
 dot(x,y-3,col,3);text(x+9,y,lab,10.5,col)
def graph(x,y,w,h,top,labels):
 for k in range(5):
  v=k*top/4;p=y+h-h*k/4
  line([(x,p),(x+w,p)],dark,.6);text(x-5,p+3,dec(v,0 if v==int(v) else 1),9,mut,'s','r')
 for t,label in labels:ct(x+t*w,y+h+16,str(label),9.2,mut)
 return lambda a,b:(x+w*a,y+h-h*b/top)

chapter(0)
box(44,176,508,263)
cols=[68,103,141,179,217,289,364,442,518]
for x0,h in zip(cols,['#','IR','LH','UWB','IMU','XYZ, '+mm,A('Plane','Плоскость','平面')+', '+mm,'SO(3), °',A('Gap','Пауза','暂停')+', '+ms]):ct(x0,193,h,9.3,ink,'b')
line([(51,199),(545,199)],grey,.6)
for i,q in enumerate(trials['masks']):
 y=210+i*14.5
 if i%4==0 and i:line([(51,y-10),(545,y-10)],dark,.55)
 ct(cols[0],y,str(i),9,mut)
 for k in range(4):
  if i & (1<<k):line([(cols[1+k]-3,y-3),(cols[1+k]+3,y-3)],R,1.3)
  else:dot(cols[1+k],y-3,M,2.4)
 for x0,j in zip(cols[5:],['tip','wall','angle','held']):
  ct(x0,y,dec(q[j],3 if j=='angle' else 0 if j=='held' else 1),10,R if j=='tip' and q[j]>20 else ink)
key(60,456,A('Available','Доступен','可用'),M);line([(184,453),(192,453)],R,1.5)
text(198,456,A('Paused from 4 to 6 s','Отключён с 4 до 6 с','第 4 至 6 秒关闭'),10,R)
text(545,456,'LH = Lighthouse',10,mut,'s','r')
finish(494,'subsets.csv')

chapter(1)
box(44,173,508,154)
for j,row in enumerate([trials['phases'][1],trials['phases'][-1]]):
 x0=85+243*j
 a=[q['withU']-q['solo'] for q in row['runs']]
 lo,hi=((-6,6) if j==0 else (-300,0))
 ct(x0+96,192,str(row['duration'])+' '+ms+'    ·    Δ XYZ, '+mm,11,ink,'b')
 for v in [hi,(hi+lo)/2,lo]:
  pos=207+(hi-v)*86/(hi-lo)
  line([(x0,pos),(x0+192,pos)],grey if v==0 else dark,.6)
  text(x0-6,pos+3,str(int(v)),9,mut,'s','r')
 for k,v in enumerate(a):
  x=x0+k*6;y=207+(hi-v)*86/(hi-lo)
  line([(x,207+hi*86/(hi-lo)),(x,y)],M if v<0 else R,.85);dot(x,y,M if v<0 else R,1.55)
 ct(x0+96,313,A('Start, 1.000 to 8.872 s','Начало от 1,000 до 8,872 с','起点 1.000 至 8.872 秒'),10,mut)
table(343,[A('Gap','Потеря','遮挡')+', '+ms,A('Lower peak','Пик ниже','降低'),A('Equal','Без изменений','相同'),A('Higher peak','Пик выше','升高'),'Δ min, '+mm,'Δ max, '+mm],
 [[str(p['duration']),str(p['better']),str(p['ties']),str(33-p['better']-p['ties']),*[dec(fn(q['withU']-q['solo'] for q in p['runs'])) for fn in (min,max)]] for p in trials['phases']],[85,78,98,82,82,83],22,10)
finish(512,'paired.csv')

chapter(2)
box(44,174,508,162)
key(94,194,'XYZ, '+mm,M);key(215,194,A('Plane','Плоскость','平面')+', '+mm,Y);key(395,194,'20 '+mm,R)
proj=graph(85,207,436,103,200,[(i/8,str(i*4)+' '+ms) for i in range(9)])
line([proj(0,20),proj(1,20)],R,1,[3,3])
for tag,col in [('wall',Y),('tip',M)]:
 pts=[proj(v['ms']/32,v[tag]) for v in trials['recovery']]
 line(pts,col,1.6)
 for x,y in pts:dot(x,y,col,3)
table(347,['#','Δt, '+ms,'XYZ, '+mm,A('Plane','Плоскость','平面')+', '+mm,A('Tip > 20 mm, 33 starts','XYZ > 20 мм, 33 начала','超限次数，33 个起点')],
 [[str(i+1),str(q['ms']),dec(q['tip']),dec(q['wall']),str(sum(v['recovery'][i]['tip']>20 for v in trials['phases'][-1]['runs']))+' / 33'] for i,q in enumerate(trials['recovery'])],[44,85,96,108,175],20,10)
finish(523,'restart.csv')

shades=['#edf5fc','#d0e7f6','#b0d1ea','#80b3d5','#4a89b9','#296494','#1a4977','#102e51']
def paint(v,limit=12,low=0):
 return '#bfbfbf' if v<0 else shades[max(0,min(7,int(8*(v-low)/(limit-low))))]
chapter(3)
box(44,173,508,192)
for idx in range(3):
 q=survey['layouts'][[0,1,3][idx]];x=65+168*idx
 ct(x+65,192,'N1–4'+['',' + N9',' + N5–9'][idx],10,ink,'b')
 for n,v in enumerate(q['maps']['screen'][1]):
  box(x+n%40*3.25,200+n//40*3.25,3.32,3.32,paint(v/10))
 line([(x+26,285.8),(x+104,285.8)],Y,1.5)
 for u,v,h in q['nodes']:dot(x+u*13,330-v*13,B if h>2 else V,2.2)
text(58,350,'Z = '+dec(1.5,1)+' m',10,mut)
for j,col in enumerate(shades):box(197+j*23,341,23,9,col)
text(187,350,'0',10,mut,'s','r');text(388,350,'12+ '+mm,10,mut)
table(378,[A('Views','Камеры','视角'),A('Open','Без ширмы','无遮挡')+', '+mm,A('Screen','Ширма','屏风')+', '+mm,'UWB · PDOP'],
 [[q['id']]+[dec(q['summary'][k]['p95']) for k in ('open','screen','range')] for q in survey['layouts'][:4]],[96,136,135,141],20,10)
ct(298,494,A('Spatial P95 across 12 heights','Пространственный P95 по 12 высотам','12 层空间 P95'),10,mut)
finish(521,'survey.md')

chapter(4)
box(44,174,508,176)
for i in [0,1]:
 x=100+244*i
 ct(x+75,193,'Y = '+dec([3.4,6.6][i],1)+' m   ·   P95, '+mm,10.8,ink,'b')
 for u,v,score in survey['search']:
  left=x+(u-1)*15;top=200+(v-1 if i else 9-v)*13
  box(left,top,29.7,25.7,paint(score,8,6));ct(left+15,top+16,dec(score),10,ink if score<7 else bg)
  if u==5 and v==(7 if i else 3):line([(left,top),(left+30,top),(left+30,top+26),(left,top+26),(left,top)],Y,1.9)
 for j in range(5):
  ct(x+15+j*30,343,str(2*j+1),9,mut);text(x-10,216+j*26,str(9-2*j),9,mut,'s','r')
 text(x+160,343,'X',10,ink,'i');text(x-25,207,'Y',10,ink,'i')
table(363,[A('Pool','Доступно','相机池'),A('All visible','Все видимые','全部可见'),A('Equal weight budget','Равная сумма весов','等总权重'),A('Best four','Лучшая четвёрка','最优四台')],
 [[q['id']]+[dec(q['summary'][k]['p95']) for k in ('screen','equal','best4')] for q in survey['layouts'][:4]],[93,116,158,141],20,10)
ct(298,482,A('P95 in mm. Equal budget rescales J by 4 / visible count.','P95 в мм. Для равной суммы весов умножаем J на 4 / число видимых камер.','P95 单位为毫米。等总权重时，J 乘以 4 / 可见相机数。'),10,mut)
finish(511,'survey.json')

chapter(5)
box(44,172,508,176)
key(83,191,'N1–4',Y);key(198,191,'4 / 9',M);text(525,191,'P95, '+mm,10.4,mut,'s','r')
proj=graph(81,205,442,114,16,[(i/31,i+1) for i in [0,7,15,23,31]])
for j,(a,b) in enumerate(zip(rays['rows']['top']['trial_p95'],rays['rows']['pick']['trial_p95'])):
 p1=proj(j/31,a);p2=proj(j/31,b);line([p1,p2],grey,.9);dot(*p1,Y,2.8);dot(*p2,M,2.8)
table(365,[A('Views','Выбор','视角'),'P50, '+mm,'P95, '+mm,'RMS, '+mm,'Max, '+mm,'> 20 '+mm],
 [[label]+[dec(rays['rows'][k][q]) for q in ['median','p95','rms','peak']]+[str(rays['rows'][k]['over'])] for label,k in [('N1–4','top'),('4 / 9','pick'),('9 / 9','all')]],[88,84,84,84,84,84],24,10.4)
ct(298,483,A('32 paired runs above. Pooled errors over 6144 estimates below the plot.','На графике 32 пары. В таблице объединены 6144 оценки каждого варианта.','图为 32 对试验。表中每组汇总 6144 次估计。'),10,mut)
finish(515,'rays.py')

chapter(6)
box(44,173,508,188)
cal=[(A('Aligned','Без сдвига','无偏移'),'all'),('N9 + 30 '+mm,'n9'),(A('All','Все','全部')+' + 30 '+mm,'common')]
for i,(label,name) in enumerate(cal):
 x=64+169*i;ct(x+64,193,label,11,ink,'b')
 q=rays['rows'][name]['spatial']
 for j in range(8):
  for k in range(8):
   v=q[k][7-j][1]
   box(x+k*16,201+j*16,15.7,15.7,paint(v,32))
   ct(x+k*16+8,211+j*16,dec(v,0),8.6,bg if v>=16 else ink)
ct(298,349,A('Median at each point, mm. Z = 1.5 m','Медиана в каждой точке, мм. Z = 1,5 м','各点中位数，毫米。Z = 1.5 米'),10.4,mut)
table(375,[A('Shift','Сдвиг','偏移'),'P95, '+mm,'Max, '+mm,A('Mean ΔX','Среднее ΔX','平均 ΔX')+', '+mm,'> 20 '+mm],[[label,dec(q['p95']),dec(q['peak']),dec(q['bias'][0]),str(q['over'])+' / 6144'] for label,k in cal for q in [rays['rows'][k]]],[118,83,83,112,112],25)
finish(511,'rays.json')

chapter(7)
box(44,172,508,134)
ct(298,194,A('Two lever arms in the same frame','Два плеча в одной системе координат','同一坐标系中的两条力臂'),12,ink,'b')
line([(106,242),(484,242)],mut,7)
for pos,lbl,co in [(133,'UWB',V),(234,'IMU',Y),(461,'P',M)]:
 dot(pos,242,co,5.5);ct(pos,229,lbl,12,co,'b')
arr((226,258),(133,258),V);arr((242,258),(461,258),M)
ct(181,277,'−80 '+mm,11,V);ct(351,277,'+180 '+mm,11,M)
ct(298,294,'P = C + R r        ·        ρ(i) = ‖C + R a − A(i)‖',12,ink)
box(44,315,508,152)
q=next(q for q in ins['cases'] if q['duration_ms']==2000 and q['mode']=='clean')
key(79,333,A('Tip error','Ошибка кончика','尖端误差')+', '+mm,M);key(270,333,A('Predicted RMS','Расчётный RMS','预测 RMS')+', '+mm,Y)
rows=[v for v in q['trace'] if 0<=v[0]<=2000]
top=ceil(max(max(v[1],v[3]) for v in rows)/8)*8
proj=graph(82,351,439,87,top,[(i/4,str(i*500)+' '+ms) for i in range(5)])
for j,co in [(1,M),(3,Y)]:line([proj(v[0]/2000,v[j]) for v in rows],co,1.4,[4,3] if j==3 else [])
ct(298,486,A('First clean-radio trial. The dashed curve is an RMS estimate, not a limit.','Первый прогон без смещения дальностей. Пунктир показывает RMS, а не предел ошибки.','首组无偏测距试验。虚线表示 RMS 估计，不能作为上限。'),10,mut)
finish(512,'inertial.md')

long=[q for q in ins['cases'] if q['duration_ms']==2000]
short=[q for q in ins['cases'] if q['duration_ms']==250]
modes=['IMU',A('Clean','Чистые','无偏'),A('Biased','Смещение','有偏'),'3σ','σ ÷ 3',A('Cauchy','Коши','柯西')]
chapter(8)
box(44,174,508,141)
for j,(left,right) in enumerate([(0,1),(2,3)]):
 x=76+252*j
 a=long[left]['peak_mm_by_seed'];b=long[right]['peak_mm_by_seed']
 top=ceil(max(a+b)/40)*40
 key(x,193,modes[left],R if j else Y);key(x+99,193,modes[right],M)
 proj=graph(x,206,190,85,top,[(0,'1'),(.5,A('Trial','Прогон','试验')),(1,'32')])
 for k,(u,v) in enumerate(zip(a,b)):
  dot(*proj(k/31,u),R if j else Y,1.9);dot(*proj(k/31,v),M,1.9)
ct(298,332,A('Two-second gaps. Each point is one peak in mm.','Перекрытие на 2 с. Точка соответствует пику одного прогона в мм.','遮挡 2 秒。每点为一次试验的峰值，单位为毫米。'),10,mut)
table(344,[A('Input','Вход','输入'),'250 '+ms,'2 s','P95 · 2 s','Max · 2 s',A('Pass','В допуске','达标')+' · 2 s'],[[label,dec(a['median_peak_mm']),dec(b['median_peak_mm']),dec(b['p95_peak_mm']),dec(b['worst_mm']),str(b['pass_count'])+' / 32'] for label,a,b in zip(modes,short,long)],[103,73,66,79,80,107],19.5,10)
ct(298,497,A('First two numeric columns show medians in mm. σ ÷ 3 assumes 20 mm.','Первые два числа — медианы в мм. При σ ÷ 3 фильтр ожидает шум 20 мм.','前两列数值为中位数，单位毫米。σ ÷ 3 假定噪声为 20 毫米。'),10,mut)
finish(524,'inertial.json')

chapter(9)
box(44,174,508,149)
ct(298,192,A('Mean NEES at the end of the gap, logarithmic scale','Средний NEES перед возвратом оптики, логарифмическая шкала','恢复前的平均 NEES，对数刻度'),11,ink,'b')
def gx(x):return 157+log(x/10)/log(60)*362
box(gx(ins['nees95'][0]),203,gx(ins['nees95'][1])-gx(ins['nees95'][0]),96,'#d7e9d4')
for v in [10,15,30,60,120,240,600]:
 line([(gx(v),203),(gx(v),300)],dark,.6);ct(gx(v),313,str(v),9,mut)
for j,(q,label) in enumerate(zip(long,modes)):
 y=211+j*16;text(142,y+3,label,10,ink,'s','r')
 v=q['mean_nees'];dot(gx(v),y,M if ins['nees95'][0]<=v<=ins['nees95'][1] else R,3.8)
table(335,[A('Input','Вход','输入'),'NEES','NIS',A('Rejected','Отклонено','拒绝比例'),A('Angle, °','Угол, °','角度, °')],
 [[label,dec(q['mean_nees']),dec(q['mean_nis']) if q['mean_nis']!=None else '—',dec(q['rejected_pct'])+'%' if q['rejected_pct']!=None else '—',dec(q['median_angle_deg'],3)] for q,label in zip(long,modes)],[118,85,84,114,107],19.5,10)
ct(298,490,A('2 s. Median of peak rotation errors. NIS uses all attempted range updates.','2 с. Медиана пиков ошибки поворота. NIS учитывает все поступившие дальности.','2 秒。角度为旋转误差峰值的中位数。NIS 包括所有测距。'),10,mut)
finish(517,'inertial.py')

chapter(10)
box(44,171,508,162)
key(90,191,'XYZ, '+mm,M);key(211,191,A('Plane','Плоскость','平面')+', '+mm,Y);key(388,191,'20 '+mm,R)
proj=graph(88,203,437,102,400,[(i/4,str(5*i)+' '+ms) for i in range(5)])
for j,co in [(1,M),(2,Y)]:
 pts=[proj(row[0]/20,row[j]) for row in trials['sensitivity']]
 line(pts,co,1.7)
 for a in pts:dot(*a,co,2.4)
line([proj(0,20),proj(1,20)],R,1,[3,3])
table(345,['Δt, '+ms,'ΔX, '+mm,'Δθ, °','XYZ, '+mm,A('Plane','Плоскость','平面')+', '+mm],[[str(q[0]),dec(q[3]),dec(q[4]),dec(q[1]),dec(q[2])] for q in trials['sensitivity']],[85,95,88,114,126],20,10)
finish(521,'trials.json')

chapter(11)
box(44,173,508,140)
for i,(label,value,source) in enumerate([
 (A('Four rays','Четыре луча','四条射线'),'−4.16 mm',A('Paired P95 change','Изменение P95 в паре','配对 P95 变化')),
 (A('Clean UWB','Без смещения','无偏测距'),'−21.30 mm',A('Paired peak change, 2 s','Изменение пика за 2 с','两秒配对峰值变化')),
 (A('Full gap passed','Допуск за 2 с','两秒全程达标'),'1 / 32',A('Clean ranges, 2 s','Чистые дальности, 2 с','无偏测距，2 秒'))]):
 x=130+167*i
 if i:line([(x-83,190),(x-83,296)],dark,.8)
 ct(x,206,label,12,ink,'b');ct(x,248,value.replace('.',',') if lang=='RU' else value,20,M);ct(x,279,source,10,mut)
ct(298,337,A('Paired changes are medians. The three values describe different tests.','Изменения даны как медианы парных разностей. У опытов разные критерии.','变化量为配对差值的中位数，各项试验采用不同指标。'),10,mut)
body(377,[(block[2],block[3]),(block[4],block[5])],end=614)
text(44,643,A('Methods and reading','Методы и литература','方法与文献'),14,ink,'b')
for k,(lab,url) in enumerate(sources):
 y=667+k*19;text(44,y,lab,10.6,M);text(551,y,['ESKF','Fisher information','UWB · NLOS','NIS · NEES','Randomized blocks'][k],10.3,mut,'s','r')
 c.linkURL(url,(44,H-y-5,552,H-y+12),thickness=0)
studyLink('study',A('Return to the study','К опытам на сайте','返回实验'))
text(552,770,'fieldwork.md',10.5,M,'s','r')
c.linkURL(repo+'fieldwork.md',(450,H-780,552,H-753),thickness=0)
