from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from math import *
import json,os
import sys,re
sys.path.insert(0,os.getcwd())
from pathlib import Path
lang=sys.argv[1].upper() if len(sys.argv)>1 else 'RU'
assert lang in ('RU','EN','ZH')
def A(en,ru,zh):return dict(EN=en,RU=ru,ZH=zh)[lang]
ru=json.loads(Path('docs/ru.json').read_text())
loc={int(i):(en,zh) for i,en,zh in (v.split('|') for v in Path('docs/locales.txt').read_text().splitlines() if v)}
def T(i):
 if lang=='RU':return ru[i]
 if 54<=i<=64:return ru[i].replace(',','.').replace('м','m')
 return loc[i][lang=='ZH']
def chinese(s):return lang=='ZH' and any('\u3400'<=v<='\u9fff' for v in s)
def font(s,f):return 'zh' if chinese(s) else f
if lang=='ZH':pm.registerFont(TTFont('zh','fonts/SC.ttf'))
W,H=596,842
# Use the publication day in UTC. Allow a new release to supply its own build timestamp.
os.environ.setdefault('SOURCE_DATE_EPOCH','1797724800')
c=canvas.Canvas(f'dist/Object-Tracking-{lang}.pdf',pagesize=(W,H),pageCompression=1, lang=A('en','ru','zh-CN'))
c.setTitle(T(0))
c.setAuthor('Object Tracking')
c.setSubject(T(6))
c.setCreator('Object Tracking · github.com/romantrnt/object-tracking')
c.setKeywords('6DoF, infrared tracking, sensor fusion, Lighthouse, UWB, IMU, ESKF, occlusion, Rust, WebAssembly')
webroot='https://romantrnt.github.io/object-tracking/?lang='+lang.lower()
paper_repo='https://github.com/romantrnt/object-tracking'
route={3:'geometry',4:'geometry',5:'room',6:'fusion',7:'infrared',8:'guide',9:'fusion',10:'imu',11:'fusion',12:'timing',13:'consistency',14:'draw',15:'forecast',16:'compare',17:'results',18:'calibration',19:'limits',20:'guide',21:'geometry',22:'guide',23:'study',24:'layouts',25:'guide',26:'guide',27:'layouts',28:'infrared',29:'restart',30:'phases',31:'fusion',32:'fusion',33:'fusion',34:'body',35:'grip',36:'layouts'}

for k,file in [('t','rm'),('s','rm'),('i','ti'),('b','bx'),('m','rm')]:
 pm.registerFont(TTFont(k,'fonts/cmun'+file+'.ttf'))
bg='#ffffff';panel='#fafafa';white='#141414';ink='#171717';mut='#454545';grey='#999999';dark='#dddddd';M='#1a5d95';B='#326e39';Y='#a36009';R='#b32e20';V='#553786'
def text(x,y,s,n=11,col=ink,f='s',a='l'):
 s=str(s);f=font(s,f)
 if pg < 77 and lang!='RU':s=re.sub(r'(?<=\d),(?=\d)', '.',s)
 if pg>=57:
  glyphs=pm.getFont(f).face.charToGlyph
  missing={ch for ch in s if not glyphs.get(ord(ch))}
  if missing:raise ValueError((pg,f,sorted(missing)))
 c.setFillColor(HexColor(col));c.setFont(f,n)
 width=pm.stringWidth(s,f,n)
 left=x-(0 if a=='l' else width if a=='r' else width/2)
 if left<0 or left+width>W:print('overflow',pg,s)
 c.drawString(left,H-y,s)
def ct(x,y,s,n=11,col=ink,f='s'):text(x,y,s,n,col,f,'c')
def line(points,col=grey,w=1,dash=None,fill=None):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.setDash(dash or []);c.setLineJoin(1);c.setLineCap(1);p=c.beginPath()
 for i,(x,y) in enumerate(points):(p.lineTo if i else p.moveTo)(x,H-y)
 if fill:c.setFillColor(HexColor(fill));p.close()
 c.drawPath(p,stroke=1,fill=bool(fill));c.setDash([])
