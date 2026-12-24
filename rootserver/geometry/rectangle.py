def rectangle_area(width, height):
    """Вычисляет площадь прямоугольника по длинам сторон."""
    if width < 0 or height < 0:
        raise ValueError("Длина стороны не может быть отрицательной")
    return width * height
