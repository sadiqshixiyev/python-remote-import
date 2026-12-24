"""Запуск: python main.py [URL корня сервера]."""

import sys

from activation_script import activate


def main(url):
    activate()
    try:
        import myremotemodule
    except ModuleNotFoundError as exc:
        if exc.name != "myremotemodule":
            raise
        print(f"До добавления URL: {exc}")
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
    try:
        main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000")
    except ImportError as error:
        sys.exit(f"Ошибка импорта: {error}")
