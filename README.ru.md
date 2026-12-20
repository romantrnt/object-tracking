[English](README.md) | [**Русский**](README.ru.md) | [简体中文](README.zh-CN.md)

<img src="docs/figures/mark.svg" align="right" width="93" alt="">

# Object Tracking

[Интерактивное исследование](https://romantrnt.github.io/object-tracking/?lang=ru)    ·    [Технический отчёт](https://romantrnt.github.io/object-tracking/Object-Tracking-RU.pdf)    ·    [Основная публикация](https://github.com/romantrnt/object-tracking/tree/main)    ·    [Открыть лабораторию](https://romantrnt.github.io/object-tracking/research/?lang=ru)

В модели **OT-42** уходит в 3,87 с и возвращается через 20 мс. Координаты поступают в приложение только в 4,00 с. Всё это время **OT-17** продолжает рисовать. Оба сообщения можно посмотреть с шагом 10 мс.

В браузере можно перейти от записи опыта к данным, открыть код и посмотреть сохранённые результаты расчётов. В основном исследовании можно воспроизвести оба потока и пересчитать привязку. Python и просмотр записей в Rerun требуют локального запуска.

[Граф заметок](https://romantrnt.github.io/object-tracking/research/?lang=ru#map) · [Блокноты](https://romantrnt.github.io/object-tracking/research/?lang=ru#books) · [Файлы](https://romantrnt.github.io/object-tracking/research/?lang=ru#files)

[Запись для браузера](vault/lab/replay/index.html) · [Начало работы](vault/Start%20Here.md) · [Лабораторный журнал](vault/Lab%20Notebook.md) · [Источники](vault/Evidence/Sources.md) · [Повторить расчёты](vault/lab/README.md) · [Внешние данные](vault/lab/DATA.md)

[**Открыть оба потока**](https://romantrnt.github.io/object-tracking/lab.html?lang=ru&trial=visits-first&k=399) · [Как из 48 файлов получены 32 таблицы](https://github.com/romantrnt/object-tracking/blob/55d8948f153398591bfaacbcddb11201b8139419/docs/bounds.ru.md#visits) · [Данные к страницам 77–92 отчёта](vault/Evidence/Public%20edition.md)

После распаковки откройте **vault/lab/replay/index.html** в браузере. Переместите курсор через 3,87 с, откройте оба сообщения и поменяйте местами уходящий и оставшийся прибор. Все 14 записей доступны без сети.

![Два луча и независимые состояния приборов](vault/lab/results/PL-005/figures/room-pair-RU.svg)

*DP-001 · Синтетический опыт, 4,27 с. Число после ID обозначает номер визита. Бледные линии показывают более поздние штрихи записи. Рисовать разрешено только по текущим данным. Стена расположена при Y = 10 м.*

## Как открыть лабораторию

1. [Скачать ветку research](https://github.com/romantrnt/object-tracking/archive/refs/heads/research.zip) и распаковать архив либо получить через Git. Сохраните структуру папок.
2. В Obsidian выберите **Открыть папку как хранилище** и укажите **vault/**. Откройте **Start Here**. Английские заметки используют обычные ссылки и локальные рисунки. Сторонние плагины не требуются.
3. В браузере используйте таблицу ниже. GitHub открывает ссылки Markdown, а внутренние ссылки в двойных скобках и встроенные рисунки удобнее смотреть в Obsidian.

```bash
git clone --depth 1 --single-branch --branch research https://github.com/romantrnt/object-tracking.git object-tracking-research
cd object-tracking-research/vault/lab
python3 run.py verify
python3 experiments/paired/test_wire.py
```

Обе проверки используют стандартную библиотеку Python 3.11+. Запускайте до редактирования. Первая сверяет контрольные суммы и ссылки, вторая проверяет идентичность, время и геометрию. Для независимого расчёта в Linux продолжите в том же каталоге.

```bash
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python run.py smoke
python run.py pair
```

Первый расчёт воспроизводит 128 пиков ошибки при перекрытии. При чистых дальностях только **1 из 32** прогонов удержал максимум ошибки кончика в пределах 20 мм. Далее проверяются 25 600 сообщений с ID. Полный парный эксперимент описан в руководстве.

## Выберите вопрос

| Вопрос | Заметка | Данные и код |
|---|---|---|
| Как получатель различает приборы? | [ID прибора, сеанс, время позы, кнопка и штрих](vault/Methods/Device%20identity.md) | [wire.py](vault/lab/experiments/paired/wire.py) |
| Что происходит со вторым прибором при выходе первого? | [Сравнение с одиночным режимом](vault/Trials/Two%20independent%20outputs.md) | [DP-001](vault/lab/results/DP-001/parity.csv) |
| Виден ли код при пересечении? | [Экспозиция, привязка и геометрия](vault/Trials/Optical%20code%20budget.md) | [OpenCV · AprilTag](vault/lab/experiments/markers/transfer.md) |
| Какие данные успевают на экран? | [Очередь и прогноз на 10 мс](vault/Methods/Presentation%20time.md) | [DX-001](vault/lab/results/DX-001/summary.csv) |
| Верна ли привязка к комнате? | [Четыре опоры и 27 независимых точек](vault/Methods/Check%20points.md) | [GR-001](vault/lab/results/GR-001/expected.csv) |
| Что меняет привязка к реперу? | [4 320 измеренных положений наконечника](vault/Methods/Three%20touches.md) | [TF-001](vault/lab/results/TF-001/paired.csv) |
| Доступны ли гнёзда для щупа? | [Оснастка и расчётный зазор](vault/Trials/Shaft%20clearance.md) | [TR-001](vault/lab/results/TR-001/robust.csv) |
| Что меняет давность калибровки? | [111 часов покоя](vault/Trials/Stationary%20drift.md) | [BA-001](vault/lab/results/BA-001/stats.csv) |
| Помогает ли уточнение изображения? | [Расфокусировка и реальная сетка 88 мм](vault/Trials/Blur%20at%20the%20wall.md) | [YG-001](vault/lab/results/YG-001/matched.csv) |
| Можно ли узнать прибор по радиосигналу? | [Два отражения без привязки](vault/Evidence/Anonymous%20motion.md) | [BR-001](vault/lab/results/BR-001/anonymous.csv) |
| Насколько важна последовательность пакетов? | [32 сочетания новых мест и участников](vault/Trials/Packet%20order.md) | [SQ-001](vault/lab/results/SQ-001/pairs.csv) |
| Поможет ли сигнал Wi-Fi? | [Перенос между комнатами и цена общего запрета](vault/Evidence/Radio%20images.md) | [PC-001](vault/lab/results/PC-001/summary.csv) |
| Что проверить на стенде? | [Эталон, повторный монтаж, потеря и возврат](vault/Evidence/Field%20protocol.md) | [SYNTHETIC](vault/lab/results/field/observations-SYNTHETIC.csv) |

[Главы JupyterLab](vault/lab/notebooks/00-Index.ipynb) · [Снимки из программ](vault/Instrument%20gallery.md) · [Запись Rerun](vault/lab/results/PL-002/rerun/pair.rrd) · [MuJoCo, Rerun и WASM](vault/lab/README.md#instruments)

## Состав архива

В журнале сохранён ход работы. Отдельно отмечены восстановленная история, новые синтетические опыты и повторный анализ внешних измерений. Максимум 20 мм остаётся целевой границей. Порог 50 мм для стены исследовательский. Подтверждения на стенде пока нет.

В переносимую копию входят код, расчёты, исполненные блокноты, сцены, рисунки, записи и журналы. Исходные наборы, сторонние статьи и отдельные тяжёлые записи загружаются у авторов. В карточках указаны страницы и условия. С разрешённой копией той же версии PDF можно восстановить выделения локально. Соблюдайте условия и авторство каждого источника.

[Исходная версия 5e98fcf](https://github.com/romantrnt/object-tracking/tree/5e98fcf37e4c6dd621b0ee91a004971c18347181) · [Отличия копии](vault/lab/history/README.md) · [Загрузка и сверка](vault/lab/DATA.md) · [Авторство](vault/lab/README.md#attribution)
