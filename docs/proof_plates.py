"""Vector figures 57–92. Executed inside report.py with the same layout and type."""
import csv
import evidence as proof
from pathlib import Path as File
from math import atan, pi, radians, tan, cos, sin, log10

dataQ = json.loads(proof.evidence_data())
factsQ = dataQ['boundaries']
unitQ = A('mm', 'мм', '毫米')
secQ = A('s', 'с', '秒')
domQ = A('Evidence and limits', 'Измерения и ограничения', '证据与局限')
scoreQ = A('Tip', 'Кончик', '尖端')
wallQ = A('Wall', 'Стена', '墙面')
axisQ = A('Direction', 'Направление', '方向')
timingQ = A('Time after loss', 'С начала перерыва', '中断后时间')+' ('+secQ+')'


def qtext(x, y, value, width, size=11, col=ink, face='s', align='c'):
    size = min(size, width/max(.01, pm.stringWidth(value, font(value, face), 1)))
    if size < 8.4:
        raise ValueError((pg, value, size))
    text(x, y, value, size, col, face, align)


def startQ(index):
    global rowsQ
    rowsQ = [A(*s.split('|')) for s in proof.chapters[index]]
    route[57+index] = proof.anchors[index]
    section = domQ
    if index>=10:section = A('An optional reference', 'Дополнительная привязка', '可选参考系')
    if index>=13:section = A('Radio timing', 'Время и фаза', '无线电时序')
    if index>=16:section = A('Wi-Fi sensing', 'Наблюдение Wi-Fi', 'Wi-Fi 感知')
    if index>=20:section = A('Two instruments', 'Два прибора', '双设备')
    if index>=25:section = A('Independent targets', 'Независимая проверка', '独立检验')
    if index>=28:section = A('From pixels to strokes', 'От пикселя до штриха', '从像素到笔画')
    if index>=32:section = A('What remains observable?', 'Что остаётся наблюдаемым?', '还能观测到什么？')
    page(*rowsQ[:2],section)
    assert pg == 57+index
    assert len(wrap(rowsQ[1], 12.1, 508, 's')) <= 3


def endQ():
    j = pg-57
    body(469, [(rowsQ[2], rowsQ[3]), (rowsQ[4], rowsQ[5])], end=740)
    suffix = A('', '.ru', '.zh-CN')
    links = [(A('Method', 'Методика', '方法'), proof.root+'bounds'+suffix+'.md#'+proof.anchors[j]),
             *proof.papers[j], (proof.files[j], proof.root+proof.files[j])]
    # Every printed link has its own hit area, including the two source licences.
    gap = (508-sum(pm.stringWidth(s, font(s, 's'), 10.7) for s, _ in links))/(len(links)-1)
    assert gap > 10
    x = 44
    for s, url in links:
        width = pm.stringWidth(s, font(s, 's'), 10.7)
        text(x, 770, s, 10.7, M)
        url=url.replace('lab.html?lang=en','lab.html?lang='+lang.lower())
        c.linkURL(url, (x-4, H-778, x+width+4, H-757), thickness=0)
        x += width+gap


def chartQ(left, right, top, bottom, maximum, ticks, xmarks, title):
    scale = lambda x:left+(right-left)*x
    height = lambda v:bottom-v*(bottom-top)/maximum
    qtext((left+right)/2, top-17, title, right-left+30, 11.8, ink, 'b')
    for v in ticks:
        y = height(v)
        line([(left,y), (right,y)], grey if v == 0 else dark, .6)
        text(left-7, y+3.2, dec(v, 0 if v == int(v) else 1 if abs(v*10-round(v*10))<1.e-8 else 2), 9.8, mut, 's', 'r')
    for f, label in xmarks:
        x = scale(f)
        line([(x,bottom), (x,bottom+4)], grey, .65)
        ct(x, bottom+17, label, 9.8, mut)
    return scale, height


def traceQ(x, y, values, color, dash=None):
    line([(x(j/(len(values)-1)), y(v)) for j, v in enumerate(values)], color, 1.55, dash)


def legendQ(x, y, width, val, color, dash=None):
    line([(x,y-3.5), (x+17,y-3.5)], color, 1.75, dash)
    qtext(x+23, y, val, width-23, 10.5, color, 's', 'l')


def noteQ(s):
    qtext(298, 427, s, 505, 11.1, mut)


# 57. A pair of admissible motions, shown with deliberately expanded lateral scale.
startQ(0)
q = factsQ['twin']
span = q['wall_mm']/2
a = 153
qtext(a, 193, A('Two rays', 'Два луча', '两条射线'), 213, 12.2, ink, 'b')
line([(47,237), (259,237)], ink, 1.25)
for s, color in [(-1,M), (1,Y)]:
    x0 = a+s*span
    ct(x0, 224, ('+' if s == 1 else '−')+dec(span)+' '+unitQ, 10.2, color)
    line([(a,364), (x0,237)], color, 1.6)
    dot(x0, 237, color, 3.6)
    dot(a+s*q['tip_mm']/2, 364-127*.26*cos(radians(1))/5, color, 2.5)
