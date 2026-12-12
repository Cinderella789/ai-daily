import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import build_digest


class EmailPauseTests(unittest.TestCase):
    def test_explicit_pause_prevents_data_read_and_smtp_even_with_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "paused"
            marker.touch()
            for args in (["build_digest.py"], ["build_digest.py", "--force"]):
                with self.subTest(args=args), patch.object(build_digest, "DISABLED_PATH", marker), patch.object(build_digest, "DATA_PATH", Path(tmp) / "missing.json"), patch.object(build_digest, "send") as send, patch.object(build_digest.sys, "argv", args), contextlib.redirect_stdout(io.StringIO()) as output:
                    build_digest.main()
                    send.assert_not_called()
                    self.assertIn("отключена", output.getvalue())

    def test_unpaused_job_still_uses_normal_duplicate_guard(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(build_digest, "DISABLED_PATH", Path(tmp) / "absent"), patch.object(build_digest, "_already_sent_today", return_value=True) as guard, patch.object(build_digest, "send") as send, patch.object(build_digest.sys, "argv", ["build_digest.py"]), contextlib.redirect_stdout(io.StringIO()) as output:
            build_digest.main()
            guard.assert_called_once()
            send.assert_not_called()
            self.assertIn("уже отправляли", output.getvalue())


if __name__ == "__main__":
    unittest.main()
