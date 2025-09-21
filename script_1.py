# Let's check what packages are available and work with them
import sys
import numpy as np
import cv2
import matplotlib.pyplot as plt
import pandas as pd
import json
from collections import deque, defaultdict
import math
import urllib.request
from pathlib import Path
import subprocess

print("Available packages:")
try:
    import cv2
    print("✓ OpenCV available")
except:
    print("✗ OpenCV not available")

try:
    import numpy as np
    print("✓ NumPy available") 
except:
    print("✗ NumPy not available")

try:
    import matplotlib.pyplot as plt
    print("✓ Matplotlib available")
except:
    print("✗ Matplotlib not available")

# Let's create the computer vision football analysis system
print("\nCreating Computer Vision Football Analysis System...")
print("="*60)