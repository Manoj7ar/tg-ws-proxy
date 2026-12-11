import runpy
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import proxy


class MacOSBundleVersionTest(unittest.TestCase):
    def test_bundle_version_fields_follow_app_version(self):
        spec = Path(__file__).resolve().parents[1] / "packaging" / "macos.spec"
        bundle = Mock()
        spec_globals = {
            "SPEC": str(spec),
            "Analysis": Mock(return_value=Mock(binaries=[])),
            "PYZ": Mock(),
            "EXE": Mock(),
            "COLLECT": Mock(),
            "BUNDLE": bundle,
        }
        spec_modules = {
            "PyInstaller.utils.hooks": Mock(collect_data_files=Mock(return_value=[])),
            "customtkinter": Mock(__file__="customtkinter/__init__.py"),
        }
        with patch.dict("sys.modules", spec_modules):
            for version in (proxy.__version__, "2.3.4"):
                with self.subTest(version=version), patch.object(proxy, "__version__", version):
                    runpy.run_path(str(spec), init_globals=spec_globals)
                    plist = bundle.call_args[1]["info_plist"]
                    self.assertEqual(plist["CFBundleShortVersionString"], version)
                    self.assertEqual(plist["CFBundleVersion"], version)
