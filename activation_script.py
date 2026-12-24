"""Импорт Python-модулей и пакетов из HTTP-каталогов."""

import sys
from importlib.abc import Loader, PathEntryFinder
from importlib.util import spec_from_loader
from urllib.parse import urlsplit

import requests


class URLLoader(Loader):
    def __init__(self, url, source):
        self.url = url
        self.source = source

    @classmethod
    def fetch(cls, url):
        """При тайм-ауте повторяем запрос один раз. При 404 продолжаем поиск."""
        try:
            try:
                response = requests.get(url, timeout=(5, 15))
            except requests.Timeout:
                print(f"Сервер не ответил вовремя. Повторяю запрос к {url}", file=sys.stderr)
                response = requests.get(url, timeout=(5, 30))
            if response.status_code == 404:
                return None
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ImportError(f"Не удалось загрузить {url}: {exc}") from exc
        return cls(url, response.content)

    def create_module(self, spec):
        return None  # Объект модуля создаёт Python.

    def exec_module(self, module):
        code = compile(self.source, self.url, "exec")
        exec(code, module.__dict__)


class URLFinder(PathEntryFinder):
    def __init__(self, base_url):
        self.base_url = base_url.rstrip("/")

    def find_spec(self, fullname, target=None):
        # Для вложенного модуля base_url уже указывает на каталог пакета.
        name = fullname.rsplit(".", 1)[-1]
        if not name.isidentifier():
            return None

        path = f"{self.base_url}/{name}"
        for suffix, is_package in [("/__init__.py", True), (".py", False)]:
            url = path + suffix
            loader = URLLoader.fetch(url)
            if loader is None:
                continue

            spec = spec_from_loader(fullname, loader, origin=url, is_package=is_package)
            spec.has_location = True
            if is_package:
                spec.submodule_search_locations = [path]
            return spec
        return None


def url_hook(path):
    if isinstance(path, str) and path.startswith(("http://", "https://")):
        if urlsplit(path).netloc:
            return URLFinder(path)
    raise ImportError


def activate():
    if url_hook not in sys.path_hooks:
        sys.path_hooks.insert(0, url_hook)
        # Python мог запомнить, что до регистрации hook URL не поддерживался.
        for path, finder in list(sys.path_importer_cache.items()):
            if finder is None and path.startswith(("http://", "https://")):
                sys.path_importer_cache.pop(path, None)


if __name__ == "__main__":
    activate()
