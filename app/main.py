import sys


def main():
    builtins = ["echo", "exit", "type"]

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
                print(f"{cmd}: not found")

        else:
            print(f"{command}: command not found")


if __name__ == "__main__":
    main()