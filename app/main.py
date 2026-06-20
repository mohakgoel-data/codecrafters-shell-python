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
        stderr_file = None
        stderr_handle = None

        try:
            if stdout_file:
                stdout_handle = open(
                    stdout_file,
                    "a" if stdout_append else "w"
                )

            if stderr_file:
                stderr_handle = open(
                    stderr_file,
                    "a" if stderr_append else "w"
                )

            subprocess.run(
                tokens,
                stdout=stdout_handle,
                stderr=stderr_handle
            )

        finally:
            if stdout_handle:
                stdout_handle.close()
            if stderr_handle:
                stderr_handle.close()