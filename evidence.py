"""Shared text, controls and data for the boundary experiments, figures 57–76."""
from html import escape
from pathlib import Path
import json
from inside import slider, buttons

anchors = 'twins incidence centroids returns runtime dependence masking closure budgets availability relative bridge coast order winding reentry channel schedule prism quiet'.split()
chapters = [s.splitlines() for s in Path('docs/boundaries.txt').read_text().strip().split('\n\n')]
assert len(chapters) == len(anchors)
assert all(len(c) == 6 and all(line.count('|') == 2 for line in c) for c in chapters)
root = 'https://github.com/romantrnt/object-tracking/blob/main/docs/'
files = ['opposite.csv', 'incidence.csv', 'sight.csv', 'returns.csv', 'pose-policy.csv', 'dependence.csv',
         'boundaries.py', 'boundaries.py', 'budget-trials.csv', 'budgets.csv', 'bridge.py', 'bridge.csv', 'bridge-trials.csv',
         'order.csv','winding.csv','reentry.csv','links-csi.csv','schedule.csv','prism.csv','trigger.csv']
licence = ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/')
cir = ('Cao & Dhekne', 'https://doi.org/10.5281/zenodo.11496545')
arrays = ('Euchner et al.', 'https://doi.org/10.18419/DARUS-4973')
papers = [
    [('Solà', 'https://arxiv.org/abs/1711.02508')],
    [('RoomAlive', 'https://www.microsoft.com/en-us/research/project/roomalive/'),
     ('AuraRing', 'https://doi.org/10.1145/3369831'), ('axial.csv', root+'axial.csv')],
    [('Python', root+'sight.py')],
    [('Rijnieks', 'https://doi.org/10.5281/zenodo.23338806'),
     ('Niehorster et al.', 'https://doi.org/10.5281/zenodo.569884'),
     ('CC BY 4.0', 'https://creativecommons.org/licenses/by/4.0/')],
    [('OpenXR', 'https://github.com/KhronosGroup/OpenXR-Docs/blob/18ebc0374da23c020ef4c949f9b144ffae6160ef/specification/sources/chapters/spaces.adoc#L657-L862'),
     ('OpenVR', 'https://github.com/ValveSoftware/openvr/blob/89a78f2224fae83a99334ee87609be92daed17f1/headers/openvr.h#L2514-L2531')],
    [('Cros et al.', 'https://arxiv.org/abs/2403.03543')],
    [('ESKF', root+'inertial.py')],
    [('Zhao et al.', 'https://arxiv.org/abs/2203.14471')],
    [('Python', root+'budgets.py')],
    [('Python', root+'budgets.py')],
    [('Aura', 'https://doi.org/10.1145/3307334.3326090'), ('Roetenberg et al.', 'https://doi.org/10.1109/TBME.2006.889184')],
    [('Python', root+'bridge.py')],
    [('Python', root+'bridge.py')],
    [cir, licence, ('Python', root+'order.py')],
    [cir, licence, ('phase.csv',root+'phase.csv')],
    [('Python',root+'reentry.py'), ('reentry-trials.csv',root+'reentry-trials.csv')],
    [('Strohmayer & Kampel','https://doi.org/10.5281/zenodo.13950918'), licence],
    [('Dubal et al.','https://doi.org/10.17632/zycty7ksky.1'), licence],
    [arrays, licence, ('bearings.csv',root+'bearings.csv')],
    [arrays, licence, ('quiet.csv',root+'quiet.csv')]]
nav = ['Two motions|Два движения|两种运动', 'Wall|Стена|墙面', 'Pixels|Пиксели|像素',
       'Returns|Возврат|恢复', 'Pose query|Запрос позы|位姿查询', 'Correlation|Корреляция|相关性',
       'Rejection|Отбраковка|拒绝观测', 'Differences|Разности|距离差', 'Schedules|Расписания|时序',
       'Coverage|Доступность|可用率', 'Reference|Привязка|参考系',
       'Optional block|Блок на теле|可穿戴模块', 'Two gyros|Два гироскопа|两个陀螺仪',
       'Path order|Порядок точек|顺序', 'Phase|Фаза|相位', 'Reopening|После перекрытия|重获观测',
       'Wi-Fi links|Линии Wi-Fi|Wi-Fi 链路', 'Clock control|Тест времени|时间对照',
       'Reflection|Отражение|反射', 'Empty room|Пустая комната|空房间']
assert len(papers)==len(nav)==len(files)==len(anchors)


