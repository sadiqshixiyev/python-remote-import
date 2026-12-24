import math
import socket
import sys
import unittest
from contextlib import redirect_stdout
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from importlib import import_module
from io import StringIO
from pathlib import Path
from threading import Thread

from activation_script import activate, url_hook


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class RemoteImportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(__file__).parent / "rootserver"
        handler = partial(Handler, directory=str(root))
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.addClassCleanup(server.server_close)
        Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.shutdown)
        cls.url = f"http://127.0.0.1:{server.server_port}"
        activate()
        cls.addClassCleanup(sys.path_hooks.remove, url_hook)

    def setUp(self):
        sys.path.append(self.url)
        self.addCleanup(sys.path.remove, self.url)

    def tearDown(self):
        for name in ("geometry.circle", "geometry.rectangle", "geometry", "myremotemodule"):
            sys.modules.pop(name, None)
        sys.path_importer_cache.pop(self.url, None)
        sys.path_importer_cache.pop(self.url + "/geometry", None)

    def test_module_requires_url(self):
        sys.path.remove(self.url)
        try:
            with self.assertRaises(ModuleNotFoundError):
                import_module("myremotemodule")
        finally:
            sys.path.append(self.url)
        module = import_module("myremotemodule")
        self.assertEqual(module.__file__, self.url + "/myremotemodule.py")
        output = StringIO()
        with redirect_stdout(output):
            module.myfoo()
        self.assertIn("module is imported", output.getvalue())

    def test_package_and_relative_imports(self):
        import geometry
        from geometry.circle import circle_area
        from geometry.rectangle import rectangle_area

        base = self.url + "/geometry/"
        self.assertEqual(geometry.__file__, base + "__init__.py")
        self.assertEqual(geometry.circle.__file__, base + "circle.py")
        self.assertEqual(geometry.rectangle.__file__, base + "rectangle.py")
        self.assertAlmostEqual(circle_area(3), 9 * math.pi)
        self.assertEqual(rectangle_area(4, 5), 20)
        self.assertEqual(geometry.circle_area(0), 0)
        with self.assertRaises(ValueError):
            geometry.rectangle_area(-1, 2)

    def test_missing_module(self):
        with self.assertRaises(ModuleNotFoundError):
            import_module("missing_module_for_http_lab")

    def test_unavailable_server(self):
        # Порт занят, но сокет не принимает соединений.
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            finder = url_hook(f"http://127.0.0.1:{sock.getsockname()[1]}")
            with self.assertRaisesRegex(ImportError, "Не удалось загрузить"):
                finder.find_spec("myremotemodule")


if __name__ == "__main__":
    unittest.main(verbosity=2)
