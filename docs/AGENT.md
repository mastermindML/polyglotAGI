# Tool, agent, agent.tool

polyglotAGI can be used in three ways. They share the same checks, [industry skills](SKILLS.md) and [environments](ENVIRONMENTS.md).

| | What it is | Use it when | Contract |
|---|---|---|---|
| **tool** | One step, one answer | You, or your own agent, decide every step | [polyglotAGI.tool](../polyglotAGI.tool) |
| **agent** | Takes a goal and works through it | You want a small project and will read the result | [polyglotAGI.agent](../polyglotAGI.agent) |
| **agent.tool** | The agent, offered as one tool | Another agent hands over a whole coding job | [polyglotAGI.agent.tool](../polyglotAGI.agent.tool) |

None of them runs the code they write. "Accepted" means valid syntax, not a correct program.

## Tool

```bash
echo '{"code": "x = (", "language": "Python"}' | python3 main.py tool check_code
```

| Tool | Uses the model |
|---|---|
| `check_code`, `list_languages`, `find_environments`, `get_skill` | no |
| `write_code`, `merge_code`, `explain_code` | yes |

`check_code` is useful on its own: any agent that writes code can have it checked without another model call.

## Agent

```bash
python3 main.py agent "A payroll calculator in Rust, and a Python script that checks its totals" --skill corporate --out payroll
```

1. **Plans.** It states its assumptions, what "done" means, and the files in order. It knows this machine's system and which environments it has.
2. **Writes** each file with the earlier ones in view, and checks it among them.
3. **Reviews** the whole against the goal.
4. **Repairs** once, checks every file again, and reviews again. A repair that breaks a file is thrown away.
5. **Reports** what was accepted, not checked, rejected and left open.

It stops after 40 model calls and keeps what it has. The command saves to a new folder only. Exit code 0 means every file was written, none was rejected, and the review found nothing more. Files that could not be checked are listed.

## agent.tool

`polyglot_agent` takes a `goal`, and if you like a `skill`, a `target` and `max_files`. It returns the files as data and saves nothing, so the calling agent stays in control. It cannot call itself.

### Any MCP client

```json
{"mcpServers": {"polyglotAGI": {"command": "python3", "args": ["/path/to/polyglotAGI/main.py", "mcp"]}}}
```

With Claude Code: `claude mcp add polyglotAGI -- python3 /path/to/polyglotAGI/main.py mcp`

The agent takes minutes. It reports each step to clients that ask for progress; others may need a longer time limit.

### Your own program

`python3 main.py tools --style openai` (or `anthropic`, or `mcp`) prints the definitions to give a model. Pass the model's choice to `tool.call(name, arguments)`. It refuses wrong arguments before doing any work.

### mindX

Copy [integrations/mindx_tool.py](../integrations/mindx_tool.py) to `tools/development/polyglot_tool.py` in mindX, set `POLYGLOT_HOME`, and add this to `registered_tools` in `data/config/augmentic_tools_registry.json`:

```json
"polyglot_tool": {
  "enabled": true,
  "class_name": "PolyglotTool",
  "module_path": "tools.development.polyglot_tool",
  "description": "Write, check and merge code in any language, or hand a coding goal to the polyglot agent",
  "priority": 5,
  "category": "development",
  "access_control": {"allowed_agents": ["*"]}
}
```

## Which one

- To check code another model wrote: the tool `check_code`.
- To write one file: `write_code`, or the `write` command.
- To write several files that depend on each other: the agent.
- To let an orchestrator such as MASTERMIND delegate the coding part of a larger plan: agent.tool.

## What has been tested

The plan, repair, limits, path rules, MCP conversation and mindX adapter are covered by `python3 -m unittest`, with scripted model answers. The server also works with the official MCP client. How good the projects are depends on the model, and that has not been measured yet.
