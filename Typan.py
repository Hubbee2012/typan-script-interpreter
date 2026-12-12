import sys
import re

memory = {}

# ---------------------PROGRAM START
program = """
set x to 10
set y to 5
set answer to x + y
set condition to pass
show x
show y
set name to request "whats ur name"
note i wonder if this still works
if answer is 15 do 
    show answer
while condition passes do
    show answer
    set condition to fail
"""
# ---------------------PROGRAM END

def error(line_num, message):
    print(f"\033[91m[ERROR!, Line {line_num}, {message}]\033[0m")
    sys.exit(1)

def to_python_expr(expr):
    pattern = r'("[^"]*"|\'[^\']*\'|\b(?:is not|is|pass|fail)\b)'
    replacements = {
        "is not": "!=",
        "is": "==",
        "pass": "True",
        "fail": "False",
    }
    return re.sub(pattern, lambda m: replacements.get(m.group(0), m.group(0)), expr)

parsed_lines = []
for idx, raw_line in enumerate(program.splitlines(), start=1):
    stripped = raw_line.strip()
    if not stripped or stripped.startswith("note ") or stripped == "note":
        continue
    indent = len(raw_line) - len(raw_line.lstrip(" "))
    parsed_lines.append({"num": idx, "indent": indent, "text": stripped})

parsed_lines.append(
    {"num": len(program.splitlines()) + 1, "indent": 0, "text": ""}
)

line_index = 0
block_stack = []

while line_index < len(parsed_lines):
    current = parsed_lines[line_index]
    line_num = current["num"]
    indent = current["indent"]
    line = current["text"]

    while block_stack and indent <= block_stack[-1]["indent"]:
        top = block_stack[-1]
        if top["type"] == "repeat" and top["remaining"] > 0:
            top["remaining"] -= 1
            line_index = top["start_index"]
            break
        elif top["type"] == "while":
            try:
                still_true = eval(
                    to_python_expr(top["condition"]), {}, memory
                )
            except Exception:
                error(
                    top["line_num"],
                    f"could not check condition '{top['condition']}'",
                )
            if still_true:
                line_index = top["start_index"]
                break
            else:
                block_stack.pop()
        else:
            block_stack.pop()
    else:
        if line == "":
            break

        if not block_stack and indent > 0:
            error(line_num, "unexpected indent")

        if line.startswith("set "):
            if " to " not in line[4:]:
                error(line_num, "use 'set <name> to <value>'")
            var_name, expression = line[4:].split(" to ", 1)
            var_name = var_name.strip()
            expression = expression.strip()

            if expression.startswith("request "):
                prompt_expr = expression[8:].strip()
                try:
                    prompt_text = str(eval(to_python_expr(prompt_expr), {}, memory))
                except Exception:
                    error(
                        line_num,
                        f"could not understand prompt '{prompt_expr}'",
                    )

                user_input = input(prompt_text + " ")
                try:
                    memory[var_name] = int(user_input)
                except ValueError:
                    try:
                        memory[var_name] = float(user_input)
                    except ValueError:
                        memory[var_name] = user_input
            else:
                try:
                    memory[var_name] = eval(to_python_expr(expression), {}, memory)
                except Exception:
                    error(
                        line_num,
                        f"could not understand '{expression}'",
                    )

        elif line.startswith("show "):
            expression = line[5:].strip()
            try:
                print(eval(to_python_expr(expression), {}, memory))
            except Exception:
                error(line_num, f"unknown variable or text '{expression}'")

        elif line.startswith("if "):
            if not line.endswith(" do"):
                if " do " in line:
                    error(
                        line_num,
                        "nothing allowed on the same line after 'do', put it on the next line indented",
                    )
                error(line_num, "'if' statements must end with 'do'")

            if (
                line_index + 1 >= len(parsed_lines)
                or parsed_lines[line_index + 1]["indent"] <= indent
            ):
                error(line_num + 1, "remember to indent after do")

            condition = line[3:-3].strip()
            try:
                result = eval(to_python_expr(condition), {}, memory)
            except Exception:
                error(line_num, f"could not check condition '{condition}'")

            if result:
                block_stack.append({"type": "if", "indent": indent})
            else:
                while (
                    line_index + 1 < len(parsed_lines)
                    and parsed_lines[line_index + 1]["indent"] > indent
                ):
                    line_index += 1

        elif line.startswith("while "):
            if not line.endswith(" passes do"):
                if " do " in line:
                    error(
                        line_num,
                        "nothing allowed on the same line after 'do', put it on the next line indented",
                    )
                error(line_num, "use 'while <condition> passes do'")

            if (
                line_index + 1 >= len(parsed_lines)
                or parsed_lines[line_index + 1]["indent"] <= indent
            ):
                error(line_num + 1, "remember to indent after do")

            condition = line[6:-10].strip()
            try:
                result = eval(to_python_expr(condition), {}, memory)
            except Exception:
                error(line_num, f"could not check condition '{condition}'")

            if result:
                block_stack.append(
                    {
                        "type": "while",
                        "indent": indent,
                        "start_index": line_index,
                        "condition": condition,
                        "line_num": line_num,
                    }
                )
            else:
                while (
                    line_index + 1 < len(parsed_lines)
                    and parsed_lines[line_index + 1]["indent"] > indent
                ):
                    line_index += 1

        elif line.startswith("repeat "):
            if not line.endswith(" times do"):
                if " do " in line:
                    error(
                        line_num,
                        "nothing allowed on the same line after 'do', put it on the next line indented",
                    )
                error(line_num, "use 'repeat <number> times do'")

            if (
                line_index + 1 >= len(parsed_lines)
                or parsed_lines[line_index + 1]["indent"] <= indent
            ):
                error(line_num + 1, "remember to indent after do")

            count_expr = line[7:-9].strip()
            try:
                count = int(eval(to_python_expr(count_expr), {}, memory))
            except Exception:
                error(
                    line_num, f"'{count_expr}' is not a valid repeat number"
                )

            if count > 0:
                block_stack.append(
                    {
                        "type": "repeat",
                        "indent": indent,
                        "start_index": line_index,
                        "remaining": count - 1,
                    }
                )
            else:
                while (
                    line_index + 1 < len(parsed_lines)
                    and parsed_lines[line_index + 1]["indent"] > indent
                ):
                    line_index += 1

        else:
            error(line_num, f"unknown command '{line.split()[0]}'")

        line_index += 1
