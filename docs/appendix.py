# Additional plates share the type, links and language of the main report.
page(A('Node coordinates and viewing axes','Координаты и направления обзора','节点坐标与观测方向'),A('The coordinates in metres identify a nominal point on each support. Calibration relates it to the optical centre, antenna position and orientation of each instrument.','Координаты в метрах задают опорную точку узла. Калибровка связывает её с оптическим центром, положением антенны и ориентацией каждого прибора.','表内坐标以米为单位，表示各节点的参考点。标定确定参考点与设备光心、天线位置和朝向的关系。'))
rows=[]
for j in range(9):
 x,y=[(.6,.6),(9.4,.6),(9.4,9.4),(.6,9.4)][j%4] if j<8 else (5.,5.)
 z=2.75 if j<4 else .65 if j<8 else 2.9
 rows.append(['N'+str(j+1),*['%.2f'%v if lang!='RU' else ('%.2f'%v).replace('.',',') for v in (x,y,z)],'IR + UWB + '+('Valve 2.0' if j<4 else 'RGB-D*' if j<8 else 'RGB-D* + Sync'),A('Down / in','Вниз к центру','斜向下') if j<4 else A('Up / in','Вверх к центру','斜向上') if j<8 else A('Down','Вниз','垂直向下')])
table(166,['','X','Y','Z',T(75),A('IR aim','Куда смотрит ИК','红外朝向')],rows,[41,46,46,46,211,118],25,11)
body(452,[(A('Two or four optical stations','Две или четыре станции','两台与四台基站'),A('A diagonal pair occupies N1 and N3. The four-station comparison includes N2 and N4. Both cases use compatible 2.0 stations and hold all nine camera and UWB positions fixed. Page 36 compares line of sight alone.','Диагональная пара занимает N1 и N3. В конфигурацию из четырёх станций входят также N2 и N4. В обоих случаях базы поколения 2.0 совместимы между собой. Положения девяти синхронных ИК-камер и девяти якорей UWB неизменны. На с. 36 сравнивается прямая видимость.','对角配置采用 N1 和 N3，四台配置还包括 N2 和 N4。两种配置均采用兼容的 2.0 基站，并保持九台同步红外相机与九个 UWB 锚点的位置不变。第 36 页只比较直视路径。')),
(A('Depth and synchronization','Глубина и синхронизация','深度与同步'),A('D* indicates an optional depth view. For a sensor such as the Femto Mega, compare N9 with N5–N8 for field of view, usable range and IR interference. S denotes synchronization of coded markers. LiDAR supplies a separate wall reference.','D* обозначает дополнительный ракурс глубины. Для камеры типа Femto Mega верхнюю позицию N9 и нижние N5–N8 сравнивают по полю зрения, рабочей дальности и ИК-помехам. S обозначает синхронизацию кодированных меток. LiDAR даёт независимую геометрию стены.','D* 表示可选深度视角。以 Femto Mega 为例，可比较 N9 与 N5–N8 的视场、有效距离和红外干扰。S 表示编码标记的同步信号。激光雷达独立测量墙面几何。')),
(A('Two independent instruments','Два независимых прибора','两台独立设备'),A('Each may carry its own tracker, IMU, radio tag and coded emitters. Both use the same room. A new visit resets only its own stroke. Pages 77–81 test crossings and late packets in simulation.','У каждого прибора могут быть свои трекер, IMU, радиометка и кодированные диоды. Комната общая. Повторный вход прерывает только свой штрих. На с. 77–81 проверяем в модели пересечения и задержки.','每台设备可配备跟踪器、IMU、无线标签与编码发光点，共用同一房间。重新进入只重置本设备的笔画。第 77–81 页模拟了路径交叉与数据延迟。'))])
def picture(name,x,y,w,h,url):
 # Geometric constructions. No digitised tracks or photographs.
 def pt(u,v):return x+w*u,y+h*v
 box(x,y,w,h,'#fafbfd')
 for j in range(1,8):line([pt(j/8,.06),pt(j/8,.94)],'#e7ebef',.4)
 for j in range(1,6):line([pt(.04,j/6),pt(.96,j/6)],'#e7ebef',.4)
 if name=='utrack':
  for i,(u,v) in enumerate([(.13,.77),(.16,.21),(.83,.17),(.88,.75)]):
   a=pt(u,v)
   line([a,pt(.55,.53+.14*sin(.27/.42*5))],V,1,[3,3])
   dot(*a,V,4,True)
   ct(*pt(u,v+.105),'R'+str(i+1),11,V,'i')
  line([pt(.28+.42*t/90,.53+.14*sin(t/18)) for t in range(91)],M,1.6)
  dot(*pt(.55,.53+.14*sin(.27/.42*5)),R,4)
  ct(*pt(.55,.44),'p(t)',12,R,'i')
 elif name=='tracking':
  for j,col in [(0,M),(1,Y)]:
   line([pt(.15+.55*t/110+.14*j,.59+.12*cos(t/19)-.25*j) for t in range(111)],col,1.7)
  for t in (5,58,98):
   u,v=.15+.55*t/110,.59+.12*cos(t/19)
   arr(pt(u,v),pt(u+.14,v-.25),mut,.9)
  ct(*pt(.3,.84),'p(t)',12,M,'i')
  ct(*pt(.68,.18),'p(t) + b',12,Y,'i')
 else:
  for i,shift in enumerate([0,.32] if name=='nodes' else [0]):
   tri=[pt(u+shift,v) for u,v in ([(.12,.72),(.24,.22),(.5,.61)] if name=='nodes' else [(.18,.74),(.41,.2),(.83,.6)])]
   col=(M,Y)[i]
   line(tri+[tri[0]],col,1.5)
   for j,z in enumerate(tri):
    dot(*z,col,3.6)
    ct(z[0],z[1]+(-10 if j==1 else 18),'ABC'[j]+("'" if i else ''),12,col,'i')
    if name=='nodes' and not i:arr(z,(z[0]+.32*w,z[1]),mut,.75)
  if name=='mobile':
   for u,v,s in [(.232,.42,'dAB'),(.69,.36,'dBC'),(.50,.78,'dAC')]:ct(*pt(u,v),s,11,mut,'i')
  else:ct(*pt(.4,.15),'1 m',11,mut)
 c.linkURL(url,(x,H-y-h,x+w,H-y),thickness=0)
def cite(s,url,y):
 ct(298,y,s,10.4,M,'i');c.linkURL(url,(44,H-y-4,552,H-y+12),thickness=0)