def arr(a,b,col,w=1.4):
 x,y=b;u=atan2(y-a[1],x-a[0]);line([a,b],col,w);line([(x-7*cos(u+t),y-7*sin(u+t)) for t in [-.4,0,.4]] if False else [(x-7*cos(u-.43),y-7*sin(u-.43)),b,(x-7*cos(u+.43),y-7*sin(u+.43))],col,w)
def box(x,y,w,h,col=panel):
 c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def dot(x,y,col=M,r=3,ring=False):
 c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col));c.setLineWidth(1.2);c.circle(x,H-y,r,stroke=ring,fill=not ring)
def wrap(s,n,w,f):
 lines=[];row=''
 if chinese(s):
  for t in re.findall(r'[a-zA-Z0-9_./%\-]+|.',s):
   if pm.stringWidth(row+t,'zh',n)>w and row and t not in '，、。？）！；：':
    lines.append(row);row=t.lstrip()
   else:row+=t
  if row:lines.append(row)
  return lines
 for t in s.split():
  if pm.stringWidth((row+' '+t).strip(),f,n)>w and row:lines.append(row);row=t
  else:row=(row+' '+t).strip()
 if row:lines.append(row)
 return lines
def par(y,s,n=11.4,w=508,x=44,col=ink,f='s',h=1.48):
 for row in wrap(s,n,w,f):text(x,y,row,n,col,f);y+=n*h
 return y
pg=0
def page(title,intro='',sec='Object Tracking'):
 global pg
 if pg:c.showPage()
 pg+=1;c.bookmarkPage('p'+str(pg));c.addOutlineEntry(title,'p'+str(pg));box(0,0,W,H,bg)
 if pg==1:return
 text(44,37,sec,10,mut,'i');text(552,37,T(1),10,mut,'s','r');line([(44,50),(552,50)],grey,.5)
 n=min(28,504/pm.stringWidth(title,font(title,'t'),1))
 ct(298,92,title,n,white,'t')
 if intro:
  y=par(121,intro,12.1,col=ink,h=1.4)
  if y>178:print('long intro',pg,y)
 line([(44,790),(552,790)],grey,.4);text(44,812,T(2),10,M,'t');text(552,812,str(pg),10,ink,'s','r')
 c.linkRect(T(2),'p2',(40,18,155,48),relative=0,thickness=0)
 if pg in route:
  ct(298,812,A('Interactive figure','Интерактивная схема','交互图示'),10,M)
  c.linkURL(webroot+'#'+route[pg],(201,18,395,47),thickness=0)
 else:
  ct(298,812,'GitHub',10,M)
  c.linkURL(paper_repo,(260,18,336,47),thickness=0)
def body(y,rows,end=776):
 start=y
 for n in [A(12.9,12.5,13.4),12.5,12.3,12.1,11.9,11.8,11.6,11.4,11.2,11,10.8,10.6,10.4,10.2,10,9.8]:
  lens=[len(wrap(s,n,508,'s')) for h,s in rows]
  total=sum(lens)*n*1.43+len(rows)*41-25
  if total<=end-y:break
 gap=min(30,(end-y-total)/max(1,len(rows)-1)+18)
 for j,(h,s) in enumerate(rows):
  text(44,y,h,15.6,white,'b')
  y=par(y+22,s,n,h=1.43)+gap
 print(pg,n,round(y-gap-16))
def table(y,headers,rows,widths,dy=29,sz=10.4):
 for j,row in enumerate([headers]+rows):
  x=44
  if not j:line([(44,y),(552,y)],ink,.7)
  for k,(s,w) in enumerate(zip(row,widths)):
   fit=min(sz,(w-10)/max(.01,pm.stringWidth(s,font(s,'b' if k==0 or not j else 's'),1)))
   if fit<8:print('small',pg,s)
   text(x+6,y+dy/2+3.7,s,fit,white if not j else ink,'b' if not j or not k else 's')
   x+=w
  y+=dy;line([(44,y),(552,y)],grey,.42)
 return y
