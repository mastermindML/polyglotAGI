# Environments and combinations

A language needs somewhere to run. polyglotAGI knows 52 programming environments and 22 combinations that work well together, and it looks at the machine it runs on to see which are there.

```bash
python3 main.py environments                      # everything, with what this machine has
python3 main.py environments --language Rust
python3 main.py write Python "Rename photos by date" --target windows
```

## Global and universal first

Unless you name a target, the code is written for every platform and for people everywhere.

**Universal.** Write for every platform: prefer open standards and the standard library, build paths with the language's path functions, do not assume one operating system, shell, processor or screen size, and keep anything that needs one platform in one named place.

**Global.** Write for people everywhere: UTF-8 text, times stored in UTC and shown in local time, dates, numbers and currencies formatted for the reader's locale, and messages kept together so that they can be translated.

Name a target, and the code may use what is normal there: algorand, android, browser, evm, fpga, ios, linux, macos, mainframe, microcontroller, solana, stacks, windows.

## Environments

Sorted by reach: what runs in the most places comes first.

| Environment | Languages | Develop on | Runs on | Used for |
|---|---|---|---|---|
| Flutter | Dart | linux, macos, windows | linux, macos, windows, android, ios, browser | One application for phones, desktops and web |
| Godot | GDScript, C# | linux, macos, windows | linux, macos, windows, android, ios, browser | Games |
| Unity | C# | linux, macos, windows | linux, macos, windows, android, ios, browser | Games |
| Browser | HTML, CSS, JavaScript, WebAssembly | linux, macos, windows | linux, macos, windows, android, ios | Applications without installation |
| llama.cpp | C++ | linux, macos, windows | linux, macos, windows, android, ios | Running language models locally |
| Progressive web app | HTML, CSS, JavaScript, TypeScript | linux, macos, windows | linux, macos, windows, android, ios | One installable application for every screen |
| SQLite | SQL | linux, macos, windows | linux, macos, windows, android, ios | A database in one file |
| Tauri | Rust, TypeScript, JavaScript | linux, macos, windows | linux, macos, windows, android, ios | Small applications around a web interface |
| Unreal Engine | C++ | linux, macos, windows | linux, macos, windows, android, ios | Large 3D games |
| GNAT | Ada, SPARK | linux, macos, windows | linux, macos, windows, microcontroller | Safety-critical software |
| .NET | C#, Visual Basic .NET, F# | linux, macos, windows | linux, macos, windows | Business services and desktop tools |
| BEAM | Erlang, Elixir | linux, macos, windows | linux, macos, windows | Systems that must not stop |
| Cargo | Rust | linux, macos, windows | linux, macos, windows | Fast, safe native programs |
| CMake | C, C++ | linux, macos, windows | linux, macos, windows | Native builds that work with any compiler |
| CPython | Python | linux, macos, windows | linux, macos, windows | Scripts, services, science |
| Deno | JavaScript, TypeScript | linux, macos, windows | linux, macos, windows | Servers and tools, with permissions |
| GHC | Haskell | linux, macos, windows | linux, macos, windows | Compilers and correctness-first programs |
| GNU Fortran | Fortran | linux, macos, windows | linux, macos, windows | Simulation |
| GnuCOBOL | COBOL | linux, macos, windows | linux, macos, windows | Business batch programs outside the mainframe |
| Go toolchain | Go | linux, macos, windows | linux, macos, windows | Single-file services and tools |
| Gradle | Java, Kotlin | linux, macos, windows | linux, macos, windows | JVM and Android builds |
| Julia | Julia | linux, macos, windows | linux, macos, windows | Numerics |
| JVM | Java, Kotlin, Scala, Clojure | linux, macos, windows | linux, macos, windows | Business services |
| Maven | Java | linux, macos, windows | linux, macos, windows | Java builds |
| Node.js | JavaScript, TypeScript | linux, macos, windows | linux, macos, windows | Servers and tools |
| OCaml | OCaml | linux, macos, windows | linux, macos, windows | Compilers and financial models |
| PHP | PHP | linux, macos, windows | linux, macos, windows | Web servers and shared hosting |
| PostgreSQL | SQL, PL/pgSQL | linux, macos, windows | linux, macos, windows | A shared database |
| PowerShell | PowerShell | linux, macos, windows | linux, macos, windows | Administration, first of all on Windows |
| PyTorch | Python | linux, macos, windows | linux, macos, windows | Machine learning |
| R | R | linux, macos, windows | linux, macos, windows | Statistics |
| Ruby | Ruby | linux, macos, windows | linux, macos, windows | Web applications and scripts |
| SBCL | Common Lisp | linux, macos, windows | linux, macos, windows | Symbolic programming |
| SWI-Prolog | Prolog | linux, macos, windows | linux, macos, windows | Rules and reasoning |
| WASI | Rust, C, C++, Go | linux, macos, windows | linux, macos, windows | WebAssembly outside the browser, in a sandbox |
| Zig toolchain | Zig, C, C++ | linux, macos, windows | linux, macos, windows | Native programs and cross-compiling |
| React Native | TypeScript, JavaScript | linux, macos, windows | android, ios | Phone applications |
| POSIX shell | Bash | linux, macos | linux, macos | Automation. On Windows it needs WSL or Git Bash |
| Xcode | Swift, Objective-C | macos | macos, ios | Apple applications |
| AlgoKit | TypeScript, Python, TEAL | linux, macos, windows | algorand | Algorand contracts |
| Anchor | Rust | linux, macos, windows | solana | Solana programs |
| Android SDK | Kotlin, Java | linux, macos, windows | android | Android applications |
| Arduino | C++ | linux, macos, windows | microcontroller | Simple devices |
| Clarinet | Clarity | linux, macos, windows | stacks | Stacks contracts |
| Foundry | Solidity | linux, macos, windows | evm | EVM contracts and their tests |
| GHDL | VHDL | linux, macos, windows | fpga | Simulating chip designs |
| Hardhat | Solidity, TypeScript | linux, macos, windows | evm | EVM contracts with JavaScript tooling |
| Icarus Verilog | Verilog, SystemVerilog | linux, macos, windows | fpga | Simulating chip designs |
| MicroPython | MicroPython | linux, macos, windows | microcontroller | Quick device prototypes |
| OCI container | any language | linux, macos, windows | linux | The same server environment on every host |
| Zephyr | C | linux, macos, windows | microcontroller | Connected devices |
| z/OS | COBOL, PL/I, Java | mainframe | mainframe | Mainframe systems of record |

