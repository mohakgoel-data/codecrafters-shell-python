import sys
import os
import shlex
import subprocess

def find_executable(cmd):
    path_dirs = os.environ.get("PATH", "").split(os.pathsep)
    for d in path_dirs:
        full_path = os.path.join(d, cmd)
        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
            return full_path
    return None

BUILTINS = ["echo", "exit", "type", "pwd", "cd", "jobs"]
background_jobs = []

def parse_redirection(tokens):
    stdout_file = None
    stdout_mode = "w"
    stderr_file = None
    stderr_mode = "w"
    new_tokens = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok in (">", "1>"):
            stdout_file = tokens[i+1]
            stdout_mode = "w"
            i += 2
        elif tok in (">>", "1>>"):
            stdout_file = tokens[i+1]
            stdout_mode = "a"
            i += 2
        elif tok == "2>":
            stderr_file = tokens[i+1]
            stderr_mode = "w"
            i += 2
        elif tok == "2>>":
            stderr_file = tokens[i+1]
            stderr_mode = "a"
            i += 2
        else:
            new_tokens.append(tok)
            i += 1
    return new_tokens, stdout_file, stdout_mode, stderr_file, stderr_mode

def next_job_num():
    if not background_jobs:
        return 1
    return max(j["job_num"] for j in background_jobs) + 1

def reap_jobs(out=None):
    target = out if out else sys.stdout
    for job in background_jobs:
        if job["status"] == "Running" and job["proc"].poll() is not None:
            job["status"] = "Done"

    sorted_jobs = sorted(background_jobs, key=lambda j: j["job_num"])
    n = len(sorted_jobs)
    done_jobs = [j for j in sorted_jobs if j["status"] == "Done"]
    for job in done_jobs:
        idx = sorted_jobs.index(job)
        if idx == n - 1:
            marker = "+"
        elif idx == n - 2:
            marker = "-"
        else:
            marker = " "
        cmd_display = job["cmd_base"]
        target.write(f"[{job['job_num']}]{marker}  {'Done':<24}{cmd_display}\n")
    target.flush()

    background_jobs[:] = [j for j in background_jobs if j["status"] != "Done"]

def print_jobs(out):
    for job in background_jobs:
        if job["status"] == "Running" and job["proc"].poll() is not None:
            job["status"] = "Done"

    sorted_jobs = sorted(background_jobs, key=lambda j: j["job_num"])
    n = len(sorted_jobs)
    for idx, job in enumerate(sorted_jobs):
        if idx == n - 1:
            marker = "+"
        elif idx == n - 2:
            marker = "-"
        else:
            marker = " "
        status = job["status"]
        cmd_display = job["cmd_base"] + (" &" if status == "Running" else "")
        out.write(f"[{job['job_num']}]{marker}  {status:<24}{cmd_display}\n")
    out.flush()

    background_jobs[:] = [j for j in background_jobs if j["status"] != "Done"]

def split_pipeline(tokens):
    segments = []
    current = []
    for tok in tokens:
        if tok == "|":
            segments.append(current)
            current = []
        else:
            current.append(tok)
    segments.append(current)
    return segments

def run_pipeline(segments, background):
    procs = []
    prev_stdout = None
    n = len(segments)

    parsed_segments = []
    for seg in segments:
        seg_tokens, stdout_file, stdout_mode, stderr_file, stderr_mode = parse_redirection(seg)
        parsed_segments.append((seg_tokens, stdout_file, stdout_mode, stderr_file, stderr_mode))

    open_files = []

    for i, (seg_tokens, stdout_file, stdout_mode, stderr_file, stderr_mode) in enumerate(parsed_segments):
        if not seg_tokens:
            continue
        cmd = seg_tokens[0]
        args = seg_tokens[1:]

        stdin_src = prev_stdout if prev_stdout is not None else None

        if i == n - 1:
            if stdout_file:
                stdout_fh = open(stdout_file, stdout_mode)
                open_files.append(stdout_fh)
                stdout_dst = stdout_fh
            else:
                stdout_dst = None
        else:
            stdout_dst = subprocess.PIPE

        stderr_dst = None
        if stderr_file:
            stderr_fh = open(stderr_file, stderr_mode)
            open_files.append(stderr_fh)
            stderr_dst = stderr_fh

        path = find_executable(cmd)
        if path:
            proc = subprocess.Popen(
                [cmd] + args,
                stdin=stdin_src,
                stdout=stdout_dst,
                stderr=stderr_dst,
            )
        else:
            sys.stderr.write(f"{cmd}: command not found\n")
            sys.stderr.flush()
            proc = None

        if prev_stdout is not None:
            prev_stdout.close()

        if proc and proc.stdout:
            prev_stdout = proc.stdout
        else:
            prev_stdout = None

        procs.append(proc)

    if background:
        return procs, open_files

    for proc in procs:
        if proc:
            proc.wait()

    for f in open_files:
        f.close()

    return None, None

