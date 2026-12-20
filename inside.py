"""One source for the sensor lab and report plates 49–56."""
from html import escape
from pathlib import Path
import json

anchors="mass gyro gravity integrate chain replay display outcome".split()
chapters=[s.splitlines() for s in Path('docs/imu.txt').read_text().strip().split('\n\n')]
assert len(chapters)==len(anchors) and all(len(b)==6 and all(t.count('|')==2 for t in b) for b in chapters)
sources=['https://www.analog.com/en/resources/glossary/accelerometer.html',
         'https://www.analog.com/en/resources/analog-dialogue/articles/imems-angular-rate-sensing-gyroscope.html',
         'https://arxiv.org/abs/1711.02508','https://github.com/romantrnt/object-tracking/blob/main/src/studies.rs']
names=['Both optics|Оба ИК|双光路','IR','Lighthouse','IMU','IMU + UWB','Arrival time|По приходу|接收时刻','Bias|Смещение|偏差','3σ']
links='https://github.com/romantrnt/object-tracking/blob/main/docs/'
def slider(key,title,a,b,step,val):
 return f'<label><span>{title}</span><output id="{key}O"></output><input id="{key}" type="range" min="{a}" max="{b}" step="{step}" value="{val}"></label>'
def buttons(key,labels):
 return f'<div class="tabs choicesR" id="{key}">'+''.join('<button>'+t+'</button>' for t in labels)+'</div>'
def bar(k):
 return '<div class="miniClock"><button id="go'+k+'"></button><button id="reset'+k+'" aria-label="Reset">↺</button></div>'
def notes(i):
 a,b,d,e=chapters[i][2:]
 return f'<div class="learnR"><details><summary>{a}</summary><p>{b}</p></details><details><summary>{d}</summary><p>{e}</p></details></div>'
def plate(i,controls):
 t,p=chapters[i][:2]
 link=links+'chain.md' if i>3 else sources[i]
 label=['Analog Devices','Analog Devices','Solà · 2017','Rust','ESKF','ESKF','ESKF','ESKF'][i]
 return f"""<section class="research inside" id="{anchors[i]}"><div><h2>{t}</h2><p>{p}</p>{controls}
 <div class="books"><a data-page="{49+i}">PDF · {49+i}</a><a href="{link}">{label} ↗</a><a href="#imu">Index ↑|К главам ↑|目录 ↑</a></div></div>
 <div><canvas id="sensor{i}" role="img"></canvas><p class="reading" id="readS{i}"></p></div>{notes(i)}</section>"""
