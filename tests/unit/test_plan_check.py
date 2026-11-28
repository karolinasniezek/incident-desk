import os
from pathlib import Path
import subprocess
import textwrap

import pytest


WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/plan-check.yml"


@pytest.mark.parametrize(
    ("changed", "plan", "expected"),
    [
        (["incidentdesk/priority.py"], None, 0),
        (["docs/plans/12.md"], "## Goal\n## Steps\n## Tests\n## Risks\n## Out of scope\n", 0),
        (
            ["docs/plans/12.md", "incidentdesk/priority.py"],
            "## Goal\n## Steps\n## Tests\n## Risks\n## Out of scope\n",
            1,
        ),
        (["docs/plans/12.md"], "## Goal\n## Steps\n## Tests\n## Risks\n", 1),
    ],
)
def test_plan_check(tmp_path, changed, plan, expected):
    workflow = WORKFLOW.read_text()
    steps = [
        textwrap.dedent(part.split("\n      - name:", 1)[0])
        for part in workflow.split("        run: |\n")[1:]
    ]
    assert len(steps) == 2

    git = tmp_path / "git"
    git.write_text('#!/bin/sh\nprintf "%s\\n" "$CHANGED_FILES"\n')
    git.chmod(0o755)
    if plan is not None:
        plan_file = tmp_path / "docs/plans/12.md"
        plan_file.parent.mkdir(parents=True)
        plan_file.write_text(plan)
    env = {
        **os.environ,
        "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}",
        "BASE": "main",
        "CHANGED_FILES": "\n".join(changed),
    }

    result = 0
    for step in steps:
        result = subprocess.run(["bash", "-e", "-c", step], cwd=tmp_path, env=env).returncode
        if result:
            break
    assert result == expected
