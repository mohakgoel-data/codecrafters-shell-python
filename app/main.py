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

    redirect_file = None
    append_mode = False

    # Handle >, 1>, >>, 1>>
    for op in [">>", "1>>", ">", "1>"]:
        if op in tokens:
            idx = tokens.index(op)
            redirect_file = tokens[idx + 1]
            append_mode = op in (">>", "1>>")
            tokens = tokens[:idx]
            break

    if not tokens:
        continue

    cmd = tokens[0]

    # exit builtin
    if cmd == "exit":
        if len(tokens) > 1 and tokens[1] == "0":
            break

    # echo builtin
    elif cmd == "echo":
        output = " ".join(tokens[1:]) + "\n"

        if redirect_file:
            mode = "a" if append_mode else "w"
            with open(redirect_file, mode) as f:
                f.write(output)
        else:
            print(output, end="")

    # external commands
    else:
        try:
            if redirect_file:
                mode = "a" if append_mode else "w"
                with open(redirect_file, mode) as f:
                    subprocess.run(tokens, stdout=f)
            else:
                subprocess.run(tokens)
        except FileNotFoundError:
            print(f"{cmd}: command not found")