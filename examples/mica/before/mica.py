"""Mica A teaching fixture. One tick represents 0.1 degrees Celsius."""


class Sensor:
    def temperature(self) -> int:
        """Return raw ticks at the simulated reference temperature."""
        return 235
