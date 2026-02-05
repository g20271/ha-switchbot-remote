import ast
import unittest
from pathlib import Path


MEDIA_PLAYER_PATH = Path("custom_components/switchbotremote/media_player.py")


class SetChannelBehaviorTest(unittest.TestCase):
    def _load_async_play_media(self):
        tree = ast.parse(MEDIA_PLAYER_PATH.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.AsyncFunctionDef) and node.name == "async_play_media":
                return node
        self.fail("async_play_media not found")

    def test_setchannel_is_sent_as_standard_command(self):
        fn = self._load_async_play_media()
        for node in ast.walk(fn):
            if isinstance(node, ast.Await) and isinstance(node.value, ast.Call):
                call = node.value
                if isinstance(call.func, ast.Attribute) and call.func.attr == "send_command":
                    arg_values = [
                        getattr(arg, "value", None) if isinstance(arg, ast.Constant) else None
                        for arg in call.args
                    ]
                    if len(arg_values) >= 1 and arg_values[0] == "SetChannel":
                        self.assertEqual(
                            len(call.args),
                            2,
                            "SetChannel should be sent with two args: command + full media_id",
                        )
                        return
        self.fail("send_command('SetChannel', ...) call not found")

    def test_setchannel_does_not_split_digits(self):
        fn = self._load_async_play_media()
        for node in ast.walk(fn):
            if isinstance(node, ast.For) and isinstance(node.target, ast.Name):
                self.assertNotEqual(
                    node.target.id,
                    "digit",
                    "Channel switching should not loop over each digit",
                )


if __name__ == "__main__":
    unittest.main()
