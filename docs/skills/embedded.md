---
name: embedded
description: Devices, vehicles, aircraft and factory control.
languages: C, C++, Ada, SPARK, Rust, Assembly, MicroPython, Structured Text, Ladder Diagram, Verilog, SystemVerilog, VHDL
---

# Embedded, automotive, aerospace and industrial

Devices, vehicles, aircraft and factory control.

| Area | Languages | Used for |
|---|---|---|
| Firmware | C, C++, Rust, Assembly, MicroPython | Microcontrollers |
| Safety-critical | Ada, SPARK, C | Aircraft, rail, medical devices |
| Factory control | Structured Text, Ladder Diagram | Programmable controllers (IEC 61131-3) |
| Chips | Verilog, SystemVerilog, VHDL | FPGA and ASIC design |

## Rules for the code

- Avoid memory allocation after start-up. Put a limit on every loop and buffer.
- State the target, clock and word size.
- Keep interrupt handlers short and protect shared data.
- Define what happens when a sensor fails. Outputs must go to a safe state.
- Follow the coding standard the project names, such as MISRA C.
- Say clearly that generated code carries no safety certification.