def select(key, title, opts, default=0):
    return (f'<div class="chooseQ"><label for="{key}"><span>{title}</span></label><select id="{key}">' +
            ''.join(f'<option value="{i}"'+(' selected' if i == default else '')+'>'+escape(s)+'</option>'
                    for i, s in enumerate(opts)) + '</select></div>')


def controls():
    measures = ['Wall|Стена|墙面', 'Tip|Кончик|尖端', 'Direction|Луч|方向',
                'Attitude|Поворот|姿态', 'Bias|Смещение|偏置', 'Rate|Скорость|角速度', 'Centre|Центр|中心']
    return [
        slider('timeQ', 'Elapsed|Прошло|经过时间', 0, 2, .01, 2) +
        slider('turnQ', 'Yaw rate|Скорость поворота|偏航角速度', 0, 1.5, .05, .5) +
        buttons('tagQ', ['IMU = UWB', 'UWB −80 mm|UWB −80 мм|UWB −80 毫米']),
        buttons('beamQ', ['Incidence|Падение луча|入射角', 'Axial roll|Крен|轴向旋转']) +
        '<div id="planeChecksQ">' + slider('angleQ', 'Incidence|Угол к нормали|入射角', 0, 100, .1, 0) +
        slider('biasQ', 'Pointing error|Ошибка угла|指向误差', -1, 1, .05, .2) +
        slider('planeQ', 'Wall shift|Сдвиг стены|墙面偏移', -50, 50, 1, 0) +
        slider('tiltQ', 'Wall yaw|Разворот стены|墙面偏转角', -2, 2, .1, 0) +
        '</div><div id="rollChecksQ" hidden>' +
        slider('rollAxisQ', 'Roll|Крен|滚转角', 0, 360, 1, 180) +
        slider('eccQ', 'Tip offset|Смещение кончика|尖端偏移', 0, 20, 1, 0) +
        slider('cantQ', 'Beam tilt|Наклон луча|光束倾角', -.6, .6, .01, .30) +
        '<p>Look straight at the wall. The IMU stays put. Compare each point with the one at zero roll.|Ось направлена по нормали к стене. IMU закреплён в одной точке. Сравните попадания с нулевым креном.|物体轴线垂直墙面，IMU 位置固定。将交点与零滚转角时的交点比较。</p></div>' +
        buttons('depthQ', ['5 m|5 м|5 米', '0.5 m|0,5 м|0.5 米']),
        select('viewsQ', 'Views|Камеры|视角', ['N3 × 2', 'N4 × 2', 'N7 × 2', 'N3 + N7', 'N4 + N7', 'N3 + N4',
                'N3 + N4 · grip *|N3 + N4 · хват *|N3 + N4 · 握持 *',
                '4 views · grip|4 камеры · хват|4 个视角 · 握持'], 5) +
        buttons('surveyQ', ['Ideal|Точно|理想', 'Survey|Обмер|标定', 'X + 30 mm|X + 30 мм|X + 30 毫米']) +
        buttons('metricQ', ['Tip|Кончик|尖端', 'Wall|Стена|墙面', 'RMS · px']),
        buttons('recordQ', ['Stylus · 2026|Перо · 2026|笔 · 2026', 'Vive · 2017']) +
        slider('radiusQ', 'Radius|Радиус|半径', 0, 110, .5, 20),
        select('stateQ', 'Example|Пример|示例', [
            'Predicted pose|Прогноз позы|预测位姿', 'Last position held|Последняя позиция|保持最后位置',
            'Orientation only|Только ориентация|仅姿态', 'Raw observation|Проверенный кадр|已核验观测',
            'Stale capture|Старый кадр|过时采样', 'Unverified source|Неясный источник|来源未核验']) +
        slider('deadlineQ', 'Decision time|Время решения|决策时刻', 95, 145, 1, 110),
        select('correlationQ', 'Errors|Ошибки|误差', ['Independent|Независимые|独立', 'Serial|Последовательные|序列相关',
               'Shared|Общие|共有', 'Copies|Копии|副本', 'Shared + 30 mm|Общие + 30 мм|共有 + 30 毫米'], 2) +
        buttons('reportsQ', ['1', '2', '4', '8', '16', '32', '60']),
        slider('priorQ', 'Prior error|Сдвиг оценки|先验偏移', 0, 600, 10, 420) +
        buttons('sigmaQ', ['2σ', '3σ', '5σ']),
        slider('fakeQ', 'Apparent shift|Мнимый сдвиг|表观位移', -500, 500, 10, 300) +
        buttons('pathQ', ['Path delays|Задержки|路径延迟', 'Differences|Разности|距离差']),
        select('scheduleQ', 'Schedule|Расписание|时序', ['Shared gap|Общий перерыв|共同中断',
               'Redistributed|Разнесённые|错开', '1 × 25 Hz|1 × 25 Гц|1 × 25 赫兹',
               '1 × 50 Hz|1 × 50 Гц|1 × 50 赫兹', '2 × 25 Hz|2 × 25 Гц|2 × 25 赫兹',
               'Ignore ρ|Без учёта ρ|忽略 ρ', 'Model ρ|С учётом ρ|计入 ρ',
               'Common offset|Общий сдвиг|共同偏移', 'Copies|Копии|副本']) +
        buttons('traceQ', ['Tip|Кончик|尖端', 'Centre|Центр|中心', 'Angle|Угол|角度', 'Wall|Стена|墙面']),
        select('lossQ', 'Schedule|Расписание|时序', ['Shared gap|Общий перерыв|共同中断',
               'Redistributed|Разнесённые|错开', 'IMU', 'Common offset|Общий сдвиг|共同偏移']) +
        buttons('ageQ', ['No cut|Все точки|不限', '80 ms|80 мс|80 毫秒', '30 ms|30 мс|30 毫秒']),
        slider('shiftQ', 'Common shift|Общий сдвиг|共同平移', -200, 200, 5, 150) +
        buttons('frameQ', ['Room|Комната|房间', 'Block|Блок|模块', 'Both|Оба|组合']),
        select('aidQ', 'Observation|Поправка|观测', [
            'Block attitude|Ориентация через блок|经模块的姿态',
            'Block pose|Поза через блок|经模块的位姿',
            'Block position|Позиция через блок|经模块的位置',
            'Direct attitude|Прямой угол|直视姿态',
            'Direct pose|Прямая поза|直视位姿',
            'Attitude · 0.10°|Угол · 0,10°|姿态 · 0.10°',
            'Attitude · 0.25°|Угол · 0,25°|姿态 · 0.25°',
            'Attitude · 1°|Угол · 1°|姿态 · 1°',
            'Attitude · 2°|Угол · 2°|姿态 · 2°',
            'Attitude · slip|Угол · перекос|姿态 · 安装偏差',
            'Pose · slip|Поза · перекос|位姿 · 安装偏差',
            'Pose · X +30 mm|Поза · X +30 мм|位姿 · X +30 毫米',
            'Pose · −10 ms|Поза · −10 мс|位姿 · −10 毫秒',
            'Pose · first second|Поза · первая секунда|位姿 · 仅第一秒',
            'Both hidden|Оба скрыты|同时遮挡',
            'Pose · 60 ms lag|Поза · задержка 60 мс|位姿 · 延迟 60 毫秒']) +
        select('showQ', 'Error|Ошибка|误差', measures),
        select('priorB', 'Block prior|Привязка|先验', [
            'Tight|Точная|较强', 'Loose|Слабая|较弱', 'Overconfident|Завышена точность|过度自信']) +
        select('showB', 'Error|Ошибка|误差', measures),
        slider('sampleC', 'Radio slot|Отсчёт|无线电样本', 0, 1663, 1, 1560) +
        buttons('orderC',['Recorded|По записи|正序','Reversed|Обратно|倒序']) +
        buttons('clockC',['Nearest|Ближайшая|最近点','Elapsed|По времени|经过时间','+100 ms|+100 мс|+100 毫秒']),
        slider('hiddenC','Missing slots|Пропущено|缺失时隙',0,6,1,2) +
        select('speedC','Speed limit|Скорость до|速度上限',
               ['0.10 m/s|0,10 м/с|0.10 米/秒','0.35 m/s|0,35 м/с|0.35 米/秒','0.65 m/s|0,65 м/с|0.65 米/秒','1.45 m/s|1,45 м/с|1.45 米/秒'],2) +
        buttons('guardC',['+0 mm|+0 мм|+0 毫米','+4 mm|+4 мм|+4 毫米','+8 mm|+8 мм|+8 毫米']),
        select('caseC','Motion|Сценарий|场景',[
               'Original|Исходный|原始','Short gap|Короткий|短中断','Late arrivals|С задержкой|延迟',
               'Fast|Быстрый|快速','Slow|Медленный|慢速']) +
        select('rangeC','Ranges|Дальности|测距',[
               'Biased|Со смещением|有偏','Biased + gate|С проверкой|有偏加检验',
               'Unbiased|Без смещения|无偏','None|Нет|无']) +
        select('ruleC','Output|Выдача|输出',[
               'RMS','RMS + veto|СКО и запрет|均方根加屏蔽',
               'RMS + age|СКО и возраст|均方根加时龄','Age + veto|Возраст и запрет|时龄加屏蔽',
               'Matched count *|Тот же объём *|同等数量 *',
               'Wait 20 ms|Ждать 20 мс|等 20 毫秒','Wait 70 ms|Ждать 70 мс|等 70 毫秒',
               'Wait 90 ms|Ждать 90 мс|等 90 毫秒','Wait 150 ms|Ждать 150 мс|等 150 毫秒'],2) +
        '<p>* Retrospective control. Waiting starts at the first fresh report.|* Ретроспективный контроль. Пауза начинается с первого свежего кадра.|* 回顾性对照。等待从首个新鲜观测开始。</p>',
        select('linkC','Training → test|Обучение → тест|训练 → 测试',
               [a+' → '+b for a in ['LB','LP','NB','NP'] for b in ['LB','LP','NB','NP'] if a!=b],8) +
        buttons('metricC',['Trees|Деревья|树模型','Lag ratio|Отношение разностей|差分比值']),
        buttons('foldC',['Train 1 → test 2|Обучение 1 → тест 2|训练 1 → 测试 2','2 → 1']) +
        slider('secondC','Second|Секунда|秒',0,490,1,91),
        slider('groupC','Packet group|Группа|数据包组',0,555,1,264) +
        select('heightC','Plane|Плоскость|平面',['Mean Z *|Средняя Z *|平均高度 *',
               '−0.50 m|−0,50 м|−0.50 米','−0.75 m|−0,75 м|−0.75 米','−0.25 m|−0,25 м|−0.25 米']) +
        buttons('targetC',['Group mean|Средняя|组内均值','Final sample|Последняя|末次采样']) +
        '<p>* Mean Z uses the reference track.|* Средняя высота взята из опорной записи.|* 平均高度取自参考轨迹。</p>',
        select('detectorC','Criterion|Признак|指标',[
               'Decorrelation|Декорреляция|去相关','Residual power|Остаточная мощность|残余功率',
               'RSSI variation|Разброс RSSI|RSSI 波动']) +
        buttons('waitC',['1 s|1 с|1 秒','2 s|2 с|2 秒','3 s|3 с|3 秒'])
    ]