line([(a,364), (a,296)], grey, .8, [3,3])
line([(a,277), (a,237)], grey, .8, [3,3])
ct(a, 290, '5 '+A('m', 'м', '米'), 10.5, mut)
dot(a, 364, V, 4.5, True)
ct(a, 385, 'UWB', 11.4, V, 'b')
xq,yq = chartQ(320,540,210,365,200,range(0,201,50),[(i/4,dec(i/2,1)) for i in range(5)],
                A('Separation', 'Расстояние', '间距')+' ('+unitQ+')')
trace = [v for v in csv.DictReader(File('docs/opposite.csv').read_text().splitlines())
         if int(v['lever_mm']) == 80 and float(v['rate_dps']) == .5]
for key, color, label in [('wall_mm', M, wallQ), ('tip_mm', Y, scoreQ)]:
    traceQ(xq, yq, [float(v[key]) for v in trace], color)
    text(533, yq(q[key])-7, label+'  '+dec(q[key]), 10.2, color, 's', 'r')
ct(432, 402, A('Time', 'Время', '时间')+' ('+secQ+')', 10.8, mut)
noteQ(A('Left, unequal axis scales. Right, both rays start with the same direction.',
        'Слева разные масштабы осей. Справа начальное направление лучей совпадает.',
        '左图横纵轴比例不同。右图中两条射线的初始方向相同。'))
endQ()

# 58. Exact finite-wall geometry.
startQ(1)
for i, (distance, stop, maximum) in enumerate([(5., 44.8, 40.), (.5, 84., 180.)]):
    left = 77+263*i
    title = A('Normal distance', 'До плоскости', '法向距离')+'  '+dec(distance, 1 if i else 0)+' '+A('m','м','米')
    xq,yq = chartQ(left,left+204,213,367,maximum,[k*maximum/4 for k in range(5)],
                   [(j/4,dec(j*stop/4,1 if not i else 0)+'°') for j in range(5)],title)
    values = []
    for j in range(121):
        t = stop*j/120
        assert distance*tan(radians(t+.2)) <= 5+1e-8
        values.append(1000*distance*(tan(radians(t+.2))-tan(radians(t))))
    traceQ(xq,yq,values,M)
    tp58 = 360*sin(radians(.2)/2)
    line([(xq(0),yq(tp58)),(xq(1),yq(tp58))],Y,1.3,[4,3])
    for j in (0,-1):
        x0,y0 = xq(0 if not j else 1), yq(values[j])
        dot(x0,y0,M,2.8)
        text(x0+6 if not j else x0-6,y0-7,dec(values[j]),10.6,M,'s','l' if not j else 'r')
legendQ(77,409,212,wallQ+' ('+unitQ+')',M)
legendQ(340,409,205,scoreQ+' ('+unitQ+')',Y,[4,3])
noteQ(A('Horizontal axis, angle to the wall normal. Stop when either hit leaves the wall.',
        'По горизонтали угол к нормали. Сравнение заканчивается при выходе за край стены.',
        '横轴为相对墙面法线的入射角。任一落点越界即停止比较。'))
endQ()

# 59. Matched image counts and different baselines. Draw in the horizontal plane.
startQ(2)
for i,(label,pair) in enumerate([('N3 × 2',(3,3)),('N3 + N7',(3,7)),('N3 + N4',(3,4))]):
    x0=129+169*i
    ct(x0,192,label,11.8,M,'b')
    line([(x0-53,208),(x0+53,208),(x0+53,285),(x0-53,285),(x0-53,208)],grey,.7)
    for j in sorted(set(pair)):
        a=(x0-47 if j==4 else x0+47,214)
        line([a,(x0,246)],M,1.5)
        dot(*a,M,3.2)
        if len(set(pair))==1 or pair==(3,7):dot(*a,V,5.2,True)
    dot(x0,246,Y,4)
    item=dataQ['sight']['rows'][[1,10,16][i]]
    ct(x0,306,scoreQ+'  P95   '+dec(float(item['tip95']))+' '+unitQ,11,ink)
qh=[A('Survey','Обмер','标定'), 'RMS P95 (px)', scoreQ+' P95 ('+unitQ+')', wallQ+' P95 ('+unitQ+')',scoreQ+' > 20 '+unitQ]
vals=[]
for item,label in zip(dataQ['sight']['rows'][16:18],['N3 + N4','N3 + N4   X +30 '+unitQ]):
    vals.append([label,dec(float(item['rms95']),3),dec(float(item['tip95'])),dec(float(item['wall95'])),str(item['bad'])+' / 601'])
table(326,qh,vals,[117,88,104,104,95],25,10.2)
noteQ(A('Plan view. N3 and N7 share X and Y but have different heights. Eight points per fit.',
        'Вид сверху. N3 и N7 различаются по высоте при одинаковых X и Y. В расчёте восемь точек.',
        '俯视图。N3 和 N7 的 X、Y 相同，高度不同。每次拟合使用八个点。'))
