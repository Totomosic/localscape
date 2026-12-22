import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools import dev


class ObligatorCliTests(unittest.TestCase):
    @patch.object(dev, "gradle")
    @patch.object(dev, "check_revision")
    def test_supplied_pack_pinned_server_and_no_automatic_restart(self, check, gradle):
        with tempfile.TemporaryDirectory(prefix="local assets ") as directory:
            dev.prepare_obligator_assets(directory)
        check.assert_called_once_with()
        gradle.assert_called_once_with("rsmod", "prepareObligatorAssets", f"-PobligatorSource={Path(directory).resolve()}")

    @patch.object(dev, "gradle")
    @patch.object(dev, "check_revision")
    def test_missing_pack_does_not_call_gradle(self, check, gradle):
        with self.assertRaisesRegex(ValueError, "local licensed"):
            dev.prepare_obligator_assets(None)
        gradle.assert_not_called()