a='https://faculty.cc.gatech.edu/~dhekne/UTrack3D_MobiSys2024.pdf'
b='https://arxiv.org/abs/2409.12505'
page(A('How far does a 9 mm result travel?','Где работают 9 миллиметров?','9 毫米的结果适用在哪里？'),A('Cao, Dhekne and Ammar compare UTrack3D with optical ground truth. The antenna layout, test volume and definition of error matter as much as the headline value.','Као, Декне и Аммар сравнили UTrack3D с оптическим эталоном. Чтобы понять результат, нужно посмотреть на размещение антенн, объём испытаний и определение ошибки.','Cao、Dhekne 和 Ammar 将 UTrack3D 与光学基准进行比较。解读结果时，需要同时看天线布局、测试体积以及误差定义。'))
picture('utrack',44,164,286,161,a);picture('tracking',342,164,208,161,a)
cite(A('Phase and constant offset','Фаза и постоянный сдвиг','相位与恒定偏移')+'  ·  Cao, Dhekne & Ammar · UTrack3D · MobiSys 2024',a,343)
table(369,[A('Barrier','Преграда','障碍物'),A('Acrylic','Акрил','亚克力'),A('Wood','Дерево','木材'),A('Body','Тело','人体'),A('Metal','Металл','金属')],[['P90','16 mm','13 mm','×','×']],[125,93,93,97,100],25,11.2)
body(456,[(A('What was measured','Что именно измерили','实际测量的量'),A('The robot carries a radio transmitter. The receivers track phase changes. After removing bias, the reported 90th percentile of trajectory error is 9 mm in a small setup. A constant offset can move the entire trace on a wall without changing its shape.','Робот перемещает радиопередатчик. Приёмники следят за изменениями фазы. На компактном стенде после исключения смещения 90-й процентиль ошибки траектории составил 9 мм. Постоянное смещение способно сдвинуть весь след на стене, сохранив форму.','机器人携带无线发射端移动，接收端跟踪相位变化。在这个小型平台上，去掉偏置后轨迹误差的第 90 百分位为 9 毫米。恒定偏置可以让整条墙面轨迹平移，同时保持形状不变。')),
(A('What stops the signal','Что происходит за преградой','遮挡试验'),A('In the separate blocking experiment in Table 3, × marks a failed track. Check both dry and folded cloth on a person. Record failures, including periods without a position. A percentile computed only from returned samples hides those gaps.','В отдельном опыте из таблицы 3 крест означает потерю трекинга. Для комнаты нужно проверить натянутую и сложенную ткань, затем повторить опыт на человеке. Записываем и интервалы без координат. В процентиле по успешным отсчётам эти провалы исчезают.','上表整理自论文表 3，叉号表示跟踪失败。先测试平展和折叠的织物，再让人穿着织物重复实验。没有坐标输出的时段也要记录，只对有效样本计算百分位会掩盖中断。')),
(A('Limits of comparison','Границы сравнения','对比的边界'),A('Phase tracking requires a separate experiment. A conventional time-of-flight tag with nine anchors cannot inherit these figures.','Фазовый трекинг требует отдельного эксперимента. Приписывать эти цифры обычной UWB-метке с девятью якорями нельзя.','相位跟踪值得独立验证。常规飞行时间标签搭配九个锚点时，不能直接沿用这些数字。'))])
page(A('Relative position and the wall','Где объект относительно стены?','相对位置与墙面坐标'),A('Armani and Holz let every radio node move. If the entire group shifts one metre together, pairwise distances do not change. The wall coordinate changes by a metre.','В опыте Армани и Хольца все радиоузлы могут двигаться. Если сдвинуть всю группу на метр, расстояния между узлами останутся прежними. Координата относительно стены изменится на метр.','Armani 和 Holz 允许所有无线节点移动。让整个群组一起平移一米，两两距离保持不变，而相对墙面的位置会改变一米。'))
picture('mobile',44,165,247,183,b);picture('nodes',304,165,245,183,b)
cite(A('Translation preserves distance','Перенос сохраняет расстояния','平移保持距离')+'  ·  Armani & Holz · arXiv 2409.12505 · Table I',b,369)
table(392,[A('RMSE in cm','RMSE, см','均方根误差，厘米'),A('Cars, clear','Модели, обзор','模型车，无遮挡'),A('Cars, blocked','С преградой','模型车，遮挡'),A('Human, 3D','Человек, 3D','人体，三维')],[['EKF','39.6','42.8','66.7'],['EKF + MDS','9.3','10.2','21.7']],[135,126,126,121],26,11)
body(505,[(A('How three distances help','Как помогают три расстояния','三条距离的作用'),A('Three ranges constrain a triangle. Multidimensional scaling (MDS) uses constraints across the whole group to refine individual extended Kalman filters (EKF). The table gives the root mean square error of relative positions for two vehicle trials and a six-node human trial.','Три расстояния задают форму треугольника. Многомерное шкалирование (MDS) использует связи всей группы, чтобы уточнить оценки отдельных расширенных фильтров Калмана (EKF). В таблице дана среднеквадратичная ошибка взаимного положения для моделей машин и шести узлов на человеке.','三条距离约束三角形。多维尺度分析（MDS）利用整个群组的几何关系来修正独立的扩展卡尔曼滤波器（EKF）。上表给出两次模型车试验和六节点人体试验中相对位置的均方根误差。')),
(A('A useful check','Полезная проверка','可复现的检查'),A('Fix the tip on a surveyed wall point and rotate the body. Then move both the body and the fixture along a measured rail. The first test reveals an incorrect tip offset. The second checks scale and registration to the room.','Прижимаем конец к известной точке и вращаем корпус. Затем сдвигаем и корпус, и опору по измеренной направляющей. Первый опыт покажет ошибку привязки конца к корпусу. Второй проверит масштаб и привязку к комнате.','将工作端固定在已测量的墙面点上并转动机身。随后沿标定导轨同时移动机身和夹具。前一个试验检查尖端偏移，后一个试验检查尺度和房间配准。'))])
page(A('Which paths survive a screen?','Что видно за ширмой?','屏风后还剩几条视线？'),A('A 6 × 2.4 m screen centred at (5, 3.4) is 7 cm thick. Each cell samples the centre of a 25 cm square. Darker blue means more unobstructed paths to the nine mounts.','Ширма размером 6 × 2,4 м и толщиной 7 см стоит в точке (5; 3,4). Проверяем центр каждого квадрата со стороной 25 см. Чем темнее синий, тем больше открытых лучей к девяти узлам.','屏风宽 6 米，高 2.4 米，厚 7 厘米，中心坐标为 (5, 3.4)。每格边长 25 厘米，采样点在格子中心。蓝色越深，可直达的节点越多。'))
grids=json.load(open('target/grids.json'))
colors=['#b33a2d','#f9efe0','#f3e2c7','#e0e5ed','#d3e4f4','#afcfe7','#82b4db','#4a8bbd','#286294','#143e64']
counts=[]
for k,g in enumerate(grids):
 x0=44+174*k
 for j,row in enumerate(g):
  for i,num in enumerate(row):box(x0+i*4,180+j*4,4.08,4.08,colors[num])
 for x,y in [(.6,.6),(9.4,.6),(9.4,9.4),(.6,9.4),(5,5)]:dot(x0+16*x,340-16*y,bg,2.7);dot(x0+16*x,340-16*y,ink,1.5)
 ct(x0+80,362,['z = 0.65 m','z = 1.50 m','z = 2.50 m'][k],13,ink,'i')
 flat=sum(g,[]);counts.append([str(n) for n in [sum(1 for v in flat if 0<v<6),sum(1 for v in flat if 6<=v<=8),flat.count(9),flat.count(0)]])
