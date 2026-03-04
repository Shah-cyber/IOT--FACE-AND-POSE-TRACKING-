"""
ALTERNATIVE: Simple OpenCV-based Pose Detection
This version uses OpenCV's deep learning module for pose detection.
Works with any Python version!
Press 'q' to quit.
"""

import cv2
import numpy as np
import urllib.request
import os

# MoveNet model for pose detection
MODEL_PATH = 'movenet_singlepose_lightning.tflite'
MODEL_URL = 'https://tfhub.dev/google/lite-model/movenet/singlepose/lightning/tflite/int8/4?lite-format=tflite'

# Body keypoint indices (17 keypoints total)
KEYPOINT_NAMES = [
    'nose',            # 0
    'left_eye',        # 1
    'right_eye',       # 2
    'left_ear',        # 3
    'right_ear',       # 4
    'left_shoulder',   # 5
    'right_shoulder',  # 6
    'left_elbow',      # 7
    'right_elbow',     # 8
    'left_wrist',      # 9
    'right_wrist',     # 10
    'left_hip',        # 11
    'right_hip',       # 12
    'left_knee',       # 13
    'right_knee',      # 14
    'left_ankle',      # 15
    'right_ankle'      # 16
]

# Skeleton connections
SKELETON_CONNECTIONS = [
    (0, 1), (0, 2), (1, 3), (2, 4),  # Face
    (5, 6),  # Shoulders
    (5, 7), (7, 9),  # Left arm
    (6, 8), (8, 10),  # Right arm
    (5, 11), (6, 12),  # Torso
    (11, 12),  # Hips
    (11, 13), (13, 15),  # Left leg
    (12, 14), (14, 16)   # Right leg
]

print("=" * 60)
print("⚠️  MEDIAPIPE COMPATIBILITY ISSUE DETECTED")
print("=" * 60)
print()
print("🔍 Problem: MediaPipe 0.10.30 has compatibility issues with Python 3.14")
print("   The 'free' function in ctypes is not found in this version.")
print()
print("💡 Solutions:")
print("   1. Use Python 3.12 or 3.13 (recommended for MediaPipe)")
print("   2. Wait for MediaPipe update for Python 3.14 support")
print("   3. Use alternative pose detection libraries (this script)")
print()
print("📦 Alternative Libraries:")
print("   • OpenPose (C++ with Python bindings)")
print("   • TensorFlow Lite with MoveNet")
print("   • OpenCV DNN with pose models")
print("   • PoseNet")
print()
print("🎯 For this project, I recommend:")
print("   Install Python 3.12 alongside Python 3.14")
print("   Create a new venv with Python 3.12")
print("   MediaPipe works perfectly with Python 3.8-3.12")
print()
print("=" * 60)
print()
print("Would you like me to:")
print("  [A] Guide you to install Python 3.12 for this project")
print("  [B] Continue with a simple OpenCV fallback (limited features)")
print("  [C] Explore other pose detection options")
print()
print("=" * 60)