endQ()

# 60. The minimum radius as more stationary returns must fit in one ball.
startQ(3)
for i,d in enumerate(dataQ['returns']):
    n=len(d['xyz'])
    q0=77+i*263
    xq,yq=chartQ(q0,q0+202,217,364,110,[0,20,40,60,80,100],
      [((j-1)/(n-1),str(j)) for j in range(1,n+1) if n==10 or j==1 or not j%2],
      [A('Stylus','Перо','笔')+'   ·   2026','Vive   ·   2017'][i])
    minimum=[v['radius'] for v in d['bounds']]
    traceQ(xq,yq,minimum,mut)
    line([(xq(0),yq(20)),(xq(1),yq(20))],M,1.25,[4,3])
    for j,v in enumerate(minimum):
        dot(xq(j/(n-1)),yq(v),M if v<=20 else R,2.8)
    text(q0+194,yq(minimum[-1])-8,dec(minimum[-1])+' '+unitQ,10.8,R,'s','r')
    ct(q0+101,402,str(sum(v<=20 for v in minimum))+' / '+str(n)+'    ·    20 '+unitQ,11.6,M,'b')
noteQ(A('Horizontal, number of returns. Vertical, smallest enclosing radius in mm. Adapted under CC BY 4.0.',
        'Число возвратов и наименьший радиус в мм. Пересчёт открытых данных по CC BY 4.0.',
        '横轴为恢复次数，纵轴为最小包围半径（毫米）。按 CC BY 4.0 对公开数据进行再分析。'))
endQ()

# 61. Reading a runtime pose and deciding whether to accept a measurement.
startQ(4)
xq=lambda t:70+456*(t-70)/80
line([(70,266),(526,266)],mut,1)
for t in range(70,151,10):
    line([(xq(t),262),(xq(t),270)],mut,.8)
    ct(xq(t),284,str(t),10,mut)
for t,y,label,color in [
    (79,223,A('Old capture','Старый кадр','旧采样'),R),
    (95,316,A('Raw capture','Кадр','采集'),M),
    (100,201,A('Receipt','Приём','接收'),mut),
    (110,233,A('Decision','Решение','决策'),B),
    (120,316,A('Requested time','Время запроса позы','请求的位姿时刻'),Y)]:
    line([(xq(t),y+6 if y<266 else y-13),(xq(t),266 if y<266 else 290)],color,.9,[3,3])
    dot(xq(t),266,color,3.7)
    qtext(xq(t),y,label+'   '+str(t)+' '+ms,142,10.7,color)
for j,case in enumerate(['future_display','qualified','late']):
    item=next(v for v in factsQ['policy'] if v['decision_ms']==110 and v['case']==case)
    lab=[A('Predicted','Прогноз','预测'),A('Qualified','Проверен','已核验'),A('Expired','Устарел','过时')][j]
    x0=129+169*j
    age=item['optical_age_ms']
    ct(x0,354,lab,11.6,ink,'b')
    ct(x0,377,(A('Unknown age','Возраст неизвестен','时龄未知') if age is None else str(age)+' '+ms),11,mut)
    if item['independent_update']:
        qtext(x0,398,A('Eligible','Допустима поправка','可用于更新'),156,11.5,B)
    else:
        qtext(x0,398,A('Hold','Пропустить','暂缓'),156,11.5,R)
noteQ(A('Three examples on one clock. The two raw captures are alternatives. Age limit 30 ms.',
        'Три примера на одной шкале. Кадры показаны как варианты. Допустимый возраст 30 мс.',
        '三个示例共用一个时钟。两次采集为不同情形。时龄上限为 30 毫秒。'))
endQ()

# 62. One correlated series with and without a systematic shift.
startQ(5)
for j,case in enumerate(['shared','offset']):
    left=62+j*261
    vals=[v for v in factsQ['dependence'] if v['case']==case and v['n']==60]
    ct(left+106,194,A('Shared noise','Общий шум','共享噪声')+('    X + 30 '+unitQ if j else ''),11.6,ink,'b')
    for f in [0,.5,.95]:
        line([(left+202*f,213),(left+202*f,383)],grey if f==.95 else dark,.65, [3,3] if f==.95 else [])
        ct(left+202*f,398,str(round(f*100))+'%',9.8,mut)
    for i,v in enumerate(vals):
        col=[M,Y,B][i]
        y=234+59*i
        text(left,y,[A('Independent','Независимо','假设独立'),'CI',A('Joint','Совместно','联合')][i],10.6,col)
        text(left+206,y,dec(v['empirical']*100)+'%',11,col,'s','r')
        box(left,y+9,202,10,panel)
        box(left,y+9,202*v['empirical'],10,col)
        dot(left+202*v['analytic'],y+14,ink,2.55)
noteQ(A('Fraction inside the nominal 95% region. Bars show draws, dots show exact probabilities.',
        'Доля внутри расчётной 95%-й области. Полосы показывают опыт, точки — точную вероятность.',
        '标称 95% 区域内的比例。条形为模拟结果，圆点为精确概率。'))
