"""Запуск: python main.py [--local | --github | URL]."""

import argparse
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from activation_script import activate

GITHUB_URL = (
    "https://raw.githubusercontent.com/sadiqshixiyev/python-remote-import/"
    "f200d2c2776d5b5c8ae571e2a5e2410067553f2a/rootserver"
)


class DemoHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        # Программа сама выводит адреса загруженных файлов.
        pass


def run_local():
    """Запускаем HTTP-сервер только на время демонстрации."""
    root = Path(__file__).resolve().parent / "rootserver"
    handler = partial(DemoHandler, directory=str(root))
    with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            main(f"http://127.0.0.1:{server.server_port}")
        finally:
            server.shutdown()
            thread.join()


def main(url):
    activate()
    try:
        import myremotemodule
    except ModuleNotFoundError as exc:
        if exc.name != "myremotemodule":
            raise
        print("До добавления URL модуль недоступен, как и ожидалось.")
    else:
        raise RuntimeError("myremotemodule уже доступен локально")

    sys.path.append(url)
    print(f"В sys.path добавлен {url}")
    import myremotemodule
    import geometry
    from geometry.circle import circle_area
    from geometry.rectangle import rectangle_area

    myremotemodule.myfoo()
    for module in (myremotemodule, geometry, geometry.circle, geometry.rectangle):
        print(f"{module.__name__} -> {module.__file__}")

    print(f"Площадь круга (r = 3): {circle_area(3):.2f}")
    print(f"Площадь прямоугольника (4 × 5): {rectangle_area(4, 5)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Демонстрация импорта по HTTP")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--local", action="store_true", help="запустить временный HTTP-сервер")
    source.add_argument("--github", action="store_true", help="загрузить файлы с GitHub")
    source.add_argument("url", nargs="?", help="адрес запущенного HTTP-сервера")
    args = parser.parse_args()
    try:
        if args.local:
            run_local()
        elif args.github:
            main(GITHUB_URL)
        else:
            main(args.url or "http://127.0.0.1:8000")
    except ImportError as error:
        sys.exit(f"Ошибка импорта: {error}")