## Combinations

| For | Languages | Environments |
|---|---|---|
| Universal web application | TypeScript, HTML, CSS, SQL | Progressive web app + Node.js + SQLite |
| Small service without dependencies | Python, SQL | CPython + SQLite |
| Business service | Java, SQL | JVM + Maven + PostgreSQL |
| Microsoft business application | C#, SQL, PowerShell | .NET + PostgreSQL + PowerShell |
| Mainframe modernization | COBOL, Java, SQL | GnuCOBOL + JVM + PostgreSQL |
| Command-line tool for every desktop | Rust | Cargo |
| Cloud service | Go, SQL | Go toolchain + PostgreSQL + OCI container |
| One application for every screen | Dart, SQL | Flutter + SQLite |
| Desktop application with a web interface | Rust, TypeScript, HTML, CSS | Tauri + SQLite |
| Native Android | Kotlin, SQL | Android SDK + Gradle + SQLite |
| Native Apple | Swift, SQL | Xcode + SQLite |
| Shared-hosting website | PHP, HTML, CSS, JavaScript, SQL | PHP + Browser + SQLite |
| EVM application | Solidity, TypeScript, HTML | Foundry + Browser + Node.js |
| Algorand application | TypeScript, HTML | AlgoKit + Browser + Node.js |
| Fast core with a Python front | Rust, Python | Cargo + CPython |
| Scientific simulation | Fortran, Python | GNU Fortran + CPython |
| Machine learning | Python, C++ | PyTorch + CPython + CMake |
| Language model on your own machine | C++, Python | llama.cpp + CPython |
| Game | GDScript | Godot |
| Connected device | C, Python | Zephyr + CPython + SQLite |
| System that must not stop | Elixir, SQL | BEAM + PostgreSQL |
| Safe module for any host | Rust | WASI + Cargo |

"Found" means the command exists on this machine. It has not been tried. The lists are a starting point: a language or environment that is missing here can still be asked for by name.

This page is made from `environments.json` by `python3 main.py environments --page`. Change the data, then make the page again.
