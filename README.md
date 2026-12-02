# longitudinal-opencode-tasks

The pinned task panel for the `longitudinal-opencode-evaluation` study. Private until each task's
licence and the screening sources' licences are checked.

Each file in `tasks/` pins one task: where its bytes come from (a git repository and commit, plus
the task folder's git tree hash), the container image and digest it runs, its licence, and the
machine-check result on the study's AMD host with the receipt that produced it.

The study's block job files read their task source from these pins (`scripts/make_blocks.py` in
the study repo). The jobs clone the public source named in the pin, not this repository: the
Slurm nodes hold no GitHub credentials, and the pinned commit and tree hash fix the task bytes.

To add a task: commit its pin here, with a machine-check receipt from the study host, before any
study job file uses it.