def room(cy,scale,labels=True):
 def P(x,y,z):return 298+scale*((x-5)*.87+(y-5)*.5),cy+scale*((x-5)*.21-(y-5)*.366-(z-1.5)*.91)
 def L(pts,*a):line([P(*p) for p in pts],*a)
 L([(0,10,0),(10,10,0),(10,10,3),(0,10,3)],grey,.85,[],panel)
 for i in range(11):
  L([(i,0,0),(i,10,0),(i,10,3)],dark,.5);L([(0,i,0),(10,i,0)],dark,.5)
 for z in [0,1,2,3]:
  L([(0,10,z),(10,10,z)],grey,.6)
  if z in [0,3]:L([(0,10,z),(0,0,z),(10,0,z),(10,10,z)],grey,.8,[4,4] if z else [])
 base=[(.6,.6),(9.4,.6),(9.4,9.4),(.6,9.4)]
 for x,y in base:L([(x,y,0),(x,y,2.75)],grey,.7,[2,3])
 a=P(5,3.5,1.5)
 for j,p in enumerate([(x,y,z) for z in [2.75,.65] for x,y in base]+[(5,5,2.9)]):
  u,v=P(*p)
  def beam(A0,A1,hue,delta,dash):
   dx=A1[0]-A0[0];dy=A1[1]-A0[1];mag=hypot(dx,dy)
   def point(t):return (A0[0]+t*dx-dy*delta/mag,A0[1]+t*dy+dx*delta/mag)
   line([point(0),point(1)],hue,.75,dash)
   if mag>30:arr(point(.39),point(.49),hue,1)
  if j<4:beam((u,v),a,B,1.65,[])
  beam(a,(u,v),M,1.65 if j<4 else 0,[3,3])
  dot(u,v,B if j<4 else M,3);dot(u,v,B if j<4 else M,6,True)
  if labels:
   xx=u+(34 if j==8 else 0); yy=v+(-11 if j<4 or j==8 else 18)
   box(xx-38,yy-9,76,12,bg)
   tags=[('N'+str(j+1),ink),('IR',M),('U',V),('L',B) if j<4 else ('D*',Y)]
   if j==8:tags.append(('S','#00706d'))
   widths=[pm.stringWidth(t,'b',9)+4 for t,hue in tags];left=xx-sum(widths)/2+2
   for (t,hue),adv in zip(tags,widths):text(left,yy,t,9,hue,'b');left+=adv
 trail=[P(5+3.5*sin(i/40),10,1.5+sin(i/20)) for i in range(235)]
 line(trail,Y,2);line([a,trail[-1]],Y,1.4);dot(*trail[-1],Y,3.7)
 line([(a[0]-13,a[1]+22),a],white,6);dot(*a,M,4)
 for p,col,k in [((1.7,0,0),R,'x'),((0,1.7,0),M,'y'),((0,0,1.7),Y,'z')]:
  arr(P(0,0,0),P(*p),col);u,v=P(*p);ct(u+17 if k=='y' else u-7,v+13,k,13,col,'i')
page('Object Tracking')
ct(298,111,'Object Tracking',38,white,'t')
ct(298,157,T(3),17,ink,'i')
ct(298,181,T(4),17,ink,'i')
room(399,36,False)
line([(175,598),(421,598)],grey,.5)
ct(298,636,T(5),16,white,'t')
par(682,T(6),12.1,col=mut)
for x,caption,link in [(98,T(2),'p2'),(245,A('Interactive study','Открыть исследование','交互研究'),webroot+'#study'),(385,A('3D room','Комната 3D','三维房间'),webroot+'#room'),(504,'GitHub',paper_repo)]:
 ct(x,758,caption,11.8,M)
 radius=70 if x==245 else 56
 area=(x-radius,H-769,x+radius,H-738)
 if link=='p2':c.linkRect(caption,link,area,relative=0,thickness=0)
 else:c.linkURL(link,area,thickness=0)