table(386,[A('Rays','Лучей','视线数'),'0.65 m','1.50 m','2.50 m'],[[label]+[v[i] for v in counts] for i,label in enumerate(['1–5','6–8','9',A('Inside screen','Внутри ширмы','屏风内部')])],[145,121,121,121],24,11)
body(544,[(A('Read one slice','Как читать срез','如何看切片'),A('At 1.5 m, 558 points have fewer than six clear paths outside the screen. Red cells lie inside the material and are excluded from the workspace. Above its top, the screen can still obscure a low camera.','На высоте 1,5 м у 558 точек вне ширмы осталось меньше шести открытых лучей. Красные ячейки внутри материала исключаем из рабочего объёма. Даже выше верхней кромки ширма способна перекрыть путь к нижней камере.','在 1.5 米高度，屏风外有 558 个点的可见节点少于六个。红色格子位于屏风内部，不计入工作区域。即使物体位于屏风上方，低位相机仍可能受阻。')),
(A('Repeat the test','Как повторить','复现实验'),A('Select Screen, Coverage and Manual. Change Z, then disable a low mount. The maps count segment intersections only. Camera field of view, emitter direction, range and triangulation angle require separate measurements.','Выбери «Ширма», «Обзор» и ручной режим. Измени Z и отключи один нижний узел. Карта проверяет пересечения отрезков. Поле зрения, диаграмму излучения, дальность и углы триангуляции оценивают отдельно.','依次选择屏风、覆盖、手动。调整 Z，再关闭一个低位节点。地图仅计算线段相交，视场角、发光方向、量程和三角测量夹角仍需实测。'))])

page(A('Covering one channel at a time','Как разделить два ИК-канала','分别遮挡两条红外光路'),A('An upper mount holds two optical devices. A matching pair travels with the object. The green and blue arrows denote light propagation. Each receiver reports its own measurement.','На верхнем узле два оптических прибора. Ещё два движутся вместе с объектом. Зелёная и синяя стрелки показывают ход света. Каждый приёмник даёт собственное измерение.','上层节点安装两个光学设备，物体上另有两个。绿色和蓝色箭头表示光线传播方向。两个接收器分别输出各自的观测量。'))
box(44,168,508,120)
text(60,187,A('Room · N1','Комната · N1','房间 · N1'),11,ink,'b')
text(535,187,A('Moving object','Подвижный объект','移动物体'),11,ink,'b','r')
text(60,218,'Valve Lighthouse',12,B,'b');text(535,218,'Tundra',12,B,'b','r')
text(60,260,A('IR camera','ИК-камера','红外相机'),12,M,'b');text(535,260,A('IR emitters','ИК-диоды','红外发光点'),12,M,'b','r')
arr((171,215),(435,215),B,1.6)
line([(435,257),(171,257)],M,1.5,[5,3]);arr((191,257),(171,257),M,1.5)
ct(303,207,A('Time of crossing','Момент прохода','扫描时刻'),10.5,B)
ct(303,249,A('Image point (u, v)','Точка в кадре (u, v)','图像点 (u, v)'),10.5,M)
trials=json.load(open('docs/optical-trials.json'))
names=[A('Neither','Ничего','均未遮挡'),'Tundra','LED',A('Both','Оба','两者')]
channels=['IR + Valve','IR','Valve','—']
rows=[]
for idx,t in enumerate(trials):
 rows.append([names[idx],channels[idx],dec(t['peak'])+' mm' if idx!=3 else '—',str(t['valid'])+' / 6001'])
table(305,[A('Covered','Закрыто','遮挡'),A('Optical input','Оптический вход','光学输入'),A('Tip peak','Пик XYZ','尖端峰值'),A('Age up to 80 ms','До 80 мс вкл.','时龄 ≤ 80 毫秒')],rows,[108,145,115,140],25,10.8)
body(468,[(A('Two different experiments','Два разных опыта','两种不同的实验'),A('Reset the loop, then open Infrared. Cover Tundra, then the LEDs. Here the cover lasts all 12 seconds. On page 17 the outage lasts only two seconds. Hiding arrows in the room changes the view alone.','Сбрось сцену и открой «ИК-свет». По очереди закрой Tundra и диоды. Здесь преграда действует все 12 секунд. На странице 17 отказ длится всего две секунды. Переключатель стрелок под комнатой меняет только вид.','重置场景后进入红外光，依次遮住 Tundra 和发光点。这里的遮挡持续整个 12 秒，第 17 页的中断仅持续两秒。房间下方的箭头开关只改变显示。')),
(A('Why the last cell is blank','Почему стоит прочерк','为何不列最后一个峰值'),A('With both channels covered, initialization supplies the only known pose. At 82 ms the output gate closes. The internal estimate keeps drifting, reaching %.1f m in this synthetic case. That estimate is never displayed as a valid point.'%(trials[3]['peak']/1000),'Когда закрыто всё, известна лишь стартовая поза. На 82-й мс вывод прекращается. Внутренняя оценка продолжает уходить, в этом опыте ошибка доходит до 17,1 м. Выдавать такой пик за ошибку видимой точки нельзя.','同时遮挡时，只有初始位姿已知。到 82 毫秒，模型停止输出。内部估计仍然漂移，在本次模拟中误差达到 17.1 米。此时的估计不会作为有效点显示。')),
(A('Controlled comparison','Сравнение в одинаковых условиях','控制变量实验'),A('Compare each subsystem alone and both together, with the same grip and path. Inspect dropped frames, false detections and timing offsets. Align both rigid transforms to one tip. A shared cover can defeat both.','Повтори один путь при одинаковом хвате сначала с каждой системой отдельно, затем с обеими. Сравни пропуски, ложные точки и сдвиги времени. Привяжи обе системы к одному концу. Общая преграда может отключить оба пути.','保持相同握法与运动路径，依次测试两个独立系统以及二者同时工作的情况。比较丢帧、误检和时间偏差，将两个刚体变换标定到同一尖端。相同的遮挡可能同时影响两条光路。'))])

