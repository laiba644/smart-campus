"""
AIMA bridge: loads the AIMA-Python reference code kept in the aima/ folder.

Roman Urdu: AIMA ki files (search.py, csp.py, logic.py ...) "from utils import *" jaise flat imports
use karti hain, is liye aima/ folder ko sys.path mein dalna parta hai. Yeh file sirf AIMA ko load karti hai;
hamara project AIMA ke baghair bhi chalta hai. AIMA sirf testing / cross-checking ke liye hai.
"""

import os
import sys
import types
import warnings

AIMA_FOLDER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "aima")

_loaded = {"modules": None, "error": None}


def add_ipython_stub():
    """
    AIMA's logic.py imports agents.py, which imports IPython only for notebook drawing.
    If IPython is not installed, put a tiny placeholder module in its place so logic.py can load.
    Roman Urdu: Hamein notebook display nahi chahiye, sirf FOL code chahiye, is liye khali stub kaafi hai.
    """
    try:
        import IPython.display  # noqa: F401
        return
    except ImportError:
        pass

    def do_nothing(*args, **kwargs):
        """Placeholder for IPython display helpers that the terminal never uses."""
        return None

    ipython = types.ModuleType("IPython")
    display = types.ModuleType("IPython.display")
    for name in ("HTML", "IFrame", "display", "clear_output", "Image"):
        setattr(display, name, do_nothing)
    ipython.display = display
    sys.modules["IPython"] = ipython
    sys.modules["IPython.display"] = display


def load_aima():
    """
    Import AIMA's search, csp and logic modules once and return them as a dictionary.
    Returns {"status": "ok", "search": ..., "csp": ..., "logic": ...} or {"status": "error", "message": ...}.
    Roman Urdu: Agar numpy / sortedcontainers / networkx install na hon to crash ke bajaye saaf error milta hai.
    """
    if _loaded["modules"] is not None:
        return _loaded["modules"]
    if _loaded["error"] is not None:
        return _loaded["error"]
    if not os.path.isdir(AIMA_FOLDER):
        _loaded["error"] = {"status": "error", "message": "AIMA folder not found: " + AIMA_FOLDER}
        return _loaded["error"]
    if AIMA_FOLDER not in sys.path:
        sys.path.append(AIMA_FOLDER)
    add_ipython_stub()
    try:
        with warnings.catch_warnings():
            # AIMA's old docstrings contain "\s" style escapes; hide those harmless warnings.
            warnings.simplefilter("ignore", SyntaxWarning)
            warnings.simplefilter("ignore", DeprecationWarning)
            import search as aima_search
            import csp as aima_csp
            import logic as aima_logic
    except ImportError as error:
        _loaded["error"] = {
            "status": "error",
            "message": "AIMA could not be loaded (" + str(error) + "). "
                       "Run: pip install -r requirements.txt",
        }
        return _loaded["error"]
    _loaded["modules"] = {
        "status": "ok",
        "search": aima_search,
        "csp": aima_csp,
        "logic": aima_logic,
    }
    return _loaded["modules"]
