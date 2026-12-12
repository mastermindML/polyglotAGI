---
name: corporate
description: Business systems for ERP, accounting, payroll, reporting, office automation.
languages: COBOL, Java, C#, Visual Basic .NET, VBA, SQL, PL/SQL, T-SQL, ABAP, Apex, RPG, PowerShell
---

# Corporate and enterprise

Business systems for ERP, accounting, payroll, reporting, office automation.

| Area | Languages | Used for |
|---|---|---|
| Mainframe and batch | COBOL, RPG | Long-lived ledgers, payroll and nightly runs |
| Business services | Java, C#, Visual Basic .NET | APIs and internal applications |
| Databases | SQL, PL/SQL, T-SQL | Records, reports, stored procedures |
| Business platforms | ABAP (SAP), Apex (Salesforce) | Extensions that live inside the platform |
| Office and administration | VBA, PowerShell | Spreadsheets, Windows administration |

## Rules for the code

- Use decimal types for money, never binary floating point. State the rounding rule.
- Keep business rules apart from screens, files and database access.
- Make batch jobs safe to run twice, and able to restart after a failure.
- Pass values to SQL as parameters. Never build a query by joining strings.
- Record who changed what and when. Keep personal data and passwords out of logs.
- State the platform and version the code is for. Match the record layouts and names already in use.
