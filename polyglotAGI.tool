[
  {
    "name": "check_code",
    "description": "Check source code with the language's own compiler or parser, without running it. `checked` is true, false, or null when this machine cannot check the language. True means valid syntax, not a correct program. Uses no model.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string"
        },
        "language": {
          "type": "string",
          "description": "Any programming language, by its usual name"
        }
      },
      "required": [
        "code",
        "language"
      ],
      "additionalProperties": false
    }
  },
  {
    "name": "write_code",
    "description": "Write one complete source file. It is checked, and repaired up to twice if the checker rejects it.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "task": {
          "type": "string"
        },
        "language": {
          "type": "string",
          "description": "Any programming language, by its usual name"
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
        }
      },
      "required": [
        "task",
        "language"
      ],
      "additionalProperties": false
    }
  },
  {
    "name": "merge_code",
    "description": "Write one program that does what two pieces of code do, in the language you name.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "code1": {
          "type": "string"
        },
        "code2": {
          "type": "string"
        },
        "language": {
          "type": "string",
          "description": "Any programming language, by its usual name"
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
        }
      },
      "required": [
        "code1",
        "code2",
        "language"
      ],
      "additionalProperties": false
    }
  },
  {
    "name": "explain_code",
    "description": "Explain the syntax of a piece of code.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string"
        },
        "language": {
          "type": "string",
          "description": "Any programming language, by its usual name"
        }
      },
      "required": [
        "code",
        "language"
      ],
      "additionalProperties": false
    }
  },
  {
    "name": "list_languages",
    "description": "List the languages this machine can check, and what the others need. Uses no model.",
    "inputSchema": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    }
  },
  {
    "name": "find_environments",
    "description": "Find programming environments and proven combinations for a language or a platform, the most portable first, with what this machine has. Uses no model.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "language": {
          "type": "string",
          "description": "Any programming language, by its usual name"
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
        }
      },
      "required": [],
      "additionalProperties": false
    }
  },
  {
    "name": "get_skill",
    "description": "List the industry skills, or read one: its languages and the rules its code must follow. Uses no model.",
    "inputSchema": {
      "type": "object",
      "properties": {
        "name": {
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
        }
      },
      "required": [],
      "additionalProperties": false
    }
  }
]
