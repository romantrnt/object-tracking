"""Vector figures 77–92. Same verified tables and translation order as the interactive edition."""
import room_trials as trial_export
tablesT = {k:trial_export.rows(dataQ['room_trials'],k) for k in dataQ['room_trials']['tables']}
def takeT(table,**keys):
    return [r for r in tablesT[table] if all(r[k]==v for k,v in keys.items())]
def pickT(table,**keys):
    selected=takeT(table,**keys)
    assert len(selected)==1,(table,keys,len(selected))
    return selected[0]
def headingT(title,y=190):
    qtext(298,y,title,501,12.6,ink,'b')
def pairT(x,y,label,width=190,color=ink):
    qtext(x,y,label,width,11.0,color,'s','l')
def barT(x,y,w,fraction,color,d=7):
    assert 0<=fraction<=1.0001
    box(x,y,w,d,dark)
    if fraction>0:box(x,y,w*fraction,d,color)
def scaleT(x1,x2,y1,y2,limit,steps):
    for i in range(steps+1):
        x=x1+(x2-x1)*i/steps
        line([(x,y1),(x,y2)],dark if i else grey,.6)
        ct(x,y2+15,dec(i*limit/steps,0 if limit%steps==0 else 1),10,mut)
def headingsT(names,widths):
    assert len(names)==len(widths) and abs(sum(widths)-508)<.01
    tx=[44+sum(widths[:i]) for i in range(len(widths))]
    def display(y,row,head=False,cl=None):
        for j,(x,w,content) in enumerate(zip(tx,widths,row,strict=True)):
            col=cl[j] if cl else mut if head else ink
            qtext(x+w-4 if j else x+3,y,str(content),w-8,10.9 if head else 11.5,col,'b' if head else 's','r' if j else 'l')
    display(220,names,True)
    line([(44,231),(552,231)],grey,.65)
    return display
def segmentsT(x,y,w,row,colors,n):
    assert sum(row)==n
    for z,col in zip(row,colors):
        if z:box(x,y,w*z/n,10,col)
        x+=w*z/n
currentT=A('Current','Текущая','当前')
holdT=A('Withheld','Пропуск','未提供')
badT=A('Wrong','Ошибки','超限')
goodT=A('Correct','Верно','合格')
usedT=A('Issued','Выдано','已输出')
testT=A('Test','Проверка','检验')
fitT=A('Fit','Опоры','拟合')
layoutT=A('Layout','Схема','布局')
baseT=A('Original','Исходный','原始')
timingT=A('Measured','По времени','实测')
markT=A('Wall','Стена','墙面')
tipT=A('Tip','Кончик','尖端')
mmT=A('mm','мм','毫米')
msT=A('ms','мс','毫秒')
def unitT(v,d=2):
    return dec(v,d)+' '+mmT

# 77. No line is drawn through a gap. The lower samples are diagnostic only.
startQ(20)
headingT(A('A closed visit and a fresh stroke','Возврат и новый штрих','一次离开，一段新笔画'))
xT=lambda t:119+415*(t-3750)/370
for j,(device,col) in enumerate([('OT-17',M),('OT-42',V)]):
    y=239+56*j
    pairT(46,y+4,device,65,col)
    entries=takeT('step',plan='visits-first',device_id=device)
    assert len(entries)==38
    for r in entries:
        x=xT(r['time_ms'])
        if r['event']=='current':box(x-4,y-8,8,16,col)
        elif r['visit']:box(x-4,y-2,8,4,grey)
        else:line([(x-3,y-4),(x+3,y+4)],R,1.35)
for t in [3750,3820,3870,3930,4000,4060,4120]:
    x=xT(t);ct(x,325,dec(t/1000),10.2,mut)
    line([(x,307),(x,312)],grey,.7)
for t,col in [(3870,R),(4000,B)]:
    x=xT(t);line([(x,216),(x,305)],col,.9,[3,3])
    ct(x,211,A('Exit','Выход','离开') if t==3870 else A('Start','Штрих','起笔'),10.8,col)
