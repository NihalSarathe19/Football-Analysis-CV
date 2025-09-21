#!/bin/bash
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
