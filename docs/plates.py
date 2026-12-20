"""Sensor physics and asynchronous estimation, pp. 49–56."""
import inside as lab9
flow=json.loads(Path('docs/chain.json').read_text())
def intro9(i):
 global info9
 info9=[A(*s.split('|')) for s in lab9.chapters[i]]
 page(*info9[:2],A('Inertial sensing','Инерциальные измерения','惯性测量'))
 assert pg==i+49
def end9(y):
 i=pg-49
 body(y,[(info9[2],info9[3]),(info9[4],info9[5])],end=740)
 studyLink(lab9.anchors[i],A('Open the experiment','Перейти к опыту','打开实验')+'   ↗')
 label=['Analog Devices','Analog Devices','Solà · 2017','Rust','chain.py','chain.md','chain.csv','chain.json'][i]
 text(551,770,label,10.6,M,'s','r')
 c.linkURL(lab9.sources[i] if i<4 else lab9.links+label,(430,H-780,554,H-752),thickness=0)
def border9(x,y,w,h,col,fill):
 box(x,y,w,h,fill)
 line([(x,y),(x+w,y),(x+w,y+h),(x,y+h),(x,y)],col,1)
def spring9(x1,x2,y):
 line([(x1+(x2-x1)*j/14,y+(0 if j in (0,14) else (4 if j%2 else -4))) for j in range(15)],mut,1)
pale9='#eaf3fb'
intro9(0)
for k,x in enumerate([165,430]):
 ct(x,188,A('Uniform motion','Равномерное движение','匀速运动') if not k else A('Acceleration to the right','Ускорение вправо','向右加速'),12,ink,'b')
 border9(x-114,222,228,134,mut,panel)
 m=x-k*21
 for s in [-1,1]:
  box(x+s*79-3,262,6,54,Y)
  for dy in [-37,37]:spring9(x+102*s,m+36*s,289+dy)
 line([(x,228),(x,350)],grey,.7,[2,3])
 border9(m-36,246,72,86,M,pale9);ct(m,295,'m',17,M,'i')
 for s,lab in [(-1,'C1'),(1,'C2')]:ct(x+79*s,378,lab,12,Y)
 ct(x,404,'C1 = C2' if not k else 'C1 > C2',15,M)
 if k:arr((x-31,210),(x+40,210),M)
ct(298,442,A('Schematic cross-section. The displacement is enlarged.','Условный разрез. Смещение увеличено.','示意剖面，位移已放大。'),11,mut)
end9(495)
intro9(1)
for i,x in enumerate([165,430]):
 s=1-2*i
 ct(x,204,'Ωz = '+('+' if i==0 else '−')+'90°/s',15,ink)
 border9(x-112,229,224,148,mut,panel)
 for q in [-1,1]:
  m=x+q*54
  border9(m-24,284,48,38,M,pale9)
  arr((m,303),(m+q*40,303),M,1.7);arr((m,303),(m,303+55*q*s),Y,1.7)
  dot(m,303,ink,2)
 dot(x,303,ink,5,True);dot(x,303,ink,1.7)
key(105,413,A('Drive velocity','Скорость колебания','驱动速度'),M);key(340,413,A('Coriolis force','Сила Кориолиса','科里奥利力'),Y)
ct(298,452,'F = −2m (Ω × v)',16,ink,'i')
end9(495)
intro9(2)
x=166;y=307
a=pi/6
P9=lambda u,v:(x+u*cos(a)-v*sin(a),y-u*sin(a)-v*cos(a))
line([(48,y),(282,y)],dark,1);line([(x,183),(x,422)],dark,1)
line([P9(*q) for q in [(-88,-12),(88,-12),(88,12),(-88,12),(-88,-12)]],M,1,fill=pale9)
arr((x,y),P9(112,0),M);arr((x,y),P9(0,112),M)
ct(275,248,'X',13,M);ct(101,208,'Z',13,M)
line([(x,y),P9(51,0),(x,y-102)],Y,1.4,[4,3])
arr((x,y),(x,y-102),B,2);arr((x,y),(x,y+102),R,2)
ct(x+13,y-92,'f',15,B,'i');ct(x+14,y+96,'g',15,R,'i');ct(239,294,'30°',12,M)
for i,(left,right,co) in enumerate([('fx','+4.903 m/s²',M),('fz','+8.493 m/s²',M),('ax  (30°)','0.000 m/s²',B),('ax  (31°)','−0.171 m/s²',R)]):
 yy=227+46*i;text(315,yy,left,13,co);text(542,yy,right,13,co,'s','r');line([(313,yy+10),(543,yy+10)],dark,.6)
