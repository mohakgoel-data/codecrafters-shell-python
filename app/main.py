import os
import sys
import shlex
import shutil
import subprocess


def main():
    builtins = {"echo", "exit", "type", "pwd", "cd"}

    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        try:
            line = input()
        except EOFError:
            break

        if not line.strip():
            continue

        try:
            parts = shlex.split(line)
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

        # cd
        elif cmd == "cd":
            # create/truncate stderr file if redirected
            if stderr_file:
                open(stderr_file, "w").close()

            if len(parts) < 2:
                target = os.path.expanduser("~")
            else:
                target = parts[1]
                if target == "~":
                    target = os.path.expanduser("~")

            try:
                os.chdir(target)
            except (FileNotFoundError, NotADirectoryError):
                error_target = parts[1] if len(parts) > 1 else target
                message = f"cd: {error_target}: No such file or directory\n"

                if stderr_file:
                    with open(stderr_file, "w") as f:
                        f.write(message)
                else:
                    sys.stderr.write(message)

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

            stdout_handle = None
            stderr_handle = None

            try:
                if stdout_file:
                    stdout_handle = open(stdout_file, "w")

                if stderr_file:
                    stderr_handle = open(stderr_file, "w")

                subprocess.run(
                    [cmd] + parts[1:],
                    executable=executable,
                    stdout=stdout_handle if stdout_handle else None,
                    stderr=stderr_handle if stderr_handle else None,
                    check=False,
                )

            finally:
                if stdout_handle:
                    stdout_handle.close()

                if stderr_handle:
                    stderr_handle.close()


if __name__ == "__main__":
    main()