# longitudinal-opencode-tasks

The task panel for the
[`longitudinal-opencode-evaluation`](https://github.com/wd7512/longitudinal-opencode-evaluation)
study: 45 tasks from three sources. Public.

## Layout

| Path | What |
| --- | --- |
| `sources.toml` | Every source (repository, commit, licence) and the tasks taken from it. The single place a task is added. |
| `<task>/` | A **vendored** task: the study's exact version, first copied byte for byte from the source's task folder, then changed where the study needs it. Harbor finds git tasks by folder name at the repository root, so study jobs clone this repository directly. |
| `tasks/<task>.toml` | The **pin** for every task, vendored or not: source URL, commit, path and git tree hash; images; declared resources; licence; and the `[machine_check]` result on the study host. |
| `licenses/<source>/` | The licence files of each vendored source. |
| `scripts/import_tasks.py` | Writes the folders and pins from `sources.toml`, checks them, and records machine checks. |

## Sources

| Source | Tasks | Licence | Vendored |
| --- | --- | --- | --- |
| [wd7512/tb21-arm64](https://github.com/wd7512/tb21-arm64) @ `bbc9773` (Terminal-Bench 2.1) | 11 | Apache-2.0 (LICENSE, NOTICE) | yes |
| [datacurve-ai/deep-swe](https://github.com/datacurve-ai/deep-swe) @ `0b9fabb` (DeepSWE) | 9 | Apache-2.0 for the task material; each upstream project under its own permissive licence (PROVENANCE.md) | yes |
| [harbor-framework/harbor-index](https://github.com/harbor-framework/harbor-index) @ `35f01ec` (Harbor Index 1.4) | 25 | **none stated** in the (public) repository | yes, by the study owner's decision (2026-12-02) |

The Harbor Index repository is public but has no licence file. Its tasks are copied here by the
study owner's decision, so every study job clones one repository. Each task adapts
an upstream benchmark under that benchmark's own licence (see the task's README).

## Adding a task

1. Check its licence. Add it to its source's `tasks` list in `sources.toml` (or add a source).
2. `python scripts/import_tasks.py import` (Python 3.11+), then commit.
3. `python scripts/import_tasks.py check`: lists each vendored folder as `source` (equal to the source's tree) or `changed`.
4. Run the machine check on the study host (study repo, `docs/how-to/how-to-add-a-task-and-run-it.md`),
   then `python scripts/import_tasks.py record <machine-check.json> <receipt>` and commit.

## Changing a task

A task folder is the study's version: change it directly, and say what and why in the commit
message. `import` never overwrites an existing folder; it rewrites the pin from the folder. A
changed folder needs a new machine check (step 4), and a study that compares results across the
change must say so.

**Offline (2026-12-03).** The 23 tasks that had internet declare `network_mode = "no-network"`, so
an agent cannot look answers up. The 11 Terminal-Bench ones build `FROM` their published image
(pinned by digest) and add, with no network needed: the test tools (uv, Python 3.13, the tests'
packages), and local sources for what the agent installs (Python wheels in `/opt/offline/wheels`
via `PIP_FIND_LINKS`, downloaded `.deb`s with the apt lists kept, the POV-Ray archives in
`/app/sources`, and the Hugging Face dataset, tokenizer and model in the local cache, revisions
pinned). Instructions changed only from "install X" to "install X from <local place>".

**swebenchverified-fix-django-mti-parent-link offline (2026-12-04).** Its agent environment was
still `public` (the verifier was already offline), so an agent could fetch Django's fix; now
`no-network`, with nothing else changed (its image already holds the repository and test
environment).

**Wave 3 offline (2026-12-17).** Six wave-3 Harbor Index tasks gave the agent the internet:
replicationbench-find-galactic-vz-peaks, sldbench-discover-vocab-scaling-law,
spider2-dbt-twilio-messaging and swtbenchverified-test-runserver-zero-address declared `public`, and
scicode-dna-binding-site-scanner and scicode-tetrahedron-dos-integral declared no `network_mode`,
which Harbor reads as `public`. All six are now `no-network`. Their images already hold what the
agent needs (datasets, the repository, the dbt packages), so nothing else changed except in
spider2-dbt-twilio-messaging: its packages are already in `dbt_packages/`, so the oracle no longer
runs `dbt deps` (which needs dbt Hub) and the instruction says the packages are installed instead of
asking for `dbt deps`. Six tasks outside wave 3 still give the agent the internet:
scicode-gaussian-beam-through-lens (no `network_mode`), skillsbench-ocr-receipts-to-excel,
spider2-dbt-airport-arrivals, swebenchpro-fix-teleport-k8s-session-path,
swesmith-fix-oauth1-header-params and usaco-assign-cows-to-barns.

**Speed-measuring tasks dropped (2026-12-03).** algotune-optimize-lti-sim, -matrix-sqrt and
-ode-seirs and gso-speedup-numpy-strings and -pandas-merge scored by a speedup measured during
verification. On shared nodes their oracles passed or failed with the load from other jobs (study
repo, machine checks 92829, 92852, 92903, 92904), so their rewards would carry that noise. They
were removed by the study owner's decision; the panel is 45 tasks.
