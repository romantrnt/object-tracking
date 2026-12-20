[English](README.md) | [**Русский**](README.ru.md) | [简体中文](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[![Rust](https://img.shields.io/badge/Rust-WebAssembly-285e84?style=flat-square&logo=rust)](src/lib.rs)
[![Pages](https://img.shields.io/badge/GitHub_Pages-Live_experiment-386d52?style=flat-square&logo=github)](https://romantrnt.github.io/object-tracking/?lang=ru)
[![PDF](https://img.shields.io/badge/PDF-EN_%C2%B7_RU_%C2%B7_ZH-946328?style=flat-square)](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf)

Два одинаковых прибора входят в комнату 10 × 10 м в любом порядке. Каждый должен работать и один, и в паре. При пересечении важно сохранить свой луч, а при возврате не прервать чужой штрих. Удастся ли удержать **максимальную ошибку каждого кончика по XYZ в пределах 20 мм**, когда обзор закрывает человек или ткань?

[Открыть эксперимент](https://romantrnt.github.io/object-tracking/?lang=ru) · [Перейти к пику и возврату](https://romantrnt.github.io/object-tracking/?lang=ru&case=blackout&focus=return) · [Отчёт, 92 страницы](dist/Object-Tracking-RU.pdf) · [Исходные данные](docs/events.json)

[**Посмотреть оба потока**](https://romantrnt.github.io/object-tracking/?lang=ru#pair) · [Выбрать четыре точки привязки](https://romantrnt.github.io/object-tracking/?lang=ru#fixture) · [Открыть лабораторию](https://romantrnt.github.io/object-tracking/research/?lang=ru) · [Архив Obsidian](https://github.com/romantrnt/object-tracking/tree/research)

![Расположение девяти узлов](docs/figures/room-RU.png)

При полном перекрытии на две секунды базовая модель **не выдерживает** допуск. Отдельно разобраны открытые измерения после возврата видимости, записи UWB и Wi-Fi. Для предлагаемой системы ещё нужны испытания в комнате.

## Навигация по исследованию

| Вопрос | Интерактивная схема | Отчёт | Данные и методика |
|---|---|---|---|
| Что чувствует IMU? | [Внутри датчика](https://romantrnt.github.io/object-tracking/?lang=ru#imu) | [49–51](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=49) | [studies.rs](src/studies.rs) |
| Как двигаться с нулевым ускорением? | [Три кривые](https://romantrnt.github.io/object-tracking/?lang=ru#integrate) | [52](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=52) | [chain.md](docs/chain.md) |
| Что приходит за ширмой? | [Четыре потока](https://romantrnt.github.io/object-tracking/?lang=ru#chain) | [53–54](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=53) | [chain.csv](docs/chain.csv) |
| Когда прогноз мешает? | [Стена через 30 мс](https://romantrnt.github.io/object-tracking/?lang=ru#display) | [55–56](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=55) | [chain.json](docs/chain.json) |
| Куда идёт ИК-свет? | [Два направления](https://romantrnt.github.io/object-tracking/?lang=ru#infrared) | [7](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=7), [28](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=28) | [optical-trials.json](docs/optical-trials.json) |
| Что корректирует позицию за ширмой? | [Шкала времени](https://romantrnt.github.io/object-tracking/?lang=ru#fusion) | [31–33](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=31) | [timing.md](docs/timing.md) |
| Когда возобновлять вывод? | [Первые шесть обновлений](https://romantrnt.github.io/object-tracking/?lang=ru#restart) | [39](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=39) | [restart.csv](docs/restart.csv) |
| Что дают дополнительные ракурсы? | [Четыре луча](https://romantrnt.github.io/object-tracking/?lang=ru#rays) | [40–43](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=40) | [comparison.md](docs/comparison.md) |
| Когда радио мешает? | [Смещение дальности](https://romantrnt.github.io/object-tracking/?lang=ru#nlos) | [44–46](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=44) | [inertial.md](docs/inertial.md) |
| Как задержка влияет на попадание? | [Сдвиг часов](https://romantrnt.github.io/object-tracking/?lang=ru#skew) | [47](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=47) | [trials.json](docs/trials.json) |
| Могут ли два движения дать одинаковые отсчёты? | [Два луча](https://romantrnt.github.io/object-tracking/?lang=ru#twins) | [57–59](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=57) | [opposite.csv](docs/opposite.csv) |
| Куда вернулся неподвижный трекер? | [Измерения](https://romantrnt.github.io/object-tracking/?lang=ru#returns) | [60](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=60) | [returns.csv](docs/returns.csv) |
| Как давно измерена поза? | [Запрос позы](https://romantrnt.github.io/object-tracking/?lang=ru#runtime) | [61–62](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=61) | [pose-policy.csv](docs/pose-policy.csv) |
| Когда фильтр принимает ложные дальности? | [Проверка невязок](https://romantrnt.github.io/object-tracking/?lang=ru#masking) | [63–64](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=63) | [boundaries.py](docs/boundaries.py) |
| Как использовать те же 50 обновлений? | [Равный бюджет](https://romantrnt.github.io/object-tracking/?lang=ru#budgets) | [65–66](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=65) | [budgets.csv](docs/budgets.csv) |
| Что даст один блок на теле? | [Подвижная опора](https://romantrnt.github.io/object-tracking/?lang=ru#relative) | [67–69](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=67) | [bridge.csv](docs/bridge.csv) |
| Что скроет обратный порядок точек? | [Радиотраектория](https://romantrnt.github.io/object-tracking/?lang=ru#order) | [70–71](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=70) | [order.csv](docs/order.csv) |
| Какие ошибки пропустит запрет? | [Возврат](https://romantrnt.github.io/object-tracking/?lang=ru#reentry) | [72](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=72) | [reentry.csv](docs/reentry.csv) |
| Сохранится ли детекция при смене антенны? | [Смена линии](https://romantrnt.github.io/object-tracking/?lang=ru#channel) | [73–74](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=73) | [links-csi.csv](docs/links-csi.csv) |
| Где Wi-Fi найдёт цель в пустой комнате? | [Четыре решётки](https://romantrnt.github.io/object-tracking/?lang=ru#prism) | [75–76](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=75) | [prism.csv](docs/prism.csv) |
| Если вернулся только один прибор? | [Пересечение и возврат](https://romantrnt.github.io/object-tracking/?lang=ru#visits) | [77–81](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=77) | [replay.csv](docs/replay.csv) |
| Как далеко переносится ошибка привязки? | [Комната и стенд](https://romantrnt.github.io/object-tracking/?lang=ru#registration) | [82–84](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=82) | [room_trials.csv](docs/room_trials.csv) |
| Прочтёт ли камера обе метки в движении? | [Выдержка и масштаб](https://romantrnt.github.io/object-tracking/?lang=ru#symbols) | [85–88](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=85) | [room_trials.csv](docs/room_trials.csv) |
| Что известно через две секунды без обзора? | [Смещение и направление](https://romantrnt.github.io/object-tracking/?lang=ru#stationary-noise) | [89–90](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=89) | [room_trials.csv](docs/room_trials.csv) |
| Кому принадлежит отражение сигнала? | [Привязка и перенос](https://romantrnt.github.io/object-tracking/?lang=ru#echoes) | [91–92](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf#page=91) | [room_trials.csv](docs/room_trials.csv) |

[Цитирование](CITATION.cff) · [Методика физических измерений](docs/fieldwork.md) · [Методики, данные и лицензии](docs/bounds.ru.md)

## Чей штрих продолжается на 3,99 с?

Камера снова видит OT-42. Внутренняя оценка кончика в модели ошибается на 22,65 мм. Получателю приходит `unavailable` без координат. В 4,00 с начинается новый штрих с ошибкой 6,62 мм. **OT-17 продолжает рисовать.** Перейдите на один кадр вперёд в [записи](https://romantrnt.github.io/object-tracking/?lang=ru#pair) и сравните оба сообщения. Решение принято по истории наблюдений. Истинную траекторию использует только проверка.

![Две независимые шкалы времени и повторный вход](docs/figures/visits-RU.png)

В [проверенном формате](https://github.com/romantrnt/object-tracking/blob/research/vault/lab/experiments/paired/wire.py) передаются постоянный `device_id`, номер входа, порядковый номер и время позы. Для каждого прибора отдельно проверяются центр, ориентация, кончик, ось и точка на стене. Прогноз `predicted` можно показать в предпросмотре. Для штриха нужны статус `current`, допустимое пересечение и нажатая кнопка. Опоздавший пакет прошлого входа не возобновит линию. На с. 15 и 22 приведён пример передачи состояний по OSC.

В **16 сравнениях с одиночной работой** при тех же слотах потоки совпали точно. Правильный адрес ещё не доказывает принадлежность измерения. В [опыте с подменой](https://romantrnt.github.io/object-tracking/?lang=ru#assignment) согласованная ошибка двух каналов пропустила по 66 чужих наблюдений на прибор. Для проверки на железе нужны независимые эталонные метки, замер пропускной способности радио и камер, обмер комнаты и время фактического показа.

### Проверка привязки

Ещё 20 мс ожидания после разрыва сократили число ошибок с 21 на 61 056 выданных результатов до нуля на 60 160. Цена — 875 потерянных верных ответов. При общем сдвиге опорных координат на 30 мм **60 154 из тех же 60 160** выходят за допуск. На [стенде](https://romantrnt.github.io/object-tracking/?lang=ru#fixture) можно пересчитать привязку по 120 файлам измерений и проверить её на остальных 16 точках. Стенд проверяет локальную геометрию. Опыт с двумя приборами выполнен в модели.

![Проверка привязки](docs/figures/registration-RU.png)

Из [заметки об идентификации](https://romantrnt.github.io/object-tracking/research/?lang=ru#map/Device%20identity/1) можно перейти в [журнал испытаний](https://romantrnt.github.io/object-tracking/research/?lang=ru#note/86%20Read%20the%20wire), открыть [код получателя](https://romantrnt.github.io/object-tracking/research/?lang=ru#file/lab/experiments/paired/wire.py) и [источники](https://romantrnt.github.io/object-tracking/research/?lang=ru#note/Sources). В [методике](docs/bounds.ru.md#visits) описана сверка 48 входных файлов с опубликованными таблицами. В [блокнотах](https://romantrnt.github.io/object-tracking/research/?lang=ru#books) видны сохранённые ячейки и результаты. Для запуска Python, просмотра записей Rerun и открытия сцен MuJoCo скачайте [ветку research](https://github.com/romantrnt/object-tracking/tree/research) и откройте [Start Here](https://romantrnt.github.io/object-tracking/research/?lang=ru#note/Start%20Here).

## Что происходит между двумя пакетами UWB?

Разгоните предмет, дайте ему двигаться по инерции и затормозите. В среднюю секунду горизонтальное ускорение равно нулю, а кончик проходит метр. IMU измеряет удельную силу и угловую скорость. Чтобы получить перемещение, фильтр учитывает предыдущую скорость, ориентацию и гравитацию.

![Ускорение, скорость и положение](docs/figures/integral-RU.png)

В опыте с четырьмя потоками IMU обновляет оценку каждые 10 мс. В 1,50 с перекрываются оба оптических пути. В 1,55 с приходят девять дальностей за 1,50 с. Фильтр поправляет состояние в момент замера и повторно обсчитывает пять шагов. На шкале можно пройти эти шаги вручную и увидеть, как запоздавший пакет меняет текущую координату.

![Время измерения и время приёма](docs/figures/capture-RU.png)

На одной расчётной траектории с **32 реализациями шума** чистые дальности снизили пик ошибки кончика в 28 случаях. Только **в одном** прогоне все отсчёты за две секунды перекрытия уложились в 20 мм. Медиана пиков составила 53,11 мм с одной IMU, 31,00 мм с дальностями и 174,78 мм при обработке тех же пакетов по времени получения.

На стене результат другой. С чистыми дальностями прогноз на 30 мс снизил медиану пиков со 193,60 до 40,01 мм. Когда N1 и N5 завышали расстояния на 450 мм, прогноз увеличил ошибку со 182,07 до 222,57 мм. Вместе с движением он продолжил и ошибку в оценке скорости.

![Восемь режимов одного опыта](docs/figures/combined-RU.png)

[Пройти по пакетам](https://romantrnt.github.io/object-tracking/?lang=ru#chain) · [Методика и ограничения](docs/chain.md) · [Python](docs/chain.py) · [CSV](docs/chain.csv)

## Если оставить ровно четыре луча, что дадут девять камер?

[Сравнить ракурсы](https://romantrnt.github.io/object-tracking/?lang=ru#rays) · [Переместить потолочную камеру](https://romantrnt.github.io/object-tracking/?lang=ru#ceiling) · [Посмотреть срезы комнаты](https://romantrnt.github.io/object-tracking/?lang=ru#survey)

Восемь углов и вид сверху дают понятную исходную схему. Для удобства близкие датчики объединены в узлы. Камеру и антенну можно разнести, если задать координаты каждой отдельно. Оптимальное число узлов остаётся открытым вопросом.

В открытой комнате восстанавливаем 192 точки при 32 реализациях шума. Сначала берём четыре верхние камеры. Затем перед каждым измерением по приближённой позиции выбираем четыре из девяти. Обе оценки получают одинаковую подсказку и ровно четыре направления. По всем точкам 95-й процентиль ошибки снижается **с 12,06 до 7,97 мм**. Если использовать все девять лучей, получается 6,47 мм.

![Ошибка восстановления точки в 32 парах прогонов](docs/figures/four-rays-RU.png)

[Сдвиньте в калибровке](https://romantrnt.github.io/object-tracking/?lang=ru#calibration) все камеры на 30 мм. Лучи по-прежнему так же хорошо сходятся, но все 6 144 оценки выходят за пределы 20 мм. Здесь видно, зачем нужен независимый эталон.

![Сдвиг потолочной камеры и общей системы координат](docs/figures/bias-RU.png)

## Когда помогает радио?

[Отключить любые из четырёх потоков](https://romantrnt.github.io/object-tracking/?lang=ru#compare) · [Сдвинуть начало перекрытия](https://romantrnt.github.io/object-tracking/?lang=ru#phases) · [Разобрать возврат по кадрам](https://romantrnt.github.io/object-tracking/?lang=ru#restart)

В модели с фиксированными весами к моменту прихода радиопоправки короткое перекрытие уже может закончиться. При потере оптики на 250 мс радио уменьшает пик ошибки лишь в 2 случаях из 33, на две секунды — во всех 33. Для каждого опыта меняется момент начала на одной траектории. Длина паузы вывода зависит от возраста оптической позы.

![Пять длительностей перекрытия на 33 участках траектории](docs/figures/phase-study-RU.png)

[В отдельном опыте](https://romantrnt.github.io/object-tracking/?lang=ru#eskf) инерциальный фильтр получает расстояния до якорей. За две секунды без оптики чистые дальности снижают медиану пиков **с 59,27 до 35,16 мм**. Весь интервал в пределах 20 мм проходит только один из 32 прогонов с радио. Если два якоря систематически завышают расстояние на 450 мм, медиана пиков достигает 314,02 мм. Отбрасывание поправок за пределами трёх стандартных отклонений снижает её до 39,48 мм на тех же данных.

![Шесть способов обработки дальностей и ошибка кончика](docs/figures/range-test-RU.png)

[Ошибки дальности](https://romantrnt.github.io/object-tracking/?lang=ru#nlos) · [Проверка неопределённости](https://romantrnt.github.io/object-tracking/?lang=ru#consistency) · [Сдвиг часов](https://romantrnt.github.io/object-tracking/?lang=ru#skew) · [Методика и данные](docs/comparison.md)

## Два движения с одинаковыми измерениями

Радиометка движется по прямой. Корпус может поворачиваться вокруг неё в любую сторону. Для каждого варианта подберём допустимую начальную скорость и противоположное смещение гироскопа. Все девять дальностей и шесть показаний IMU совпадут. Где на стене поставить точку?

![Два поворота вокруг одной метки и расхождение на стене](docs/figures/opposite-RU.png)

*При смещении метки на 80 мм и противоположных скоростях поворота по 0,5°/с за две секунды кончики разойдутся на 9,08 мм, а точки на стене на 174,55 мм. Слева растянут горизонтальный масштаб. [Изменить движение](https://romantrnt.github.io/object-tracking/?lang=ru#twins) · [Проверить допущения](docs/bounds.ru.md#twins).*

[Восемь точек на снимках](https://romantrnt.github.io/object-tracking/?lang=ru#centroids) показывают, как второй ракурс уточняет глубину. Общий сдвиг камер на 30 мм проходит все проверки изображений для пары N3 + N4. Ошибка кончика превышает допуск во всех 601 кадрах. Нужна независимая контрольная точка в комнате.

## Куда возвращается неподвижная точка?

Малый разброс во время удержания не предсказывает положение после следующего перекрытия. Допустим, прибор неподвижен. Каков минимальный радиус шара, который охватит все вернувшиеся точки, если даже центр разрешено выбрать после опыта?

![Минимальный радиус для заданного числа возвратов в двух открытых сериях](docs/figures/stationary-RU.png)

*Открытые измерения. [K. Rijnieks](https://doi.org/10.5281/zenodo.23338806) записал десять отдельных отсчётов. [Niehorster, Li и Lappe](https://doi.org/10.5281/zenodo.569884) записали 20 серий по 180 кадров. Взяты средние по сериям, а данные каждого прибора центрированы отдельно. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Данные и расчёт](docs/bounds.ru.md#returns).*

[Задайте радиус 20 мм](https://romantrnt.github.io/object-tracking/?lang=ru#returns). В него попадает не более трёх из десяти отдельных точек. Во второй серии помещаются шестнадцать из двадцати средних. Приборы и условия разные. В обоих опытах ждали несколько секунд. Даже [допустимая поза в API](https://romantrnt.github.io/object-tracking/?lang=ru#runtime) может приходить без времени последнего оптического отсчёта. Проверьте, [как влияет общая ошибка](https://romantrnt.github.io/object-tracking/?lang=ru#dependence).

## Пятьдесят коррекций за две секунды

В 64 парных симуляциях сохраняем показания IMU и все 50 ошибок позы. При общем перерыве на одну секунду 37 траекторий целиком укладываются в 20 мм. Перенесём один из потоков в эту секунду. Теперь проходят все 64. Единственный непрерывный поток 25 Гц тоже проходит все 64 раза.

![Медиана ошибки кончика и моменты наблюдений при одинаковом шуме](docs/figures/schedules-RU.png)

*Штрихи обозначают моменты съёмки. [Переместить наблюдения](https://romantrnt.github.io/object-tracking/?lang=ru#budgets) · [Посчитать пропуски](https://romantrnt.github.io/object-tracking/?lang=ru#availability) · [Воспроизвести](docs/bounds.ru.md#budgets).*

Порог давности 80 мс при общем перерыве оставляет только точки в допуске ценой 930 мс пропуска за прогон. У радио свои отказы. [Сдвиньте начальную оценку](https://romantrnt.github.io/object-tracking/?lang=ru#masking), пока фильтр не отвергнет четыре верные дальности, или [замкните контур разностей](https://romantrnt.github.io/object-tracking/?lang=ru#closure) при ложной позиции.

## Что даст один блок на теле?

В основной схеме за объектом следит комната. Один блок на теле может дать относительные положение и направление. Для точки на стене нужна ещё поза блока относительно комнаты или поверхности. Гарнитура не требуется.

![Измерения со стороны комнаты, локальная связь и сочетание двух путей](docs/figures/reference-RU.png)

*В модели при двухсекундном перерыве оптики и работающем радио поправка ориентации через видимый блок снижает медиану пика ошибки направления с 0,200° до 0,173°. В 58 из 64 прогонов кончик всё ещё выходит за 20 мм. Для полной позы через блок медиана максимальной ошибки кончика равна 7,78 мм, для сохранившегося прямого обзора — 5,59 мм. [Сдвинуть опору](https://romantrnt.github.io/object-tracking/?lang=ru#relative) · [Сравнить входы](https://romantrnt.github.io/object-tracking/?lang=ru#bridge) · [Скрыть оба устройства](https://romantrnt.github.io/object-tracking/?lang=ru#coast) · [Условия и источники](docs/bounds.ru.md#relative).*

## Что будет, если развернуть штрих?

Развернём ряд из 1664 позиций в открытой записи UWB. По расстоянию до ближайшей точки эталона **P90 остаётся 14,63 мм**. Если сравнить на одном и том же времени от начала, P90 вырастает с 16,35 до 340,15 мм. До ближайшей в пространстве точки может быть несколько секунд.

![Прямой и обратный порядок точек UWB в момент 20,102 с](docs/figures/order-RU.png)

*По [примеру 2 из архива Cao и Dhekne](https://doi.org/10.5281/zenodo.11496545), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). В обоих случаях сохранена исходная привязка. [Сдвинуть время](https://romantrnt.github.io/object-tracking/?lang=ru#order) · [Скрыть пакеты](https://romantrnt.github.io/object-tracking/?lang=ru#winding) · [Методика](docs/bounds.ru.md#order).*

## Когда возобновлять выдачу?

В [модели с задержками](https://romantrnt.github.io/object-tracking/?lang=ru#reentry) две дальности завышены на 450 мм. Перед выдачей проверяем расчётное СКО кончика и возраст оптики. Идеальный сигнал перекрытия снимает 224 верных ответа, но пропускает **все 88 ошибок**. Они возникают после открытия. Проверка дальностей убирает все 88 в этом сценарии без потери доступности. На медленной траектории возникает вторая волна даже после пяти верных ответов. [Разобрать 32 прогона](docs/bounds.ru.md#reentry).

![Выданные ошибки от 50 мс до открытия до 400 мс после него](docs/figures/after-RU.png)

## Что видит Wi-Fi?

После [смены антенны](https://romantrnt.github.io/object-tracking/?lang=ru#channel) детектор может срабатывать в пустом офисе. В [другой записи](https://romantrnt.github.io/object-tracking/?lang=ru#schedule) по одному времени с начала сеанса удаётся верно оценить 826 из 826 размеченных секунд. Достаточно повторяющегося расписания. Проверьте эти эффекты, прежде чем прерывать штрих по признаку движения.

![Худшая оценка на плоскости и два распределения ошибки](docs/figures/prism-RU.png)

*Четыре синхронные решётки дают для идущего человека **P95 775 мм** по средней позиции в группе и 822 мм по последней позиции при тех же оценках. Отдельный принудительный поиск выдаёт точку в каждой из 2605 пустых секунд. По данным [Euchner и др.](https://doi.org/10.18419/DARUS-4973), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Сравнить моменты](https://romantrnt.github.io/object-tracking/?lang=ru#prism) · [Проверить пустую комнату](https://romantrnt.github.io/object-tracking/?lang=ru#quiet) · [Данные и метод](docs/bounds.ru.md#prism).*

В этих записях нет синхронной разметки пропадания оптики, кончика и луча. До совместного опыта оставляем Wi-Fi за пределами оценки позы.

## Первые 98 мс за ширмой

[До потери оптики](https://romantrnt.github.io/object-tracking/?lang=ru&moment=before#fusion) · [Пропущенный пакет](https://romantrnt.github.io/object-tracking/?lang=ru&moment=skip#fusion) · [Первая поправка](https://romantrnt.github.io/object-tracking/?lang=ru&moment=radio#fusion) · [Долгое перекрытие](https://romantrnt.github.io/object-tracking/?lang=ru&moment=late#fusion) · [Возврат оптики](https://romantrnt.github.io/object-tracking/?lang=ru&moment=back#fusion)

![Приход пакетов четырёх датчиков на общей шкале времени](docs/figures/packets-RU.png)

Метки показывают момент получения данных. Заливка начинается с 4,000 с. В этот момент объект скрывается от обеих оптических систем. Последний кадр камер снят в 3,992 с. У Lighthouse пакет приходит позже, в 4,002 с, но относится к более раннему положению в 3,990 с.

| Вход модели | Частота | Шаг | Задержка | Роль |
|---|---:|---:|---:|---|
| IMU | 500 Гц | 2 мс | 0 мс | Движение и поворот между поправками |
| Светодиоды → ИК-камеры | 125 Гц | 8 мс | 8 мс | Положение, скорость и поворот |
| Lighthouse → Tundra | 100 Гц | 10 мс | 12 мс | Положение, скорость и поворот |
| UWB | 20 Гц | 50 мс | 48 мс | Поправки по отдельным осям XYZ |

**4,048 с.** Получили пакет UWB за 4,000 с. На момент замера оптике было 8 мс. По правилу модели нужно минимум 24 мс, поэтому радиопоправку пропускаем.

**4,098 с.** Пришёл замер за 4,050 с. Оптике уже 58 мс. Поправка меняет прошлую оценку на (−5,8, −1,4, +4,2) мм. Повторяем 24 шага IMU, получаем оценку на сейчас. Штрих остаётся на паузе, последней оптической позе уже 106 мс.

![Ошибка XYZ с радиопоправками и без них](docs/figures/radio-effect-RU.png)

Первая поправка увеличила ошибку на 0,4 мм. К 5,748 с вся серия поправок уменьшила промах примерно на 211 мм. В 6,008 с пришёл первый новый кадр камер.

Попробуйте на одном кадре менять **частоту от 5 до 100 Гц** и **задержку от 0 до 200 мс**. Если остановиться на радиопакете и менять задержку, курсор последует за тем же замером. «Сбросить» возвращает прогон без перекрытий. В режиме «Авто» оптические лучи при общей потере сменяются фиолетовыми связями с якорями. Выбор слоя меняет только рисунок.

[Журнал 239 радиопакетов](docs/radio.csv) · [12 опытов](docs/rates.json) · [Формат данных](docs/timing.md) · [Алгоритм на Rust](src/lib.rs)

## От корпуса к геометрии комнаты

[Разрез](https://romantrnt.github.io/object-tracking/?lang=ru#body) · [Переместить хват](https://romantrnt.github.io/object-tracking/?lang=ru#grip) · [Сравнить высоты](https://romantrnt.github.io/object-tracking/?lang=ru#layouts) · [Данные](docs/layouts.json)

![Жёсткая основа, оптические окна и рабочий наконечник](docs/figures/body-RU.png)

Если поворачивать корпус, уперев кончик в выемку, расчётная точка P должна остаться в выемке. Дуга вместо точки может указывать на ошибку смещения или на движение метки при деформации оболочки. Чтобы различить эти причины, опыт повторяют с разной силой хвата.

![Развёртка корпуса с четырьмя и восемью диодами](docs/figures/grip-RU.png)

Полоса от 2 до 38% длины закрывает корпус по всей окружности. В одном варианте остаются открытыми два диода из четырёх, в другом — четыре из восьми. Две известные 3D-точки оставляют неопределённым вращение вокруг соединяющей их прямой. Даже открытый диод может быть скрыт от отдельных камер.

![Видимость верхних станций на высоте 1,5 м](docs/figures/stations-RU.png)

На высоте 1,5 м из 1600 точек 24 попадают внутрь ширмы. В случае диагональной пары два луча открыты в **545 из 1576** внешних точек. При четырёх станциях хотя бы два луча открыты в **1576 из 1576**. На высоте 2,5 м обе схемы видят поверх ширмы. Так измеряется запас видимости. Дальность, углы приёма и точность проверяют отдельно.

## Два направления ИК-света

![От станции к приёмнику и от светодиодов к камере](docs/figures/optics-RU.png)

Зелёные лучи идут от станций Valve к фотодатчикам Tundra на корпусе. Синий пунктир идёт от асимметричной группы светодиодов на корпусе к ИК-камерам комнаты. Это две системы со своей калибровкой. В Quest камеры закреплены на гарнитуре. Здесь они неподвижны. За основу взят опубликованный принцип. Прошивки Quest и Valve не разбирались.

| Узлы | Высота | Предлагаемое оснащение |
|---|---:|---|
| N1–N4 | 2,75 м | ИК-камера и якорь UWB. Для Lighthouse 2.0 сравниваются диагональная пара N1 и N3 и четыре станции N1–N4 |
| N5–N8 | 0,65 м | ИК-камера, якорь UWB и опциональная RGB-D камера. Для низких узлов важна защита от ударов |
| N9 | 2,90 м | Над центром комнаты. ИК-камера, якорь UWB, синхронизация активных меток и возможный верхний ракурс RGB-D, например Orbbec Femto Mega |

В модели высота потолка равна 3 м. На каждом объекте расположены один трекер Tundra, ИК-метки, IMU и радиометка UWB. Четыре трекера позволяют исследовать два разных вопроса. На одном теле сравнивают согласие оценок после калибровки, на четырёх — одновременное отслеживание нескольких объектов. Одна преграда может закрыть сразу несколько трекеров. LiDAR задаёт плоскость стены. Выберите узел на [схеме](https://romantrnt.github.io/object-tracking/?lang=ru#room), чтобы увидеть его координаты и состав. В [опыте с ИК-светом](https://romantrnt.github.io/object-tracking/?lang=ru#infrared) по очереди закройте Tundra и метки. Переключатели направления меняют только рисунок.

## Сколько теряется за две секунды

| Отключено с 4 до 6 с | Пик ошибки XYZ | Пик на плоскости |
|---|---:|---:|
| [Всё работает](https://romantrnt.github.io/object-tracking/?lang=ru&case=baseline) | 5,2 мм | 11,2 мм |
| [ИК-камеры](https://romantrnt.github.io/object-tracking/?lang=ru&case=cameras) | 10,1 мм | 21,9 мм |
| [Lighthouse](https://romantrnt.github.io/object-tracking/?lang=ru&case=lighthouse) | 5,7 мм | 12,7 мм |
| [Вся оптика](https://romantrnt.github.io/object-tracking/?lang=ru&case=blackout) | 330,9 мм | 658,0 мм |
| [Оптика и UWB](https://romantrnt.github.io/object-tracking/?lang=ru&case=inertial) | 605,9 мм | 1001,2 мм |
| [Все четыре входа](https://romantrnt.github.io/object-tracking/?lang=ru&case=hold) | 1231,5 мм | 6008,1 мм |

![Возврат оптики, шаг две миллисекунды](docs/figures/recovery-RU.png)

Внутри системы расчёт продолжается даже при остановке вывода. Пик 658 мм возникает на 5,996 с в скрытом интервале. На 6,008 с вывод уже разрешён, а ошибка кончика ещё 97 мм. На стене виден промах на 192,9 мм. Через 8 мс кончик возвращается в допуск, но точка на стене всё ещё смещена на 26,3 мм.

Откройте [сравнение длительностей](https://romantrnt.github.io/object-tracking/?lang=ru#results). При 100 мс пик XYZ равен 9,4 мм, но вывод пропадает на 38 мс. При 250 мс пик достигает 25,2 мм. Одним критерием измеряют точность, другим — непрерывность. UWB здесь даёт синтетические поправки положения. Физика прохождения сигнала через ткань и людей не моделируется.

## От позы до стены

Положение опорной точки **C** и поворот **R** определяют кончик **P = C + Rr**, где **r** измеряют при калибровке. Поверните предмет [вокруг продольной оси](https://romantrnt.github.io/object-tracking/?lang=ru#geometry). Боковая метка перемещается, а луч сохраняет направление. Ошибка направления в 1° на расстоянии 2 м даёт около 35 мм промаха при перпендикулярном наведении.

[Опоздавшую поправку](https://romantrnt.github.io/object-tracking/?lang=ru#timing) применяют к состоянию на момент замера. Затем повторяют записанные шаги IMU до настоящего времени. Прогноз к моменту показа и сглаживание штриха выполняют отдельно. При возобновлении вывода нужен новый штрих. Пример передачи в TouchDesigner по OSC описан на с. 15 и 22. Симулятор воспроизводит поток данных программно. Для подключения физических датчиков нужны их драйверы.

## Как повторить

Скачайте репозиторий и откройте [dist/index.html](dist/index.html) локально. Клавиша пробела останавливает сцену. Нажмите на время события, скопируйте ссылку или скачайте CSV со всеми 6001 отсчётами. В [журнале](docs/events.json) единица индекса равна 2 мс, −1 означает отсутствие события.

Для встроенных опытов сохраните `index.html` и [lab.html](dist/lab.html) в одной папке. Во втором файле можно отдельно посмотреть сообщения обоих приборов и пересчитать привязку без сети. Команда `python3 docs/room_trials.py` сверяет исходные данные. [Браузерный каталог](catalog/README.md) собирается отдельно из зафиксированной версии публичного vault.

Для пересборки нужны Rust, Node.js и Python 3. [Протокол измерений](docs/fieldwork.md) описывает независимый эталон, проверку углов и погрешность часов. [Обзор со схемами и разбором статей](README.md) дополняет [библиографию](sources.json).

```sh
rustup target add wasm32-unknown-unknown
python3 -m pip install -r docs/requirements.txt
sh docs/reproduce.sh
```