endQ()

# 63. Normalized innovation at each step. The initial mean changes, packets are fixed.
startQ(6)
for j,prior in enumerate([0,420]):
    d=next(v for v in factsQ['gates'] if v['gate']==3 and v['prior']==prior)
    left=71+263*j
    qtext(left+102,194,A('Initial error','Начальная ошибка','初始误差')+'   '+str(prior)+' '+unitQ,226,12,ink,'b')
    fac=lambda v:291-v*13
    box(left,fac(3),208,78,'#edf5ec')
    for z in (0,3,-3):
        line([(left,fac(z)),(left+208,fac(z))],grey if not z else B,.75,[] if not z else [3,3])
        text(left-6,fac(z)+3,str(z),9.8,mut,'s','r')
    for k,(z,keep,bad,_) in enumerate(d['nodes']):
        xp=left+11+k*23
        color=R if bad else V
        line([(xp,fac(0)),(xp,fac(z))],color,1.55)
        dot(xp,fac(z),color,3.3,not keep)
        ct(xp,386,'N'+str(k+1),9.7,mut)
    qtext(left+103,408,A('Final X error','Итог по X','最终 X 误差')+'   '+dec(d['after_mm'])+' '+unitQ,226,11,ink)
noteQ(A('Red, lengthened paths. Violet, clean paths. Filled points pass the ±3σ check.',
        'Красные пути удлинены, фиолетовые точны. Закрашенные точки прошли проверку ±3σ.',
        '红色为路径延长，紫色为正常路径。实心点通过 ±3σ 检验。'))
endQ()

# 64. Non-negative individual delays generate signed differences around a loop.
startQ(7)
record=next(row for row in factsQ['cycles'] if row['shift_mm']==300)
for j,(key,name) in enumerate([('delays_mm',A('Path increase','Удлинение пути','路径增量')),
                              ('errors_mm',A('Error in differences','Ошибка разностей','距离差误差'))]):
    left=79+260*j
    title=name+' ('+unitQ+')'
    qtext(left+100,194,title,239,12,ink,'b')
    labels=range(-400 if j else 0,401,200)
    fac=lambda z:(290-z*.177 if j else 367-z*.34)
    for z in labels:
        line([(left,fac(z)),(left+203,fac(z))],grey if z==0 else dark,.6)
        text(left-6,fac(z)+3,str(z),9.2,mut,'s','r')
    for k,z in enumerate(record[key]):
        x0=left+12+25.5*k
        color=V if z>=0 else R
        line([(x0,fac(0)),(x0,fac(z))],color,1.6)
        dot(x0,fac(z),color,3)
        ct(x0,388,str(k+1)+'→'+str((k+1)%8+1) if j else 'N'+str(k+1),8.9,mut)
ct(298,412,A('Apparent X shift','Мнимый сдвиг X','表观 X 偏移')+'   300 '+unitQ+'       ·       '+
   A('Loop sum','Сумма по контуру','环路和')+'   '+dec(record['closure_mm'])+' '+unitQ,11.7,M)
endQ()

# 65. Each observation occurs once. The observation times alone have changed.
startQ(8)
seriesQ=dataQ['budgets']['series']
for i,k in enumerate(['same_loss','reassign']):
    d=seriesQ[k]
    left=72+263*i
    xq,yq=chartQ(left,left+207,212,329,20,[0,5,10,15,20],[(v/199,dec(v/100,2)) for v in [0,50,100,150,199]],
                 A('Shared gap','Общий перерыв','同时中断') if i==0 else A('Redistributed','Разнесённые поправки','错开更新'))
    traceQ(xq,yq,[v[0] for v in d['median']],M)
    for col,channel in enumerate('AB'):
        y=371+col*19
        text(left-12,y+3,channel,10,mut,'s','r')
        line([(left,y),(left+207,y)],dark,.7)
        for index,sample in enumerate(d['schedule']):
            if sample[1+col]:
                line([(xq(index/199),y-4),(xq(index/199),y+4)],Y if col else B,1.3)
noteQ(A('Median tip error in mm over 2 s. Marks show the two capture schedules.',
        'Медиана ошибки кончика в мм за 2 с. Метки показывают моменты съёмки двух каналов.',
        '两秒内各时刻尖端误差的中位数，单位为毫米。短线标出两个通道的采集时刻。'))
endQ()

# 66. All requests remain in the denominator.
startQ(9)
for j,(name,i) in enumerate([('same_loss',0),('same_loss',1),('reassign',1),('blind',1)]):
    v=seriesQ[name]['stats'][i]
    y=211+49*j
    x0=218
    title=[A('Shared, no cutoff','Общий, без порога','同时中断，无阈值'),
           A('Shared, 80 ms','Общий, 80 мс','同时中断，80 毫秒'),
           A('Redistributed, 80 ms','Разнесены, 80 мс','错开，80 毫秒'),
           A('No poses, 80 ms','Нет поз, 80 мс','无位姿，80 毫秒')][j]
    qtext(44,y+4,title,168,11.5,ink,'s','l')
    box(x0,y-8,257,16,dark)
    box(x0,y-8,257*v['issued']/v['requested'],16,R)
    box(x0,y-8,257*v['tip20']/v['requested'],16,M)
    text(551,y+4,dec(100*v['tip20']/v['requested'])+'%',11.6,M,'s','r')
