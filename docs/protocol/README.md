# Протокол выполнения лабораторной работы № 7

**Процедурная генерация уровней** · Дисциплина «Игровой искусственный интеллект» · Печенов В. В., ИВТ‑465

Цель работы — автоматически строить клеточные карты уровней и сравнить их по проходимости, связности и времени генерации. Реализованы двоичное разбиение пространства (**BSP**), клеточный автомат (**CA**) и дополнительный вариант автомата с соединением изолированных областей (`ca_connected`). Каждый вариант проверен на **100 картах**, всего исследовано **300 генераций**.

**Результат.** У BSP и CA с соединением все 100 карт проходимы и полностью связны. У исходного CA проходимы **93 из 100**, полностью связны **25 из 100**. Дополнительные коридоры повысили связность пещер, а среднее время генерации в сохранённом прогоне выросло с **0,926 до 4,896 мс**. [Сводная таблица][summary]

[Алгоритмы](#2-алгоритмы-генерации) · [Проверка карты](#3-проходимость-и-связность) · [Результаты эксперимента](#5-результаты-эксперимента) · [Структура реализации](#7-структура-реализации) · [Требования задания](../requirements.md) · [Отчёт PDF](../report.pdf)

## 1. Постановка задачи и представление карты

Процедурная генерация (Procedural Content Generation, **PCG**) формирует содержимое уровня по алгоритму и набору параметров. В работе карта хранится как массив `grid` из **48 строк по 64 клетки**. Значение `WALL = 1` обозначает стену, `FLOOR = 0` — пол. Координаты клетки в массиве и в результатах проверки записываются как `(строка, столбец)`, начиная с нуля. Переменная `y` обозначает строку, `x` — столбец. [Обозначения клеток][cell-values] · [Размеры и параметры эксперимента][saved-settings]

`seed` — начальное число генератора псевдослучайных чисел. При одинаковом алгоритме, настройках и начальном числе получается одинаковая карта. В BSP используется локальный `random.Random(seed)`, в клеточном автомате — локальный `np.random.default_rng(seed)` из NumPy. Для сравнения каждому варианту заданы одинаковые последовательности `seed = 0…99`. [Инициализация BSP][bsp-init] · [Инициализация CA][ca-init] · [Тесты повторяемости][test-reproduce]

## 2. Алгоритмы генерации

### Двоичное разбиение пространства

BSP (Binary Space Partitioning) делит исходный прямоугольник на две области и повторяет деление для каждой полученной области. `Leaf` хранит координаты и размеры прямоугольника, ссылки на две дочерние области и центр комнаты. Длинный размер вытянутой области делится на две части, для близких ширины и высоты направление выбирается случайно. Параметр `min_leaf = 10` задаёт минимальную длину каждой части по оси разреза, `depth = 5` — максимум раундов деления. [Выбор направления и разреза][bsp-split] · [Формирование дерева][bsp-init]

В конечных областях вырезаются прямоугольные комнаты размером от **4×4** с отступом от края области. При обратном обходе дерева каждая пара соседних поддеревьев соединяется Г-образным коридором шириной в одну клетку. Связность создаётся поэтапно. К моменту соединения двух поддеревьев комнаты внутри каждого из них уже соединены. [Вырезание комнаты][bsp-room] · [Прокладка коридоров и обход дерева][bsp-corridor]

![Уровень BSP с seed=0. Прямоугольные комнаты соединены узкими коридорами](../../results/levels/bsp_0.png)

На карте с `seed=0` доступны все **1 254 клетки пола**. Зелёная точка обозначает старт, красная — финиш, бирюзовая линия — кратчайший маршрут длиной **107 шагов**. [Строка измерений для BSP, seed=0][bsp-zero] · [Галерея BSP](../../results/gallery_bsp.png)

### Клеточный автомат

CA (Cellular Automaton) изменяет состояние каждой клетки по соседним клеткам. В начале вероятность стены в каждой клетке равна `fill = 0,45`, внешняя рамка принудительно закрывается. Выполняется `iterations = 5` синхронных обновлений. Все новые состояния одного раунда вычисляются из предыдущей карты. [Начальное случайное поле][ca-init]

Для каждого положения `neigh` хранит количество стен среди **восьми** соседей, включая диагонали. Правило `B5678/S45678` означает, что `birth = 5` — минимальное число соседних стен для появления новой стены, а `survive = 4` — минимум для сохранения прежней стены. Например, клетка пола с пятью соседними стенами становится стеной, а клетка стены с четырьмя остаётся стеной. Рамка восстанавливается после каждого обновления. В результате образуются пещеры с неровными границами, которые могут оказаться изолированными. [Подсчёт соседей и обновление][ca-update] · [Тест одного шага автомата][test-ca] · [Галерея CA](../../results/gallery_ca.png)

## 3. Проходимость и связность

Обход в ширину (**BFS**, Breadth-First Search) проверяет карту при движении по четырём соседям: вверх, вниз, влево и вправо. Стартом выбирается первая клетка пола при просмотре массива по строкам. BFS использует очередь и заполняет `dist` — массив кратчайших расстояний до старта. У старта расстояние 0, непосещённые клетки имеют значение −1. Первое посещение клетки даёт кратчайшее расстояние, потому что все переходы стоят один шаг. В качестве финиша выбирается достижимая клетка с максимальным расстоянием. При равенстве выбирается первая в порядке строк. [Проверка сетки и выбор старта][grid-start] · [Цикл BFS][bfs-loop] · [Выбор финиша и измерения][bfs-metrics]

| Показатель | Расчёт и смысл |
|---|---|
| Доля пола `floor_ratio` | `floor_cells / (ширина × высота)`, где `floor_cells` — число клеток пола. Показатель описывает, сколько места в карте занято полом. |
| Доступная доля пола `reach_ratio` | `reached / floor_cells`, где `reached` — число клеток, посещённых из старта. Для карты без пола доля равна 0. |
| Длина кратчайшего пути `path_len` | Расстояние в шагах от старта до выбранного финиша. `shortest_path()` идёт от финиша к соседу с расстоянием на единицу меньше, затем разворачивает цепочку клеток. Например, 70 шагов соответствуют 71 клетке маршрута. |
| Компоненты `components` | Группы клеток пола, внутри которых можно перемещаться по вертикали и горизонтали. Новый обход начинается на каждой ещё не посещённой клетке пола. |
| Проходимость `playable` | Доступно не менее **60%** всего пола, а маршрут до финиша составляет не менее **20 шагов**. |
| Полная связность `fully_connected` | На карте есть пол, и из старта доступны **100%** его клеток. В этом случае весь пол образует одну компоненту. |

Поскольку финиш выбирается среди достижимых клеток, маршрут может существовать и на карте с изолированными областями. [Обход компонент][bfs-components] · [Восстановление маршрута][bfs-path] · [Вычисление показателей в эксперименте][stats-map] · [Тест маршрута с известным ответом][test-bfs]

## 4. Восстановление связности пещер

Вариант `ca_connected` использует исходную карту клеточного автомата и создаёт её копию. Функция `connect_components()` находит группы пола, выбирает первую клетку самой большой группы как опорную и соединяет её с первой клеткой каждой группы. Коридор прокладывается сначала по строке, затем по столбцу. Клетки маршрута переводятся в пол, прежние клетки пола сохраняются. Если исходная карта состоит целиком из стен, открывается её внутренняя область с сохранением внешней рамки. [Выбор опорной клетки и случай пустой карты][repair-groups] · [Прокладка коридоров][repair-corridors] · [Тест сохранения пола][test-repair]

### Изменение карты при seed=0

| Исходная карта CA | Карта после соединения |
|---|---|
| ![CA, seed=0. Оранжевые участки пола отделены от старта](../../results/levels/ca_0.png) | ![CA с коридорами, seed=0. Все участки пола доступны](../../results/levels/ca_connected_0.png) |

Светлый цвет обозначает доступный пол, оранжевый — пол вне компоненты старта, тёмный — стены. До соединения получены четыре компоненты размером **1 107, 402, 15 и 140 клеток**. Опора и старт находятся в точке `(1, 13)`. Доступная доля составляет `1 107 / 1 664 ≈ 66,5%`, маршрут до `(45, 21)` — **70 шагов**. Карта проходит оба заданных порога, хотя содержит изолированный пол.

Коридоры добавили **63 клетки пола**. Все **1 727 клеток** вошли в одну компоненту. Финиш выбирается заново и теперь находится в `(44, 44)`, поэтому длина **102 шага** относится к этой паре старта и финиша. [Измерения исходной карты][ca-examples] · [Измерения карты с коридорами][fixed-examples] · [Галерея восстановленных пещер](../../results/gallery_ca_connected.png)

## 5. Результаты эксперимента

Для каждого варианта один раз сгенерировано по 100 карт размером 64×48 при `seed = 0…99`. `gen_ms` — время в миллисекундах от начала генерации до возврата массива. Для `ca_connected` в это время входит соединение областей. Измерение останавливается до BFS и отрисовки. После генерации сохраняются показатели карты и контрольная сумма SHA-256 — цифровой отпечаток массива клеток. [Выбор вариантов][stats-variants] · [Измерение времени][stats-timing] · [Построчные измерения][stats-map] · [Сводка и параметры прогона][stats-summary]

| Вариант | Проходимых | Полностью связных | Доля пола, среднее | Доступная доля пола, среднее ± σ | Путь, шаги, среднее | Время, мс, среднее ± σ |
|---|---:|---:|---:|---:|---:|---:|
| BSP | 100% | 100% | 0,365 | 1,000 ± 0,000 | 101,21 | 0,136 ± 0,071 |
| CA | 93% | 25% | 0,591 | 0,902 ± 0,234 | 85,26 | 0,926 ± 0,074 |
| CA с коридорами | 100% | 100% | 0,602 | 1,000 ± 0,000 | 96,51 | 4,896 ± 0,303 |

Среднее для каждого показателя равно `Σ xᵢ / N`, где `xᵢ` — результат одной карты, `N = 100`. Стандартное отклонение `σ` вычисляется как `√(Σ (xᵢ − среднее)² / N)`. Оно показывает разброс карт по соответствующему показателю в тех же единицах. Параметр `ddof=0` означает, что делитель равен полному числу карт `N`. [Агрегация измерений][stats-summary] · [Точные значения в CSV][summary] · [Размеры, версии и критерии][stats-settings]

![Сравнение вариантов. Слева процент проходимых карт, в центре доступная доля пола, справа время генерации](../../results/comparison.png)

На всех панелях по горизонтали отложены варианты `bsp`, `ca` и `ca_connected`. Левая панель отражает долю проходимых карт в процентах. Средняя — среднюю доступную долю от 0 до 1. Правая — среднее время генерации в миллисекундах. Чёрные отрезки на средней и правой панелях соответствуют среднему плюс-минус одно стандартное отклонение. Верхний конец отрезка у CA на средней панели может выходить за 1 при построении `среднее + σ`. У каждой отдельной карты доля ограничена единицей. [Построение трёх панелей][compare-figure]

У исходного CA **68 карт** выполнили порог проходимости, сохранив изолированные области. После соединения все карты стали полностью связными, однако дополнительные прямые коридоры изменили форму пещер, а время выросло. BSP в этом эксперименте оказался самым быстрым из трёх вариантов. Замеры относятся к сохранённому локальному прогону с указанными параметрами. [Сохранённые условия замера][saved-settings]

## 6. Визуализация и проверка

По каждому варианту сохранены десять карт, `seed = 0…9`. Формат **NPY** хранит исходные числовые массивы NumPy, **PNG** — изображения с маршрутом и цветовым выделением достижимости. Интерактивный просмотрщик pygame использует те же генераторы и тот же валидатор. [Отрисовка маршрута][render-map] · [Сохранение PNG и NPY][render-files] · [Галереи][render-gallery]

![Фактический кадр окна pygame. CA при seed=1 содержит короткий маршрут и большую недоступную область](../../results/viewer-ca-seed1.png)

В окне выбран исходный CA с `seed=1`. От старта доступны **25 из 1 664 клеток** пола, то есть около **1,5%** (`reach`). Маршрут (`path`) составляет **10 шагов**. Карта ниже обоих порогов проходимости. Снимок получен из работающего просмотрщика после переключения алгоритма и начального числа. [Обработка клавиш][viewer-events] · [Отрисовка и счётчики][viewer-draw] · [Сохранённое измерение для seed=1][ca-examples]

Видеозапись из релиза содержит 30 карт, воспроизведение маршрутов и итоговую таблицу. Для каждой карты отведено 30 кадров, ещё 70 кадров занимает итоговая таблица. При частоте 10 кадров в секунду длительность равна `(30 × 30 + 70) / 10 = 97` секундам. [Отрисовка кадров][video-frame] · [Формирование видео][video-export] · [Параметры записи][video-manifest] · [Видео в релизе проекта][release-video]

Повторная генерация воспроизвела контрольные суммы и метрики карт всех **300 испытаний**. Аудит сверил **30 пар NPY и PNG** и сводные значения. При дополнительном прогоне модуля отрисовки по двум начальным числам на вариант все шесть массивов совпали с опубликованными. Измеренное время генерации в таблице относится к исходному прогону. [Проверка отдельных карт][audit-grids] · [Проверка сводки][audit-summary] · [Тесты повторяемости и связности][test-reproduce] · [Автоматические проверки GitHub Actions][ci]

## 7. Структура реализации

| Файл проекта | Назначение и ключевые участки |
|---|---|
| [`src/pcg/__init__.py`][cell-values] | Общее кодирование стен и пола. |
| [`src/pcg/bsp.py`][bsp-init] | Двоичное деление карты. [Разрез][bsp-split] · [Комната][bsp-room] · [Коридоры][bsp-corridor] |
| [`src/pcg/cellular.py`][ca-init] | Начальное случайное поле и [синхронное обновление клеток][ca-update]. |
| [`src/pcg/validator.py`][bfs-loop] | [Выбор старта][grid-start], обход в ширину, [пороги и финиш][bfs-metrics], [компоненты][bfs-components] и [маршрут][bfs-path]. |
| [`src/pcg/repair.py`][repair-groups] | Выбор опоры и [соединение пещер][repair-corridors]. |
| [`src/pcg/stats.py`][stats-timing] | Замер генерации, [метрики одной карты][stats-map] и [сводка][stats-summary]. |
| [`src/pcg/render.py`][render-map] | [Сохранение карт][render-files] и [построение галерей][render-gallery]. |
| [`src/pcg/viewer.py`][viewer-events] | Управление интерактивным окном и [отрисовка результата][viewer-draw]. |
| [`src/pcg/audit.py`][audit-grids] | Повторная генерация, сверка карт и [пересчёт сводки][audit-summary]. |
| [`tests/test_pcg.py`][test-reproduce] | Тесты генерации и связности. [Проверка BFS][test-bfs] · [Один шаг CA][test-ca] · [Сохранение пола при соединении][test-repair] |
| [`tools/build_report.py`][compare-figure] | Сравнительный график по CSV и [сохранение отчёта][report-export]. |
| [`tools/record_demo.py`][video-export] | Сборка видео из [кадров карт и маршрутов][video-frame]. |
| [`pyproject.toml`][deps], [`results/experiment.json`][saved-settings] | Зависимости Python-проекта и параметры сохранённого эксперимента. |

Эксперимент выполнен в Python. В репозитории также сохранён [стартовый файл альтернативного варианта Unity][unity-starter].

## 8. Воспроизведение

Установка окружения приведена в [основном README](../../README.md#запуск). Из корня проекта в PowerShell выполняются команды:

```powershell
.\.venv\Scripts\python.exe -m pcg.audit
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m pcg.viewer
```

Стрелки влево и вправо меняют начальное число `seed`, `Tab` переключает генератор, `Esc` закрывает окно. Команда `pcg.render --gen all --seeds 10` сохраняет карты и галереи. Команда `pcg.stats --gen all --n 100` формирует новые CSV и сводную таблицу, включая повторный замер времени. [Параметры отрисовки][render-files] · [Параметры эксперимента][stats-summary]

[cell-values]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/__init__.py#L1-L4
[bsp-split]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/bsp.py#L11-L39
[bsp-init]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/bsp.py#L42-L60
[bsp-room]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/bsp.py#L62-L67
[bsp-corridor]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/bsp.py#L70-L94
[ca-init]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/cellular.py#L8-L21
[ca-update]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/cellular.py#L22-L33
[grid-start]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/validator.py#L10-L20
[bfs-loop]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/validator.py#L23-L47
[bfs-metrics]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/validator.py#L48-L63
[bfs-components]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/validator.py#L66-L87
[bfs-path]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/validator.py#L90-L103
[repair-groups]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/repair.py#L8-L17
[repair-corridors]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/repair.py#L18-L30
[stats-variants]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/stats.py#L16-L20
[stats-timing]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/stats.py#L21-L33
[stats-map]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/stats.py#L34-L55
[stats-summary]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/stats.py#L58-L81
[stats-settings]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/stats.py#L82-L100
[saved-settings]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/experiment.json#L6-L26
[bsp-zero]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/stats_bsp.csv?plain=1#L1-L2
[ca-examples]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/stats_ca.csv?plain=1#L1-L3
[fixed-examples]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/stats_ca_connected.csv?plain=1#L1-L3
[summary]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/summary.csv?plain=1#L1-L4
[render-map]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/render.py#L21-L37
[render-files]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/render.py#L40-L57
[render-gallery]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/render.py#L58-L73
[viewer-events]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/viewer.py#L10-L34
[viewer-draw]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/viewer.py#L35-L56
[audit-grids]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/audit.py#L15-L44
[audit-summary]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/src/pcg/audit.py#L45-L51
[test-reproduce]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tests/test_pcg.py#L9-L35
[test-bfs]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tests/test_pcg.py#L37-L55
[test-ca]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tests/test_pcg.py#L58-L69
[test-repair]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tests/test_pcg.py#L71-L78
[compare-figure]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tools/build_report.py#L26-L47
[report-export]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tools/build_report.py#L270-L292
[video-frame]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tools/record_demo.py#L22-L71
[video-export]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/tools/record_demo.py#L74-L129
[video-manifest]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/results/video.json#L1-L13
[deps]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/pyproject.toml#L1-L14
[ci]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/.github/workflows/ci.yml#L11-L26
[unity-starter]: https://github.com/VladimirPechenov/lab07-pcg-levels/blob/f0b35b1801a0dbf905082f4db43474ce5af07315/unity/starter/_Project/Scripts/PCG/DungeonGenerator.cs#L6-L24
[release-video]: https://github.com/VladimirPechenov/lab07-pcg-levels/releases/download/v1.0/lab07_demo.mp4
