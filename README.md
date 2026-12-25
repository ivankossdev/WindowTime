# WindowTime

[![CI](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml/badge.svg)](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml)

Минимальные часы для рабочего стола на Python и встроенном Tkinter. Окно по центру
экрана показывает локальное время в формате `ЧЧ:ММ:СС` и обновляется точно в начале
каждой секунды.

## Возможности

- крупные моноширинные цифры без обрезки и полос прокрутки;
- обновление по границе секунды — без дрейфа и лишних перерисовок;
- окно фиксированного размера по центру экрана, закрытие по `Esc`;
- никаких сторонних pip-зависимостей — только стандартная библиотека и системный Tk.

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

После установки доступна команда `windowtime`.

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

## Разработка

```bash
python -m pip install -e ".[dev]"
pytest -m "not gui"    # быстрые тесты без GUI
pytest                 # все тесты; GUI-тест пропустится без Tk или дисплея
ruff check .
```

На Linux GUI-тест можно запустить без реального экрана:

```bash
xvfb-run -a pytest -m gui
```

## Структура

```text
src/windowtime/
  clock.py       — форматирование времени и расчёт задержки до следующей секунды
  app.py         — окно на Tkinter
  __main__.py    — точка входа для `python -m windowtime`
tests/
  test_clock.py  — юнит-тесты чистой логики
  test_app.py    — smoke-тест окна (требует Tk и дисплей)
```

Почему Tkinter: приложению нужна одна надпись с большим шрифтом и таймер, поэтому
тяжёлая Qt-зависимость не требуется. Tkinter доступен в стандартной библиотеке и
даёт нативное окно на всех трёх основных платформах.

CI на GitHub Actions проверяет линтер и тесты на Python 3.10–3.13, а GUI-тест
запускает под Xvfb с системным Tk.