for x0,lab,col in [(52,A('Within 20 mm','В пределах 20 мм','20 毫米以内'),M),(233,A('Outside','За пределом','超差'),R),
                   (405,A('Withheld','Пропуск','未输出'),dark)]:
    box(x0,390,18,12,col)
    qtext(x0+25,400,lab,120,11.2,mut,'s','l')
noteQ(A('Successes per 12800 requested tip samples. Each missing tick costs 10 ms.',
        'Успехи на 12 800 запросов положения кончика. Один пропуск длится 10 мс.',
        '尖端位置请求共 12800 次。每次缺失为 10 毫秒。'))
endQ()

# 67. Optional branch. Positions are schematic, not three proposed installations.
startQ(10)
for i, title in enumerate([A('Room','Комната','房间'),A('Local','Блок','模块'),A('Hybrid','Оба пути','组合')]):
    x0=49+171*i
    ct(x0+78,195,title,12.6,ink,'b')
    w0=(x0+15,236)
    b0=(x0+15,354)
    h0=(x0+108,354)
    if i:
        line([(x0-9,181),(x0-9,399)],dark,.55)
        line([(b0[0]+5,b0[1]),(h0[0]-6,h0[1])],B,1.8)
        dot(*b0,Y,4)
        ct(b0[0],374,'B',11.4,Y,'b')
    if i!=1:
        line([(x0+4,236),(x0+150,236)],ink,1)
        ct(x0+80,224,wallQ,11.6,mut)
        line([h0,(x0+140,236)],ink,1.05)
        dot(x0+140,236,ink,3.3,True)
        line([w0,b0 if i else h0],M,1.5)
        box(w0[0]-3.7,w0[1]-3.7,7.4,7.4,M)
        text(w0[0]+(7 if i else -10),255,'W',11.3,M,'b')
        if i:dot(*b0,Y,4)
    else:
        qtext(x0+78,235,A('Same observations','Те же измерения','相同观测'),151,11.3,mut)
        pts=[]
        for x,y in [b0,h0]:
            pts.append((x+27,y-56))
            arr((x+2,y-6),(x+24,y-50),grey,1)
        line(pts,B,1.4,[3,3])
        for j,(x,y) in enumerate(pts):
            dot(x,y,Y if j==0 else ink,3.7,True)
    dot(*h0,ink,4.5)
    ct(h0[0],374,'H',11.4,ink,'b')
    ct(x0+78,400,['T(W,H)','T(B,H)','T(W,B) T(B,H)'][i],11.7,ink)
noteQ(A('W is the room frame, B the moving block and H the object. Top view, schematic.',
        'W — комната, B — блок на теле, H — предмет в руке. Схема, вид сверху.',
        'W 为房间参考系，B 为可穿戴模块，H 为手持物体。俯视示意图。'))
endQ()

# 68. Median per-trial maxima under the same correction timing.
startQ(11)
bridgeQ=dataQ['bridge']
labels=[A('Room + radio','Комната и радио','房间与无线电'),
        A('Direct pose','Прямая поза','直视位姿'),
        A('Pose via block','Поза через блок','经模块的位姿'),
        A('Position only','Только позиция','仅位置'),
        A('Attitude only','Только ориентация','仅姿态'),
        A('Attitude with slip','Поворот крепления','姿态含安装偏差')]
keys=['room','direct_pose','registered_pose','position_only','registered_axis','axis_slip']
qtext(46,195,A('Observation','Наблюдение','观测'),129,11.2,ink,'b','l')
for x,val,wid in [(273,wallQ+' ('+unitQ+')',165),(415,axisQ+' (°)',86),(507,scoreQ+' ('+unitQ+')',79)]:
    qtext(x,195,val,wid,11.4,ink,'b')
for j,key68 in enumerate(keys):
    d=bridgeQ[key68]['summary']
    y=222+j*32
    col=[V,M,B,B,B,R][j]
    qtext(46,y+3.8,labels[j],128,11.4,ink,'s','l')
    right=179+2.82*d['wall_mm']
    line([(179,y),(right,y)],col,1.5)
    dot(right,y,col,3.2)
    text(right+8,y+3.5,dec(d['wall_mm']),10.7,col)
    ct(415,y+3.5,dec(d['direction_deg'],3),11.6,col)
    ct(507,y+3.5,dec(d['tip_mm']),11.6,col)
