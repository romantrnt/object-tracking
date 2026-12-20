"""Shared chapter order for the site, bookmarks and references."""
from pathlib import Path
import json
from html import escape

anchors='compare phases restart survey ceiling rays calibration eskf nlos consistency skew limits'.split()
chapters=[b.splitlines() for b in Path('docs/study.txt').read_text().strip().split('\n\n')]
assert len(chapters)==len(anchors) and all(len(b)==6 and all(t.count('|')==2 for t in b) for b in chapters)
repo='https://github.com/romantrnt/object-tracking/blob/main/docs/'
sources=[
 ('Solà · 2017','https://arxiv.org/abs/1711.02508'),
 ('Zhao, Chen & Lee · 2012','https://arxiv.org/abs/1210.7397'),
 ('Zhu & Kia · 2020','https://arxiv.org/abs/2009.03538'),
 ('NIS / NEES · 2023','https://arxiv.org/abs/2306.07225'),
 ('NIST · Experimental design','https://www.itl.nist.gov/div898/handbook/pri/section3/pri332.htm')]
def tabs(key,labels):
    return '<div class="tabs choicesR" id="'+key+'">'+''.join('<button>'+s+'</button>' for s in labels)+'</div>'
def slider(key,label,a,b,x,step=1):
    return f'<label><span>{label}</span><output id="{key}V"></output><input id="{key}" type="range" min="{a}" max="{b}" value="{x}" step="{step}"></label>'
modes=['IMU','Clean|Чистые|无偏','Bias|Смещение|偏差','3σ','σ ÷ 3','Cauchy|Коши|柯西']
sub=['250 ms|250 мс|250 毫秒','2 s|2 с|2 秒']
controls=[
 '<p class="hintR">Select streams to interrupt|Какие потоки отключить|选择中断的通道</p>'+tabs('switchR',['IR','Lighthouse','UWB','IMU'])+tabs('metricR',['Tip|Кончик|尖端','Plane|Плоскость|平面','Rotation|Поворот|旋转']),
 tabs('phaseR',[f'{k} ms|{k} мс|{k} 毫秒' for k in (100,250,500,1000,2000)])+slider('pairR','Start|Начало|起点',0,32,12),
 slider('waitR','Optical update|Номер обновления|光学更新序号',1,6,3),
 tabs('setR',['4','5','8','9','9′'])+tabs('kindR',['Screen|Ширма|屏风','Open|Без ширмы|无遮挡','UWB'])+tabs('levelR',['0.65 m|0,65 м|0.65 米','1.50 m|1,50 м|1.50 米','2.50 m|2,50 м|2.50 米'])+'<p class="hintR">Select a cell to inspect it. 9′ shifts N9 to (5, 3).|Выберите ячейку на карте. В варианте 9′ узел N9 смещён в (5, 3).|选择网格点查看。9′ 将 N9 移至 (5, 3)。</p>',
 tabs('placeR',['Y = 3.4 m|Y = 3,4 м|Y = 3.4 米','Y = 6.6 m|Y = 6,6 м|Y = 6.6 米'])+'<p class="hintR">Select a ceiling position on the grid.|Выберите положение камеры на сетке.|在网格上选择顶置相机的位置。</p>',
 tabs('pickR',['4 / 9','9 / 9'])+slider('seedR','Noise realization|Реализация шума|噪声组',1,32,1),
 tabs('moveR',['Aligned|Калибровка верна|标定正确','N9 + 30 mm|N9 + 30 мм|N9 + 30 毫米','All + 30 mm|Все + 30 мм|全部 + 30 毫米'])+tabs('heightR',['0.65 m|0,65 м|0.65 米','1.50 m|1,50 м|1.50 米','2.50 m|2,50 м|2.50 米']),
 tabs('gapR',sub)+tabs('inputR',modes)+slider('instantR','Time from loss|От начала потери|距中断开始',-200,2300,1600,10),
 tabs('testR',sub)+tabs('peaksR',['Median|Медиана|中位数','P95','Maximum|Максимум|最大值']),
 tabs('diagR',['NEES','NIS'])+tabs('dgapR',sub),
 slider('timeR','Offset|Сдвиг времени|时间偏差',0,20,5,.25)+slider('turnR','Turn rate|Угловая скорость|角速度',-360,360,180,5)+slider('alignR','Axis bias|Ошибка оси|轴线偏差',-1,1,.1,.05),
 '']
def article():
    links=['subsets.csv','paired.csv','restart.csv','survey.md','survey.json','rays.py','rays.json','inertial.md','inertial.json','inertial.py','trials.json','fieldwork.md']
    nav=['Channels|Каналы|通道','Gap duration|Длительность|遮挡时长','Recovery|Возврат|恢复','Maps|Карты|地图','Ceiling|Потолок|顶部机位','Four rays|Четыре луча|四条射线','Calibration|Калибровка|标定','ESKF','Range bias|Ошибки дальности|测距偏差','Uncertainty|Неопределённость|不确定性','Timing|Время|时间','Limits|Ограничения|局限']
    h='<section id="study"><h2>Which measurements earn their place?|Какие измерения действительно нужны?|哪些测量真正有用？</h2>'
    h+='<p>Three independent numerical experiments isolate timing, geometry and sensor noise. Each comparison holds the other inputs fixed. The controls below leave the room playback untouched.|Три отдельных численных опыта исследуют время, геометрию и шум датчиков. Внутри каждой пары сохраняются остальные условия. Параметры основной сцены остаются прежними.|三项独立数值实验分别研究时序、几何和传感器噪声。每组比较固定其余条件。下方控件不改变主场景。</p>'
    h+='<div class="books">'+''.join(f'<a href="#{anchors[i]}">{title}</a>' for i,title in enumerate(nav))+'<a href="#evidence">Evidence and counterexamples ↓|Данные и контрпримеры ↓|数据与反例 ↓</a></div></section>'
    for i,(key,(title,lead,a,b,d,e)) in enumerate(zip(anchors,chapters)):
        h+=f'<section class="research" id="{key}"><div><h2>{escape(title)}</h2><p>{escape(lead)}</p>{controls[i]}'
        h+=f'<div class="books"><a data-page="{i+37}">PDF · {i+37}</a><a href="{repo+links[i]}">{links[i]}</a><a href="#study">Index ↑|К опытам ↑|目录 ↑</a></div></div>'
        if i!=11:
            h+=f'<div><canvas id="figure{i}" role="img"></canvas><p class="reading" id="reading{i}" aria-live="polite"></p></div>'
        else:
            h+='<div class="books">' + ''.join(f'<a target="_blank" rel="noopener" href="{link}">{escape(label)}</a>' for label,link in sources)+'</div>'
        h+=f'<div class="learnR"><details><summary>{escape(a)}</summary><p>{escape(b)}</p></details><details><summary>{escape(d)}</summary><p>{escape(e)}</p></details></div></section>'
    return h
def research_data():
    return json.dumps([json.loads(Path('docs/'+n+'.json').read_text()) for n in ('trials','survey','rays','inertial')],separators=(',',':'),allow_nan=False)
