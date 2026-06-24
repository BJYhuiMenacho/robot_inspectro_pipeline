import random

class PowerSensorACS712:
    def __init__(self):
        # Aquí se inicializará la lectura analógica (ADC) real cuando definas los pines
        pass

    def read_metrics(self) -> dict:
        """
        Lee el voltaje del bus umbilical y la corriente consumida.
        Calcula la Potencia Eléctrica Instantánea (P = V * I) para la tesis.
        """
        # Valores simulados realistas coherentes con el hardware bajo diferentes cargas
        voltage = round(random.uniform(11.7, 12.1), 2)  # Alimentación umbilical nominal 12V
        current = round(random.uniform(0.32, 0.95), 3)  # Amperios (A)
        power = round(voltage * current, 3)             # Watts (W)

        return {
            "voltage_v": voltage,
            "current_a": current,
            "power_w": power
        }
