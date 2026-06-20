import os
import shlex
import subprocess

while True:
    try:
        print("$ ", end="", flush=True)
        line = input()
    except EOFError:
        break

    if not line.strip():
        continue

    tokens = shlex.split(line)

    # Detect stdout append redirection
    append_file = None

    if ">>" in tokens:
        idx = tokens.index(">>")
        append_file = tokens[idx + 1]
        tokens = tokens[:idx]

    elif "1>>" in tokens:
        idx = tokens.index("1>>")
        append_file = tokens[idx + 1]
        tokens = tokens[:idx]

    cmd = tokens[0]

    # exit builtin
    if cmd == "exit":
        if len(tokens) > 1 and tokens[1] == "0":
            break

    # echo builtin
    elif cmd == "echo":
        output = " ".join(tokens[1:]) + "\n"

        if append_file:
            with open(append_file, "a") as f:
                f.write(output)
        else:
            print(output, end="")

    else:
        try:
            if append_file:
                with open(append_file, "a") as f:
                    subprocess.run(tokens, stdout=f)
            else:
                subprocess.run(tokens)

        except FileNotFoundError:
            print(f"{cmd}: command not found")