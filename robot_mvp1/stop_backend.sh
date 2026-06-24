#!/bin/bash
echo "🛑 Deteniendo procesos de Python y GStreamer de forma segura..."
pkill -f uvicorn
pkill -f gst-launch-1.0
deactivate
echo "✅ Servidores y pipelines cerrados."
