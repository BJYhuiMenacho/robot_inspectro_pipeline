import subprocess
import os
import signal
import asyncio

class VideoStreamModule:
    def __init__(self):
        self.process = None
        self.codec = "H.264"
        self.resolution = "720p"
        self.bitrate = 4000
        self.res_map = {
            "480p": (854, 480), 
            "720p": (1280, 720), 
            "1080p": (1920, 1080)
        }

    async def start_stream(self, codec: str, resolution: str, bitrate_kbps: int, target_ip: str = "127.0.0.1", port: int = 5004):
        """
        Pipeline optimizado para RKISP de Rockchip.
        Quitamos restricciones de formato en el v4l2src y dejamos que 
        videoconvert realice la conversión a NV12 necesaria para el encoder.
        """
        await self.stop_stream()
        
        self.codec = codec
        self.resolution = resolution
        self.bitrate = bitrate_kbps
        width, height = self.res_map.get(resolution, (1280, 720))

        # Codificador Rockchip MPP
        if codec == "H.265":
            encoder = f"mpph265enc bps={bitrate_kbps * 1000}"
            payloader = "rtph265pay config-interval=1"
        else:
            encoder = f"mpph264enc bps={bitrate_kbps * 1000}"
            payloader = "rtph264pay config-interval=1"

        # Pipeline corregido para RKISP:
        # El v4l2src no debe tener parámetros de caps iniciales para que el driver 
        # rkisp_mainpath negocie la resolución nativa correctamente.
        # videoscale se encarga del redimensionamiento.
        cmd = (
            f"gst-launch-1.0 v4l2src device=/dev/video0 ! "
            f"video/x-raw,framerate=30/1 ! "
            f"videoscale ! "
            f"video/x-raw,width={width},height={height} ! "
            f"videoconvert ! "
            f"video/x-raw,format=NV12 ! "
            f"{encoder} ! {payloader} ! "
            f"udpsink host={target_ip} port={port} sync=false"
        )
        
        print(f"[VIDEO] Lanzando pipeline optimizado Rockchip: {cmd}")
        self.process = subprocess.Popen(cmd, shell=True, preexec_fn=os.setsid)

    async def stop_stream(self):
        if self.process and self.process.poll() is None:
            try:
                os.killpg(os.getpgid(self.process.pid), signal.SIGINT)
                await asyncio.sleep(0.5)
            except Exception:
                os.killpg(os.getpgid(self.process.pid), signal.SIGKILL)
            finally:
                self.process = None

    def get_status(self) -> dict:
        return {
            "codec": self.codec, 
            "resolution": self.resolution, 
            "bitrate_kbps": self.bitrate, 
            "active": self.process is not None and self.process.poll() is None
        }