text(44,802,'Object Tracking',12,white,'t');text(552,802,T(7),10,mut,'s','r')
page(T(8),T(9))
text(44,199,T(10),17,M,'t')
y=par(225,T(11),11.8)
line([(44,292),(44,365)],M,1.4)
par(310,T(12),11.1,476,60,white,h=1.38)
text(44,394,T(13),18,white,'t')
for j,(name,desc,num) in enumerate([(T(14),T(15),3),(T(16),T(17),5),(T(18),T(19),7),(T(20),T(21),10),(T(22),T(23),13),(T(24),T(25),14),(T(26),T(27),16),(T(28),T(29),18),(T(30),T(31),20),(T(32),T(33),21),(A('Coordinates','Координаты','坐标'),A('Reference frames and sensor positions','Положение узлов и систем отсчёта','参考系与传感器位置'),24),(A('Experiments','Эксперименты','实验'),A('Two studies and a visibility test','Две работы и опыт с ширмой','两项研究与屏风实验'),25),(A('Infrared','ИК-свет','红外光'),A('Cover one channel at a time','Раздельное перекрытие двух каналов','分别遮挡两个通道'),28),(A('Recovery','Возврат','恢复'),A('Error peaks and interruption length','Пики и длительность перекрытия','误差峰值与遮挡时长'),29),(A('Sensor timing','Частоты','传感器时序'),A('Packets, corrections and prediction','Пакеты, поправки и прогноз','数据包、校正与预测'),31),(A('Geometry tests','Сравнение','几何实验'),A('Body, grip and station coverage','Корпус, хват и видимость станций','外壳、握持与基站可见性'),34),(A('Comparisons','Опыты','对照'),A('Sensor subsets, geometry, ESKF and limits','Состав системы, геометрия, ESKF и границы','传感器组合、几何、ESKF 与局限'),37),(A('Inside the IMU','Внутри IMU','惯性传感器'),A('From moving masses to the wall','От движения массы до точки на стене','从质量块到墙面'),49),
    (A('Evidence','Проверки','证据'),A('Geometry, failures and coverage','Геометрия, отказы и пропуски','几何、失效与覆盖率'),57),
    (A('Moving reference','Подвижная опора','移动参考系'),A('What an optional block adds','Что даёт блок на теле','可穿戴模块带来的变化'),67),
    (A('Radio timing','Время и фаза','无线电时序'),A('Path order, phase and recovery','Порядок точек, фаза и возврат','路径顺序、相位与恢复'),70),
    (A('Wi-Fi sensing','Наблюдение Wi-Fi','Wi-Fi 感知'),A('Motion, location and an empty room','Движение, координаты и пустая комната','运动、定位与空房间'),73),
    (A('Two instruments','Два прибора','双设备'),A('Identity, deadlines and a new stroke','Привязка, время и новый штрих','身份、时限与新笔画'),77),
    (A('Registration','Привязка','配准'),A('Room controls, bench and clearance','Обмер, стенд и зазоры','房间控制点、试验台与间隙'),82),
    (A('Camera pair','Пара камер','双相机'),A('Codes, exposure, blur and scale','Коды, выдержка, размытие и масштаб','编码、曝光、模糊与尺度'),85),
    (A('Observations','Наблюдения','观测'),A('Drift, directions, reflections and transfer','Дрейф, направления, отражения и перенос','漂移、方向、反射与迁移'),89)]):
 y=416+j*14.2;line([(44,y+5),(552,y+5)],dark,.5);text(44,y,name,11.2,M,'b');text(178,y,desc,10.9,ink);text(550,y,str(num),11,white,'b','r');c.linkRect(name,'p'+str(num),(42,H-y-4,554,H-y+10),thickness=0)
page(T(34),T(35))
box(44,180,508,186);o=(151,300)
for dest,col,k in [((236,327),R,'x'),((82,332),M,'y'),((151,210),B,'z')]:
 arr(o,dest,col);ct(dest[0]+7,dest[1]-5,k,15,col,'i')