pairT(47,325,A('Time, s','Время, с','时间，秒'),64,mut)
for j,(t,col) in enumerate([(3990,R),(4000,B)]):
    r=pickT('step',plan='visits-first',device_id='OT-42',time_ms=t)
    x=47+254*j
    text(x,363,'OT-42 / '+str(r['packet_visit'])+'     '+dec(t/1000)+' '+secQ,11,V)
    pairT(x,386,(holdT if j==0 else currentT)+'     '+tipT+'  '+unitT(r['tip_mm']),230,col)
noteQ(A('Crosses mark absence. Thin marks withhold coordinates. The errors use hidden truth.',
        'Крест — прибор вышел. Тонкая черта — нет выдачи. Ошибки рассчитаны по эталону.',
        '叉号表示离场，细线表示暂不输出坐标。误差由隐藏真值计算。'))
endQ()

# 78. Preserve both the count and empty slots of the solo baseline.
startQ(21)
headingT(A('A fixed number of optical observations','Одно число оптических измерений','光学观测次数不变'))
for x,name,col in [(195,currentT,B),(331,A('Preview','Прогноз','预览'),Y),(459,holdT,mut)]:
    box(x,211,11,7,col);pairT(x+17,218,name,85,col)
for j,(policy,title) in enumerate([('reserved',A('Alternate','По очереди','交替')),('phase',A('Shifted','Со сдвигом','错开')),('common',A('Shared','Общая','共享'))]):
    for k,r in enumerate(takeT('channels',plan='clear-'+policy)):
        y=244+55*j+20*k
        if k==0:pairT(44,y+11,title,80)
        pairT(128,y+4,r['device_id'],59,M if k==0 else V)
        z=[r[s] for s in ['current','predicted','unavailable']]
        segmentsT(194,y-5,245,z,[B,Y,grey],800)
        qtext(549,y+4,'  /  '.join(map(str,z)),105,10.3,ink,'s','r')
noteQ(A('Per device, 200 camera observations, 200 sweeps, 400 ranges and 800 requests.',
        'На прибор приходятся 200 кадров, 200 развёрток, 400 дальностей и 800 запросов.',
        '每台设备有 200 次相机观测、200 次扫描、400 次测距和 800 次请求。'))
endQ()

# 79. Input counts, delivered outputs and downstream errors have different denominators.
startQ(22)
headingT(A('After the two paths cross','После пересечения траекторий','两条轨迹交叉后'))
showT=headingsT([A('Assignment','Привязка','分配'),A('Misrouted','Чужие','错配'),A('Erased','Стерто','丢失'),currentT,badT+' 17',badT+' 42'],[113,86,72,83,77,77])
for j,(policy,name) in enumerate([('coded',A('Decoded','Код','解码')),('order',A('Order by X','Сортировка X','按 X 排序')),('erased',A('Erasure','Нет кода','编码丢失')),('swap',A('Swap','Подмена','对调'))]):
    a,b=takeT('channels',plan='identity-'+policy)
    assert a['current']==b['current'] and a['wrong_input']==b['wrong_input']
    y=255+j*36
    showT(y,[name,a['wrong_input'],a['ambiguous'],a['current'],a['wrong'],b['wrong']],cl=[ink,R,Y,M,R,R])
    line([(44,y+10),(552,y+10)],dark,.5)
noteQ(A('Per tool, 400 inputs and 800 requests. The last two columns count failed current outputs.',
        'На прибор 400 входов и 800 запросов. Справа число ошибочных текущих ответов.',
        '每台设备 400 个输入、800 次请求。最后两列分别为各设备超限的当前输出数。'))
endQ()

# 80. Query at the actual presentation clock. Queue results come from a separate service trace.
startQ(23)
headingT(A('One trajectory, two display horizons','Одна траектория, два срока показа','一条轨迹，两个显示时距'))
showT=headingsT([A('Display','Показ','显示'),A('Advance','Прогноз','前推'),A('Requests','Запросы','请求'),usedT,badT,holdT],[89,84,92,82,79,82])
for j,r in enumerate(takeT('display',plan='mixed-select')):
    y=252+j*30
    showT(y,[str(r['display_ms'])+' '+msT,str(r['forecast_ms'])+' '+msT,r['present'],r['used'],r['wrong'],r['present']-r['used']],cl=[ink,M,ink,B,R,mut])
    if j==1:line([(44,y+10),(552,y+10)],dark,.6)
