import asyncio
import time
from drivers.sensores.power_sensor import PowerSensorACS712
from drivers.sensores.thermal_sensor import CPUThermalSensor

class TelemetryPollModule:
    def __init__(self):
        self.power_sensor = PowerSensorACS712()
        self.thermal_sensor = CPUThermalSensor()
        self.current_hz = 10.0  # Frecuencia por defecto
        self.is_running = True

    def set_frequency(self, hz: float):
        """Ajusta la tasa de muestreo experimental (10 Hz, 50 Hz o 100 Hz)."""
        if hz in [10.0, 50.0, 100.0]:
            self.current_hz = hz
            print(f"[TELEMETRIA] Frecuencia de muestreo cambiada a: {hz} Hz")

    async def start_polling(self, broadcast_callback):
        """Bucle asíncrono con compensación de tiempo para mitigar el jitter."""
        while self.is_running:
            start_time = time.time()
            
            # Captura de datos estructurados de forma modular
            power_data = self.power_sensor.read_metrics()
            cpu_temp = self.thermal_sensor.read_temperature()
            
            latest_trama = {
                "timestamp": time.time(),
                "hz_actual": self.current_hz,
                "voltage_v": power_data["voltage_v"],
                "current_a": power_data["current_a"],
                "power_w": power_data["power_w"],
                "cpu_temp_c": cpu_temp
            }
            
            # Callback para emitir directo a la red a través del router websocket
            await broadcast_callback(latest_trama)
            
            # Compensación matemática fina de tiempo
            sleep_time = (1.0 / self.current_hz) - (time.time() - start_time)
            if sleep_time > 0:
                await asyncio.sleep(sleep_time)
            else:
                await asyncio.sleep(0.001)
