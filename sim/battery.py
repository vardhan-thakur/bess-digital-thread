"""Simple battery model for verification tests.

Deliberately simple (see sim/README.md for its limits):
- state of charge integrates power (positive = discharge)
- one lumped cell temperature: heat rises with the square of power,
  and the HVAC pulls it back towards ambient
"""

RATED_KW = 1000.0


class Battery:
    def __init__(self, capacity_kwh=2000.0, soc=50.0, cell_temp=25.0, ambient=25.0):
        self.capacity_kwh = capacity_kwh
        self.soc = soc                  # %
        self.cell_temp = cell_temp      # degC
        self.ambient = ambient          # degC
        self.sensor_failed = False      # fault injection: temperature sensor dropout

    def step(self, power_kw, cooling_demand, dt):
        # energy: positive power empties the battery
        self.soc -= power_kw * dt / 3600.0 / self.capacity_kwh * 100.0
        self.soc = min(100.0, max(0.0, self.soc))

        # heat: 0.02 degC/s at full power, cooling stronger with HVAC demand
        heating = 0.02 * (power_kw / RATED_KW) ** 2
        cooling = 0.001 * (1.0 + 4.0 * cooling_demand) * (self.cell_temp - self.ambient)
        self.cell_temp += (heating - cooling) * dt

    def temperature_reading(self):
        """What the BMS reports. None when the sensor has failed."""
        return None if self.sensor_failed else self.cell_temp