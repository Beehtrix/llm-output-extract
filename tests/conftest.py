import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))

FENCE = chr(96) * 3


def fence(body, lang="json"):
    return FENCE + lang + "\n" + body + "\n" + FENCE