# The time labels correspond to samples, not the browser refresh rate.
events=json.load(open('docs/events.json'))
trial=events['reference'][3]
frames=json.load(open('target/results.json'))[3]
assert trial['stable']==3008 and trial['release']==3004
assert round(frames[3004][0],1)==97 and round(frames[3004][1],1)==192.9
page(A('The first point after a gap','Первая точка после паузы','中断后的第一个点'),A('Both optical paths are hidden from 4 to 6 s. To see the first corrections, enlarge the last 20 ms of occlusion and the next 40 ms. Each dot is a 2 ms sample.','Оба ИК-канала закрыты с 4 до 6 с. Увеличим последние 20 мс перекрытия и первые 40 мс после него. Каждая точка соответствует шагу 2 мс.','两条光路均在第 4 至第 6 秒被遮挡。下图放大了遮挡结束前的 20 毫秒和结束后的 40 毫秒，每个点对应 2 毫秒。'))
box(44,168,508,210)
xx=lambda i:88+14.5*(i-2990)
yy=lambda v:340-v*.193
box(xx(2990),200,145,140,'#f3eddf')
for n in [0,200,400,600]:
 line([(88,yy(n)),(523,yy(n))],dark,.5);text(79,yy(n)+3,str(n),9,mut,'s','r')
for i,col in [(3000,mut),(3004,R),(3008,B)]:
 line([(xx(i),200),(xx(i),341)],col,.75,[3,3])
for i in [2990,3000,3004,3008,3014,3020]:ct(xx(i),360,('%.3f'%(i/500)).replace('.',','),9.2,ink)
for k,col in [(1,Y),(0,M)]:
 pts=[(xx(i),yy(frames[i][k])) for i in range(2990,3021)]
 line(pts,col,1.35)
 for a,b in pts:dot(a,b,col,1.65)
line([(88,yy(20)),(523,yy(20))],R,.7,[2,3])
text(56,187,'mm',10,mut);text(115,187,A('Tip','Кончик','尖端'),10,M,'b');text(212,187,A('Plane','Проекция','平面'),10,Y,'b')
text(345,187,'20 mm',10,R);text(529,187,A('Time, s','Время, с','时间（秒）'),10,mut,'s','r')
rows=[]
for k,desc in [('gap',A('Output pauses','Вывод остановлен','暂停输出')),('firstOver',A('First XYZ error above 20 mm','Первый выход XYZ за 20 мм','尖端误差首次超过 20 毫米')),('worst',A('Peak error','Пик ошибки','误差峰值')),('end',A('Optical paths clear','Перекрытие снято','遮挡解除')),('release',A('Output resumes','Вывод возобновлён','恢复输出')),('stable',A('Start of 100 ms within tolerance','Начало 100 мс в допуске','连续达标 100 毫秒的起点'))]:
 i=trial[k];rows.append([('%.3f'%(i/500)).replace('.',','),desc,dec(frames[i][0]),dec(frames[i][1])])
table(392,['t, s',A('Event','Событие','事件'),'XYZ, mm',A('Plane, mm','Проекция, мм','平面误差, mm')],rows,[66,244,94,104],23,10.5)
body(590,[(A('When the trace becomes visible','Что увидит человек','屏幕上的轨迹'),A('The 80 ms age test hides 967 samples. When output resumes, the tip is still 97.0 mm off and the wall point misses by 192.9 mm. Eight milliseconds later the tip passes, yet the projection still misses by 26.3 mm.','За паузу в 1,934 с пропущено 967 отсчётов. Возраст оптических данных уже 8 мс, но первая точка ошибается на 97,0 мм в XYZ и на 192,9 мм на стене. Ещё через 8 мс кончик в допуске, а промах на стене всё ещё 26,3 мм.','按 80 毫秒时龄门限，系统暂停输出 967 个采样点。恢复输出时，尖端误差仍为 97.0 毫米，墙面偏差为 192.9 毫米。再过 8 毫秒，尖端已经达标，投影误差仍有 26.3 毫米。')),
(A('A separate check for recovery','Как проверять возврат','如何验证恢复'),A('Only the simulation knows the true path. In physical trials, compare the first new points against an independent reference. Test a restart rule based on agreement across several observations. Begin a new stroke after a gap.','Истинная траектория известна в симуляции. В опыте первые точки сверяют с независимым эталоном. Проверьте правило допуска по нескольким согласованным измерениям. После разрыва начинайте новый штрих.','仿真给出了真实轨迹。实测时用独立基准核对恢复后的首批点。测试多次观测一致后才恢复输出的策略。中断后另起一笔。'))],746)
text(44,770,A('Open the first visible frame in the simulator','Открыть в симуляторе первый кадр после паузы','在仿真器中打开恢复输出的第一帧'),12,M,'b')
c.linkURL(replay+'blackout&focus=return',(44,H-781,550,H-752),thickness=0)

page(A('How long can the view be lost?','Как долго можно терять объект?','能容忍多长的遮挡？'),A('Repeat the same loop. At 4 s interrupt both optical channels and vary the duration. In the control run, interrupt radio updates for the same interval. Keep the IMU running.','Повторяем одну петлю. На 4-й секунде отключаем оба ИК-канала на разное время. В контрольном прогоне на тот же срок отключаем ещё и радио. IMU продолжает работать.','重复相同的环形轨迹。从第 4 秒开始，两条光路同时中断，逐次改变中断时长。对照组在同一时段内还停用无线电更新。IMU 始终工作。'))
tabrows=[]
for t in events['sweep']:
 tabrows.append([str(t['duration']),dec(t['max']),dec(t['imuMax']),str(t['drop']*2),dec(t['maxWall'])])
