from math import pi


def circle_area(radius):
    """Вычисляет площадь круга по радиусу."""
    if radius < 0:
        raise ValueError("Радиус не может быть отрицательным")
    return pi * radius ** 2
