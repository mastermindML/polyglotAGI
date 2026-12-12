[
  {
    "name": "polyglot_agent",
    "description": "Hand over a whole goal. The agent plans a small project, writes every file, checks each one among the others, reviews the result against the goal and repairs it once. Takes minutes. Returns the files as data with what was accepted, not checked, rejected and left open. It does not save or run anything.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "goal": {
          "type": "string"
        },
        "skill": {
          "type": "string",
          "enum": [
            "blockchain",
            "corporate",
            "data",
            "embedded",
            "finance",
            "games",
            "logic",
            "mobile",
            "public-sector",
            "science",
            "systems",
            "web"
          ],
          "description": "Follow the rules of this industry"
        },
        "target": {
          "type": "string",
          "enum": [
            "universal",
            "algorand",
            "android",
            "browser",
            "evm",
            "fpga",
            "ios",
            "linux",
            "macos",
            "mainframe",
            "microcontroller",
            "solana",
            "stacks",
            "windows"
          ],
          "description": "Where the code must run. The default, universal, means every platform"
        },
        "max_files": {
          "type": "integer",
          "minimum": 1,
          "maximum": 12
        }
      },
      "required": [
        "goal"
      ],
      "additionalProperties": false
    }
  }
]
