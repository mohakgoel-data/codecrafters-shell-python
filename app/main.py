import os
import sys
import shutil
import subprocess


def main():
    builtins = {"echo", "exit", "type", "pwd"}

    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        try:
            command = input()
        except EOFError:
            break

        command = command.strip()

        if not command:
            continue

        parts = command.split()
        cmd = parts[0]

        if cmd == "exit":
            exit_code = 0

            if len(parts) > 1:
                try:
                    exit_code = int(parts[1])
                except ValueError:
                    exit_code = 1

            sys.exit(exit_code)

        elif cmd == "echo":
            print(" ".join(parts[1:]))

        elif cmd == "pwd":
            print(os.getcwd())

        elif cmd == "type":
            if len(parts) < 2:
                continue

            target = parts[1]

            if target in builtins:
                print(f"{target} is a shell builtin")
            else:
                executable = shutil.which(target)

                if executable:
                    print(f"{target} is {executable}")
                else:
                    print(f"{target}: not found")

        else:
            executable = shutil.which(cmd)

            if executable:
                try:
                    subprocess.run(
                        [cmd] + parts[1:],
                        executable=executable,
                        check=False,
                    )
                except Exception:
                    print(f"{cmd}: command not found")
            else:
                print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()