table(170,[A('Loss, ms','Потеря, мс','遮挡, ms'),'XYZ + UWB, mm',A('XYZ, IMU only*','XYZ, IMU*','仅 IMU*'),A('Pause, ms','Пауза, мс','暂停, ms'),A('Wall, mm','Стена, мм','墙面, mm')],tabrows,[85,119,107,94,103],24.5,10.5)
par(438,A('* Peak tip error in mm without UWB updates during the gap. Pause and visible wall peak refer to the run with UWB. All maxima cover 12 s.','* Пик ошибки кончика в мм при потере UWB вместе с оптикой. Пауза и видимый пик на стене относятся к прогону с UWB. Максимумы взяты за 12 с.','* 遮挡期间同时停用 UWB 时的尖端误差峰值，单位为毫米。暂停时长和墙面可见误差峰值来自使用 UWB 的一组。所有峰值均取自完整的 12 秒。'),10.4,col=mut)
body(503,[(A('A gap can fail in two ways','Два критерия отказа','两种失效方式'),A('At 100 ms the tip never exceeds 9.4 mm, but output pauses for 38 ms. At 250 ms the tip also crosses the 20 mm limit. Measure both accuracy and continuity.','При перекрытии на 100 мс ошибка кончика достигает всего 9,4 мм, но вывод пропадает на 38 мс. При 250 мс нарушен и допуск 20 мм. Точность и непрерывность проверяют отдельно.','遮挡 100 毫秒时，尖端误差最多为 9.4 毫米，输出却中断了 38 毫秒。遮挡 250 毫秒时，尖端误差也超过 20 毫米。精度与连续性要分别检验。')),
(A('Does radio always help?','Всегда ли помогает радио?','无线电总能改善结果吗？'),A('At 250 ms the radio correction makes the maximum 1.9 mm worse. At 2 s it reduces the peak by about 275 mm. The sign depends on the errors and the timing of the correction.','При 250 мс радио увеличивает пик на 1,9 мм. При 2 с снижает его примерно на 275 мм. Результат зависит от ошибки измерения и момента, в который пришла поправка.','遮挡 250 毫秒时，加入无线电使峰值增加 1.9 毫米。遮挡 2 秒时，峰值降低了约 275 毫米。效果取决于测量误差和校正时刻。')),
(A('What to vary next','Следующая проверка','下一步实验'),A('Repeat at different speeds, corners, grip angles and onset times. These deterministic data cannot establish a safe timeout. Select any row on page 17 to replay its scenario.','Повторите опыт с разной скоростью, в углах, с другим хватом и временем начала. По одной петле нельзя установить безопасный тайм-аут. Нажмите строку на с. 17 для повтора сценария.','改变速度、角落位置、握持角度和遮挡开始时刻后重复试验。单条确定性轨迹无法确定安全时限。点击第 17 页的任一数据行即可回放。'))])

# Receipt-time diagnostics extracted from the same WebAssembly module as the site.
trace=json.load(open('target/arrivals.json'))
rates=json.load(open('docs/rates.json'))
pair=json.load(open('target/results.json'))[3:5]
moment='https://romantrnt.github.io/object-tracking/?lang='+lang.lower()+'&moment='
def jump(y,label,key):
 text(44,y,label,12,M,'b')
 c.linkURL(moment+key+'#fusion',(44,H-y-10,552,H-y+14),thickness=0)
page(A('Four streams on one clock','Четыре потока на одних часах','同一时钟上的四路数据'),A('Stop at 4.098 s. Read each line from left to right. Marks show when the estimator received data. At 4.000 s the object disappears from both optical systems.','Остановимся на 4,098 с. Читаем слева направо. Каждая отметка показывает момент получения данных. С 4,000 с обе оптические системы теряют объект.','暂停在 4.098 秒。从左向右阅读，标记表示估计器收到数据的时刻。从 4.000 秒起，两条光路均被遮挡。'))
box(44,168,508,210)
xx=lambda t:154+(t-3940)*2.34
box(xx(4000),182,xx(4100)-xx(4000),158,'#f5efdf')
for t in range(3940,4101,20):
 line([(xx(t),182),(xx(t),342)],dark,.55)
 ct(xx(t),357,str(t),9,mut)
for j,(name,bit,hz,lag,col) in enumerate([('IMU',8,500,0,Y),('IR',1,125,8,M),('Lighthouse',2,100,12,B),('UWB',4,20,48,V)]):
 y=203+35*j
 text(55,y-1,name,11,col,'b');text(55,y+12,f'{hz} Hz / {lag} ms',9.2,mut)
 line([(xx(3940),y),(xx(4100),y)],dark,.5)
 for i in range(1970,2050):
  if not int(trace[i][0])&bit:continue
  x=xx(i*2)
  if j==0:line([(x,y-3),(x,y+3)],col,1)
  else:dot(x,y,col,3.2 if j==3 else 2.15,j==3 and not trace[i][1])
line([(xx(4050),316),(xx(4050),332),(xx(4098),332),(xx(4098),316)],V,.9)
ct(xx(4074),328,'48 ms',10,V)
text(55,357,'t, ms',10,mut)
body(409,[(A('Light is blocked, packets are still arriving','Почему после перекрытия ещё есть точки','遮挡后为何仍有数据'),A('The last camera measurement at 3.992 s arrives at 4.000 s. The last Lighthouse measurement from 3.990 s arrives at 4.002 s. These earlier observations correct earlier states. The IMU continues at 2 ms intervals.','Последний кадр камер снят в 3,992 с и получен в 4,000 с. Замер Lighthouse за 3,990 с приходит в 4,002 с. Оба уточняют прошлые состояния. IMU продолжает передавать движение с шагом 2 мс.','最后一帧相机数据在 3.992 秒采集，4.000 秒送达。Lighthouse 在 3.990 秒采集的数据于 4.002 秒到达。它们校正的是先前状态。IMU 仍每隔 2 毫秒推进一次。')),
(A('An open circle at 4.048 s','Пустой кружок в 4,048 с','4.048 秒处的空心圆'),A('At capture, 4.000 s, the most recent optical pose was just 8 ms old. The model requires at least 24 ms before accepting UWB. At delivery its optical age is already 56 ms. Using that later age would change the decision.','В момент радиозамера 4,000 с последней оптической позе было 8 мс. Для поправки UWB нужно хотя бы 24 мс. К доставке прошло уже 56 мс с последнего кадра. Проверка по времени доставки дала бы другой ответ.','无线定位在 4.000 秒采集，当时最近的光学位姿仅过去 8 毫秒。模型要求至少 24 毫秒才采用 UWB。包到达时光学数据已过去 56 毫秒。按到达时刻判断，结果就会不同。')),
(A('A filled circle at 4.098 s','Закрашенный кружок в 4,098 с','4.098 秒处的实心圆'),A('At 4.050 s the optical pose is 58 ms old. UWB adjusts X, Y and Z by −5.8, −1.4 and +4.2 mm. Replay 24 IMU steps to reach the present. The radio observation supplies no rotation and cannot reopen the optical output gate.','На 4,050 с оптической позе уже 58 мс. UWB поправляет X, Y и Z на −5,8, −1,4 и +4,2 мм. Затем повторяются 24 шага IMU до настоящего момента. Радио не даёт углов и не возобновляет вывод.','到 4.050 秒时，光学数据时龄为 58 毫秒。UWB 对 X、Y、Z 分别校正 −5.8、−1.4 和 +4.2 毫米。随后重放 24 个 IMU 步长。无线定位不提供旋转观测，也不会重新开放输出。'))],742)
jump(768,A('Inspect the UWB correction','Разобрать радиопоправку в симуляторе','在仿真器中查看无线校正'),'radio')

