# WindowTime

[![CI](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml/badge.svg)](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)

Минимальные часы для рабочего стола на Python и встроенном Tkinter. Окно по центру экрана
показывает локальное время в формате `ЧЧ:ММ:СС` и обновляется точно в начале каждой секунды.

![Окно WindowTime](docs/screenshot.png)

## Возможности

- крупные моноширинные цифры без обрезки и полос прокрутки;
- обновление по границе секунды — без дрейфа и лишних перерисовок;
- окно фиксированного размера по центру экрана, закрытие по `Esc`;
- меню по правому клику: «поверх всех окон», 12/24-часовой формат, размер шрифта,
  копирование времени;
- настройки сохраняются между запусками;
- иконка приложения для окна и сборок;
- никаких сторонних pip-зависимостей — только стандартная библиотека и системный Tk;
- CLI с `--version` и `--help` и понятным сообщением, если Tk не установлен;
- сборка в один исполняемый файл через PyInstaller и автоматический релизный пайплайн для
  Linux, Windows и macOS;
- установщики: `setup.exe` для Windows, DMG для macOS и `.deb` для Linux.

## Требования

- Python 3.10 или новее.
- Tkinter — см. раздел «Установка Tkinter» ниже.

## Установка Tkinter

Tkinter входит в стандартную библиотеку, но модуль `_tkinter` на Linux часто
поставляется отдельным системным пакетом. Через pip его установить нельзя:
`pip install tkinter` не работает — нужен пакетный менеджер ОС.

- **Windows и macOS**: входит в официальную сборку Python с python.org.
- **Debian и Ubuntu**:

  ```bash
  sudo apt update
  sudo apt install python3-tk
  ```

- **Fedora**:

  ```bash
  sudo dnf install python3-tkinter
  ```

- **Arch**:

  ```bash
  sudo pacman -S tk
  ```

Проверьте установку:

```bash
python -c "import tkinter; print(tkinter.TkVersion)"
```

Команда должна вывести версию Tk, например `8.6`.

Если вы используете не системный Python (pyenv, uv, conda), Tk должен быть доступен
именно этому интерпретатору. Для `.venv`, созданного на системном Python, достаточно
установить системный пакет — пересоздавать окружение не нужно.

