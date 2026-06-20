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

        # Handle > and 1>
        if ">" in parts:
            idx = parts.index(">")
            if idx + 1 < len(parts):
                stdout_file = parts[idx + 1]
                parts = parts[:idx]

        elif "1>" in parts:
            idx = parts.index("1>")
            if idx + 1 < len(parts):
                stdout_file = parts[idx + 1]
                parts = parts[:idx]

        if not parts:
            continue

        cmd = parts[0]

        # exit
        if cmd == "exit":
            exit_code = 0
            if len(parts) > 1:
                try:
                    exit_code = int(parts[1])
                except ValueError:
                    exit_code = 1
            sys.exit(exit_code)

        # echo
        elif cmd == "echo":
            output = " ".join(parts[1:]) + "\n"

            if stdout_file:
                with open(stdout_file, "w") as f:
                    f.write(output)
            else:
                sys.stdout.write(output)

        # pwd
        elif cmd == "pwd":
            output = os.getcwd() + "\n"

            if stdout_file:
                with open(stdout_file, "w") as f:
                    f.write(output)
            else:
                sys.stdout.write(output)

        # cd
        elif cmd == "cd":
            if len(parts) < 2:
                target = os.path.expanduser("~")
            else:
                target = parts[1]
                if target == "~":
                    target = os.path.expanduser("~")

            try:
                os.chdir(target)
            except (FileNotFoundError, NotADirectoryError):
                print(f"cd: {target}: No such file or directory")

        # type
        elif cmd == "type":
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

            if executable:
                if stdout_file:
                    with open(stdout_file, "w") as f:
                        subprocess.run(
                            [cmd] + parts[1:],
                            executable=executable,
                            stdout=f,
                            stderr=sys.stderr,
                            check=False,
                        )
                else:
                    subprocess.run(
                        [cmd] + parts[1:],
                        executable=executable,
                        check=False,
                    )
            else:
                print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()