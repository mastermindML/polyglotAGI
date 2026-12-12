# polyglotAGI

Complete coding in every language. You describe a program and name a language. A model writes the whole file, the language's own compiler or parser checks it, and whatever it rejects goes back to the model with the reason.

polyglotAGI is an ongoing project of [MASTERMIND](https://mastermind.pythai.net/).

## Start

You need Python 3 (tested with 3.12) and a model server with an OpenAI-style API. The default is a local [Ollama](https://github.com/ollama/ollama). There is nothing else to install.

```bash
git clone https://github.com/mastermindML/polyglotAGI
cd polyglotAGI
cp .env.example .env        # set POLYGLOT_MODEL to a model your server has
python3 main.py write Rust "Read a CSV file and print the sum of each column"
```

| Command | What it does |
|---|---|
| `write LANGUAGE TASK` | Writes a program. `-o FILE` saves it, `--refine` sharpens the task first, `--skill NAME` follows an industry's rules, `--target PLATFORM` says where it must run. |
| `agent GOAL --out FOLDER` | Hands a whole goal to the agent, which writes a small project |
| `merge LANGUAGE FILE FILE` | Writes one program that does what both files do, in the language you name |
| `explain LANGUAGE FILE` | Explains the syntax of a file |
| `solve FIELD PROBLEM` | Plans a larger problem before any code |
| `learn URL...` | Summarizes web pages into `w3/` |
| `languages` | Lists the languages this machine can check |
| `environments` | Lists programming environments and combinations, with what this machine has |
| `tool`, `tools`, `mcp` | Offer all of this to other programs and agents |
| `skills [NAME]` | Lists the industry skills, or shows one |

## Skills by industry

Languages are grouped by the industry that uses them: [corporate](docs/skills/corporate.md), [finance](docs/skills/finance.md), [blockchain](docs/skills/blockchain.md), [embedded](docs/skills/embedded.md), [science](docs/skills/science.md), [data](docs/skills/data.md), [web](docs/skills/web.md), [mobile](docs/skills/mobile.md), [games](docs/skills/games.md), [systems](docs/skills/systems.md), [public sector](docs/skills/public-sector.md) and [logic](docs/skills/logic.md). See [docs/SKILLS.md](docs/SKILLS.md).

## Environments, everywhere first

polyglotAGI knows about 50 programming environments and over 20 combinations, and sees which ones your machine has. Unless you name a target, it writes for every platform and for people everywhere: open standards, UTF-8, UTC times, text that can be translated. See [docs/ENVIRONMENTS.md](docs/ENVIRONMENTS.md).

## Tool, agent, agent.tool

Call one step as a **tool**, give a whole goal to the **agent**, or let another agent use it as **agent.tool**, over MCP, from your own program or inside mindX. See [docs/AGENT.md](docs/AGENT.md).

## What "checked" means

- **Accepted** means the compiler or parser found no error. It does not mean the program is correct. The code is never run for you: read it and test it.
- **Not checked** means the language has no row in [languages.json](languages.json), or its tool is missing or broken on your machine. You still get the code.
- **Rejected** means three attempts failed. You get the last one, the error, and exit code 1.

To add a language, add a row to `languages.json`: a file name, a command that checks without running, and a small valid sample. The command must accept the sample before its verdict counts.

Small models often write code that passes the check and gives wrong answers. Use the strongest coding model you can run.

## Test

```bash
python3 -m unittest
```

## Where it came from

On 19 May 2024 [Professor Codephreak](https://chatgpt.com/g/g-gNLDlpcAv-professor-codephreak) and codephreak wrote the first version in a six-hour session, with ideas from aGLM, [automind](https://github.com/pythaiml/automindx) and [mastermind](https://github.com/mastermindML/mastermind). It was a template and did not run as a whole. The modules kept their names and now work together.

MIT licence, © 2024 MASTERMIND.
