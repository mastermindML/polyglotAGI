import io
import json
import os
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

import algorithm_generation as gen
import language_proficiency as lang
import model
import skills
from knowledge_integration import page_text
from main import main


class Server(BaseHTTPRequestHandler):
    reply, seen = {}, {}

    def do_POST(self):
        Server.seen = {"path": self.path, "auth": self.headers.get("Authorization"),
                       "body": json.loads(self.rfile.read(int(self.headers["Content-Length"])))}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(Server.reply).encode())

    def log_message(self, *a):
        pass


class Tests(unittest.TestCase):
    def test_every_language_row_accepts_good_code_and_rejects_bad(self):
        for name, row in lang.LANGUAGES.items():
            with self.subTest(name):
                if lang.checker(name):
                    self.skipTest(lang.checker(name))
                self.assertEqual(lang.check(row["sample"], name), (True, ""))
                passed, why = lang.check("if ( { ((\n", name)
                self.assertIs(passed, False)
                self.assertTrue(why)

    def test_a_broken_checker_does_not_blame_the_code(self):
        row = {"file": "a", "check": ["false"], "sample": "x"}
        with mock.patch.dict(lang.LANGUAGES, {"broken": row}), mock.patch.dict(lang.NAMES, {"broken": "broken"}):
            passed, why = lang.check("x", "broken")
        self.assertIsNone(passed)
        self.assertIn("does not work", why)

    def test_checking_does_not_run_the_code(self):
        self.assertTrue(lang.check("import sys\nsys.exit(3)\n", "Python")[0])

    def test_unknown_language_is_written_but_called_unchecked(self):
        with mock.patch.object(gen, "ask", return_value="```\n+++.\n```"):
            r = gen.write_code("print", "Brainfuck")
        self.assertEqual((r.code, r.checked, r.attempts), ("+++.\n", None, 1))

    def test_rejected_code_goes_back_with_the_reason(self):
        with mock.patch.object(gen, "ask", side_effect=["```\ndef f(:\n```", "```\n# TODO\n```", "```\nx = 1\n```"]) as ask:
            r = gen.write_code("x", "python")
        self.assertEqual((r.code, r.checked, r.attempts), ("x = 1\n", True, 3))
        self.assertIn("SyntaxError", ask.call_args_list[1].args[0])
        self.assertIn("unfinished", ask.call_args_list[2].args[0])

    def test_failure_is_reported_as_failure(self):
        with mock.patch.object(gen, "ask", return_value="def f(:"), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
            self.assertEqual(main(["write", "python", "x"]), 1)
        self.assertIn("Still rejected after 3 attempts", err.getvalue())

    def test_skills_are_complete_and_listed(self):
        page = Path("docs/SKILLS.md").read_text(encoding="utf-8")
        for name in skills.names():
            s = skills.load(name)
            self.assertEqual(s["name"], name)
            self.assertIn(f"(skills/{name}.md)", page)
            self.assertIn(", ".join(s["languages"]), page)
            table = s["text"].split("## Rules")[0]
            for language in s["languages"]:
                self.assertIn(language, table, f"{name} does not say what {language} is for")

    def test_the_skill_reaches_the_model(self):
        with mock.patch.object(gen, "ask", return_value="x = 1") as ask:
            gen.write_code("x", "python", "corporate")
        self.assertIn("never binary floating point", ask.call_args.args[1])
        with self.assertRaises(ValueError):
            gen.write_code("x", "python", "../../README")

    def test_page_text_leaves_scripts_out(self):
        self.assertEqual(page_text("<p>a</p><script>b</script><style>c</style><p>d</p>"), "a\nd")

    def test_model_request_and_errors(self):
        s = HTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        env = {"POLYGLOT_BASE_URL": f"http://127.0.0.1:{s.server_port}/v1", "POLYGLOT_MODEL": "m", "POLYGLOT_API_KEY": "k"}
        with mock.patch.dict(os.environ, env):
            Server.reply = {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}]}
            self.assertEqual(model.ask("q", "s"), "hi")
            self.assertEqual((Server.seen["path"], Server.seen["auth"], Server.seen["body"]["model"]), ("/v1/chat/completions", "Bearer k", "m"))
            for reply in ({}, {"choices": [{"message": {"content": ""}}]}, {"choices": [{"message": {"content": "x"}, "finish_reason": "length"}]}):
                Server.reply = reply
                with self.assertRaises(model.ModelError):
                    model.ask("q")
        with mock.patch.dict(os.environ, {"POLYGLOT_MODEL": ""}), self.assertRaises(model.ModelError):
            model.ask("q")


if __name__ == "__main__":
    unittest.main()
