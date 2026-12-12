import io
import json
import os
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sys
import tempfile
from unittest import mock

import algorithm_generation as gen
import environments
import language_proficiency as lang
import model
import mcp_server
import skills
import tool
from agent import PolyglotAgent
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
        with mock.patch.object(model, "ask", return_value="```\n+++.\n```"):
            r = gen.write_code("print", "Brainfuck")
        self.assertEqual((r.code, r.checked, r.attempts), ("+++.\n", None, 1))

    def test_rejected_code_goes_back_with_the_reason(self):
        with mock.patch.object(model, "ask", side_effect=["```\ndef f(:\n```", "```\n# TODO\n```", "```\nx = 1\n```"]) as ask:
            r = gen.write_code("x", "python")
        self.assertEqual((r.code, r.checked, r.attempts), ("x = 1\n", True, 3))
        self.assertIn("SyntaxError", ask.call_args_list[1].args[0])
        self.assertIn("unfinished", ask.call_args_list[2].args[0])

    def test_failure_is_reported_as_failure(self):
        with mock.patch.object(model, "ask", return_value="def f(:"), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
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
        with mock.patch.object(model, "ask", return_value="x = 1") as ask:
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

    def test_environment_data_is_complete_and_the_page_is_current(self):
        for c in environments.COMBINATIONS.values():
            for name in c["environments"]:
                self.assertIn(name, environments.ENVIRONMENTS)
        self.assertEqual(Path("docs/ENVIRONMENTS.md").read_text(encoding="utf-8"), environments.page())

    def test_the_widest_reach_comes_first_and_platforms_are_respected(self):
        with mock.patch.object(environments.platform, "system", return_value="Linux"):
            swift = environments.find("Swift")["environments"]
            self.assertEqual([(e["name"], e["state"]) for e in swift], [("Xcode", "needs macos")])
        found = [len(e["runs_on"]) for e in environments.find()["environments"]]
        self.assertEqual(found, sorted(found, reverse=True))
        self.assertTrue(all("ios" in e["runs_on"] for e in environments.find(target="ios")["environments"]))

    def test_code_is_universal_and_global_unless_a_platform_is_named(self):
        with mock.patch.object(model, "ask", return_value="x = 1") as ask:
            gen.write_code("x", "python")
            gen.write_code("x", "python", target="windows")
        first, second = (c.args[1] for c in ask.call_args_list)
        self.assertIn("every platform", first)
        self.assertIn("Write for windows", second)
        self.assertTrue("UTF-8" in first and "UTF-8" in second)

    # ── the agent ──
    PLAN = json.dumps({"assumptions": ["a"], "done_when": ["b"], "files": [
        {"path": "lib.h", "language": "C", "purpose": "declares two"}, {"path": "src/main.c", "language": "C", "purpose": "uses it"}]})
    H, C = "```c\nint two(void);\n```", "```c\n#include \"../lib.h\"\nint main(void){return two();}\n```"
    FINE = json.dumps({"problems": []})

    def agent(self, *answers, **kw):
        with mock.patch.object(model, "ask", side_effect=answers) as self.asked:
            return PolyglotAgent(**kw).run("goal")

    def test_agent_checks_files_among_each_other(self):
        r = self.agent(self.PLAN, self.H, self.C, self.FINE)
        self.assertTrue(r["finished"], r)
        self.assertEqual((sorted(r["files"]), r["model_calls"], r["code_was_run"]), (["lib.h", "src/main.c"], 4, False))
        self.assertEqual(set(r["bdi"]), {"belief", "desire", "intention"})

    def test_agent_repairs_once_and_reports_what_is_left(self):
        fault = json.dumps({"problems": [{"path": "lib.h", "problem": "wrong"}, {"path": "../x", "problem": "ignored"}]})
        r = self.agent(self.PLAN, self.H, self.C, fault, "```c\nint two(void); /* v2 */\n```", fault)
        self.assertIn("v2", r["files"]["lib.h"])
        self.assertEqual((r["finished"], [p["path"] for p in r["open_problems"]]), (False, ["lib.h"]))

    def test_a_broken_repair_does_not_replace_a_better_file(self):
        fault = json.dumps({"problems": [{"path": "lib.h", "problem": "wrong"}]})
        r = self.agent(self.PLAN, self.H, self.C, fault, "int (", "int (", "int (", self.FINE)
        self.assertEqual(r["files"]["lib.h"], "int two(void);\n")

    def test_agent_refuses_paths_that_leave_its_folder(self):
        for path in ("../a", "/etc/a", "a/../b", ".env", "-x", "a\\b", "C:/a", "a//b", ""):
            bad = json.dumps({"files": [{"path": path, "language": "C", "purpose": "x"}]})
            r = self.agent(bad, bad)
            self.assertEqual((r["files"], r["finished"]), ({}, False), path)
            self.assertTrue(r["stopped"])

    def test_agent_stops_at_its_limit_and_keeps_its_work(self):
        r = self.agent(self.PLAN, self.H, max_calls=2)
        self.assertEqual((list(r["files"]), r["missing"], r["finished"]), (["lib.h"], ["src/main.c"], False))
        self.assertIn("limit of 2", r["stopped"])

    def test_agent_command_saves_only_into_a_new_folder(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with mock.patch.object(model, "ask", side_effect=[self.PLAN, self.H, self.C, self.FINE]):
                self.assertEqual(main(["agent", "goal", "-o", f"{d}/new"]), 0)
            self.assertTrue(Path(d, "new/src/main.c").is_file())
            self.assertEqual(main(["agent", "goal", "-o", f"{d}/new"]), 1)

    # ── the tools ──
    def test_contract_files_match_the_code(self):
        for name, tools in (("polyglotAGI.tool", tool.STEPS), ("polyglotAGI.agent.tool", tool.AGENT)):
            self.assertEqual(json.loads(Path(name).read_text(encoding="utf-8")), tool.definitions("mcp", tools))

    def test_wrong_calls_are_refused_before_any_work(self):
        for name, args in (("nope", {}), ("write_code", {"task": "x"}), ("write_code", {"task": "x", "language": "C", "skill": "../x"}),
                           ("check_code", {"code": 1, "language": "C"}), ("check_code", {"code": "x", "language": "C", "run": "yes"}),
                           ("polyglot_agent", {"goal": "x", "max_files": 99}), ("polyglot_agent", {"goal": "x", "max_files": True}), ("check_code", [])):
            with self.assertRaises(ValueError, msg=f"{name} {args}"):
                tool.call(name, args)

    def mcp(self, *messages):
        out = io.StringIO()
        mcp_server.serve([m if isinstance(m, str) else json.dumps(m) for m in messages], out)
        return [json.loads(line) for line in out.getvalue().splitlines()]

    def test_mcp_conversation(self):
        hello, tools, good, bad, unknown, junk = self.mcp(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "check_code", "arguments": {"code": "x=1", "language": "python"}}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "check_code", "arguments": {}}},
            {"jsonrpc": "2.0", "id": 5, "method": "nope"}, "{")
        self.assertEqual(hello["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(len(tools["result"]["tools"]), len(tool.TOOLS))
        self.assertTrue(good["result"]["structuredContent"]["checked"])
        self.assertTrue(bad["result"]["isError"])
        self.assertEqual((unknown["error"]["code"], junk["error"]["code"]), (-32601, -32700))

    def test_agent_as_a_tool_reports_progress(self):
        with mock.patch.object(model, "ask", side_effect=[self.PLAN, self.H, self.C, self.FINE]):
            *steps, last = self.mcp({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                "name": "polyglot_agent", "arguments": {"goal": "g"}, "_meta": {"progressToken": "t"}}})
        self.assertEqual([s["params"]["progress"] for s in steps], [1, 2, 3, 4])
        self.assertTrue(last["result"]["structuredContent"]["finished"])

    @unittest.skipUnless(os.environ.get("MINDX_TREE"), "MINDX_TREE is not set")
    def test_mindx_can_use_it(self):
        import asyncio
        sys.path.insert(0, os.environ["MINDX_TREE"])
        from integrations.mindx_tool import PolyglotTool
        t = PolyglotTool(home=str(Path.cwd()), memory_agent=None)
        run = lambda **kw: asyncio.run(t.execute(**kw))
        self.assertEqual(run(operation="check_code", code="x = 1", language="python")[0], True)
        self.assertEqual(run(operation="check_code", code="x = (", language="python")[0], False)
        ok, why = run(operation="rm")
        self.assertFalse(ok)
        self.assertIn("invalid choice", why)


if __name__ == "__main__":
    unittest.main()
