---
name: finance
description: Payments, pricing, risk and market data.
languages: C++, Java, C#, Python, SQL, COBOL, q, OCaml, Scala, Rust, R, MATLAB
---

# Banking, trading and insurance

Payments, pricing, risk and market data.

| Area | Languages | Used for |
|---|---|---|
| Core banking | COBOL, Java, SQL | Accounts and settlement |
| Trading engines | C++, Java, Rust | Low and predictable delay |
| Trading desks | C#, Java | Applications for traders and back office |
| Market data | q, SQL | Time series |
| Pricing and risk | Python, C++, R, MATLAB, OCaml, Scala | Models and simulation |

## Rules for the code

- Use integers in the smallest unit or decimals for money. Always carry the currency.
- Post every movement as a balanced debit and credit. Correct with a new entry, not an edit.
- Give each payment request a key, so that a retry cannot pay twice.
- Store time in UTC. State the calendar and day-count convention.
- Fix the random seed of a simulation and report its error.
- Name the assumptions of a model. Do not present its output as advice.
