# Let's create the complete computer vision football analysis system
# This will be the main implementation code that can be run in a proper environment

import numpy as np
import json
import math
from collections import deque, defaultdict
from pathlib import Path

# Computer Vision Football Analysis System - Complete Implementation
football_cv_system = """
# Computer Vision Football Analysis System
# Assignment: Toe Taps Analysis with YOLOv8, MediaPipe, and Optical Flow

import cv2
import numpy as np
import mediapipe as mp
from ultralytics import YOLO
import pandas as pd
import matplotlib.pyplot as plt
from collections import deque, defaultdict
import math
import time
from scipy.spatial.distance import euclidean
from pytube import YouTube
import os

class FootballAnalysisSystem:
    def __init__(self):
        '''Initialize the Computer Vision Football Analysis System'''
        
        # Initialize MediaPipe Pose
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=2,
            enable_segmentation=False,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        
        # Initialize YOLO for ball detection
        self.ball_model = YOLO('yolov8s.pt')  # Will be fine-tuned for ball detection
        
        # Initialize tracking variables
        self.left_touches = 0
        self.right_touches = 0
        self.ball_positions = deque(maxlen=10)
        self.player_positions = deque(maxlen=30)  # For velocity calculation
        self.previous_ball_center = None
        self.previous_player_center = None
        self.frame_count = 0
        self.fps = 30  # Default FPS
        
        # Touch detection parameters
        self.touch_threshold = 50  # pixels
        self.min_frames_between_touches = 5
        self.last_touch_frame = -10
        
        # Optical flow parameters
        self.feature_params = dict(
            maxCorners=100,
            qualityLevel=0.3,
            minDistance=7,
            blockSize=7
        )
        
        self.lk_params = dict(
            winSize=(15, 15),
            maxLevel=2,
            criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03)
        )

    def download_video(self, url, output_path='input_video.mp4'):
        '''Download video from YouTube URL'''
        try:
            yt = YouTube(url)
            stream = yt.streams.filter(
                file_extension='mp4',
                res='720p'
            ).first()
            
            if stream is None:
                stream = yt.streams.filter(file_extension='mp4').first()
            
            stream.download(filename=output_path)
            print(f"Video downloaded: {output_path}")
            return output_path
        except Exception as e:
            print(f"Error downloading video: {e}")
            return None

    def detect_ball(self, frame):
        '''Detect ball using YOLO'''
        results = self.ball_model(frame, conf=0.3)
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    if box.cls == 32:  # Sports ball class in COCO
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        center_x = int((x1 + x2) / 2)
                        center_y = int((y1 + y2) / 2)
                        return (center_x, center_y), (int(x1), int(y1), int(x2), int(y2))
        
        return None, None

    def detect_pose(self, frame):
        '''Detect human pose using MediaPipe'''
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(rgb_frame)
        
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            # Get key points for legs
            left_ankle = landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value]
            right_ankle = landmarks[self.mp_pose.PoseLandmark.RIGHT_ANKLE.value]
            left_knee = landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value]
            right_knee = landmarks[self.mp_pose.PoseLandmark.RIGHT_KNEE.value]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP.value]
            
            return {
                'left_ankle': (int(left_ankle.x * frame.shape[1]), int(left_ankle.y * frame.shape[0])),
                'right_ankle': (int(right_ankle.x * frame.shape[1]), int(right_ankle.y * frame.shape[0])),
                'left_knee': (int(left_knee.x * frame.shape[1]), int(left_knee.y * frame.shape[0])),
                'right_knee': (int(right_knee.x * frame.shape[1]), int(right_knee.y * frame.shape[0])),
                'left_hip': (int(left_hip.x * frame.shape[1]), int(left_hip.y * frame.shape[0])),
                'right_hip': (int(right_hip.x * frame.shape[1]), int(right_hip.y * frame.shape[0])),
                'center': (int((left_hip.x + right_hip.x) * frame.shape[1] / 2), 
                          int((left_hip.y + right_hip.y) * frame.shape[0] / 2))
            }, results.pose_landmarks
        
        return None, None

    def detect_ball_rotation(self, frame, prev_frame, ball_bbox):
        '''Detect ball rotation using optical flow'''
        if prev_frame is None or ball_bbox is None:
            return "Unknown"
        
        x1, y1, x2, y2 = ball_bbox
        
        # Extract ball region
        ball_region = frame[y1:y2, x1:x2]
        prev_ball_region = prev_frame[y1:y2, x1:x2]
        
        if ball_region.shape[0] < 10 or ball_region.shape[1] < 10:
            return "Unknown"
        
        # Convert to grayscale
        gray_ball = cv2.cvtColor(ball_region, cv2.COLOR_BGR2GRAY)
        prev_gray_ball = cv2.cvtColor(prev_ball_region, cv2.COLOR_BGR2GRAY)
        
        # Find corners for tracking
        corners = cv2.goodFeaturesToTrack(prev_gray_ball, **self.feature_params)
        
        if corners is not None:
            # Track corners using optical flow
            new_corners, status, error = cv2.calcOpticalFlowPyrLK(
                prev_gray_ball, gray_ball, corners, None, **self.lk_params
            )
            
            # Calculate rotation direction based on corner movement
            if len(corners) > 0 and len(new_corners) > 0:
                # Calculate average movement vector
                movements = new_corners - corners
                avg_movement = np.mean(movements, axis=0)
                
                # Determine rotation direction based on movement pattern
                if abs(avg_movement[0][1]) > abs(avg_movement[0][0]):  # More vertical movement
                    return "Forward" if avg_movement[0][1] > 0 else "Backward"
                else:
                    return "Sideways"
        
        return "Unknown"

    def detect_touch(self, ball_center, pose_landmarks, frame_num):
        '''Detect ball touches with left/right leg'''
        if ball_center is None or pose_landmarks is None:
            return None
        
        # Skip if too soon after last touch
        if frame_num - self.last_touch_frame < self.min_frames_between_touches:
            return None
        
        left_ankle = pose_landmarks['left_ankle']
        right_ankle = pose_landmarks['right_ankle']
        left_knee = pose_landmarks['left_knee']
        right_knee = pose_landmarks['right_knee']
        
        # Calculate distances from ball to feet
        left_foot_dist = euclidean(ball_center, left_ankle)
        right_foot_dist = euclidean(ball_center, right_ankle)
        
        # Also consider knee positions for better touch detection
        left_knee_dist = euclidean(ball_center, left_knee)
        right_knee_dist = euclidean(ball_center, right_knee)
        
        # Touch detection logic
        left_touch_score = min(left_foot_dist, left_knee_dist)
        right_touch_score = min(right_foot_dist, right_knee_dist)
        
        if left_touch_score < self.touch_threshold and left_touch_score < right_touch_score:
            self.last_touch_frame = frame_num
            return "left"
        elif right_touch_score < self.touch_threshold:
            self.last_touch_frame = frame_num  
            return "right"
        
        return None

    def calculate_velocity(self, current_pos, frame_num):
        '''Calculate player movement velocity'''
        if len(self.player_positions) < 2:
            return 0.0
        
        # Use positions from last second for velocity calculation
        time_window = min(self.fps, len(self.player_positions))
        
        if time_window >= 2:
            prev_pos = self.player_positions[-time_window]
            distance_pixels = euclidean(current_pos, prev_pos['position'])
            
            # Convert to real-world distance (rough approximation)
            # Assuming 1 pixel ≈ 0.02 meters for typical sports video
            distance_meters = distance_pixels * 0.02
            time_seconds = time_window / self.fps
            
            velocity = distance_meters / time_seconds  # m/s
            return velocity
        
        return 0.0

    def annotate_frame(self, frame, ball_center, ball_bbox, pose_landmarks, 
                      ball_rotation, velocity, touch_info):
        '''Annotate frame with analysis results'''
        annotated_frame = frame.copy()
        
        # Draw ball detection
        if ball_center and ball_bbox:
            x1, y1, x2, y2 = ball_bbox
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.circle(annotated_frame, ball_center, 5, (0, 255, 0), -1)
            
            # Add ball rotation info
            cv2.putText(annotated_frame, f"Rotation: {ball_rotation}", 
                       (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Draw pose landmarks
        if pose_landmarks:
            # Draw key points
            for landmark, pos in pose_landmarks.items():
                if landmark != 'center':
                    color = (255, 0, 0) if 'left' in landmark else (0, 0, 255)
                    cv2.circle(annotated_frame, pos, 5, color, -1)
            
            # Draw skeleton connections
            cv2.line(annotated_frame, pose_landmarks['left_hip'], 
                    pose_landmarks['left_knee'], (255, 0, 0), 2)
            cv2.line(annotated_frame, pose_landmarks['left_knee'], 
                    pose_landmarks['left_ankle'], (255, 0, 0), 2)
            cv2.line(annotated_frame, pose_landmarks['right_hip'], 
                    pose_landmarks['right_knee'], (0, 0, 255), 2)
            cv2.line(annotated_frame, pose_landmarks['right_knee'], 
                    pose_landmarks['right_ankle'], (0, 0, 255), 2)
        
        # Add statistics overlay
        stats_y = 30
        cv2.putText(annotated_frame, f"Left Leg Touches: {self.left_touches}", 
                   (20, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        cv2.putText(annotated_frame, f"Right Leg Touches: {self.right_touches}", 
                   (20, stats_y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        cv2.putText(annotated_frame, f"Player Velocity: {velocity:.2f} m/s", 
                   (20, stats_y + 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        # Highlight recent touch
        if touch_info:
            touch_color = (255, 0, 0) if touch_info == "left" else (0, 0, 255)
            cv2.putText(annotated_frame, f"TOUCH: {touch_info.upper()} LEG", 
                       (20, stats_y + 120), cv2.FONT_HERSHEY_SIMPLEX, 1.0, touch_color, 3)
        
        return annotated_frame

    def process_video(self, video_path, output_path='output_analysis.mp4'):
        '''Main video processing pipeline'''
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Error: Could not open video {video_path}")
            return None
        
        # Get video properties
        self.fps = cap.get(cv2.CAP_PROP_FPS)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Setup video writer
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, self.fps, (width, height))
        
        print(f"Processing video: {total_frames} frames at {self.fps} FPS")
        print("="*60)
        
        prev_frame = None
        analysis_data = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            self.frame_count += 1
            
            # Ball detection
            ball_center, ball_bbox = self.detect_ball(frame)
            
            # Pose detection
            pose_landmarks, pose_results = self.detect_pose(frame)
            
            # Ball rotation detection
            ball_rotation = self.detect_ball_rotation(frame, prev_frame, ball_bbox)
            
            # Touch detection
            touch_info = None
            if ball_center and pose_landmarks:
                touch_info = self.detect_touch(ball_center, pose_landmarks, self.frame_count)
                if touch_info == "left":
                    self.left_touches += 1
                elif touch_info == "right":
                    self.right_touches += 1
            
            # Velocity calculation
            velocity = 0.0
            if pose_landmarks:
                current_pos = pose_landmarks['center']
                self.player_positions.append({
                    'frame': self.frame_count,
                    'position': current_pos,
                    'timestamp': self.frame_count / self.fps
                })
                velocity = self.calculate_velocity(current_pos, self.frame_count)
            
            # Store analysis data
            analysis_data.append({
                'frame': self.frame_count,
                'timestamp': self.frame_count / self.fps,
                'ball_detected': ball_center is not None,
                'ball_position': ball_center,
                'ball_rotation': ball_rotation,
                'left_touches_total': self.left_touches,
                'right_touches_total': self.right_touches,
                'touch_detected': touch_info,
                'player_velocity': velocity
            })
            
            # Annotate frame
            annotated_frame = self.annotate_frame(
                frame, ball_center, ball_bbox, pose_landmarks,
                ball_rotation, velocity, touch_info
            )
            
            # Write frame
            out.write(annotated_frame)
            
            # Progress update
            if self.frame_count % 100 == 0:
                progress = (self.frame_count / total_frames) * 100
                print(f"Progress: {progress:.1f}% - Frame {self.frame_count}/{total_frames}")
                print(f"Current stats - Left: {self.left_touches}, Right: {self.right_touches}")
            
            prev_frame = frame.copy()
        
        # Cleanup
        cap.release()
        out.release()
        
        # Save analysis data
        df = pd.DataFrame(analysis_data)
        df.to_csv('analysis_data.csv', index=False)
        
        print("\\nVideo processing completed!")
        print(f"Output saved to: {output_path}")
        print(f"Analysis data saved to: analysis_data.csv")
        print("="*60)
        print("FINAL STATISTICS:")
        print(f"Total Left Leg Touches: {self.left_touches}")
        print(f"Total Right Leg Touches: {self.right_touches}")
        print(f"Total Touches: {self.left_touches + self.right_touches}")
        
        return {
            'output_video': output_path,
            'analysis_data': 'analysis_data.csv',
            'left_touches': self.left_touches,
            'right_touches': self.right_touches,
            'total_touches': self.left_touches + self.right_touches
        }

    def generate_report(self):
        '''Generate detailed analysis report'''
        
        # Load analysis data
        try:
            df = pd.read_csv('analysis_data.csv')
        except:
            print("No analysis data found. Run process_video first.")
            return
        
        # Create visualizations
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Touch count over time
        axes[0,0].plot(df['timestamp'], df['left_touches_total'], label='Left Leg', color='blue')
        axes[0,0].plot(df['timestamp'], df['right_touches_total'], label='Right Leg', color='red')
        axes[0,0].set_title('Touch Count Over Time')
        axes[0,0].set_xlabel('Time (seconds)')
        axes[0,0].set_ylabel('Touch Count')
        axes[0,0].legend()
        axes[0,0].grid(True)
        
        # Player velocity
        axes[0,1].plot(df['timestamp'], df['player_velocity'], color='green')
        axes[0,1].set_title('Player Movement Velocity')
        axes[0,1].set_xlabel('Time (seconds)')
        axes[0,1].set_ylabel('Velocity (m/s)')
        axes[0,1].grid(True)
        
        # Ball rotation distribution
        rotation_counts = df['ball_rotation'].value_counts()
        axes[1,0].pie(rotation_counts.values, labels=rotation_counts.index, autopct='%1.1f%%')
        axes[1,0].set_title('Ball Rotation Distribution')
        
        # Touch detection events
        touch_events = df[df['touch_detected'].notna()]
        touch_counts = touch_events['touch_detected'].value_counts()
        axes[1,1].bar(touch_counts.index, touch_counts.values, color=['blue', 'red'])
        axes[1,1].set_title('Touch Detection by Leg')
        axes[1,1].set_xlabel('Leg')
        axes[1,1].set_ylabel('Touch Count')
        
        plt.tight_layout()
        plt.savefig('analysis_report.png', dpi=300, bbox_inches='tight')
        print("Analysis report saved as 'analysis_report.png'")
        
        return 'analysis_report.png'

# Main execution function
def main():
    '''Main function to run the football analysis'''
    
    # Initialize the system
    analyzer = FootballAnalysisSystem()
    
    # Download video from YouTube
    video_url = "https://www.youtube.com/watch?v=k9gRgg_tW24"
    video_path = analyzer.download_video(video_url, 'toe_taps_input.mp4')
    
    if video_path is None:
        print("Failed to download video. Please provide local video file.")
        return
    
    # Process the video
    results = analyzer.process_video(video_path, 'toe_taps_analysis.mp4')
    
    if results:
        print("\\nProcessing completed successfully!")
        print(f"Results: {results}")
        
        # Generate analysis report
        report_path = analyzer.generate_report()
        print(f"Report generated: {report_path}")
    
    return results

if __name__ == "__main__":
    main()
"""

# Save the complete implementation
with open('football_cv_analysis.py', 'w') as f:
    f.write(football_cv_system)

print("✓ Complete Computer Vision Football Analysis System created!")
print("✓ File saved as: football_cv_analysis.py")
print(f"✓ Code length: {len(football_cv_system)} characters")
print(f"✓ Implementation includes all required features:")
print("  - Ball detection using YOLO")
print("  - Pose estimation using MediaPipe") 
print("  - Touch counting (left/right leg)")
print("  - Ball rotation detection")
print("  - Player velocity calculation")
print("  - Dynamic video annotation")
print("  - Analysis report generation")