p=(266,250);u=(390,216);line([o,p],mut,1,[4,4]);line([p,u],white,10);dot(*p,B,5);dot(*u,M,6);arr(u,(512,183+1),Y,1.6)
ct(239,227,T(36),10.7,B);ct(412,251,T(37),11,M);ct(319,307,'p',23,M,'i');ct(338,307,'=',20,ink);ct(355,307,'t',23,B,'i');ct(374,307,'+',20,ink);ct(405,307,'R r',23,Y,'i');ct(373,341,T(38),10.6,mut)
body(405,[(T(39),T(40)),
(T(41),T(42)),
(T(43),T(44))])
page(T(45),T(46))
box(44,177,508,163);line([(467,196),(467,320)],mut,2);arr((83,290),(467,290),M);arr((83,290),(467,215),Y);dot(83,290,white,5);ct(274,315,T(47),13,ink,'i');ct(240,246,T(48),11.3,Y);line([(477,215),(487,215),(487,290),(477,290)],R);text(495,255,'Δ',15,R,'m');ct(283,204,T(49),10,mut)
table(354,[T(50),T(51),T(52),T(53)],[[T(54),T(55),T(56),'1,146°'],[T(57),T(58),T(59),'0,382°'],[T(60),T(61),T(62),'0,229°'],[T(63),T(56),T(64),'0,115°']],[113,139,110,146],25)
body(512,[(T(65),T(66)),
(T(67),T(68)),
(T(69),T(70))])
page(T(71),T(72))
room(302,29)
for cx,label,hue in [(99,'IR = '+A('camera','камера','相机'),M),(181,'U = UWB',V),(275,'L = Valve 2.0',B),(384,'D* = Orbbec',Y),(488,'S = Sync','#00706d')]:ct(cx,443,label,10,hue,'b')
table(457,[T(73),T(74),'Z',T(75)],[['N1–N2','(0,6; 0,6)   (9,4; 0,6)','2,75',T(76)],['N3–N4','(9,4; 9,4)   (0,6; 9,4)','2,75',T(76)],['N5–N6',T(77),'0,65',T(78)],['N7–N8',T(79),'0,65',T(78)],['N9','(5; 5)','2,90',T(78)+' + Sync']],[79,175,60,194],25)
body(641,[(T(80),T(81)),
(T(82),T(83))])
page(T(84),T(85))
table(173,[T(86),T(87),T(88)],[
['Valve Base Station',T(89),T(90)],
['Tundra Tracker',T(91),T(92)],
[T(93),T(94),T(95)],
[T(96),T(97),T(98)],
['Orbbec Femto Mega',T(99),T(100)],
['UWB',T(101),T(102)],
[T(103),T(104),T(105)],
['LiDAR',T(106),T(107)],
[T(108),T(104),T(109)]],[139,114,255],26,9.75)
body(471,[(T(110),T(111)),
(T(112),T(113)),
(T(114),T(115))])
page(T(116),T(117))
box(44,178,508,180)
for y,col,l,r in [(228,B,T(118),T(119)),(308,M,T(93),T(120))]:
 for x in [88,500]:dot(x,y,col,7,True);dot(x,y,col,3)
 for dy in [-13,0,13]:
  if y==228:arr((106,y),(478,y+dy),col,1)
  else:arr((481,y+dy),(110,y),col,1)
 text(60,y-25,l,11,white,'b');text(533,y-25,r,11,white,'b','r')
ct(294,260,T(121),10.4,B);ct(294,340,T(122),10.4,M)
body(396,[(T(123),T(124)),
(T(125),T(126)),
(T(127),T(128))])
page(T(129),T(130))
box(44,176,508,183)
for j,(name,col) in enumerate([(T(131),M),(T(132),B),(T(133),Y)]):
 x=55+165*j;ct(x+77,202,name,10,col,'b');box(x+5,218,144,117,bg)
 if j<2:
  for k in range(12):
   if j:box(x+7+k*11.7,221,11.8,110,'#'+('%02x%02x%02x'%(24+k*2,42+k*3,70+k*4)))
  line([(x+30,308),(x+120,246)],grey if not j else '#79bde7',14)
  if not j:
   for a,b in [(31,307),(60,286),(96,256),(121,247)]:dot(x+a,b,M,4);dot(x+a,b,M,7,True)
  box(x+66,222,22,110,'#86554f' if not j else '#b7dae8')
 else:
  def uv(u,v):return x+13+u*15,235+v*13+7*sin(u*.65)
  for k in range(9):line([uv(k,0),uv(k,6)],grey,.8)
  for k in range(7):line([uv(u,k) for u in range(9)],grey,.8)
  arr((x+16,314),uv(6,2),Y);dot(*uv(6,2),Y,4)
