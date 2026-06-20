import sys

import os
import subprocess


def find_executable(cmd):
    for directory in os.environ["PATH"].split(os.pathsep):
        full_path = os.path.join(directory, cmd)

        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
            return full_path

    return None


def main():
    builtins = {"echo", "exit", "type"}

    while True:
        command = input("$ ")
        parts = command.split()

        if not parts:
            continue

        if parts[0] == "exit":
            break

        elif parts[0] == "echo":
            print(" ".join(parts[1:]))

        elif parts[0] == "type":
            cmd = parts[1]

            if cmd in builtins:
                print(f"{cmd} is a shell builtin")
            else:
                path = find_executable(cmd)

                if path:
                    print(f"{cmd} is {path}")
                else:
                    print(f"{cmd}: not found")

        else:
            executable = find_executable(parts[0])

            if executable:
                subprocess.run(
                    [parts[0]] + parts[1:],
                    executable=executable
                )
            else:
                print(f"{parts[0]}: command not found")


if __name__ == "__main__":
    main()