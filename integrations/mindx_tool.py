"""polyglotAGI as a mindX tool.

Copy this file to mindX as tools/development/polyglot_tool.py, set POLYGLOT_HOME to the polyglotAGI folder, and add the
entry from docs/AGENT.md to data/config/augmentic_tools_registry.json. polyglotAGI runs as its own process, so nothing in
it can clash with mindX's modules.
"""
import asyncio
import json
import os
import sys
from pathlib import Path

from agents.core.bdi_agent import BaseTool


class PolyglotTool(BaseTool):
    """Write, merge, check or explain code in any language, or hand a whole coding goal to the polyglot agent.
    operation is one of: check_code(code, language), write_code(task, language, skill?, target?),
    merge_code(code1, code2, language), explain_code(code, language), list_languages(), find_environments(language?, target?),
    get_skill(name?), polyglot_agent(goal, skill?, target?, max_files?). Returns data. It never saves or runs the code."""

    def __init__(self, config=None, llm_handler=None, bdi_agent_ref=None, home=None, timeout=1800, **kwargs):
        super().__init__(config=config, llm_handler=llm_handler, bdi_agent_ref=bdi_agent_ref, **kwargs)
        self.home, self.timeout = home or os.environ.get("POLYGLOT_HOME", ""), timeout

    async def execute(self, operation, **kwargs):
        main = Path(self.home) / "main.py"
        if not self.home or not main.is_file():
            return False, "Set POLYGLOT_HOME to the polyglotAGI folder."
        process = await asyncio.create_subprocess_exec(
            sys.executable, str(main), "tool", str(operation), cwd=self.home,
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            out, err = await asyncio.wait_for(process.communicate(json.dumps(kwargs).encode()), self.timeout)
        except asyncio.TimeoutError:
            return False, f"polyglotAGI did not finish within {self.timeout} seconds."
        finally:
            if process.returncode is None:
                process.kill()
                await process.wait()
        if process.returncode:
            return False, err.decode(errors="replace").strip()[-2000:]
        result = json.loads(out)
        if operation == "polyglot_agent":
            return result["finished"], result
        return result.get("checked") is not False, result
