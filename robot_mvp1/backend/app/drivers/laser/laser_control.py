import os

class LaserPWMControl:
    def __init__(self, pwm_channel: int = 0):
        self.pwm_channel = pwm_channel
        self.pwm_path = f"/sys/class/pwm/pwmchip0/pwm{self.pwm_channel}"
        self.is_hardware_available = os.path.exists("/sys/class/pwm/pwmchip0")
        self.setup_pwm()

    def setup_pwm(self):
        """Exporta y configura el periodo del canal PWM de la Radxa."""
        if self.is_hardware_available:
            try:
                if not os.path.exists(self.pwm_path):
                    with open("/sys/class/pwm/pwmchip0/export", "w") as f:
                        f.write(str(self.pwm_channel))
                # Periodo estándar de 1,000,000 ns (1 kHz)
                with open(f"{self.pwm_path}/period", "w") as f:
                    f.write("1000000")
            except Exception as e:
                print(f"[LASER_HW] Error inicializando PWM: {e}")

    def set_intensity(self, intensity_pct: float):
        """Ajusta el ciclo de trabajo del transistor del láser (0.0 a 1.0)."""
        intensity_pct = max(0.0, min(1.0, intensity_pct))
        duty_cycle_ns = int(intensity_pct * 1000000)
        
        if self.is_hardware_available:
            try:
                with open(f"{self.pwm_path}/enable", "w") as f:
                    f.write("1")
                with open(f"{self.pwm_path}/duty_cycle", "w") as f:
                    f.write(str(duty_cycle_ns))
            except Exception as e:
                print(f"[LASER_HW] Error escribiendo PWM: {e}")
        else:
            print(f"[LASER_SIM] Ciclo del transistor ajustado al: {intensity_pct * 100}%")

    def turn_off(self):
        self.set_intensity(0.0)
