# English-Like Programming Language Interpreter

A custom interpreted programming language written in Python that executes plain-English commands with indentation-based block scoping.

## Supported Syntax
* **Variables & Input:** `set x to 10` or `set name to request "What is your name?"`
* **Output:** `show answer`
* **Comments:** `note this is ignored`
* **Conditionals:** `if answer is 15 do` (supports `is`, `is not`, `pass`, `fail`)
* **Loops:** `while condition passes do` and `repeat 5 times do`

## How It Works
Uses regular expressions (`re`) to translate readable keywords into Python expressions, tracks indentation levels via a block stack (`block_stack`), and reports syntax errors with exact line numbers.

## How to Run
```bash
python3 interpreter.py
```