noteQ(A('Each incorrect output counts once even if the centre, tip and beam all fail.',
        'Ответ с тремя нарушениями учитывается как одна ошибка.',
        '中心、尖端和射线同时超限时只计一次错误。'))
endQ()

# 81. Device veto and room veto against delayed acquisition.
startQ(24)
headingT(A('64 paired trials with exact room coordinates','64 парных опыта с точной привязкой','房间坐标准确的 64 次配对试验'))
showT=headingsT([A('Rule','Правило','规则'),usedT,badT,A('Good lost','Потеряно верных','损失正确数'),A('Both correct','Два верных','同时正确')],[133,78,78,115,104])
for j,(rule,name) in enumerate([('fresh',currentT),('device-0',A('Device veto','Сигнал прибора','单机警报')),('room-0',A('Room veto','Общий сигнал','全室警报')),('acquire-20','+20 '+msT),('sd-7','7 '+mmT)]):
    r=pickT('hold',profile='both',layout='ideal',rule=rule)
    y=253+j*31;showT(y,[name,r['issued'],r['wrong'],r['lost_good'],r['jointly_correct']],cl=[ink,M,R,Y,B])
    if j==2:line([(44,y+11),(552,y+11)],dark,.6)
noteQ(A('102272 requests across both tools. The last column counts 51136 shared ticks once each.',
        '102 272 запроса на два прибора. Справа успех на общих тактах из 51 136.',
        '两台共 102,272 次请求。最后一列以 51,136 个共同时刻为分母。'))
endQ()

# 82. Do not let two nearly equal residuals conceal a forty-millimetre target miss.
startQ(25)
headingT(A('RMS displacement, mm','Среднеквадратичное смещение, мм','均方根位移，毫米'))
scaleT(192,496,221,375,45,5)
for j,r in enumerate(tablesT['target']):
    name=A('Compact','В углу','集中') if j==0 else A('Spread','По комнате','分散')
    for k,(key,label,col) in enumerate([('fit',fitT,Y),('check',testT,M)]):
        y=242+j*85+k*31
        if not k:pairT(45,y+19,name,77)
        pairT(124,y+4,label,65,col)
        box(192,y-5,304*r[key]/45,10,col)
        text(548,y+4,dec(r[key]),11,col,'s','r')
line([(192+304*20/45,219),(192+304*20/45,375)],R,1,[3,3])
noteQ(A('Red rule at 20 mm. Four controls set the origin. Twenty-seven other points test it.',
        'Красная линия — 20 мм. Привязку по четырём опорам проверяют на 27 других точках.',
        '红线为 20 毫米。用四个控制点配准，用另外 27 个点检验。'))
endQ()

# 83. Geometric prediction and instantaneous residual are different ranking criteria.
startQ(26)
headingT(A('RMS error on sixteen independent seats, mm','СКО на шестнадцати проверочных гнёздах, мм','十六个独立检验点的均方根误差，毫米'))
for j,(sysT,col) in enumerate([('HoloLens',M),('RealSense',V)]):
    x=200+182*j
    ct(x+77,216,sysT,11.4,col,'b')
    for k,(policy,name) in enumerate([('geometry',A('Geometry','Геометрия','几何')),('smallest_fit_now',A('Smallest residual','Мин. невязка','最小残差')),('trained_targets',A('Learn on targets','По проверке','按检验点学习')),('largest_predicted',A('Worst geometry','Худшая геометрия','最差几何'))]):
        y=244+42*k
        r=pickT('bench',system=sysT,policy=policy)
        if not j:pairT(45,y+4,name,146)
        barT(x,y-4,121,r['test']/15,col,9)
        text(x+164,y+4,dec(r['test']),11,ink,'s','r')
noteQ(A('One scale, 0 to 15 mm. Each row uses the same sixty files per instrument.',
        'Одна шкала от 0 до 15 мм. В строках одни и те же 60 файлов каждой системы.',
        '同一刻度为 0 至 15 毫米。各行均使用每套系统相同的 60 份文件。'))
endQ()

