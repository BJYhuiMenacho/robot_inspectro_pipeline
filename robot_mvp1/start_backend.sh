#!/bin/bash
cd branch_tesis/robot-inspector-mvp1/interfaz_v1/robot_mvp1
source venv/bin/activate
cd backend/app
echo "🚀 Levantando servidor modular FastAPI en puerto 8000..."
nohup uvicorn main:app --host 0.0.0.0 --port 8000 > ../../backend_output.log 2>&1 &
echo "✅ Backend ejecutándose en segundo plano."
