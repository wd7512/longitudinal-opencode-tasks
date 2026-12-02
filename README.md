# longitudinal-opencode-tasks

The task panel for the
[`longitudinal-opencode-evaluation`](https://github.com/wd7512/longitudinal-opencode-evaluation)
study: 50 tasks from three sources. Public.

## Layout

| Path | What |
| --- | --- |
| `sources.toml` | Every source (repository, commit, licence) and the tasks taken from it. The single place a task is added. |
| `<task>/` | A **vendored** task: a byte-for-byte copy of the source's task folder. Harbor finds git tasks by folder name at the repository root, so study jobs clone this repository directly. |
| `tasks/<task>.toml` | The **pin** for every task, vendored or not: source URL, commit, path and git tree hash; images; declared resources; licence; and the `[machine_check]` result on the study host. |
| `licenses/<source>/` | The licence files of each vendored source. |
| `scripts/import_tasks.py` | Writes the folders and pins from `sources.toml`, checks them, and records machine checks. |

## Sources

| Source | Tasks | Licence | Vendored |
| --- | --- | --- | --- |
| [wd7512/tb21-arm64](https://github.com/wd7512/tb21-arm64) @ `bbc9773` (Terminal-Bench 2.1) | 11 | Apache-2.0 (LICENSE, NOTICE) | yes |
| [datacurve-ai/deep-swe](https://github.com/datacurve-ai/deep-swe) @ `0b9fabb` (DeepSWE) | 9 | Apache-2.0 for the task material; each upstream project under its own permissive licence (PROVENANCE.md) | yes |
| [harbor-framework/harbor-index](https://github.com/harbor-framework/harbor-index) @ `35f01ec` (Harbor Index 1.4) | 30 | **none stated** in the (public) repository | yes, by the study owner's decision (2026-12-02) |

The Harbor Index repository is public but has no licence file. Its tasks are copied here by the
study owner's decision, unmodified, so every study job clones one repository. Each task adapts
an upstream benchmark under that benchmark's own licence (see the task's README).

## Adding a task

1. Check its licence. Add it to its source's `tasks` list in `sources.toml` (or add a source).
2. `python scripts/import_tasks.py import` (Python 3.11+), then commit.
3. `python scripts/import_tasks.py check`: every vendored folder's tree must equal the source's.
4. Run the machine check on the study host (study repo, `docs/how-to/how-to-add-a-task-and-run-it.md`),
   then `python scripts/import_tasks.py record <machine-check.json> <receipt>` and commit.

Never edit a vendored folder by hand: a fix goes upstream (or into a fork listed as a new
source), and is imported from a new commit.
