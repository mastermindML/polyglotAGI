---
name: systems
description: Operating systems, infrastructure and networks.
languages: C, C++, Rust, Go, Zig, Bash, PowerShell, Python, Erlang, Elixir, HCL, YAML, P4
---

# Systems, cloud and telecom

Operating systems, infrastructure and networks.

| Area | Languages | Used for |
|---|---|---|
| Operating systems and tools | C, C++, Rust, Zig | Kernels, drivers, command-line tools |
| Cloud services | Go, Rust, Python | Servers and controllers |
| Automation | Bash, PowerShell, Python, HCL (Terraform), YAML | Set-up and deployment |
| Telecom | Erlang, Elixir, C, P4 | Switching and messaging |

## Rules for the code

- Set a time limit on every network call. Retry with growing pauses, and only what is safe to repeat.
- Run with the fewest rights that work.
- Show what a script will change before it deletes or overwrites.
- Quote shell variables and stop at the first error.
- Give long-running services a health check and a clean shutdown.
