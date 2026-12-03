"""Import the tasks listed in sources.toml, and record machine-check results in their pins.

Usage (Python 3.11+, git):
    python scripts/import_tasks.py import
        For every task in sources.toml: copy the folder byte for byte from the source commit to
        <task>/ when the source is vendored and <task>/ does not exist yet (plus the source's
        licence files to licenses/<source>/), and write the pin tasks/<task>.toml. An existing
        <task>/ is the study's version and is never overwritten. Source clones are cached in
        .cache/ (not committed). Running it again on the same sources.toml writes the same bytes.
    python scripts/import_tasks.py check
        After committing: list each vendored folder as the same as its source or changed by the study.
    python scripts/import_tasks.py record MACHINE_CHECK_JSON RECEIPT [STUDY_COMMIT]
        Write each checked task's [machine_check] table into its pin from an HRR machine check.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tarfile
import io
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def clone(source: dict) -> Path:
    path = CACHE / source["name"]
    if not path.exists():
        CACHE.mkdir(exist_ok=True)
        subprocess.run(["git", "clone", "--quiet", "--filter=blob:none", "--no-checkout",
                        source["url"], str(path)], check=True)
    try:
        git("cat-file", "-e", f"{source['commit']}^{{commit}}", cwd=path)
    except subprocess.CalledProcessError:
        git("fetch", "--quiet", "origin", source["commit"], cwd=path)
    return path


def q(value: object) -> str:
    """TOML literal for a str, number, bool or list of those."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(q(v) for v in value) + "]"
    return json.dumps(str(value))


def extract(repo: Path, commit: str, path: str, dest: Path) -> None:
    """Write the tree at commit:path to dest, keeping file modes and symlinks."""
    data = subprocess.run(["git", "archive", "--format=tar", commit, path], cwd=repo,
                          check=True, capture_output=True).stdout
    if dest.exists():
        shutil.rmtree(dest)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar.getmembers():
            if not Path(member.name).is_relative_to(path):
                continue  # parent folders of a nested path
            rel = Path(member.name).relative_to(path)
            target = dest / rel
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.issym():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.symlink_to(member.linkname)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(member).read())
                target.chmod(0o755 if member.mode & 0o111 else 0o644)


def pin_text(source: dict, task: str, repo: Path) -> str:
    path = f"{source['prefix']}{task}"
    tree = git("rev-parse", f"{source['commit']}:{path}", cwd=repo).strip()
    blob = git("rev-parse", f"{source['commit']}:{path}/task.toml", cwd=repo).strip()
    source_config = tomllib.loads(git("show", f"{source['commit']}:{path}/task.toml", cwd=repo))
    local = ROOT / task / "task.toml"
    config = tomllib.loads(local.read_text()) if source["vendor"] and local.exists() else source_config
    env = config.get("environment", {})
    verifier = config.get("verifier", {})
    verifier_env = verifier.get("environment", {})
    authors = [a.get("name", "") for a in config.get("task", {}).get("authors", [])
               if isinstance(a, dict)] or config.get("metadata", {}).get("author_name", [])
    licence_files = [f"licenses/{source['name']}/{f}" for f in source["licence_files"]]
    lines = [
        "# Written by scripts/import_tasks.py from sources.toml; the [machine_check] table by",
        "# `import_tasks.py record`. Do not edit by hand.",
        f"name = {q(task)}",
        f"benchmark = {q(source['benchmark'])}",
        f"upstream_name = {q(source_config.get('task', {}).get('name', task))}",
        f"authors = {q(authors if isinstance(authors, list) else [authors])}",
        f"vendored = {q(source['vendor'])}"
        + ("   # <task>/ is the study's version, copied from the source; `check` shows if it changed"
           if source["vendor"] else "   # not copied here; jobs clone the source"),
        "",
        "[source]",
        f"name = {q(source['name'])}",
        f"url = {q(source['url'])}",
        f"commit = {q(source['commit'])}",
        f"path = {q(path)}",
        f"tree = {q(tree)}   # git tree of the task folder at the source commit",
        f"task_toml_blob = {q(blob)}",
        "",
        "[image]   # [image] and [resources]: as declared by the study's version of the task",
        f"mode = {q('prebuilt' if env.get('docker_image') else 'build')}   # HRR tasks.images",
        f"agent = {q(env.get('docker_image', 'built from environment/Dockerfile'))}",
        f"verifier_mode = {q(verifier.get('environment_mode', 'shared'))}",
    ]
    if verifier.get("environment_mode") == "separate":
        lines.append(f"verifier = {q(verifier_env.get('docker_image', 'built from tests/Dockerfile'))}")
    lines += [
        "",
        "[resources]",
        f"cpus = {q(env.get('cpus', 1))}",
        f"memory_mb = {q(env.get('memory_mb', env.get('memory', 'unset')))}",
        f"agent_timeout_s = {q(config.get('agent', {}).get('timeout_sec', 'unset'))}",
        f"verifier_timeout_s = {q(verifier.get('timeout_sec', 'unset'))}",
        f"agent_network = {q(config.get('agent', {}).get('network_mode', env.get('network_mode', 'public')))}",
        "",
        "[licence]",
        f"source = {q(source['licence'])}",
        f"files = {q(licence_files)}",
    ]
    return "\n".join(lines) + "\n"


