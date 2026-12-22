# SABLE MultiProtocol Radio

USB-радиоблок для Raspberry Pi 4. CP2108 объединяет три независимых радиоинтерфейса и сервисный UART. Питание только от внешнего источника 12 В. USB-C используется для связи и детектирования подключения.

**A03 · Шаг 12 · Разводка продолжается.** На плате размещены 104 из 264 позиций схемы. Остаются четыре разрыва общих шин P4V0 и 3V3_DIG между блоками. В это число не входят цепи к 160 ещё не размещённым компонентам. Проект пока не готов к изготовлению.

![Фрагменты платы с локальной разводкой радиоканалов](docs/SABLE-A03-RF12.png)

| Порт | Назначение | Модуль | Антенный разъём |
|---|---|---|---|
| UART0 | Zigbee Coordinator | MGM240PB32VNN3 · U15 | J4 |
| UART1 | Thread RCP | MGM240PB32VNN3 · U19 | J5 |
| UART2 | Z-Wave 800 US LR | ZGM230SB27HGN3 · U23 | J6 |
| UART3 | Сервисный порт 3,3 В | Колодка 2×5 с ключом | — |

## Работа с платой

Откройте [SABLE-A03-09.kicad_pro](project/SABLE-A03-09.kicad_pro) в KiCad 10 из полного клона репозитория. Суффикс 09 соответствует ревизии схемы. Текущий этап разводки указан выше. Локальные библиотеки входят в каталог проекта.

- [Плата](project/SABLE-A03-09.kicad_pcb) · [Схема](project/SABLE-A03-09.kicad_sch) · [Состав](project/BOM.csv) · [Связи](project/Connections.csv)
- [Шаг 12 и распиновка SWD](docs/design/Step12.md) · [Стек и геометрия](docs/design/Step11.md) · [История решений](docs/design/)
- [ВЧ-аудит](docs/rf/SABLE-A03-RF10.pdf) · [Калькулятор для локального запуска](docs/rf/SABLE-RF-Lab.html) · [Матрица испытаний](docs/rf/RF-matrix.csv)
- [ERC](checks/ERC12.txt) · [DRC](checks/DRC12.txt) · [Сверка с полной схемой](checks/Parity12.txt) · [Проверки связей](checks/Checks12.txt)

Документы предыдущих шагов отражают состояние на дату создания. Для размещения и распиновки используйте актуальные исходники KiCad. Выбор каналов, расположение антенн и укладка коаксиала остаются до испытаний с эталонными устройствами.

## Проверка из корня репозитория

Для Linux с KiCad 10, системным Python с модулем pcbnew и стандартными библиотеками KiCad в /usr/share/kicad.

~~~sh
mkdir -p build
kicad-cli sch erc project/SABLE-A03-09.kicad_sch -o build/ERC.txt
kicad-cli sch export netlist --format kicadxml project/SABLE-A03-09.kicad_sch -o build/net.xml
/usr/bin/python3 tools/check_rf.py build/net.xml project
/usr/bin/python3 tools/verify12.py
kicad-cli pcb drc --refill-zones --schematic-parity project/SABLE-A03-09.kicad_pcb -o build/Parity.txt
~~~

Сравните отчёт с [базовым состоянием шага 12](checks/Parity12.txt). Скрипт verify12.py проверяет только позиции из Placement12.csv. Для расчёта импеданса в tools/cpwg.py нужны NumPy и SciPy.

## Следующий этап

Ввод 12 В, защита, преобразователь 4 В, цифровой LT3045, супервизор и распределение питания. Сохранить место под USB-C, мост CP2108 и сервисную колодку.