body(399,[(T(134),T(135)),
(T(136),T(137)),
(T(138),T(139))])
page(T(140),T(141))
box(44,179,508,164)
ct(168,205,T(142),12.5,B,'t');ct(421,205,T(143),12.5,M,'t')
for x,t in [(82,T(144)),(251,T(145))]:
 line([(x,218),(x,309)],grey);ct(x,328,t,10,mut)
arr((82,225),(251,250),B);arr((251,277),(82,301),Y);ct(163,267,T(146),10.5,Y)
line([(298,197),(298,326)],grey,.4)
for k in range(1,5):
 for side in [-1,1]:
  line([(422+side*(13*k+13*k*cos(i*.063)),266+11*k*sin(i*.063)) for i in range(101)],'#3c7dbc',.85)
line([(422,241),(422,291)],white,6);dot(477,255,Y,5);ct(424,328,T(147),10,mut)
body(382,[(T(148),T(149)),
(T(150),T(151)),
(T(152),T(153))])
page(T(154),T(155))
box(44,176,508,184)
for i,lab in enumerate([T(156),T(157),T(158)]):
 x=61+165*i;ct(x+70,203,lab,12,[B,M,Y][i],'t')
 line([(x+9,225),(x+9,319),(x+140,319)],grey)
 if i==0:line([(x+9,270),(x+140,270)],grey,.7,[3,3])
 line([(x+9+j*1.3, [270-36*cos(pi*j/100),318-78*sin(pi*j/100),318-40*(1-cos(pi*j/100))][i]) for j in range(101)],[B,M,Y][i],2.1)
 ct(x+75,342,[T(159),T(160),T(161)][i],10,mut)
body(400,[(T(162),T(163)),
(T(164),T(165)),
(T(166),T(167))])
page(T(168),T(169))
box(44,175,508,190)
for j,(name,period,col) in enumerate([('IMU',2,M),(T(170),8,B),('Lighthouse',10,Y),('UWB',50,V)]):
 y=208+j*35;text(57,y+4,name,10.5,col,'b');line([(151,y),(529,y)],grey,.65)
 for t in range(0,101,period):dot(151+3.78*t,y,col,1.8 if j==0 else 3.4)
for t in range(0,101,20):ct(151+3.78*t,348,str(t),10,ink)
text(58,348,T(171),10,mut)
body(404,[(T(172),T(173)),
(T(174),T(175)),
(T(176),T(177))])
page(T(178),T(179))
box(44,178,508,211)
for i,x in enumerate([87,275,473]):
 line([(x,200),(x,349)],grey,.8,[3,4]);ct(x,372,str(i*20)+T(180),10,mut)
line([(87,349),(275,285),(473,221)],mut,1.4,[4,4]);line([(87,349),(275,285),(275,267),(473,203)],M,2)
for x,y,col in [(87,349,white),(275,285,mut),(275,250,Y),(275,267,M),(473,221,mut),(473,203,M)]:dot(x,y,col,3.4)
text(258,240,T(181),10.6,Y,'b','r');text(260,302,T(182),10,mut,'s','r');text(290,281,'21,5',11,M);text(484,207,'41,5',11,M,'b');text(484,231,'40',10,mut)
ct(322,338,T(183),9.5,mut)
body(425,[(T(184),T(185)),
(T(186),T(187)),
(T(188),T(189))])
page(T(190),T(191))
box(44,177,508,167)
for j,(t,col,width,x) in enumerate([(T(93),M,14,246),('Lighthouse',B,25,261),('UWB',V,96,356)]):
 y=210+j*43;text(60,y+4,t,11,col,'b');line([(172,y),(526,y)],grey,.7);line([(x-width,y),(x+width,y)],col,3);dot(x,y,col,5)