line([(44,205),(552,205)],grey,.55)
line([(44,400),(552,400)],grey,.55)
noteQ(A('Medians of the maxima over two seconds. The final row includes a 0.5° mounting error.',
        'Медианы максимумов за две секунды. В последней строке перекос крепления 0,5°.',
        '两秒内误差峰值的中位数。最后一行包含 0.5° 的安装偏差。'))
endQ()

# 69. Compare the same block with a tight, loose and underestimated prior.
startQ(12)
for i,(m,top,lab) in enumerate([(4,75,wallQ+' ('+unitQ+')'),(5,.30,A('Gyro bias error','Ошибка смещения гироскопа','陀螺仪偏置误差')+' (°/'+secQ+')')]):
    x0=74+261*i
    xq,yq=chartQ(x0,x0+204,212,355,top,[0,25,50,75] if i==0 else [0,.1,.2,.3],
                [(j/199,dec(j/100,2)) for j in [0,50,100,150,199]],lab)
    for k,col,dash in [('room',V,None),('coast',B,None),('loose',Y,[4,3]),('optimistic',R,None)]:
        traceQ(xq,yq,[row[m] for row in bridgeQ[k]['series']],col,dash)
for x0,col,lab in [(47,V,A('Room','Комната','房间')),(158,B,A('Tight prior','Точная привязка','强先验')),
                   (282,Y,A('Loose prior','Слабая привязка','弱先验')),(412,R,A('Overconfident','Завышена точность','过度自信'))]:
    legendQ(x0,401,128 if x0!=412 else 139,lab,col,[4,3] if col==Y else None)
noteQ(timingQ+'    ·    '+A('Pointwise medians across 64 trials','Медианы 64 прогонов в каждый момент','64 次试验各时刻的中位数'))
endQ()

# 70. Same positions, opposite order. Keep equal X and Z scales and score all three axes.
startQ(13)
orderQ=dataQ['order']['path']
pairsQ=orderQ['rows']
for flip in (0,1):
    center=165+266*flip
    project=lambda row,j:(center+.45*(row[j]-20),292-.45*(row[j+2]-20))
    qtext(center,192,A('Recorded','По записи','正序') if not flip else A('Reversed','В обратном порядке','倒序'),232,12,ink,'b')
    for v in [-100,0,100]:
        line([project([v,0,-155],0),project([v,0,200],0)],dark,.55)
        line([project([-165,0,v],0),project([205,0,v],0)],dark,.55)
    line([project(r,8) for r in pairsQ],M,1.15)
    line([project(r,1) for r in pairsQ],V,.92,[1.7,2.1])
    p=project(pairsQ[103 if flip else 1560],1)
    q=project(pairsQ[1560],8)
    line([p,q],R,1.8)
    dot(*p,V,3.7)
    dot(*q,M,4.6,True)
    qtext(center,395,'P90   '+dec(orderQ['scores'][flip*3+1][1],2)+' '+unitQ,228,12.1,M if not flip else R,'b')
noteQ(A('At 20.102 s. UWB violet, reference blue. XZ grid 100 mm. P90 uses the full XYZ trace.',
        'В 20,102 с. UWB фиолетовым, эталон синим. Сетка XZ через 100 мм. P90 по всей записи XYZ.',
        '时刻 20.102 秒。紫色为 UWB，蓝色为参考。XZ 网格间距 100 毫米，按完整的 XYZ 轨迹计算 P90。'))
endQ()

# 71. Counts after fixed-peak erasures, without treating overlaps as independent trials.
startQ(14)
gapQ=dataQ['order']['phase']['gaps']
for j,v in enumerate([.10,.35,.65]):
    left=48+j*171
    group=[r for r in gapQ if r[1:3]==[v,4]]
    qtext(left+78,193,dec(v,2)+' '+A('m/s','м/с','米/秒'),140,12,ink,'b')
    for b,row in enumerate(group):
        y=213+22*b
        text(left+14,y+4.5,str(row[0]),10,mut,'s','r')
        pos=left+21
        for n,col in [(row[6]-row[7],B),(row[5],Y),(row[4]+row[7],R)]:
            dx=104*n/row[3]
            if n:box(pos,y-4,dx,10,col)
            pos+=dx
        text(left+159,y+4.5,str(row[6]),10,ink,'s','r')
for x0,lab,clr in [(68,A('One, agrees','Один, совпал','唯一且一致'),B),(236,A('Several','Несколько','多解'),Y),(393,A('Wrong or none','Ошибка или нет ответа','错误或无解'),R)]:
    box(x0,375,12,9,clr)
    qtext(x0+19,384,lab,137,11.1,clr,'s','l')
noteQ(A('Left, missing packets. Right, windows with one answer. Each bar spans all trials. Allowance 4 mm.',
        'Слева число пропусков, справа число однозначных окон. Длина полосы равна 100%. Запас 4 мм.',
        '左侧为丢包数，右侧为唯一解窗口数。每条代表全部窗口，余量 4 毫米。'))
endQ()

