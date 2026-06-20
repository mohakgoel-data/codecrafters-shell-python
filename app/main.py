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
    import os
    import sys

    while True:
        sys.stdout.write("$ ")
        sys.stdout.flush()

        command = input().strip()

        if command == "exit 0":
            break

        elif command == "pwd":
            print(os.getcwd())

        else:
            print(f"{command}: command not found")


if __name__ == "__main__":
    main()