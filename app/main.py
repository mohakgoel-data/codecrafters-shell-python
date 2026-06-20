import sys


import os

def main():
    builtins = {"echo", "exit", "type"}

    while True:
        command = input("$ ")

        parts = command.split()

        if len(parts) == 0:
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
                found = False

                for directory in os.environ["PATH"].split(os.pathsep):
                    full_path = os.path.join(directory, cmd)

                    if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
                        print(f"{cmd} is {full_path}")
                        found = True
                        break

                if not found:
                    print(f"{cmd}: not found")

        else:
            print(f"{command}: command not found")

if __name__ == "__main__":
    main()