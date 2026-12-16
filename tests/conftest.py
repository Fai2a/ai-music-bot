import os
import sys

# Project folder ko Python ke path mein daalo taake "import app" chal sake
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
