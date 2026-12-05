#!/bin/bash
# One-time setup (Mac). Downloads: YuNet face model (230 KB, github.com/opencv/opencv_zoo) + pip packages into the project venv.
set -e
SKILL="$(cd "$(dirname "$0")" && pwd)"
PY="/Users/abhijeettomar/Documents/AST_BTS Edit/07_Scripts/.venv/bin/python"
"$PY" -m pip install opencv-python-headless numpy pillow soundfile
mkdir -p "$SKILL/models"
curl -L -o "$SKILL/models/face_detection_yunet_2023mar.onnx" \
 https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
echo "ready. python = $PY"
