"""Compare the two bundled teaching sources locally."""

from after.mica import Sensor as SensorB
from before.mica import Sensor as SensorA

first = SensorA().temperature() / 10
second = SensorB().temperature(unit="C")
if first != 23.5 or first != second:
    raise SystemExit("FAIL: check conversion")
print(f"A = {first:.1f} C, B = {second:.1f} C")