# 72. The first return and the later tail use identical vertical scales.
startQ(15)
testQ=dataQ['reentry']['cases']
for i,key in enumerate(['original','slow']):
    left=69+263*i
    caseQ=testQ[key]['modes']
    xq,yq=chartQ(left,left+206,218,354,32,[0,8,16,24,32],
        [((j+50)/450,str(j)) for j in [0,100,200,300,400]],
        A('Original','Исходная скорость','原始速度') if not i else A('Slower motion','Медленное движение','较慢运动'))
    line([(xq(50/450),218),(xq(50/450),354)],grey,.7,[2,3])
    for dt,age,origin,tip,future,wrong,sent in caseQ['biased']['profiles']['fresh80']:
        x0=xq((dt+50)/450)
        if wrong:box(x0-1.65,yq(wrong),3.3,yq(0)-yq(wrong),R)
    traceQ(xq,yq,[r[5] for r in caseQ['gate']['profiles']['fresh80']],B)
legendQ(53,398,223,A('Biased ranges','Дальности со смещением','有偏测距'),R)
legendQ(300,398,249,A('With range check','С проверкой дальностей','加入测距检验'),B)
noteQ(A('Wrong emissions per 32 draws. Optical age at most 80 ms. Time from reopening (ms).',
        'Ошибки на 32 прогона. Возраст оптики до 80 мс. Время от открытия (мс).',
        '每 32 次试验中的错误输出数。光学时龄不超过 80 毫秒。横轴为解除遮挡后的时间（毫秒）。'))
endQ()

# 73. Each change has the same pair of held-out test segments.
startQ(16)
radioQ=dataQ['radio_checks']
linksQ=radioQ['links']
for j,(labelQ,colorQ) in enumerate([(A('False positive rate','Ложные срабатывания','误报率'),R),
                                      (A('Recall','Полнота','召回率'),B)]):
    left=126+228*j
    qtext(left+87,188,labelQ,194,12,ink,'b')
    for m in range(5):
        x0=left+43.5*m
        ct(x0,204,str(25*m)+'%',9.3,mut)
        line([(x0,210),(x0,382)],dark,.6)
    for i,(pair,row) in enumerate(zip(linksQ['pairs'],linksQ['sets'][0])):
        y=215+i*14.6
        if not j:qtext(45,y+3,' → '.join(pair),62,10.3,mut if i!=8 else ink,'b' if i==8 else 's','l')
        a,b=[left+174*r[5+j]/r[3+j] for r in row]
        line([(a,y),(b,y)],grey,.85)
        dot(a,y,V,3.25,True)
        dot(b,y,colorQ,2.1)
dot(65,398,V,3.4,True)
qtext(76,401,A('Original threshold','Исходный порог','原阈值'),188,10.6,V,'s','l')
dot(299,398,R,2.5)
dot(309,398,B,2.5)
qtext(321,401,A('Local P99','Местный P99','本地 P99'),207,10.6,ink,'s','l')
noteQ(A('Trees trained on the first link, tested on the second. Only the threshold changes.',
        'Ансамбль обучен на первой линии, проверен на второй. Меняется только порог.',
        '树模型在第一条链路训练，在第二条链路测试。只改变阈值。'))
endQ()

# 74. Preserve the gaps and show both folds on the same clock.
from itertools import groupby
startQ(17)
colorsQ=[M,Y,B]
for i,session in enumerate(radioQ['sessions']):
    bins=session['bins']
    y=188+i*98
    qtext(46,y,A('Train','Уч.','训练')+' '+str(i+1)+'  →  '+A('test','тест','测试')+' '+str(2-i),91,11,ink,'b','l')
    for m in [0,100,200,300,400,490]:
        ct(150+331*m/491,y,str(m),9.5,mut)
    for j,titleQ in enumerate([A('Labels','Метки','标签'),A('Time only','Часы','仅时间'),A('Signal','Сигнал','信号')]):
        cy=y+15+j*21
        qtext(46,cy+5,titleQ,95,10.7,ink,'s','l')
        offset=0
        correct=totalQ=0
        for code,block in groupby(bins,key=lambda b:b[j]):
            chunk=list(block)
            if code>=0:
                box(150+331*offset/491,cy-4,331*len(chunk)/491,11,colorsQ[code])
                correct+=sum(b[0]==code for b in chunk)
                totalQ+=len(chunk)
            offset+=len(chunk)
        qtext(550,cy+5,str(correct)+'/'+str(totalQ) if j else str(totalQ),61,10.6,mut,'s','r')
for j,word in enumerate([A('Empty','Пусто','空房'),A('Present','Стоит','有人'),A('Moving','Движение','运动')]):
    x0=81+j*163
    box(x0,381,12,9,colorsQ[j])
    qtext(x0+19,390,word,118,11,colorsQ[j],'s','l')
noteQ(A('Elapsed time in seconds. Blank intervals are unscored. Counts on the right show correct labels.',
        'Время в секундах. Пробелы вне зачёта. Справа число верных ответов.',
        '横轴为经过时间（秒）。空白区间不计分。右侧为正确标签数。'))
endQ()