ct(298,452,'a = R (f − b) + g',16,ink,'i')
end9(496)
intro9(3)
for i,(name,col,sc) in enumerate([('a, m/s²',M,2),('v, m/s',B,1),('x, m',Y,1.5)]):
 y=213+i*82;ct(73,y,name,11,col)
 for j in range(5):
  x=119+105*j
  line([(x,y-32),(x,y+38)],dark,.8)
  if i==2:ct(x,y+58,dec(j/2,1),10,mut)
 line([(119,y+22),(539,y+22)],grey,.7)
 pts=[]
 for k in range(201):
  t=k/100;u=max(0,t-.5);v=max(0,t-1.5)
  value=[2 if t<.5 else 0 if t<1.5 or t==2 else -2,2*(t-u-v),t*t-u*u-v*v][i]
  pts.append((119+t*210,y+(0 if not i else 22)-value*(25 if not i else 51)/sc))
 line(pts,col,1.8)
ct(300,461,A('Elapsed time, s','Время от старта, с','时间，秒'),11,mut)
end9(503)
intro9(4)
table(188,[A('Stream','Канал','通道'),'Hz',A('Delay','Задержка','延迟'),A('Measurement','Измерение','观测量')],[
 ['IMU','100','0 ms',A('Specific force and turn rate','Удельная сила и угловая скорость','比力与角速度')],
 ['IR','50','10 ms',A('Pose from LED observations','Поза по наблюдениям диодов','发光标记位姿')],
 ['Lighthouse','25','20 ms',A('Pose from sweeps','Поза по развёрткам','扫描位姿')],
 ['UWB','10','50 ms',A('Nine ranges during the gap','Девять дальностей в паузе','遮挡时的九个距离')]], [105,52,90,261],26,11)
for j,(label,co) in enumerate([('IMU',mut),('IR',M),('LH',B),('UWB',V)]):
 yy=353+j*28;text(48,yy+3,label,11,co);line([(101,yy),(549,yy)],dark,.7)
 for k in range(33):
  step=138+k;capture=step-[0,1,2,5][j]
  if capture%[1,2,4,10][j]:continue
  if (j in (1,2) and capture>=150) or (j==3 and capture<150):continue
  dot(101+k*14,yy,co,2.6)
for a in (140,150,155,160,165,170):
 x=101+(a-138)*14;ct(x,462,dec(a/100),10,mut)
 if a in (150,155):line([(x,334),(x,446)],grey,.7,[3,3])
end9(502)
def plot9(ids,columns,ymax,labels):
 for i,lab in enumerate(labels):key(84+237*i,195,lab,[M,Y][i])
 box(94+433*149/419,218,433*200/419,183,panel)
 xy=graph(94,218,433,183,ymax,[(x/4.2,str(x)) for x in range(5)])
 for i,(j,k) in enumerate(zip(ids,columns)):
  line([xy(idx/419,row[k]) for idx,row in enumerate(flow['series'][j])],[M,Y][i],1.3)
 ct(298,447,A('Time, s. First noise draw. Error in mm.','Время, с. Первая реализация шума. Ошибка в мм.','时间，秒。第一组噪声。误差单位为毫米。'),10.7,mut)
intro9(5)
plot9([4,5],[3,3],200,[A('Capture time','По времени замера','采样时刻'),A('Arrival time','По времени прихода','接收时刻')])
end9(492)
intro9(6)
plot9([4,4],[6,5],240,[A('Prediction','С прогнозом','预测'),A('Hold','Без прогноза','保持当前值')])
end9(492)
intro9(7)
rows=[]
for name,code in zip(lab9.names,flow['modes']):
 result=flow['summary'][code]
 rows.append([A(*name.split('|')) if '|' in name else name,dec(result['median'][0]),str(result['passes'])+'/32',dec(result['median'][2]),dec(result['median'][3])])
table(170,[A('In the gap','В паузе','遮挡期间'),A('Tip','Кончик','尖端'),A('Pass','Зачёт','通过'),A('Hold','Без прогноза','保持'),A('Predict','С прогнозом','预测')],rows,[129,90,76,112,101],26.5,11)
ct(298,438,A('Median peaks, mm. The last two columns score the wall at +30 ms.','Медианы пиков, мм. Последние два столбца — ошибка на стене через 30 мс.','峰值中位数，毫米。最后两列为 30 毫秒后的墙面误差。'),10.6,mut)
end9(477)
