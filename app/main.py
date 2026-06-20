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

        if cmd == "exit" and len(parts) > 1 and parts[1] == "0":
            break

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
                subprocess.run([executable] + parts[1:])
            else:
                print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()