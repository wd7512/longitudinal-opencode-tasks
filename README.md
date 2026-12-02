# longitudinal-opencode-tasks

The pinned task panel for the `longitudinal-opencode-evaluation` study. Public: every pinned task
so far is Apache-2.0 (Terminal-Bench 2.1). Check each new task's licence before pinning it.

Each file in `tasks/` pins one task: where its bytes come from (a git repository and commit, plus
the task folder's git tree hash), the container image and digest it runs, its licence, and the
machine-check result on the study's AMD host with the receipt that produced it.

The study's block job files read their task source from these pins (`scripts/make_blocks.py` in
the study repo). The jobs clone the source named in the pin (the commit and tree hash fix the
task bytes), not this repository.

To add a task: commit its pin here, with a machine-check receipt from the study host, before any
study job file uses it.
