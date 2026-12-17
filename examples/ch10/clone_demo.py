"""Marcus clones the shared repository, then pulls the merged change (fictional).

So that the example runs anywhere, without a network or an account, a Git setting
(`url.<base>.insteadOf`) makes the GitHub address below read from a local folder.
The commands are exactly as typed. `git pull` is shown as its two steps, fetch and
merge, because the fetch reports the folder that stands in for GitHub.
"""

import tempfile
from pathlib import Path

import history_tools
from branch_demo import KOFI, SAM, kofi_commits, kofi_starts, merge_args
from history_tools import build, git, show
from revert_fix import fix

ADDRESS = "https://github.com/ORGANIZATION/"
MARCUS = "2027-04-20T08:45:00-06:00"


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        team = build(root)  # the team's copy, at v0.8.1 after the fix
        fix(team)
        git(root, "clone", "-q", "--bare", "screening", "shared/screening.git")
        settings = root / "gitconfig"
        settings.write_text(f'[url "{root / "shared"}/"]\n\tinsteadOf = {ADDRESS}\n')
        history_tools.GLOBAL_CONFIG = str(settings)
        git(team, "remote", "add", "origin", f"{ADDRESS}screening.git")

        desk = root / "marcus"
        desk.mkdir()
        show(desk, "clone", f"{ADDRESS}screening.git", who="marcus", when=MARCUS)
        marcus = desk / "screening"
        show(marcus, "remote", who="marcus", when=MARCUS)
        show(marcus, "config", "remote.origin.url", who="marcus", when=MARCUS)
        show(marcus, "log", "--oneline", "-1", who="marcus", when=MARCUS)

        kofi_starts(team)  # pull request #3, merged and pushed by Sam
        git(team, "add", ".", when=KOFI)
        kofi_commits(team)
        git(team, "switch", "-q", "main", who="sam", when=SAM)
        git(team, *merge_args(3, "report/commit-id"), who="sam", when=SAM)
        git(team, "push", "-q", "origin", "main", who="sam", when=SAM)

        show(marcus, "fetch", "-q", who="marcus", when=SAM)
        show(marcus, "merge", "--ff-only", "origin/main", who="marcus", when=SAM)


if __name__ == "__main__":
    main()