page(A('Does a correction always help?','Всегда ли поправка полезна?','校正一定有效吗？'),A('Compare two identical runs with both optical channels interrupted from 4 to 6 s. Only the purple run receives radio fixes during that gap. The vertical scale shows 3D tip error.','В обоих опытах оптика недоступна с 4 до 6 с. Фиолетовая линия показывает ошибку кончика с UWB, серая — с одной IMU во время перекрытия.','两次实验均从第 4 秒到第 6 秒中断光学输入。紫线表示遮挡时使用 UWB，灰线表示遮挡时仅使用 IMU。纵轴为尖端三维误差。'))
box(44,168,508,200)
xx=lambda t:90+(t-3.75)*174
yy=lambda v:329-.195*v
box(xx(4),199,348,130,'#f5efdf')
for n in (0,200,400,600):
 line([(90,yy(n)),(525,yy(n))],dark,.5);text(79,yy(n)+3,str(n),9,mut,'s','r')
for t in (4,4.5,5,5.5,6):ct(xx(t),348,str(t).replace('.',',')+' s',10,mut)
for k,col in [(1,mut),(0,V)]:
 line([(xx(i/500),yy(pair[k][i][0])) for i in range(1875,3126)],col,1.35)
 dot(xx(5.748),yy(pair[k][2874][0]),col,3)
line([(90,yy(20)),(525,yy(20))],R,.7,[3,3])
text(56,188,'mm',10,mut);text(148,188,'IMU + UWB',11,V,'b');text(300,188,'IMU',11,mut,'b');text(431,188,'20 mm',10,R)
table(388,['t, s',A('Event','Событие','事件'),'IMU + UWB, mm','IMU, mm'],[[('%.3f'%(i/500)).replace('.',','),lab,dec(pair[0][i][0]),dec(pair[1][i][0])] for i,lab in [(2024,A('Skipped','Пропуск','跳过')),(2049,A('First correction','Первая поправка','首次校正')),(2874,A('During occlusion','Под перекрытием','遮挡期间')),(3004,A('Output resumes','Вывод возобновлён','恢复输出'))]],[80,176,139,113],24,10.5)
body(547,[(A('A small local loss','Первая поправка увеличила ошибку','局部误差反而增加'),A('At 4.098 s the corrected result is 0.4 mm worse. The receiver cannot see ground truth. Its check only establishes that the residual on each accepted axis is no larger than 400 mm. It applies 5.5% of each accepted residual.','В 4,098 с после поправки стало хуже на 0,4 мм. Истинная точка устройству неизвестна. Фильтр проверяет каждую ось и принимает 5,5% расхождения, если оно не превышает 400 мм.','在 4.098 秒，校正后的误差反而大了 0.4 毫米。接收器无法看到真值。它按轴检查残差，仅当绝对值不超过 400 毫米时才应用该轴残差的 5.5%。')),
(A('What changes over two seconds','Что меняется за две секунды','两秒内的变化'),A('At 5.748 s the correction history reduces tip error by about 211 mm. Both estimates still fail the limit. The gyroscope must carry rotation during the whole gap. A single radio tag cannot identify which way the tip points.','В 5,748 с накопленный эффект поправок уменьшает промах примерно на 211 мм. Обе оценки далеко за пределами допуска. Весь интервал поворот считается по гироскопу. Одной радиометки для направления недостаточно.','在 5.748 秒，历次校正使尖端误差减少约 211 毫米。两条曲线仍超出上限。遮挡期间陀螺仪持续推算旋转，单个无线标签无法确定尖端指向。'))],742)
jump(768,A('Compare both paths at 5.748 s','Сравнить оба прогона в 5,748 с','在 5.748 秒比较两次实验'),'late')