## Установка и запуск

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e .
python -m windowtime
```

После установки доступны команда `windowtime` и те же флаги, что у модуля:

```bash
windowtime
windowtime --version
windowtime --help
```

На Windows GUI-лаунчер `windowtime` не выводит текст в консоль. Для `--version` и
`--help` используйте `windowtime-cli` или `python -m windowtime`.

### Если появилась ошибка `ModuleNotFoundError: No module named 'tkinter'`

Это значит, что Tk не установлен для текущего интерпретатора. Выполните шаги из раздела
«Установка Tkinter» выше. Затем убедитесь, что импорт работает именно в вашем окружении:

```bash
python -c "import tkinter; print(tkinter.TkVersion)"
python -c "import sys; print(sys.executable)"
```

Вторая команда должна указать на Python из `.venv`. Если пакет уже установлен, но ошибка
остаётся, проверьте, что приложение запускается тем же интерпретатором, а не системным
`python3` вне виртуального окружения.

## Управление

Меню открывается правым кликом по окну. На macOS доступны также правый клик и `Ctrl`+клик.

| Действие | Пункт меню | Горячие клавиши |
| --- | --- | --- |
| Поверх всех окон | «Поверх всех окон» | `Ctrl`+`T` |
| 12/24-часовой формат | «24-часовой формат» | `Ctrl`+`H` |
| Увеличить шрифт | «Увеличить шрифт» | `Ctrl`+`+` или `Ctrl`+`=` |
| Уменьшить шрифт | «Уменьшить шрифт» | `Ctrl`+`-` |
| Сбросить размер шрифта | «Сбросить размер шрифта» | `Ctrl`+`0` |
| Копировать время | «Копировать время» | `Ctrl`+`C` |
| Закрыть | «Закрыть» | `Esc` или `Ctrl`+`Q` |

На macOS вместо `Ctrl` используется `Command` (`⌘`).

## Настройки

Настройки сохраняются автоматически при каждом изменении:

- **Linux**: `$XDG_CONFIG_HOME/WindowTime/config.json` или
  `~/.config/WindowTime/config.json`;
- **macOS**: `~/Library/Application Support/WindowTime/config.json`;
- **Windows**: `%APPDATA%\WindowTime\config.json`.

Пример файла:

```json
{
  "always_on_top": false,
  "font_size": 72,
  "use_24h": true
}
```

- `always_on_top` — окно поверх остальных;
- `use_24h` — 24-часовой формат (иначе 12-часовой с `AM`/`PM`);
- `font_size` — размер шрифта в диапазоне 24–160.

Повреждённый или недоступный файл игнорируется: приложение запускается со значениями по
умолчанию. Удаление файла сбрасывает настройки.

## Сборка и установщики

Сначала нужно собрать standalone-версию:

```bash
python -m pip install -e ".[build]"
python -m PyInstaller --noconfirm --clean windowtime.spec
```

Результат:

- Linux: `dist/WindowTime`;
- Windows: `dist/WindowTime.exe`;
- macOS: `dist/WindowTime.app`.

Спецификация [windowtime.spec](windowtime.spec) включает в сборку иконки и ресурсы. На Linux
для сборки нужен установленный Tk; на Windows и macOS достаточно официального Python с Tk.

### Linux: .deb

```bash
python installer/build_deb.py
sudo apt install ./dist/windowtime_*.deb
```

Скрипт [installer/build_deb.py](installer/build_deb.py) собирает пакет через `dpkg-deb`:
бинарник `/usr/bin/windowtime`, `.desktop`-файл, иконку и документацию. Пакет собирается под
текущую архитектуру и зависит от `libc6` (минимальная версия определяется по среде сборки),
`libx11-6` и `zlib1g`. После установки команда `windowtime` появляется в `PATH`, а
приложение — в меню рабочего стола.

Официальные Linux-сборки собираются на Ubuntu 22.04 и требуют glibc 2.35 или новее.

### Windows: setup.exe

Нужны Windows и установленный Inno Setup 6. После сборки `WindowTime.exe`:

```powershell
.\installer\build_windows.ps1
```

Скрипт читает версию из `src\windowtime\__init__.py` и создаёт
`dist\WindowTime-<version>-setup.exe` с ярлыками, удалением и выбором языка установки.
Установка идёт в профиль пользователя, без обязательного UAC.

### macOS: DMG

```bash
bash installer/build_dmg.sh
```

Скрипт [installer/build_dmg.sh](installer/build_dmg.sh) создаёт
`dist/WindowTime-<version>-macos.dmg` с приложением и ярлыком `Applications`.

Сборка macOS идёт на Intel-раннере (`macos-15-intel`), поэтому DMG содержит x86_64-приложение;
на Apple Silicon оно запускается через Rosetta 2. Intel-раннер выбран потому, что доступность
arm64-раннеров GitHub ограничена.

Сборки не подписаны: Windows SmartScreen и macOS Gatekeeper могут предупредить при первом
запуске.

Релизный workflow публикует архивы и установщики для Linux, Windows и macOS при пуше тега
вида `v2.2.2`. Тег должен совпадать с версией в [__init__.py](src/windowtime/__init__.py):

```bash
git tag v2.2.2
git push origin v2.2.2
```

Workflow также можно запустить вручную через `workflow_dispatch`, чтобы проверить сборки
без публикации релиза.

## Разработка

```bash
python -m pip install -e ".[dev]"
pytest -m "not gui"    # быстрые тесты без GUI
pytest                 # все тесты; GUI-тест пропустится без Tk или дисплея
pytest --cov=windowtime --cov-report=term-missing
ruff check .
ruff format --check .
```

Покрытие проверяется при запуске с `--cov` и должно быть не ниже 90%. GUI-тесты помечены
маркером `gui`. На Linux их можно запустить без реального экрана:

```bash
xvfb-run -a pytest --cov=windowtime --cov-report=term-missing
```

## Структура

```text
src/windowtime/
  app.py         — окно, меню, клавиши и отрисовка времени
  cli.py         — CLI (`--version`, `--help`, запуск GUI)
  clock.py       — форматирование времени и расчёт задержки
  settings.py    — загрузка, валидация и сохранение настроек
  __main__.py    — точка входа для `python -m windowtime`
  assets/        — иконки приложения (PNG, ICO, ICNS)
tests/
  test_app.py    — GUI-тесты (требуют Tk и дисплей)
  test_cli.py    — тесты командной строки
  test_clock.py  — юнит-тесты логики времени
  test_settings.py — юнит-тесты настроек
docs/            — скриншот для README
windowtime.spec  — спецификация PyInstaller
installer/       — сборка установщиков (Inno Setup, DMG, .deb, .desktop, copyright)
.github/         — CI и релизный workflow
CHANGELOG.md     — история версий
LICENSE          — лицензия MIT
```

## CI и релизы

- CI запускается на push в ветки и на pull request и проверяет `ruff check`, форматирование,
  юнит-тесты на Ubuntu (Python 3.10–3.13), Windows и macOS (Python 3.12), а также полный
  набор тестов с покрытием, GUI-тесты, дымовой запуск standalone-сборки и сборку/установку
  `.deb` под Xvfb на Linux (Ubuntu 22.04). На тегах CI не запускается, чтобы не дублировать
  релизный workflow.
- Релизный workflow по тегу `v*` собирает исполняемые файлы на трёх ОС, проверяет совпадение
  тега и версии и создаёт GitHub Release с архивами и установщиками. macOS-джобы используют
  Intel-раннер `macos-15-intel`, так как arm64-раннеры GitHub периодически недоступны.

История изменений — в [CHANGELOG.md](CHANGELOG.md).

## Почему Tkinter

Приложению нужна одна надпись с большим шрифтом и таймер, поэтому тяжёлая Qt-зависимость
не требуется. Tkinter доступен в стандартной библиотеке и даёт нативное окно на всех трёх
основных платформах.

## Лицензия

MIT — см. [LICENSE](LICENSE).