# A common metre frame for the walking and empty recordings.
from math import log1p, hypot
from collections import Counter
def floorQ(left,top,scale):
    coord=lambda r:(left+(r[0]+3.6)*scale,top+(7.95-r[1])*scale)
    for v in range(-3,6):
        line([coord([v,-.6]),coord([v,7.9])],dark,.55)
    for v in range(0,8):
        line([coord([-3.55,v]),coord([5.5,v])],dark,.55)
    for pt in radioQ['prism']['receivers']:
        x0,y0=coord(pt)
        box(x0-2.1,y0-2.1,4.2,4.2,ink)
    return coord


# 75. Preserve the tail and put the worst case next to its CDF.
startQ(18)
walkQ=radioQ['prism']
itemsQ=walkQ['rows']
mapQ=floorQ(48,209,21.3)
qtext(146,193,A('Group 264','Группа 264','第 264 组'),209,12,ink,'b')
c.saveState()
c.setStrokeAlpha(.62)
line([mapQ(r[2:4]) for r in itemsQ],M,.65)
c.restoreState()
rowQ=itemsQ[walkQ['worst']]
assert walkQ['worst']==264
pa,pb=mapQ(rowQ[2:4]),mapQ(rowQ[6:8])
line([pa,pb],R,1.5,[3,2])
dot(*pa,M,4.5,True)
dot(*pb,V,3.85)
box((pa[0]+pb[0])/2-23,pa[1]-22,46,15,bg)
ct((pa[0]+pb[0])/2,pa[1]-11,dec(walkQ['scores'][0][0][2],2)+' '+A('m','м','米'),11.2,R)
xq,yq=chartQ(312,539,214,361,1,[0,.25,.5,.75,1],
            [(j/6,str(j)) for j in [0,1,2,3,4,5,6]],
            A('Share within distance (m)','Доля в пределах ошибки (м)','误差不超过给定距离（米）的比例'))
for j,col in [(2,M),(4,Y)]:
    errs=sorted(hypot(r[j]-r[6],r[j+1]-r[7]) for r in itemsQ)
    xy=[(xq(0),yq(0))]
    for k,e in enumerate(errs):
        xy.extend([(xq(e/6),yq(k/len(errs))),(xq(e/6),yq((k+1)/len(errs)))])
    line(xy,col,1.3)
    dot(xq(walkQ['scores'][0][int(j==4)][1]/6),yq(.95),col,2.65)
legendQ(306,400,117,A('Mean','Средняя','平均'),M)
legendQ(429,400,120,A('Last','Последняя','末次'),Y)
noteQ(A('One metre grid. Squares mark arrays. The purple point is the fit. Both curves use 556 groups.',
        'Сетка 1 м. Квадраты обозначают решётки. Фиолетовая точка даёт оценку. Обе кривые по 556 группам.',
        '网格间距 1 米，方块为阵列，紫色点为估计位置。两条曲线均包含 556 组。'))
endQ()

# 76. No-coordinate control and the cost of waiting. All seconds remain in the denominator.
startQ(19)
quietQ=radioQ['quiet']
mapQ=floorQ(45,207,21.6)
histQ=Counter(map(tuple,quietQ['falseXY']))
largest=max(histQ.values())
qtext(144,192,A('Forced XY','Все оценки XY','强制输出 XY'),196,12,ink,'b')
for p,count in sorted(histQ.items(),key=lambda item:item[1]):
    x0,y0=mapQ(p)
    c.saveState()
    c.setFillAlpha(.2+.8*log1p(count)/log1p(largest))
    dot(x0,y0,V,1.4)
    c.restoreState()
qtext(409,192,A('Flagged seconds','Секунды со срабатыванием','触发秒数'),257,12,ink,'b')
for j,(lab,col) in enumerate([(A('Empty','Пусто','空房'),R),(A('Still','Стоит','站立'),Y),
                             (A('Walk','Ходьба','步行'),B),(A('Robot','Робот','机器人'),M)]):
    cy=226+j*44
    qtext(270,cy+3,lab,58,10.6,col,'s','l')
    for k in range(2):
        n,elig,hit,episodes=quietQ['scores'][0]['counts'][k][j]
        y=cy-9+15*k
        box(330,y-1,144,6,panel if k==0 else dark)
        box(330,y-1,144*hit/n,6,col if not k else ink)
        text(550,y+5,str(hit)+'/'+str(n),10.15,col if not k else ink,'s','r')
qtext(271,396,A('Colour, one second. Black, two in a row.',
                  'Цветом одна секунда, чёрным две подряд.',
                  '彩色为一秒，黑色为连续两秒。'),280,10.6,mut,'s','l')
noteQ(A('Grid at 1 m. Darker dots repeat more often. The bars use packet decorrelation.',
        'Сетка 1 м. Чем темнее точка, тем чаще она встречается. Справа тест декорреляции.',
        '网格间距 1 米。深色点出现更频繁。右侧用数据包去相关判定。'))
endQ()

exec(File('docs/plates_room.py').read_text())
