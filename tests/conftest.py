import os
import sys

# fish_app modules (fish_model, fish_params, presets, colors) use bare imports
# because the app runs from inside fish_app/; make them importable from tests.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fish_app"))