def section():
    out = ['<section id="evidence" class="story">',
           '<h2>What can the measurements prove?|Что доказывают измерения?|测量能够证明什么？</h2>',
           '<p>Change one assumption at a time. Pages 60, 70–71 and 73–76 use open recordings. The other figures test models and interface contracts.|Меняйте по одному условию. На страницах 60, 70–71 и 73–76 использованы открытые записи. Остальные рисунки показывают модели и работу интерфейсов.|每次只改变一个条件。第 60、70–71 和 73–76 页使用公开记录。其余图示检验模型与接口约定。</p>',
           '<div class="books">']
    out.extend(f'<a href="#{key}">{name}</a>' for key, name in zip(anchors, nav))
    out.append('</div></section>')
    assert len(controls())==len(anchors)
    for i, (key, content, setting) in enumerate(zip(anchors, chapters, controls())):
        title, lead, a, b, c, d = map(escape, content)
        page = 57+i
        refs = ''.join(f'<a href="{link}">{name} ↗</a>' for name, link in papers[i])
        out.append(f'''<section class="research proofQ" id="{key}">
        <div><h2>{title}</h2><p>{lead}</p>{setting}
        <div class="books"><a data-page="{page}">PDF · {page}</a>{refs}
        <a href="{root+files[i]}">{files[i]}</a><a class="methodQ" data-part="{key}" href="{root}bounds.md#{key}">Method|Методика|方法</a>
        <a href="#evidence">Index ↑|К опытам ↑|目录 ↑</a></div></div>
        <div><canvas id="plotQ{i}" role="img"></canvas><p class="reading" id="readQ{i}" aria-live="polite"></p></div>
        <div class="learnR"><details><summary>{a}</summary><p>{b}</p></details>
        <details><summary>{c}</summary><p>{d}</p></details></div></section>''')
    return ''.join(out)


def evidence_data():
    data = {k: json.loads(Path('docs/'+k+'.json').read_text())
            for k in ('boundaries', 'sight', 'returns', 'budgets', 'bridge', 'order', 'reentry', 'radio_checks')}
    return json.dumps(data, ensure_ascii=False, separators=(',', ':'), allow_nan=False)
