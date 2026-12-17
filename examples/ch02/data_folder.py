"""Where the expense project keeps its data (Chapter 2).

The folder comes from the environment variable EXPENSE_DATA_DIR when it is set, and
otherwise from a default inside the project. The same code then works on a laptop, in a
container, and on a server. Chapter 11's settings follow the same pattern.
"""

import os
from collections.abc import Mapping
from pathlib import PurePosixPath

DEFAULT_FOLDER = "data"


def data_folder(environ: Mapping[str, str] = os.environ) -> PurePosixPath:
    """The folder named by EXPENSE_DATA_DIR, or the default if it is unset or empty."""
    return PurePosixPath(environ.get("EXPENSE_DATA_DIR") or DEFAULT_FOLDER)


if __name__ == "__main__":
    print(f"Data folder: {data_folder()}")
