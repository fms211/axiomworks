# Mica 迁移 · 只换算一次

示例使用同一模拟温度。A 版的 `Sensor.temperature()` 返回 235 个计量单位，每单位 0.1 °C。除以 10 后显示 23.5 °C。B 版直接返回摄氏温度，重复折算会得到 2.35 °C。

在 AxiomWorks 源码根目录的 Python 3.11+ 解释器中粘贴整段。维护 A 版时保留计量换算。直接使用 B 版时读取带单位的温度。

```python
from examples.mica.before.mica import Sensor as SensorA
from examples.mica.after.mica import Sensor as SensorB

degrees_a = SensorA().temperature() / 10
degrees_b = SensorB().temperature(unit="C")
print(degrees_a, degrees_b)
```

应看到 `23.5 23.5`。用 `unit="F"` 读取 B 版时应看到 74.3 °F。

在 AxiomWorks 源码目录执行以下离线验证。

```sh
python examples/mica/verify.py
python tools/aw.py sdk examples/mica/after --old examples/mica/before --docs examples/mica/guide.md
```

首条命令应显示 `A = 23.5 C, B = 23.5 C`。第二条命令显示签名变化，单位来自工程声明和模拟样本。实验只用模拟输入。把 B 版单位切换为 `F`，记录变化后的第二个数值并给它标注 °F。传入未定义的单位时检查错误。
