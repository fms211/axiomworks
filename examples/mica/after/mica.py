"""Mica B teaching fixture. Units are expressed explicitly."""


class Sensor:
    def temperature(self, *, unit: str = "C") -> float:
        """Return degrees Celsius or Fahrenheit."""
        if unit == "C":
            return 23.5
        if unit == "F":
            return 74.3
        raise ValueError("Choose C or F")
