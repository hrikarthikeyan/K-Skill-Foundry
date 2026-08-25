import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.request import urlopen

from task_cockpit.ownership import StateFileOwnership, StateFileOwnershipError


APP = Path(__file__).resolve().parents[1] / "app.py"


class StateFileOwnershipTests(unittest.TestCase):
    def test_first_owner_succeeds_and_second_owner_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state.json"
            first = StateFileOwnership(path).acquire()
            self.addCleanup(first.release)
            with self.assertRaisesRegex(StateFileOwnershipError, "already owned"):
                StateFileOwnership(path).acquire()

    def test_different_state_files_can_have_different_owners(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = StateFileOwnership(root / "one.json").acquire()
            second = StateFileOwnership(root / "two.json").acquire()
            self.addCleanup(first.release)
            self.addCleanup(second.release)

    def test_release_allows_next_owner_after_normal_shutdown(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "state.json"
            with StateFileOwnership(path):
                pass
            with StateFileOwnership(path):
                pass

    def test_second_server_process_is_rejected_for_same_state_file(self):
        with tempfile.TemporaryDirectory() as temp:
            state_path = Path(temp) / "state.json"
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                probe.bind(("127.0.0.1", 0))
                port = probe.getsockname()[1]
            first = subprocess.Popen(
                [sys.executable, "-u", str(APP), "--data", str(state_path), "--port", str(port)],
                cwd=APP.parent,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
            try:
                self._wait_for_health(port, first)
                second = subprocess.run(
                    [sys.executable, str(APP), "--data", str(state_path), "--port", "0"],
                    cwd=APP.parent,
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                self.assertEqual(3, second.returncode, second.stderr)
                self.assertIn("already owned", second.stderr)
            finally:
                if first.poll() is None:
                    first.send_signal(signal.SIGINT)
                _, stderr = first.communicate(timeout=5)
            self.assertEqual(0, first.returncode, stderr)
            with StateFileOwnership(state_path):
                pass

    def _wait_for_health(self, port: int, process: subprocess.Popen[str]) -> None:
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if process.poll() is not None:
                _, stderr = process.communicate()
                self.fail(f"first Task Cockpit server exited before startup: {stderr}")
            try:
                with urlopen(f"http://127.0.0.1:{port}/api/health", timeout=0.2) as response:
                    if response.status == 200:
                        return
            except OSError:
                time.sleep(0.05)
        self.fail("first Task Cockpit server did not become healthy")


if __name__ == "__main__":
    unittest.main()
