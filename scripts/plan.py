"""Split the task list into chunks for the GitHub Actions matrix.

Input (argv[1]): comma-separated SWE-bench image names, or empty for every line of tasks_all.txt.
Output (stdout): one line `matrix=<json>` for $GITHUB_OUTPUT. At most 4 chunks run in parallel.
"""
import json
import pathlib
import sys

arg = sys.argv[1].strip() if len(sys.argv) > 1 else ""
if arg:
    tasks = [t.strip() for t in arg.split(",") if t.strip()]
else:
    tasks = [l.strip() for l in pathlib.Path("tasks_all.txt").read_text().splitlines() if l.strip()]
n = min(4, len(tasks))
chunks = [tasks[i::n] for i in range(n)]
print("matrix=" + json.dumps({"include": [{"chunk": ",".join(c)} for c in chunks]}))
