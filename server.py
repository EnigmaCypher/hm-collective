"""Start the H&M Collective bookstore.

    python server.py           # then open http://localhost:8000
    python server.py --open    # also opens your browser
"""
import sys

if sys.version_info < (3, 9):
    sys.exit("H&M Collective needs Python 3.9 or newer.")

from backend.server import main  # noqa: E402

if __name__ == "__main__":
    main(open_browser="--open" in sys.argv)