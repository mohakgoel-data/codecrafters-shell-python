import os
import sys
import shutil
import subprocess
import shlex


def main():
    builtins = {"echo", "exit", "type", "pwd", "cd"}

    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        try:
            command = input()
        except EOFError:
            break

        if not command.strip():
            continue

        try:
            parts = shlex.split(command)
        except ValueError:
            continue

        stdout_file = None
        stderr_file = None

        filtered = []
        i = 0

        while i < len(parts):
            if parts[i] in (">", "1>"):
                if i + 1 < len(parts):
                    stdout_file = parts[i + 1]
                i += 2
            elif parts[i] == "2>":
                if i + 1 < len(parts):
                    stderr_file = parts[i + 1]
                i += 2
            else:
                filtered.append(parts[i])
                i += 1

        parts = filtered

        if not parts:
            continue

        cmd = parts[0]

        # exit
        if cmd == "exit":
            code = 0
            if len(parts) > 1:
                try:
                    code = int(parts[1])
                except ValueError:
                    code = 1
            sys.exit(code)

# echo
        elif cmd == "echo":
            if stderr_file:
                open(stderr_file, "w").close()

            output = " ".join(parts[1:]) + "\n"

            if stdout_file:
                with open(stdout_file, "w") as f:
                    f.write(output)
            else:
                sys.stdout.write(output)

        # pwd
        elif cmd == "pwd":
            if stderr_file:
                open(stderr_file, "w").close()

            output = os.getcwd() + "\n"

            if stdout_file:
                with open(stdout_file, "w") as f:
                    f.write(output)
            else:
                sys.stdout.write(output)

        # type
        elif cmd == "type":
            if stderr_file:
                open(stderr_file, "w").close()

            if len(parts) < 2:
                continue

            target = parts[1]

            if target in builtins:
                output = f"{target} is a shell builtin\n"
            else:
                executable = shutil.which(target)

                if executable:
                    output = f"{target} is {executable}\n"
                else:
                    output = f"{target}: not found\n"

            if stdout_file:
                with open(stdout_file, "w") as f:
                    f.write(output)
            else:
                sys.stdout.write(output)

        # external commands
        else:
            executable = shutil.which(cmd)

            if executable is None:
                error = f"{cmd}: command not found\n"

                if stderr_file:
                    with open(stderr_file, "w") as f:
                        f.write(error)
                else:
                    sys.stderr.write(error)

                continue

            stdout_target = None
            stderr_target = None

            try:
                if stdout_file:
                    stdout_target = open(stdout_file, "w")

                if stderr_file:
                    stderr_target = open(stderr_file, "w")

                subprocess.run(
                    [cmd] + parts[1:],
                    executable=executable,
                    stdout=stdout_target if stdout_target else None,
                    stderr=stderr_target if stderr_target else None,
                    check=False
                )

            finally:
                if stdout_target:
                    stdout_target.close()
                if stderr_target:
                    stderr_target.close()


if __name__ == "__main__":
    main()