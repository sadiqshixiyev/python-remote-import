# Удалённый импорт модулей и пакетов в Python

Лабораторная работа по [инструкции преподавателя](https://gist.github.com/nzhukov/919cd2864a4828f65625fb3f5cea7cec).

Цель работы — научить Python загружать исходный код по HTTP и HTTPS при обычном вызове `import`. Для проверки использованы отдельный модуль `myremotemodule` и пакет `geometry`. Пакет вычисляет площади круга и прямоугольника.

## Быстрый запуск

Проверено на Python 3.12. Из корня репозитория установите зависимости и запустите демонстрацию.

```bash
python -m pip install -r requirements.txt
python main.py --local
```

Программа сама запустит HTTP-сервер на свободном порту, импортирует файлы из `rootserver` по HTTP и остановит сервер. После установки зависимостей интернет для этого режима не нужен. В конце появятся результаты вычислений `28.27` и `20`.

## Запуск с GitHub

```bash
python main.py --github
```

Программа скачает исходные файлы из [проверенной версии пакета](https://github.com/sadiqshixiyev/python-remote-import/tree/f200d2c2776d5b5c8ae571e2a5e2410067553f2a/rootserver). При тайм-ауте загрузчик повторит запрос один раз, увеличив время ожидания данных с 15 до 30 секунд. Если GitHub по-прежнему недоступен, запустите `python main.py --local`.

Для другого сервера передайте его адрес командой `python main.py URL`. Загрузчик выполняет полученный код, поэтому указывайте только доверенный источник.

## Как работает импорт

1. [activation_script.py](activation_script.py) регистрирует функцию `url_hook` в списке `sys.path_hooks`. Для адресов HTTP и HTTPS функция возвращает объект `URLFinder`.
2. [main.py](main.py) пробует импортировать `myremotemodule` до добавления адреса сервера. Python выдаёт `ModuleNotFoundError`, поскольку каталог `rootserver` не входит в путь поиска.
3. После добавления URL в `sys.path` поисковик проверяет сначала файл `имя/__init__.py`, затем `имя.py`. Ответ 404 для первого пути ожидаем, если запрошен отдельный модуль.
4. `URLLoader` получает исходный код через `requests` и выполняет его в пространстве имён модуля. При недоступности сервера загрузчик выдаёт `ImportError` с адресом и причиной сбоя.
5. Для пакета `spec_from_loader` получает параметр `is_package=True`. В `submodule_search_locations` записывается URL каталога пакета. Благодаря этому относительные импорты в [geometry/__init__.py](rootserver/geometry/__init__.py) находят файлы `circle.py` и `rectangle.py` на том же сервере.

## Повторение опыта на локальном сервере

В первом терминале запустите сервер из корня репозитория.

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory rootserver
```

Во втором терминале из того же каталога выполните `python main.py`. Для пошаговой проверки можно запустить `python -i activation_script.py` и ввести команды по очереди.

```pycon
>>> import myremotemodule
Traceback (most recent call last):
    ...
ModuleNotFoundError: No module named 'myremotemodule'
>>> sys.path.append("http://127.0.0.1:8000")
>>> import myremotemodule
>>> myremotemodule.myfoo()
sadiqshixiyev's module is imported
>>> import geometry
>>> round(geometry.circle_area(3), 2)
28.27
>>> from geometry.rectangle import rectangle_area
>>> rectangle_area(4, 5)
20
```

## Результаты

### Локальный сервер

После добавления адреса в путь поиска импорт прошёл успешно. Значения `__file__` указывают на HTTP-адреса всех четырёх исходных файлов.

![Журнал запуска с локального сервера](screenshots/local.png)

### GitHub

При загрузке с GitHub адреса файлов изменились на `https://raw.githubusercontent.com/…`. Результаты вычислений совпали. Для круга радиуса 3 получено 9π ≈ 28,27, а для прямоугольника со сторонами 4 и 5 — 20.

![Журнал запуска с GitHub](screenshots/github.png)

### Автоматические тесты

```bash
python test_remote_import.py
```

[Тесты](test_remote_import.py) запускают собственный HTTP-сервер на свободном порту. Они проверяют импорт до и после добавления URL, загрузку пакета с относительными импортами, отсутствие файла на сервере и недоступность самого сервера. Все четыре теста прошли.

![Журнал выполнения четырёх тестов](screenshots/tests.png)
