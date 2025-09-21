#!/usr/bin/env python3
"""
Simple Main Entry Point for Computer Vision Football Analysis
"""

from football_cv_analysis import FootballAnalysisSystem

def main():
    print("🏈 Computer Vision Football Analysis System")
    print("=" * 50)

    # Initialize the system
    analyzer = FootballAnalysisSystem()

    # YouTube video URL (toe taps)
    video_url = "https://www.youtube.com/watch?v=k9gRgg_tW24"

    # Download and process video
    print("📥 Downloading video...")
    video_path = analyzer.download_video(video_url, 'input_toe_taps.mp4')

    if video_path:
        print("🚀 Starting analysis...")
        results = analyzer.process_video(video_path, 'output_analysis.mp4')

        if results:
            print("📊 Generating report...")
            analyzer.generate_report()

            print("\n✅ ANALYSIS COMPLETE!")
            print(f"Left Leg Touches: {results['left_touches']}")
            print(f"Right Leg Touches: {results['right_touches']}")
            print(f"Total Touches: {results['total_touches']}")
            print("📁 Check output files:")
            print("  • output_analysis.mp4 (annotated video)")
            print("  • analysis_data.csv (detailed data)")
            print("  • analysis_report.png (charts)")
        else:
            print("❌ Analysis failed!")
    else:
        print("❌ Video download failed!")

if __name__ == "__main__":
    main()
