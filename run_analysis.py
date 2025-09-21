#!/usr/bin/env python3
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
            print("\nAnalysis completed successfully!")
        else:
            print("\nAnalysis failed!")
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
