# Skills by industry

A skill groups the languages an industry uses and the rules its code must follow. Each one is a short file that people can read and the model receives:

```bash
python3 main.py write COBOL "Monthly payroll from a fixed-width file" --skill corporate
python3 main.py skills corporate
```

| Skill | For | Languages |
|---|---|---|
| [corporate](skills/corporate.md) | Corporate and enterprise | COBOL, Java, C#, Visual Basic .NET, VBA, SQL, PL/SQL, T-SQL, ABAP, Apex, RPG, PowerShell |
| [finance](skills/finance.md) | Banking, trading and insurance | C++, Java, C#, Python, SQL, COBOL, q, OCaml, Scala, Rust, R, MATLAB |
| [blockchain](skills/blockchain.md) | Blockchain and smart contracts | Solidity, Vyper, Rust, Move, TEAL, Clarity, Cairo, TypeScript, Go |
| [embedded](skills/embedded.md) | Embedded, automotive, aerospace and industrial | C, C++, Ada, SPARK, Rust, Assembly, MicroPython, Structured Text, Ladder Diagram, Verilog, SystemVerilog, VHDL |
| [science](skills/science.md) | Science and engineering | Fortran, C, C++, Python, Julia, MATLAB, R, Mathematica |
| [data](skills/data.md) | Data and machine learning | Python, SQL, R, Scala, Java, Julia, C++ |
| [web](skills/web.md) | Web | HTML, CSS, JavaScript, TypeScript, PHP, Python, Ruby, Go, Java, C#, SQL, WebAssembly |
| [mobile](skills/mobile.md) | Mobile | Swift, Objective-C, Kotlin, Java, Dart, TypeScript |
| [games](skills/games.md) | Games and graphics | C++, C#, GDScript, Lua, Rust, HLSL, GLSL, WGSL |
| [systems](skills/systems.md) | Systems, cloud and telecom | C, C++, Rust, Go, Zig, Bash, PowerShell, Python, Erlang, Elixir, HCL, YAML, P4 |
| [public-sector](skills/public-sector.md) | Health, government and research records | MUMPS, SAS, R, SQL, COBOL, Java, C#, Python |
| [logic](skills/logic.md) | Logic, language and teaching | Prolog, Common Lisp, Scheme, Clojure, Haskell, OCaml, Lean, Python, Scratch |

A language can belong to several industries. The same Java is judged differently in a bank and in a game, which is why the rules belong to the industry and not to the language.

## Add or change a skill

Add a file to `docs/skills/` with `name`, `description` and `languages` at the top, as in the others. The program finds it by itself. Then add its row to this page; a test fails if you forget.

The rules guide the model. They do not prove that the code follows them, and no skill replaces a review by someone who knows the field.