line([(250,188),(250,309)],white,1,[3,3]);ct(342,328,T(192),10,mut)
body(382,[(T(193),T(194)),
(T(195),T(196)),
(T(197),T(198))])
page(T(199),T(200))
box(44,174,508,190)
for j,title in enumerate([T(201),T(202),T(203)]):
 x=55+j*165;ct(x+77,201,title,12,[mut,M,Y][j],'t')
 pts=[(x+9+i*3,273+33*sin(i*.14)+8*sin(i*3.7)+3*cos(i*2.8)) for i in range(46)]
 sm=[pts[0]]
 for a,b in pts[1:]:sm.append((a,sm[-1][1]*.65+.35*b))
 for a,b in pts:dot(a,b,grey if j else mut,1.6)
 if j==0:line(pts,mut,.8)
 if j==1:line(sm,M,1.6)
 if j==2:
  path=c.beginPath();path.moveTo(sm[0][0],H-sm[0][1])
  for k in range(6,43,6):
   a,b=sm[k-6];u,v=sm[k]
   path.curveTo(a+6,H-b-(sm[k-3][1]-b)*.65,u-6,H-v+(v-sm[k-3][1])*.65,u,H-v)
  c.setLineWidth(2.1);c.setStrokeColor(HexColor(Y));c.drawPath(path)
ct(298,345,T(204),10,mut)
body(400,[(T(205),T(206)),
(T(207),T(208)),
(T(209),T(210))])
page(T(211),T(212))
box(44,175,508,163)
for j,(a,col) in enumerate([('Motive / NatNet',M),('SteamVR',B),(T(213),V)]):
 y=207+j*49;text(59,y,a,10.7,col,'b');arr((156,y-4),(206,252),col,1)
line([(210,218),(333,218),(333,287),(210,287),(210,218)],grey,.7);ct(271,247,T(22),12,white,'b');ct(271,268,T(214),10,mut);arr((334,252),(411,252),Y);ct(373,242,'OSC',11,Y,'b')
ct(476,248,'TouchDesigner',11.3,white,'b');ct(476,269,T(215),10.4,mut)
arr((271,288),(271,307),mut);ct(271,324,T(216),10,mut)
body(372,[(T(217),T(218)),
(T(219),T(220)),
(T(221),T(222))])
page(T(223),T(224))
table(175,[T(225),T(226),T(227),T(228)],[
['IMU',T(229),T(230),T(231)],
[T(93),T(232),T(233),T(234)],
['Lighthouse',T(235),T(236),T(237)],
['UWB',T(238),T(239),T(240)]],[109,82,97,220],28,10.25)
text(44,336,T(241),10,mut)
body(377,[(T(242),T(243)),
(T(244),T(245)),
(T(246),T(247))])
page(T(248),T(249))
res=json.load(open('target/results.json'));box(44,174,508,196)
X=lambda t:90+(t-3.5)*123;Yv=lambda v:329-v*.168
box(X(4),202,246,127,'#f5efdf')
for n in [0,200,400,600]:
 y=Yv(n);line([(90,y),(520,y)],grey,.5);text(79,y+3,str(n),9,mut,'s','r')
for t in [4,5,6,7]:ct(X(t),348,str(t)+T(250),9.4,mut)
for k,col in [(1,Y),(0,M)]:line([(X(i/500),Yv(res[3][i][k])) for i in range(1750,3501)],col,1.75)
line([(90,Yv(20)),(520,Yv(20))],R,.85,[3,3])
text(58,194,T(251),10,mut);text(144,194,T(252).replace(' ',''),10,M,'b');text(267,194,T(253),10,Y,'b');text(412,194,T(254),10,R,'b')
def dec(a):return ('%.1f'%a).replace('.',',')
table(386,[T(255),T(256),T(257)],[[name]+[dec(max(v[k] for v in rr))+T(258) for k in [0,1]] for name,rr in zip([T(259),T(93),'Lighthouse',T(260),T(261),T(262)],res)],[222,144,142],24,10.3)
replay='https://romantrnt.github.io/object-tracking/?lang='+lang.lower()+'&case='
for j,key in enumerate(['baseline','cameras','lighthouse','blackout','inertial','hold']):
 y=410+j*24
 c.linkURL(replay+key,(44,H-y-24,552,H-y),thickness=0)
