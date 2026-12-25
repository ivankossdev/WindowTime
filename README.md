# WindowTime

[![CI](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml/badge.svg)](https://github.com/ivankossdev/WindowTime/actions/workflows/ci.yml)

Минимальные часы для рабочего стола на Python и встроенном Tkinter. Окно по центру
экрана показывает локальное время в формате `ЧЧ:ММ:СС` и обновляется точно в начале
каждой секунды.

## Возможности

- крупные моноширинные цифры без обрезки и полос прокрутки;
- обновление по границе секунды — без дрейфа и лишних перерисовок;
- окно фиксированного размера по центру экрана, закрытие по `Esc`;
- никаких сторонних runtime-зависимостей — только стандартная библиотека.

## Требования

- Python 3.10 или новее.
- Tkinter:
  - Windows и macOS: входит в официальную сборку Python;
  - Debian/Ubuntu: `sudo apt install python3-tk`;
  - Fedora: `sudo dnf install python3-tkinter`;
  - Arch: `sudo pacman -S tk`.

Если вы используете не системный Python (pyenv, uv, conda), убедитесь, что Tk установлен
для того же интерпретатора, которым будете запускать приложение.

## Установка и запуск

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e .
python -m windowtime
```

После установки доступна команда `windowtime`.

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