def do_import() -> int:
    sources = tomllib.loads((ROOT / "sources.toml").read_text())["source"]
    (ROOT / "tasks").mkdir(exist_ok=True)
    for source in sources:
        repo = clone(source)
        if source["vendor"]:
            lic = ROOT / "licenses" / source["name"]
            lic.mkdir(parents=True, exist_ok=True)
            for name in source["licence_files"]:
                (lic / name).write_bytes(subprocess.run(
                    ["git", "show", f"{source['commit']}:{name}"], cwd=repo,
                    check=True, capture_output=True).stdout)
        for task in source["tasks"]:
            if source["vendor"] and not (ROOT / task).exists():
                extract(repo, source["commit"], f"{source['prefix']}{task}", ROOT / task)
            pin = ROOT / "tasks" / f"{task}.toml"
            recorded = ""
            if pin.exists() and "\n[machine_check]\n" in pin.read_text():
                recorded = "\n[machine_check]\n" + pin.read_text().split("\n[machine_check]\n", 1)[1]
            pin.write_text(pin_text(source, task, repo) + recorded)
            print(f"{source['name']}: {task}{' (vendored)' if source['vendor'] else ''}")
    return 0


def do_check() -> int:
    for pin_path in sorted((ROOT / "tasks").glob("*.toml")):
        pin = tomllib.loads(pin_path.read_text())
        if not pin.get("vendored"):
            continue
        here = git("rev-parse", f"HEAD:{pin['name']}").strip()
        same = here == pin["source"]["tree"]
        print(f"{'source ' if same else 'changed'} {pin['name']} {here}")
    return 0


def do_record(check_path: Path, receipt: str, study_commit: str = "") -> int:
    check = json.loads(check_path.read_text())
    source = check["task_source"].get("git", {})
    for task in check["tasks"]:
        name = task["name"]
        pin_path = ROOT / "tasks" / f"{name}.toml"
        if not pin_path.exists():
            print(f"skip {name}: no pin")
            continue
        head = pin_path.read_text().split("\n[machine_check]\n", 1)[0].rstrip("\n") + "\n"
        rows = {
            "receipt": receipt,
            "study_commit": study_commit,
            "hrr_version": check["tool_version"],
            "harbor_version": check["harbor_version"],
            "task_source_url": source.get("url", ""),
            "task_source_commit": source.get("commit", ""),
            "concurrency": check["concurrency"],
            "included": name in check["included"],
            "oracle_reward": task.get("oracle_reward"),
            "nothing_reward": task.get("nothing_reward"),
            "setup_error": task.get("setup_error"),
            "listen_ports": task.get("listen_ports"),
            "arch": task.get("arch"),
            "task_digest": task.get("digest"),   # HRR's hash of the task folder
            "memory_mb": task.get("memory_mb"),
            "oracle_agent_s": round(task["agent_s"], 1) if task.get("agent_s") is not None else None,
            "verifier_s": round(task["verifier_s"], 1) if task.get("verifier_s") is not None else None,
        }
        body = "".join(f"{k} = {q(v)}\n" for k, v in rows.items() if v is not None and v != "")
        pin_path.write_text(head + "\n[machine_check]\n" + body)
        print(f"recorded {name}: oracle {task.get('oracle_reward')} nothing {task.get('nothing_reward')}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["import"]:
        return do_import()
    if argv[:1] == ["check"]:
        return do_check()
    if argv[:1] == ["record"] and len(argv) in (3, 4):
        return do_record(Path(argv[1]), argv[2], argv[3] if len(argv) == 4 else "")
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