# 84. Table values retain even a feasible count of one.
startQ(27)
headingT(A('Usable sets out of 4845','Доступные наборы из 4 845','4,845 组中的可用数量'))
for j,t in enumerate([0,5,10,15,30,45]):
    x=174+j*63
    ct(x,219,str(t)+'°',11,ink,'b')
    for k,d in enumerate([0,.10,.25,.50]):
        y=250+38*k
        if not j:pairT(45,y+4,'+ '+unitT(d),89)
        n=pickT('access',extra_mm=d,max_tilt=t)['certified']
        # Blend with paper explicitly. ReportLab's HexColor would reset setFillAlpha.
        opacity=.035+.34*log10(max(1,n))/log10(1820)
        shade='#'+''.join(f'{round(255+(int(M[q:q+2],16)-255)*opacity):02x}' for q in (1,3,5))
        box(x-29,y-16,58,30,shade)
        ct(x,y+4,str(n),11.2,ink)
pairT(45,219,A('Extra radius','Запас','额外半径'),92,mut)
noteQ(A('Each column requires every tilt up to that angle, at every azimuth.',
        'В каждом столбце проверены все наклоны до указанного угла при любом азимуте.',
        '每列要求任意方位角下，从零到指定倾角均无碰撞。'))
endQ()
# 85. Same devices and trajectories. Change the label, decoder and neighbouring image.
startQ(28)
headingT(A('Correct reads in a shared image, out of 200','Прочитано в общем кадре из 200 экспозиций','共同画面中的正确解码数，共 200 次曝光'))
showT=headingsT([A('Trajectory','Траектория','轨迹'),A('Code','Код','编码'),'4 × 4','36h11 · OpenCV','36h11 · AprilTag'],[105,64,78,128,133])
for j,device in enumerate(['OT-17','OT-42']):
    for k,code in enumerate([17,42]):
        r=takeT('codes',device_id=device,code=code)
        assert [q['method'] for q in r]==['cv-subpix','april-contrast','cv-subpix']
        y=257+76*j+31*k
        showT(y,[device,code,*[r[t]['joint'] for t in [0,2,1]]],cl=[M if not j else V,ink,ink,ink,ink])
        if not j and k:line([(44,y+20),(552,y+20)],dark,.7)
noteQ(A('OpenCV reads both families. The other reader uses 36h11 with local contrast correction.',
        'OpenCV читает обе серии. Для второго декодера 36h11 усилен локальный контраст.',
        'OpenCV 解码两类图案。另一种解码器对 36h11 做局部对比度校正。'))
endQ()

# 86. A missing code and a bad ray both cost a usable sample.
startQ(29)
headingT(A('36h11   ·   All three limits on the same sample','36h11   ·   Три допуска одновременно','36h11   ·   同一时刻三项均合格'))
for j,(label,col) in enumerate([('AprilTag',M),(A('Edges','Края','边缘'),Y),(A('Full pattern','Вся метка','完整图案'),B)]):
    legendQ(130+136*j,218,131,label,col)
for j,rid in enumerate(['MF-001','MF-005','MF-006']):
    a=takeT('shutter',run=rid)
    y=248+j*54
    pairT(45,y+4,str(900*a[0]['scale'])+' px',82)
    pairT(45,y+20,str(a[0]['shutter_ms'])+' '+msT,82,mut)
    for k,(r,col) in enumerate(zip(a,[M,Y,B])):
        z=y+k*13
        barT(130,z-5,353,r['joint']/400,col,7)
        text(546,z+2,str(r['joint']),10.2,col,'s','r')
noteQ(A('Focal length in pixels and exposure time. All bars end at 400 requests.',
        'Фокусное расстояние в пикселях и выдержка. Полная шкала — 400 запросов.',
        '左侧为像素焦距与曝光时间。满刻度为 400 次请求。'))
endQ()

# 87. Reduced errors may coexist with lower throughput.
startQ(30)
headingT(A('Defocus   ·   Measured camera service times','Расфокусировка   ·   Измеренные времена обработки','离焦   ·   实测相机处理时间'))
for j,(name,col) in enumerate([(goodT,B),(badT,R),(holdT,mut)]):
    legendQ(148+121*j,217,119,name,col)