def inside():
 nav=['Acceleration|Ускорение|加速度','Turn|Поворот|转动','Gravity|Гравитация|重力','Distance|Перемещение|位移','Four streams|Четыре потока|四路输入','Replay|Пересчёт|重放','Wall|Стена|墙面','Results|Итог|结果']
 h='<section id="imu"><h2>Inside the IMU|Как устроена IMU|IMU 的内部结构</h2><p>Start with two mechanical sensors, then follow one movement all the way to the wall.|Начнём с двух механических датчиков и проследим путь одного движения до точки на стене.|从两个机械传感器开始，逐步追踪一次运动如何在墙上形成落点。</p><div class="books">'+''.join(f'<a href="#{k}">{t}</a>' for k,t in zip(anchors,nav))+'</div></section>'
 h+=plate(0,slider('pushS','Horizontal push|Ускорение корпуса|水平加速度',-5,5,.1,3)+buttons('pushKeys',['Brake|Тормозить|减速','Coast|По инерции|滑行','Push|Разогнать|加速']))
 h+=plate(1,slider('turnS','Turn rate|Скорость поворота|角速度',-180,180,5,90)+bar('Gy')+'<p class="hintR">Slow motion. The arrows show transverse force.|Замедлено. Стрелки показывают поперечную силу.|慢动作。箭头表示横向力。</p>')
 h+=plate(2,slider('pitchS','Actual tilt|Наклон корпуса|实际倾角',-90,90,1,30)+slider('errS','Tilt error|Ошибка наклона|倾角误差',-3,3,.1,1)+buttons('zeroS',['Correct tilt|Уточнить угол|校正倾角','+1°']))
 h+=plate(3,buttons('motionS',['Push|Толчок|推力','Rest|Покой|静止','Coast|По инерции|匀速'])+slider('speedS','Initial speed|Начальная скорость|初速度',0,1,.1,0)+slider('biasS','X bias|Смещение X|X 零偏',-.1,.1,.01,0)+slider('misS','Tilt error|Ошибка наклона|倾角误差',-3,3,.1,0)+slider('atS','Time|Время|时间',0,200,1,100)+bar('Ax')+'<p class="hintR">Solid lines show the estimate, dashed lines the reference. Time in seconds.|Сплошная линия показывает оценку, пунктир — эталон. Время в секундах.|实线表示估计，虚线表示真值。时间单位为秒。</p>')
 h+='<section class="story" id="chain"><h2>'+chapters[4][0]+'</h2><p>'+chapters[4][1]+'</p>'
 h+='<p class="hintR">During the gap choose what survives. The IMU is always active. The first three runs keep optics without radio. All other runs lose both optical paths. Select a row below to replay it.|Выберите, что уцелеет при перекрытии. IMU работает всегда. В первых трёх опытах остаётся оптика без радио. В остальных исчезают оба оптических канала. Строки итоговой таблицы тоже запускают опыт.|选择遮挡期间保留的信号。IMU 始终工作。前三组保留光学信号且无测距，其余组失去两路光学信号。点击下方表格行也能重放实验。</p>'
 h+=buttons('modesS',names)+'<p id="modelS"></p><div class="pairS"><div><canvas id="sensor4" role="img"></canvas><p class="reading" id="readS4"></p></div><div><canvas id="roomS" role="img"></canvas><p class="reading" id="poseS"></p></div></div>'
 h+='<p class="hintR">Dots mark arrivals. A cross means no packet was used at that tick. The short line above a dot connects capture to arrival. Grey marks lie ahead of the cursor.|Точки отмечают приход данных. Крестик означает, что в этот такт пакет не использовался. Отрезок над точкой связывает замер с доставкой. Серым показано продолжение записи.|圆点表示到达，叉号表示该时刻未使用数据。点上方的短线连接采样与到达时刻。灰色区域为后续记录。</p><div id="rawS"></div><div class="timelineS">'+bar('Seq')+buttons('stepS',['−10 ms','+10 ms'])+slider('timeS','Time|Время|时间',1,420,1,155)+buttons('stopsS',['Start|До потери|遮挡前','1.55 s','Peak|Пик XYZ|峰值','3.51 s','3.54 s'])+'</div>'
 h+='<div class="books"><a data-page="53">PDF · 53</a><button id="saveS">CSV ↓</button><a href="'+links+'chain.md">Methods ↗|Методика ↗|方法 ↗</a><a href="#replay">Errors ↓|Ошибки ↓|误差 ↓</a></div>'+notes(4)+'</section>'
 h+=plate(5,'<p id="traceS"></p>'+buttons('otherS',['IMU','IMU + UWB','Arrival time|По приходу|接收时刻','3σ'])+'<p class="hintR">Select a point on the trace to move the shared clock.|Нажмите на график, чтобы переместить общие часы.|点击曲线可移动公共时间轴。</p><a class="returnS" href="#chain">↑ <span>All streams|К потокам|全部通道</span></a>')
 h+=plate(6,'<p id="targetS"></p>'+buttons('wallS',['Wall|Стена|墙面','Error over time|График ошибки|误差曲线'])+bar('Wall')+'<a class="returnS" href="#chain">↑ <span>All streams|К потокам|全部通道</span></a>')
 h+='<section id="outcome" class="story"><h2>'+chapters[7][0]+'</h2><p>'+chapters[7][1]+'</p><div id="outTable"></div><p class="hintR">All errors in mm. Columns show medians of peaks except for the pass count. The last two columns use the true hit 30 ms later.|Ошибки в мм. Кроме числа зачётов, показаны медианы пиков. В двух последних столбцах эталон взят на 30 мс позже.|误差单位为毫米。除通过数外，各列为峰值中位数。最后两列与 30 毫秒后的真值比较。</p>'
 return h+'<div class="books"><a data-page="56">PDF · 56</a><a href="'+links+'chain.csv">CSV ↗</a><a href="'+links+'chain.py">Python ↗</a><a href="#evidence">Evidence ↓|Проверки ↓|验证 ↓</a><a href="#imu">IMU ↑</a></div>'+notes(7)+'</section>'
def chain_data():
 d=json.loads(Path('docs/chain.json').read_text())
 d['names']=names
 for row in d['summary'].values(): del row['trials']
 return json.dumps(d,ensure_ascii=False,separators=(',',':'))
