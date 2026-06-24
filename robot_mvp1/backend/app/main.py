from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from routers import ws
from modules.telemetry_poll import TelemetryPollModule
from modules.video_stream import VideoStreamModule
from drivers.laser.laser_control import LaserPWMControl
import asyncio

app = FastAPI(title="Robot Inspector Central App")

# Instanciación única de los módulos de control e instrumentación
telemetry_mod = TelemetryPollModule()
video_mod = VideoStreamModule()
laser_hw = LaserPWMControl()

# Inyección del canal websocket de red al bucle continuo de sensores
@app.on_event("startup")
async def startup_event():
    asyncio.create_task(telemetry_mod.start_polling(ws.manager.broadcast))
    # Arranca un stream inicial por defecto
    await video_mod.start_stream("H.264", "720p", 4000)

@app.post("/api/config/pipeline")
async def config_pipeline(request: Request):
    """Endpoint central para alterar las variables independientes de video de la tesis."""
    data = await request.json()
    codec = data.get("codec", "H.264")
    resolution = data.get("resolution", "720p")
    bitrate = int(data.get("bitrate_kbps", 4000))
    
    # Reinicia el subproceso dinámico de GStreamer
    await video_mod.start_stream(codec, resolution, bitrate)
    return JSONResponse(content={"status": "success", "config": video_mod.get_status()})

@app.post("/api/config/telemetry")
async def config_telemetry(request: Request):
    """Endpoint central para alterar las tasas de muestreo sensorial (10, 50, 100 Hz)."""
    data = await request.json()
    hz = float(data.get("hz", 10.0))
    telemetry_mod.set_frequency(hz)
    return JSONResponse(content={"status": "success", "hz_actual": telemetry_mod.current_hz})

@app.post("/api/control/laser")
async def control_laser(request: Request):
    data = await request.json()
    state = data.get("state", "off")
    intensity = float(data.get("intensity", 1.0))
    
    if state == "on":
        laser_hw.set_intensity(intensity)
    else:
        laser_hw.turn_off()
    return JSONResponse(content={"status": "laser updated"})

# Enrutamiento de WebSockets y montaje del Frontend Web Estático nativo
app.include_router(ws.router)
app.mount("/", StaticFiles(directory="static", html=True), name="static")