body(588,[(T(263),T(264)),
(T(265),T(266))])
page(T(267),T(268))
box(44,175,508,174)
for j,(label,col) in enumerate([(T(269),M),(T(270),Y)]):
 x=164+j*250;ct(x,205,label,11.5,col,'b')
 if j==0:
  for a in [-.9,-.45,0,.45,.9]:
   end=(x+91*sin(a),318-91*cos(a));line([(x,318),end],grey,4);dot(*end,B,3.5)
  line([(65,321),(265,321)],mut);dot(x,318,M,5)
 else:
  line([(507,221),(507,323)],mut,1.6)
  for y in [237,275,308]:
   arr((348,291),(504,y),Y,1.2);dot(507,y,M,3)
  dot(348,291,white,5)
body(386,[(T(271),T(272)),
(T(273),T(274)),
(T(275),T(276))])
page(T(277),T(278))
table(176,[T(279),T(280)],[
[T(281),T(282)],
[T(283),T(284)],
[T(285),T(286)],
[T(287),T(288)],
[T(289),T(290)],
[T(291),T(292)]],[142,366],26,10.3)
body(396,[(T(293),T(294)),
(T(295),T(296)),
(T(297),T(298))])
page(T(299),T(300))
urls=json.load(open('sources.json'))+['https://business.vive.com/ca/support/vive-pro/faq/considerations-to-make-when-installing-more-than-two-base-stations.html']
names=[('Valve Index',T(301)),('Tundra Labs',T(302)),('OptiTrack PrimeX 22',T(303)),('OptiTrack Active',T(304)),('NatNet SDK',T(305)),('Orbbec Femto Mega',T(306)),('Orbbec Sync',T(307)),('Qorvo DW3110',T(308)),('UTrack3D, MobiSys 2024',T(309)),('Polhemus G4',T(310)),('PX4 EKF2',T(311)),('Casiez, Roussel, Vogel',T(312)),('Derivative',T(313)),('Meta Horizon',T(314)),('VIVE Pro',T(315))]
for j,((name,desc),url) in enumerate(zip(names,urls)):
 y=190+j*32;text(44,y,str(j+1),9.7,mut);text(69,y,name,10.25,M,'b');text(227,y,desc,10.1,ink);line([(44,y+10),(552,y+10)],dark,.5)
 c.linkURL(url,(43,H-y-8,554,H-y+14),relative=0,thickness=0)
par(696,T(316),10.8,col=mut)

page(T(317),T(318),T(319))
box(44,174,508,198)
line([(466,194),(466,350)],mut,1.4)
line([(82,332),(260,270)],ink,11)
dot(82,332,grey,5);dot(172,301,white,8,True);dot(172,301,bg,4)
dot(260,270,M,6);arr((269,267),(465,199),Y,1.6);dot(466,199,Y,5)
ct(90,357,T(320),10.2,mut);ct(178,327,'C',18,ink,'i');ct(256,251,'P',18,M,'i');ct(371,218,'d',18,Y,'i');ct(487,207,'H',18,Y,'i')
ct(365,317,'H = P + λd',20,ink,'i');ct(366,343,'λ > 0',13,mut)
body(409,[(T(321),T(322)),
(T(323),T(324)),
(T(325),T(326))])
page(T(327),T(328),T(329))
table(175,[T(330),T(331),T(332)],[
[T(333),T(334),'42, 12, 50000'],
[T(335),T(336),'5, 5.18, 1.5'],
[T(337),T(338),'0, 0, 0, 1'],
[T(339),T(340),'1, 1, 7'],
[T(341),T(342),'8.0']],[107,246,155],29,10.9)
body(393,[(T(343),T(344)),
(T(345),T(346)),
(T(347),T(348))])
page(T(349),T(350),T(351))
table(173,[T(352),T(353),T(354)],[['1',T(93),T(233)],['2','Lighthouse',T(355)],['4','UWB',T(356)],['8','IMU',T(357)]],[83,298,127],26)
body(337,[(T(358),T(359)),
(T(360),T(361)),
(T(362),T(363)),
(T(364),T(365))])
exec(Path('docs/appendix.py').read_text())
exec(Path('docs/pages.py').read_text())
exec(Path('docs/plates.py').read_text())
exec(Path('docs/proof_plates.py').read_text())
assert pg == 56 + len(proof.chapters)
c.save()