for j,(mask,method) in enumerate([('clear','photo'),('clear','iso'),('mixed','photo'),('mixed','iso')]):
    r=pickT('lens',run='XE-003',case='soft',cost='parallel',mask=mask,method=method,rule='current')
    y=251+j*39
    name=A('Open','Видно','可见') if mask=='clear' else A('Gaps','Паузы','遮挡')
    name+='  /  '+(baseT if method=='photo' else A('Fitted','Ширина','拟合'))
    pairT(44,y+4,name,108)
    nums=[r[k] for k in ['good','wrong','withheld']]
    segmentsT(158,y-5,244,nums,[B,R,grey],r['present'])
    qtext(551,y+4,'  /  '.join(map(str,nums)),142,10.3,ink,'s','r')
noteQ(A('Each line covers 51136 device requests. The fitted reader estimates one blur width.',
        'В строке 51 136 запросов. Второй алгоритм оценивает одну ширину размытия.',
        '每行共 51,136 次设备请求。拟合算法估计一个模糊宽度。'))
endQ()

# 88. Match detections before scoring. Intervals are for medians of paired frame differences.
startQ(31)
headingT(A('Mean absolute side error   ·   P95, mm','Средняя абсолютная ошибка стороны   ·   P95, мм','边长平均绝对误差   ·   P95，毫米'))
for k,(seq,label) in enumerate([('imu4','IMU 4'),('cam3','Cam 3')]):
    r=pickT('grid',sequence=seq,method='iso')
    x=45+k*258
    qtext(x+119,219,label+'   ·   '+str(r['same']),236,12,ink,'b')
    for j,(s,col,v) in enumerate([(baseT,mut,r['side_mae_mm_old95']),(A('Fitted','Подбор','拟合'),M,r['side_mae_mm_new95'])]):
        y=255+33*j;pairT(x,y+4,s,59,col)
        barT(x+63,y-5,125,v/1.6,col,10)
        text(x+238,y+4,dec(v,3),11,col,'s','r')
    z=pickT('blocks',sequence=seq,block=30)
    qtext(x+119,325,A('Paired median','Парная медиана','配对中位差')+'    '+dec(z['median_mm'],3)+' '+unitQ,233,11,mut)
    xp=lambda v:x+7+224*(v+.16)/.20
    line([(xp(-.16),357),(xp(.04),357)],grey,.7)
    line([(xp(0),340),(xp(0),372)],R,1)
    line([(xp(z['p025']),357),(xp(z['p975']),357)],M,2.3)
    dot(xp(z['median_mm']),357,M,3.4)
    for v in [-.16,-.08,0,.04]:ct(xp(v),388,dec(v),9.6,mut)
noteQ(A('Below, change in mm. Resample 30-frame blocks. The red tick marks no change.',
        'Внизу изменение в мм. Повторные выборки по 30 кадров. Красная отметка — ноль.',
        '下图为毫米变化量。以 30 帧为块重采样。红线表示无变化。'))
endQ()

# 89. Original rate samples. Position is integrated from a known stationary initial state.
startQ(32)
headingT(A('P95 peak drift, mm','Пиковый дрейф, P95 в мм','峰值漂移 P95，毫米'))
namesT=[A('First 10 s','Первые 10 с','最初 10 秒'),A('Mean','Среднее','均值'),A('Temperature','Температура','温度'),A('Recent 10 s','Свежие 10 с','最近 10 秒')]
for j,(label,col) in enumerate(zip(namesT,[V,Y,M,B])):legendQ(68+j*121,217,113,label,col)
sx=lambda t:93+(t-.25)*435/1.75
sy=lambda z:372-134*(log10(z)+1)/3.3
for q in [.1,1,10,20,100]:
    y=sy(q);line([(89,y),(532,y)],R if q==20 else dark,.65,[3,4] if q==20 else None)
    text(80,y+3,dec(q,int(q<1)),10,mut,'s','r')
for j,method in enumerate(['frozen','mean','thermal','local']):
    col=[V,Y,M,B][j];values=takeT('drift',method=method)
    pts=[(sx(r['end_s']),sy(r['peak_mm_p95'])) for r in values]
    line(pts,col,1.6)
    for x,y in pts:dot(x,y,col,2.6)
for t in [.25,.5,1,2]:ct(sx(t),393,dec(t,2 if t==.25 else int(t==.5))+' '+secQ,10,mut)
noteQ(A('Log vertical scale. The dashed line is 20 mm. All trials begin at rest.',
        'Логарифмическая шкала по вертикали. Пунктир — 20 мм. Старт из покоя.',
        '纵轴为对数刻度。虚线为 20 毫米。所有试验均从静止开始。'))
