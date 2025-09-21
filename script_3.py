# Create requirements.txt file
requirements = """# Computer Vision Football Analysis System Requirements
ultralytics>=8.0.0
mediapipe>=0.10.0
opencv-python>=4.8.0
numpy>=1.24.0
pandas>=2.0.0
matplotlib>=3.7.0
scipy>=1.10.0
pytube>=15.0.0
scikit-learn>=1.3.0
seaborn>=0.12.0
"""

with open('requirements.txt', 'w') as f:
    f.write(requirements)

print("✓ Requirements file created: requirements.txt")

# Create configuration file
config = {
    "video_settings": {
        "input_video_url": "https://www.youtube.com/watch?v=k9gRgg_tW24",
        "output_video_name": "toe_taps_analysis.mp4",
        "download_quality": "720p"
    },
    "detection_parameters": {
        "ball_detection_confidence": 0.3,
        "pose_detection_confidence": 0.7,
        "pose_tracking_confidence": 0.5,
        "touch_threshold_pixels": 50,
        "min_frames_between_touches": 5
    },
    "analysis_settings": {
        "velocity_calculation_window": 30,
        "pixel_to_meter_ratio": 0.02,
        "optical_flow_window_size": 15,
        "max_tracking_corners": 100
    },
    "output_settings": {
        "save_annotated_video": True,
        "save_analysis_csv": True,
        "generate_report_plots": True,
        "report_dpi": 300
    }
}

import json
with open('config.json', 'w') as f:
    json.dump(config, f, indent=4)

print("✓ Configuration file created: config.json")

# Create a simplified runner script
runner_script = """#!/usr/bin/env python3
'''
Computer Vision Football Analysis Runner
Simple script to execute the analysis system
'''

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.append(str(Path(__file__).parent))

from football_cv_analysis import FootballAnalysisSystem, main

def run_analysis(video_path=None):
    '''Run the complete football analysis'''
    
    print("Computer Vision Football Analysis System")
    print("="*50)
    
    if video_path:
        print(f"Processing video: {video_path}")
        analyzer = FootballAnalysisSystem()
        results = analyzer.process_video(video_path)
        
        if results:
            analyzer.generate_report()
            print("\\nAnalysis completed successfully!")
        else:
            print("\\nAnalysis failed!")
    else:
        print("Running with YouTube video download...")
        results = main()
    
    return results

if __name__ == "__main__":
    if len(sys.argv) > 1:
        video_file = sys.argv[1]
        run_analysis(video_file)
    else:
        run_analysis()
"""

with open('run_analysis.py', 'w') as f:
    f.write(runner_script)

print("✓ Runner script created: run_analysis.py")

# Create installation script
install_script = """#!/bin/bash
# Installation script for Computer Vision Football Analysis System

echo "Installing Computer Vision Football Analysis System..."
echo "====================================================="

# Create virtual environment
python3 -m venv cv_football_env
source cv_football_env/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install requirements
pip install -r requirements.txt

echo "Installation completed!"
echo "To activate the environment, run: source cv_football_env/bin/activate"
echo "To run analysis, execute: python run_analysis.py"
"""

with open('install.sh', 'w') as f:
    f.write(install_script)

print("✓ Installation script created: install.sh")

print("\n" + "="*60)
print("PROJECT FILES CREATED:")
print("1. football_cv_analysis.py - Main analysis system")
print("2. requirements.txt - Python package requirements") 
print("3. config.json - Configuration parameters")
print("4. run_analysis.py - Simple runner script")
print("5. install.sh - Installation script")
print("="*60)