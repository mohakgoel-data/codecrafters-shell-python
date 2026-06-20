import os
import sys


def main():
    builtins = {"echo", "exit", "type", "pwd"}

    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        command = input().strip()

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
                print(f"{target}: not found")

        else:
            print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()