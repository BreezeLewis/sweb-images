"""Build OpenHands sandbox images on a GitHub runner and push them to Aliyun ACR (2026-12-13).

Same recipe as D:\\SYSU-PhD\\swe_test\\build_oh_image.py on the lab PC: SWE-bench eval image as the base,
OpenHands agent-server added with target=source-minimal, SDK commit b0789c7. Run from inside the SDK checkout
(the build tool finds the source tree from the current directory).

Usage: python build_one.py "swebench/sweb.eval.x86_64.django_1776_django-12419:latest,..."
Env:   ACR_REGISTRY, ACR_NS (registry login happens in the workflow before this runs)
Output: mapping.csv in the repo root (base image, original ghcr tag, ACR tag, seconds, status)
"""
import os
import subprocess
import sys
import time
from pathlib import Path

from openhands.agent_server.docker.build import BuildOptions, build

REG = os.environ["ACR_REGISTRY"]
NS = os.environ["ACR_NS"]
OUT = Path(os.environ.get("GITHUB_WORKSPACE", ".")) / "mapping.csv"


def sh(*args):
    print("+", " ".join(args), flush=True)
    subprocess.run(args, check=True)


def acr_name(base):
    # swebench/sweb.eval.x86_64.django_1776_django-12419:latest -> oh-django-1776-django-12419
    inst = base.split("sweb.eval.x86_64.")[1].split(":")[0]
    return f"{REG}/{NS}/oh-{inst.replace('_', '-').lower()}:b0789c7"


for base in [b.strip() for b in sys.argv[1].split(",") if b.strip()]:
    t0 = time.time()
    status, ghcr, dst = "ok", "", acr_name(base)
    try:
        src = "docker.io/" + base
        sh("docker", "pull", src)
        tags = build(opts=BuildOptions(base_image=src, target="source-minimal",
                                       platforms=["linux/amd64"], push=False))
        ghcr = tags[0]
        sh("docker", "tag", ghcr, dst)
        sh("docker", "push", dst)
    except Exception as ex:  # keep going with the other tasks, record the failure
        status = f"FAILED: {type(ex).__name__}: {ex}"[:300].replace(",", ";")
        print(status, flush=True)
    secs = round(time.time() - t0)
    with OUT.open("a") as f:
        f.write(f"{base},{ghcr},{dst},{secs},{status}\n")
    # free disk for the next task (the runner has limited space)
    for img in filter(None, [dst, ghcr, "docker.io/" + base]):
        subprocess.run(["docker", "rmi", "-f", img], capture_output=True)
    subprocess.run(["docker", "builder", "prune", "-af"], capture_output=True)
    subprocess.run(["docker", "image", "prune", "-af"], capture_output=True)
    print(f"== {base}: {status} in {secs} s", flush=True)