endQ()

# 90. A second nearly parallel direction may add very little information.
startQ(33)
headingT(A('Fraction within all limits, %','Выполнены все условия, %','三项均合格的比例，%'))
for j,col in enumerate([M,Y]):legendQ(169+151*j,217,130,dec([.2,1][j],1)+'°',col)
xx=lambda ang:83+448*ang/180
yy=lambda pct:371-131*pct
for t in range(0,101,25):
    line([(83,yy(t/100)),(531,yy(t/100))],dark,.65)
    text(74,yy(t/100)+3,str(t),10,mut,'s','r')
for sd,col in [(.2,M),(1,Y)]:
    pts=[(xx(r['angle_deg']),yy(r['good']/r['n'])) for r in takeT('angles',trial='two',fault='clean',sd_deg=sd)]
    line(pts,col,1.5)
    for x,y in pts:dot(x,y,col,2.1)
for t in range(0,181,30):ct(xx(t),391,str(t)+'°',10,mut)
noteQ(A('Angle between the two directions. Endpoints have no unique rotation. Invalid rays fail.',
        'Угол между направлениями. На концах вращение неоднозначно. Выход за стену — отказ.',
        '横轴为方向夹角。端点处旋转不唯一。射线未命中墙面即失败。'))
endQ()

# 91. Identical unordered observations remain identical after changing ID assignment.
startQ(34)
headingT(A('What one receiver measures','Что измеряет один приёмник','一个接收机的观测'))
for k,(key,unitName) in enumerate([(['d1_m','d2_m'],A('Path length, m','Длина пути, м','路径长度，米')),(['f1_Hz','f2_Hz'],A('Doppler, Hz','Доплер, Гц','多普勒，赫兹'))]):
    rows=takeT('echo',layout='spread')
    vals=[r[v] for v in key for r in rows]
    lo,hi=min(vals),max(vals)
    x=89+k*259
    qtext(x+94,222,unitName,194,11.3,ink)
    xx=lambda t:x+192*t/2.4
    yy=lambda a:370-126*(a-lo)/(hi-lo)
    for t in [lo,(lo+hi)/2,hi]:
        line([(x,yy(t)),(x+192,yy(t))],dark,.7)
        text(x-7,yy(t)+3,dec(t),9.8,mut,'s','r')
    for v,col in zip(key,[M,V]):line([(xx(r['time_s']),yy(r[v])) for r in rows],col,1.6,[5,3] if col==V else None)
    for t in [0,1.2,2.4]:ct(xx(t),392,dec(t,1)+' '+secQ,10,mut)
noteQ(A('Solid and dashed curves identify paths. Either path can belong to OT-17.',
        'Сплошная и пунктирная линии — два пути. Любой может принадлежать OT-17.',
        '实线和虚线表示两条路径。任一条都可能属于 OT-17。'))
endQ()

# 92. A joint holdout is harder than another repetition by the same people.
startQ(35)
headingT(A('Seven activities   ·   fraction correct, %','Семь действий   ·   верные ответы, %','七类活动   ·   正确率，%'))
legendQ(146,218,139,'MiniRocket',M)
legendQ(323,218,169,A('Trees','Деревья','树模型'),B)
for j,(name,kind,n) in enumerate([(A('Repetitions','Повторы','重复试验'),'repetition',741),(A('Unseen pair','Новые условия','新人员与场地'),'joint',741),(A('First 100','Первые 100','前 100 个包'),'joint',100)]):
    y=245+j*54
    pairT(45,y+9,name,119)
    for k,(model,col) in enumerate([('rocket',M),('tree',B)]):
        r=pickT('recognition',split=kind,packets=n,model=model)
        barT(167,y-6+16*k,325,r['micro'],col,10)
        text(549,y+3+16*k,dec(r['micro']*100),10.7,col,'s','r')
line([(167+325/7,230),(167+325/7,386)],R,.95,[3,3])
noteQ(A('Dashed line, one in seven. First two rows use 741 packets. The last also excludes both.',
        'Пунктир — один из семи. Вверху 741 пакет. В двух нижних строках новые люди и места.',
        '虚线为七分之一。前两行用 741 个包。后两行同时留出人员和场地。'))
endQ()