page(A('Rate and delay are different','Частота и задержка','频率与延迟'),A('Keep the motion and 2 s interruption fixed. First vary the spacing between radio fixes. Then return to 20 Hz and vary the time each packet spends in transit.','Движение и перекрытие на 2 с фиксированы. Сначала меняем интервал между радиозамерами. Затем возвращаем 20 Гц и меняем время доставки пакета.','固定运动轨迹和两秒遮挡。先改变无线采样间隔，再回到 20 Hz，改变每个数据包的传输延迟。'))
def rateTable(y,group):
 table(y,['Hz',A('Period, ms','Шаг, мс','周期, ms'),A('Delay, ms','Задержка, мс','延迟, ms'),A('First fix, ms','Поправка, мс','首次校正, ms'),A('Used / in','Принято / всего','采用 / 收到'),A('Peak, mm','Пик, мм','峰值, mm')],[[str(d['hz']),str(1000//d['hz']),str(d['lag']),str(d['first_ms']-4000),str(d['accepted'])+' / '+str(d['received']),dec(d['max_mm'])] for d in group],[48,75,83,98,118,86],20,10.3)
text(44,179,A('Fixed delay','Фиксированная задержка','固定延迟'),14,ink,'b')
rateTable(193,rates[:6])
text(44,361,A('Fixed rate','Фиксированная частота','固定频率'),14,ink,'b')
rateTable(375,sorted([rates[2]]+rates[6:],key=lambda d:d['lag']))
par(561,A('First fix is measured from loss at 4 s. Counts include all 12 s. Any accepted axis counts once on arrival. The final column is the maximum tip error.','Время первой поправки отсчитывается от потери оптики. За 12 с считаем пакет один раз при получении, если принята хотя бы одна ось. Справа — пик ошибки кончика.','首次校正从光学中断算起。统计覆盖完整的 12 秒，到达时至少采用一个轴就计一次。最后一列为尖端误差峰值。'),10.4,col=mut)
body(617,[(A('What limits this comparison','Границы сравнения','如何理解对比'),A('At 20 Hz a fix is taken every 50 ms, even when delivery takes 200 ms. Fixed gain per fix gives faster streams more influence. The simulated radio supplies synthetic XYZ values. No signal propagation, network congestion or timing jitter is modelled. Actual rates and delays require separate measurements.','При 20 Гц замер происходит каждые 50 мс даже с доставкой за 200 мс. Вес каждой поправки фиксирован, поэтому частые пакеты сильнее влияют на результат. Радио в модели выдаёт готовые XYZ. Здесь нет отражений, перегрузки сети и разброса задержек. Реальную частоту и задержку измеряют отдельно.','即使传输需要 200 毫秒，20 Hz 仍表示每隔 50 毫秒采样。每次校正增益固定，频率越高影响越大。无线输入为合成的三维位置，未模拟反射、网络拥塞或时延抖动。实际频率和时延需分别测量。'))],741)
jump(767,A('Try a different rate or delay','Изменить частоту и задержку','改变采样频率和延迟'),'skip')

# Controlled geometry studies. The mask and station layouts are independent of pose fusion.
layout=json.load(open('docs/layouts.json'))
slices=json.load(open('target/visibility.json'))
def studyLink(key,label):
 text(44,770,label,11.8,M,'b')
 c.linkURL('https://romantrnt.github.io/object-tracking/?lang='+lang.lower()+'#'+key,(44,H-781,552,H-751),thickness=0)
page(A('What moves with the tip?','Что движется вместе с наконечником?','哪些部件与尖端一起运动？'),A('A rigid core defines the geometry. A softer outer layer can change shape under a grip. This longitudinal section separates the two and shows a single active end P. Dimensions are illustrative.','Положение наконечника P задаёт жёсткая основа. Мягкая оболочка при сжатии может менять форму. На продольном разрезе видно, какие элементы должны сохранять положение относительно P. Масштаб условный.','刚性内芯确定尖端 P 的位置，柔性外壳在握持时可能变形。纵剖面标出了需要与唯一工作端 P 保持相对位置的部件。示意图不按比例绘制。'))
box(44,169,508,236)
def casing(pts,co,fill=None,w=1):
 line(pts+[pts[0]],co,w,fill=fill)
casing([(66,262),(82,244),(426,244),(489,270),(489,286),(426,312),(82,312),(66,294)],mut,'#eef2f5',1.25)
casing([(78,264),(89,254),(425,254),(481,274),(481,282),(425,302),(89,302),(78,292)],grey,bg)
line([(90,278),(492,278)],dark,2)
box(94,264,64,28,'#ede7f7');ct(126,282,'UWB',11,V,'b')
for i in range(3):line([(86+i*5,264),(86+i*5,292)],V,1.3)
box(174,264,82,28,'#eeeeee');ct(215,282,A('Cell','Питание','电池'),10.4,ink)
box(269,264,49,28,'#f9eed8');ct(293,282,'IMU',11,Y,'b')
box(332,264,78,28,'#e1efdf');ct(371,282,'Tundra',11,B,'b')
for x in [340,363,384,404]:line([(x,265),(x-4,252),(x-4,244)],B,1.4)
for x,y in [(111,244),(169,312),(243,244),(315,312),(425,244),(445,304)]:dot(x,y,M,3.8)
dot(323,278,ink,3);dot(489,278,Y,4.7);arr((493,278),(537,278),Y)
ct(490,258,'P',14,Y,'i');ct(529,265,'d',13,Y,'i')
for x,t,y,tx,ty,col in [(111,A('IR emitter','ИК-диод','红外发光点'),239,97,208,M),(243,A('Outer layer','Оболочка','外壳'),239,214,208,mut),(377,A('Optical windows','Оптические окна','感光窗口'),247,373,208,B),(86,A('Antenna','Антенна','天线'),292,108,350,V),(323,A('Reference C','Центр отсчёта C','参考点 C'),283,282,350,ink),(413,A('Rigid core','Жёсткая основа','刚性内芯'),299,438,350,mut)]:
 line([(x,y),(x,ty+18 if y<260 else ty-22),(tx,ty+6 if y<260 else ty-13)],col,.75)
 ct(tx,ty,t,10.5,col,'b')
ct(298,388,'P = C + R r                 d = R e',15,ink,'i')
body(444,[(A('A stable mechanical reference','Что должно оставаться неподвижным','稳定的机械基准'),A('C is the reference point of a calibrated body frame. The offset r points to P in that frame. If the shell compresses and a marker moves relative to the core, one rigid transform can no longer explain every observation. A fixed-tip rotation test exposes this discrepancy.','C — начало связанной с корпусом системы координат. Вектор r ведёт от C к P в этой системе. Если при сжатии метка смещается относительно основы, одно жёсткое преобразование уже не описывает все наблюдения. Проверка — вращение вокруг закреплённого кончика.','C 是物体坐标系的参考点，向量 r 从 C 指向 P。若握持使外壳上的标记相对内芯移动，单个刚体变换就无法描述所有观测。可绕固定尖端旋转来检验这一点。')),
(A('Placement changes what can be observed','Что зависит от расположения датчиков','位置如何影响观测'),A('The distributed LEDs and the Tundra windows need clear optical paths. The IMU needs a known orientation relative to the core. For UWB, compare antenna positions near and far from the hand or battery under the same motion. Measure lost fixes and range residuals separately.','Диодам и окнам Tundra нужен обзор. Для IMU важна известная ориентация относительно основы. Влияние руки и батареи на UWB проверяют на одной траектории, меняя положение антенны. Пропуски и ошибки дальности учитывают отдельно.','发光点和 Tundra 感光窗口需要通畅的光路。IMU 与内芯之间的方向关系必须已知。沿同一轨迹比较天线靠近和远离手或电池时的结果，分别记录定位丢失和测距残差。')),
(A('What the model assumes','Что упрощено в расчёте','模型的简化'),A('The simulator treats the body as rigid. It uses a single reference point for visibility. Flex, individual windows and antenna effects require separate measurements.','В основной симуляции тело жёсткое, видимость проверяется для одной точки. Изгиб корпуса, отдельные окна и влияние антенны требуют других измерений.','主仿真假设物体为刚体，仅检查一个参考点的可见性。外壳弯曲、各个感光窗口和天线影响需另行测量。'))],738)
studyLink('body',A('Explore the body and marker positions','Изучить корпус и положение меток','查看外壳与标记位置'))

page(A('Which markers does a grip cover?','Какие метки закрывает рука?','手会遮住哪些标记？'),A('Unroll the cylindrical surface. The horizontal axis runs from the passive end to P. The vertical axis is the angle around the barrel. The shaded band covers 36% of the length and wraps all the way around.','Развернём поверхность цилиндра. По горизонтали — расстояние от тыльного торца до P, по вертикали — угол вокруг оси. Затенённая полоса занимает 36% длины и весь обхват.','展开圆柱表面。横轴从尾端延伸至 P，纵轴为绕轴方位角。阴影覆盖长度的 36%，并包围整个圆周。'))
box(44,169,508,213)
for j,count in enumerate([4,8]):
 l=85+j*246;wi=195
 ct(l+wi/2,193,str(count)+' LED',13,ink,'b')
 box(l,210,wi,123,bg);box(l+.02*wi,210,.36*wi,123,'#f6ead7')
 for a in range(0,361,90):
  yy=333-a/360*123;line([(l,yy),(l+wi,yy)],dark,.5);text(l-6,yy+3,str(a)+'°',8.4,mut,'s','r')
 for v in [0,50,100]:ct(l+wi*v/100,352,str(v)+'%',9.5,mut)
 for k,(pos,a) in enumerate(layout['pattern'][:count]):
  x=l+pos*wi/100;yy=333-a/360*123
  if layout['grips'][3*j]['free'][k]:dot(x,yy,M,3.4)
  else:
   line([(x-3,yy-3),(x+3,yy+3)],R,1.5);line([(x+3,yy-3),(x-3,yy+3)],R,1.5)
 ct(l+wi/2,373,A('Uncovered','Открыто','未遮挡')+'   '+str(layout['grips'][3*j]['remaining'])+' / '+str(count),10.2,M,'b')
table(400,[A('Grip centre','Центр хвата','握持中心'),A('Covered interval','Закрытый участок','遮挡范围'),'4 LED','8 LED'],[[str(ctr)+'%',str(ctr-18)+'–'+str(ctr+18)+'%',str(layout['grips'][j]['remaining'])+' / 4',str(layout['grips'][3+j]['remaining'])+' / 8'] for j,ctr in enumerate([20,50,80])],[127,155,113,113],24,10.6)
body(534,[(A('Two points leave an ambiguity','Почему двух точек мало','两点的歧义'),A('With two known points the body can still turn about the line through them. Three identified, non-collinear 3D points can determine a rigid pose. The two blue dots on the left therefore cannot resolve roll about their connecting line.','Через две известные точки проходит прямая. Вращение тела вокруг неё не меняет ни одну из этих точек. Для однозначной позы достаточно трёх опознанных неколлинеарных точек с известными 3D-координатами.','连接两个已知点的直线仍可作为旋转轴，绕它转动不会改变这两点的位置。三个已识别且不共线的三维点可以确定刚体位姿。')),
(A('An upper bound on usable markers','Сколько точек действительно можно измерить','可用标记数的上界'),A('The crosses indicate markers covered by the band, including its boundary. Blue dots are only candidates. Each still needs suitable camera views. The two arrays share their first four positions. The grip is a geometric mask, not a measured model of a hand.','Крестиками отмечены метки под полосой, включая границу. Синие точки могут быть доступны камерам, если есть подходящие ракурсы. Первые четыре позиции у обеих схем общие. Полоса — условная модель перекрытия, без анатомии пальцев.','叉号表示落在遮挡带内或边界上的标记。蓝点仍需合适的相机视角才能定位。两种阵列共用前四个位置。条带只是遮挡的几何近似，未模拟手指形状。'))],744)
studyLink('grip',A('Move the grip along the body','Переместить хват вдоль корпуса','沿物体移动握持位置'))

page(A('Two stations or four?','Две станции или четыре?','两台还是四台基站？'),A('Compare N1 and N3 with all four upper stations. The screen at Y = 3.4 m is 6 m wide and 2.4 m high. Each square represents a sample at Z = 1.5 m. More blue means more unobstructed paths.','Сравним N1 и N3 со всеми четырьмя верхними станциями. Ширма на Y = 3,4 м имеет ширину 6 м и высоту 2,4 м. Каждая клетка — один замер видимости на Z = 1,5 м. Чем темнее синий, тем больше открытых лучей.','比较 N1、N3 与全部四台上层基站。屏风位于 Y = 3.4 米，宽 6 米，高 2.4 米。每格表示 Z = 1.5 米处的一个采样点。蓝色越深，无遮挡路径越多。'))
swatches=['#f9eeee','#e0edf5','#a5c9e2','#5593bc','#1b557f']
box(44,171,508,257)
for k,x0 in enumerate([95,335]):
 ct(x0+82,192,['N1 + N3','N1 + N2 + N3 + N4'][k],11,ink,'b')
 for i,cell in enumerate(slices[1]['cells']):
  box(x0+i%40*4.1,208+i//40*4.1,4.15,4.15,swatches[cell[k]] if cell else '#eeeae3')
 line([(x0+32.8,316.24),(x0+131.2,316.24)],Y,2.1)
 for j,(u,v) in enumerate([(0.06,.94),(.94,.94),(.94,.06),(.06,.06)]):
  if k or j%2==0:
   dot(x0+164*u,208+164*v,B,3.3);text(x0+164*u+(-21 if u<.5 else 8),211+164*v,'N'+str(j+1),9,ink)
 ct(x0+82,389,'10 × 10 m',9,mut)
for k in range(1,5):
 box(120+k*66,403,19,10,swatches[k]);text(146+k*66,412,str(k),9.5)
table(441,['Z, m',A('Outside screen','Вне ширмы','屏风外'),A('Pair, 2+ views','Пара, 2+ луча','两台，至少两条'),A('Four, 2+ views','Четыре, 2+ луча','四台，至少两条')],[[str(d['z']).replace('.',','),str(d['exterior']),str(sum(d['counts'][0][2:])),str(sum(d['counts'][1][2:]))] for d in slices],[67,128,155,158],23)
body(569,[(A('What changes with the second diagonal','Зачем нужна вторая диагональ','第二条对角线的作用'),A('Of 1,600 cell centres at 1.5 m, 24 fall inside the screen. The pair leaves 1,031 exterior points with just one clear path. Four stations give at least two paths at all 1,576 exterior samples. All cameras and UWB anchors remain fixed.','На высоте 1,5 м из 1600 центров клеток 24 лежат внутри ширмы. С парой станций в 1031 точке остаётся один открытый луч. С четырьмя во всех 1576 внешних точках есть минимум два. Камеры и якоря UWB остаются на тех же местах.','在 1.5 米高度，1600 个格心中有 24 个落在屏风内。两台基站时有 1031 个外部采样点仅剩一条路径。四台时全部 1576 个外部点都有至少两条路径。相机和 UWB 锚点均保持不变。')),
(A('Visibility and accuracy','Что нельзя вывести из карты','可见性与精度'),A('Two paths measure redundancy. The estimator enables Lighthouse with one. The map omits range, angle of incidence, receiver geometry and interference. It cannot certify 20 mm accuracy.','Два луча здесь — мера избыточности. Модель включает Lighthouse уже при одном. Карта не учитывает дальность, угол падения, расположение приёмников и помехи. Проверить по ней допуск 20 мм нельзя.','两条路径衡量冗余度，主模型只需一条即可启用 Lighthouse。图中忽略距离、入射角、接收器几何及干扰，无法证明达到 20 毫米精度。'))],742)
studyLink('layouts',A('Compare at another height','Сравнить на другой высоте','比较不同高度'))
