"""Check synchronized review against the same 35-file repo as Git tab restoration."""
from functools import partial

from test_git_tabs import project
from test_preview_project import run


if __name__ == "__main__":
    fixture = partial(project, kind="gr", suite="REVIEW")
    run("gr", ("next", "scroll", "page", "draft"), fixture, capture_mode="mac")
