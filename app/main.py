import os
import sys
import shutil
import subprocess


def main():
    builtins = {"echo", "exit", "type", "pwd", "cd"}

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

        # exit
        if cmd == "exit":
            sys.exit(0)

        # echo
        elif cmd == "echo":
            print(" ".join(parts[1:]))

        # pwd
        elif cmd == "pwd":
            print(os.getcwd())

        # cd
        elif cmd == "cd":
            if len(parts) < 2:
                continue

            directory = parts[1]

            try:
                os.chdir(directory)
            except FileNotFoundError:
                print(f"cd: {directory}: No such file or directory")

        # type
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

        # external commands
        else:
            executable = shutil.which(cmd)

            if executable:
                subprocess.run(
                    [cmd] + parts[1:],
                    executable=executable,
                    check=False
                )
            else:
                print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()