def main():
    while True:
        reap_jobs()
        sys.stdout.write("$ ")
        sys.stdout.flush()
        try:
            line = input()
        except EOFError:
            break

        if not line.strip():
            continue

        try:
            tokens = shlex.split(line, posix=True)
        except ValueError:
            continue

        background = False
        if tokens and tokens[-1] == "&":
            background = True
            tokens = tokens[:-1]

        if "|" in tokens:
            segments = split_pipeline(tokens)
            cmd_base = " ".join(tokens)
            if background:
                procs, open_files = run_pipeline(segments, True)
                last_proc = procs[-1] if procs else None
                jn = next_job_num()
                background_jobs.append({
                    "job_num": jn,
                    "pid": last_proc.pid if last_proc else 0,
                    "proc": last_proc,
                    "cmd_base": cmd_base,
                    "status": "Running"
                })
                sys.stdout.write(f"[{jn}] {last_proc.pid if last_proc else 0}\n")
                sys.stdout.flush()
            else:
                run_pipeline(segments, False)
            continue

        cmd_str_tokens = list(tokens)

        tokens, stdout_file, stdout_mode, stderr_file, stderr_mode = parse_redirection(tokens)

        if not tokens:
            continue

        cmd = tokens[0]
        args = tokens[1:]

        stdout_fh = open(stdout_file, stdout_mode) if stdout_file else None
        stderr_fh = open(stderr_file, stderr_mode) if stderr_file else None

        out_target = stdout_fh if stdout_fh else sys.stdout
        err_target = stderr_fh if stderr_fh else sys.stderr

        if cmd == "exit":
            if stdout_fh: stdout_fh.close()
            if stderr_fh: stderr_fh.close()
            code = int(args[0]) if args else 0
            sys.exit(code)

        elif cmd == "echo":
            out_target.write(" ".join(args) + "\n")
            out_target.flush()

        elif cmd == "pwd":
            out_target.write(os.getcwd() + "\n")
            out_target.flush()

        elif cmd == "cd":
            target = args[0] if args else os.path.expanduser("~")
            if target == "~":
                target = os.path.expanduser("~")
            try:
                os.chdir(target)
            except FileNotFoundError:
                err_target.write(f"cd: {target}: No such file or directory\n")
                err_target.flush()

        elif cmd == "type":
            if args:
                name = args[0]
                if name in BUILTINS:
                    out_target.write(f"{name} is a shell builtin\n")
                else:
                    path = find_executable(name)
                    if path:
                        out_target.write(f"{name} is {path}\n")
                    else:
                        out_target.write(f"{name}: not found\n")
                out_target.flush()

        elif cmd == "jobs":
            print_jobs(out_target)

        else:
            path = find_executable(cmd)
            if path:
                try:
                    if background:
                        proc = subprocess.Popen(
                            [cmd] + args,
                            stdout=stdout_fh if stdout_fh else None,
                            stderr=stderr_fh if stderr_fh else None,
                        )
                        cmd_base = " ".join(cmd_str_tokens)
                        jn = next_job_num()
                        background_jobs.append({
                            "job_num": jn,
                            "pid": proc.pid,
                            "proc": proc,
                            "cmd_base": cmd_base,
                            "status": "Running"
                        })
                        sys.stdout.write(f"[{jn}] {proc.pid}\n")
                        sys.stdout.flush()
                    else:
                        subprocess.run(
                            [cmd] + args,
                            stdout=stdout_fh if stdout_fh else None,
                            stderr=stderr_fh if stderr_fh else None,
                        )
                except Exception:
                    pass
            else:
                err_target.write(f"{cmd}: command not found\n")
                err_target.flush()

        if stdout_fh: stdout_fh.close()
        if stderr_fh: stderr_fh.close()

if __name__ == "__main__":
    main()