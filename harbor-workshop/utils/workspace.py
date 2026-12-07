"""Small helpers for the notebook. None of this is Harbor: it keeps the cells about the ideas."""
import collections
import json
import pathlib
import shutil

AGENT_ID = "workshops"   # The LangSmith agent that the workshop's traces, dataset and experiments go under.


def workshops_project(client) -> str:
    """The tracing project of the agent Workshops, for its Development environment. Makes the agent if it is missing."""
    try:
        agent = client.agents.retrieve(AGENT_ID)
    except Exception:
        agent = client.agents.create(id=AGENT_ID, name="Workshops", source_type="EXTERNAL", agent_type="CUSTOM")
    development = next(e for e in agent.environments if e.environment == "DEVELOPMENT")
    return client.read_project(project_id=development.tracer_session_id).name


def seed_workspace(task: pathlib.Path, workspace: pathlib.Path) -> pathlib.Path:
    """Make `workspace` look like the task's sandbox: the month's files, and an empty output folder.

    It copies what the task's Dockerfile copies, so you can run the same agent with no sandbox.
    """
    if workspace.exists():
        shutil.rmtree(workspace)
    shutil.copytree(task / "environment" / "data", workspace / "data")
    (workspace / "output").mkdir()
    return workspace


def print_tree(root: pathlib.Path) -> None:
    """Print a folder as a tree."""
    root = pathlib.Path(root)
    print(f"{root.name}/")
    for path in sorted(root.rglob("*")):
        if any(part.startswith(".") or part == "__pycache__" for part in path.parts):
            continue
        depth = len(path.relative_to(root).parts)
        print(f"{'  ' * depth}{path.name}{'/' if path.is_dir() else ''}")


def job_scores(jobs: pathlib.Path) -> dict[str, float]:
    """The mean of each check over the trials of the newest Harbor job in `jobs`."""
    newest = sorted(path for path in pathlib.Path(jobs).iterdir() if path.is_dir())[-1]
    checks = collections.defaultdict(list)
    for file in newest.glob("*/verifier/reward.json"):
        for key, score in json.loads(file.read_text()).items():
            checks[key].append(score)
    return {key: round(sum(scores) / len(scores), 2) for key, scores in checks.items()}


def show(scores: dict[str, float], title: str = "") -> None:
    """Print a job's checks, one for each line."""
    if title:
        print(title)
    for key, score in scores.items():
        print(f"  {key:20} {score:.2f}")


def run_reference_solution(task: pathlib.Path, workspace: pathlib.Path) -> None:
    """Run the task's reference solution in a local folder, as the oracle does in a sandbox."""
    import subprocess
    script = (task / "solution" / "solve.sh").read_text().replace("cd /app", f'cd "{workspace}"')
    subprocess.run(["bash", "-c", script], check=True)


def run_live(command: str, columns: int = 130) -> None:
    """Run a command that draws a live display for a terminal, such as `harbor run`, and keep the display in place.

    A notebook is not a terminal: each redraw of a progress bar becomes new lines. This gives the command
    a terminal of its own, keeps track of what that terminal shows, and prints it again over the last print.
    """
    import fcntl, os, pty, re, select, struct, subprocess, termios, time
    from IPython.display import clear_output

    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 60, columns, 0, 0))
    process = subprocess.Popen(command, shell=True, stdin=slave, stdout=slave, stderr=slave, close_fds=True,
                               env={**os.environ, "TERM": "xterm-256color", "COLUMNS": str(columns)})
    os.close(slave)

    lines, row, drawn = [""], 0, 0.0
    part = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])|\r|\n|[^\x1b\r\n]+|\x1b")

    def draw() -> None:
        clear_output(wait=True)
        print("\n".join(lines).rstrip())

    while True:
        ready, _, _ = select.select([master], [], [], 0.3)
        try:
            data = os.read(master, 65536).decode(errors="replace") if ready else ""
        except OSError:   # The command closed its terminal.
            break
        if ready and not data:
            break
        for match in part.finditer(data):
            text, count, code = match.group(0), match.group(1), match.group(2)
            if text == "\n":
                row += 1
                if row == len(lines):
                    lines.append("")
            elif code == "A":                    # Cursor up.
                row = max(0, row - int(count or 1))
            elif code == "K":                    # Erase the line.
                lines[row] = ""
            elif code == "m":                    # A colour. The notebook shows it.
                lines[row] += text
            elif code is None and text not in ("\r", "\x1b"):
                lines[row] += text
        if time.time() - drawn > 0.5:
            draw()
            drawn = time.time()
    process.wait()
    os.close(master)
    draw()


if __name__ == "__main__":   # run.sh uses this to find the project.
    from langsmith import Client
    print(workshops_project(Client()))
