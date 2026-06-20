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
            print(" ".join(parts[1:]))

        # pwd
        elif cmd == "pwd":
            print(os.getcwd())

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
            except FileNotFoundError:
                print(f"cd: {target}: No such file or directory")
            except NotADirectoryError:
                print(f"cd: {target}: No such file or directory")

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
                try:
                    subprocess.run(
                        [cmd] + parts[1:],
                        executable=executable,
                        check=False
                    )
                except Exception:
                    print(f"{cmd}: command not found")
            else:
                print(f"{cmd}: command not found")


if __name__ == "__main__":
    main()