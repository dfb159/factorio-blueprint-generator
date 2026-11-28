from factorio_model.ControlBehaviour import ControlBehaviour
from factorio_model.Signal import Signal

class Lamp:

    def __init__(self):
        self.entity_number = 0
        self.always_on = True
        self.set_position()
        self.set_color()
        self.disable_circuit_condition()
        self.disable_color_mode()

    def set_position(self, x: float = 0, y: float = 0):
        self.x = x
        self.y = y

    def set_color(self, r: float = 1.0, g: float = 1.0, b: float = 1.0, a: float = 1.0):
        self.color = {
            "r": r,
            "g": g,
            "b": b,
            "a": a,
        }

    def disable_circuit_condition(self):
        self.circuit_enabled = False
        self.circuit_condition = ControlBehaviour()

    def set_circuit_condition(self, control: ControlBehaviour):
        self.circuit_enabled = True
        self.circuit_condition = control

    def disable_color_mode(self):
        self.use_colors = False
        self.color_mode = 0
        self.red_signal = Signal("signal-red", True)
        self.green_signal = Signal("signal-green", True)
        self.blue_signal = Signal("signal-blue", True)
        self.packed_signal = Signal("signal-white", True)

    def use_colors(self):
        self.use_colors = True
        self.color_mode = 0

    def use_rgb_colors(self, red_signal: Signal, green_signal: Signal, blue_signal: Signal):
        self.use_colors = True
        self.color_mode = 1
        self.red_signal = red_signal
        self.green_signal = green_signal
        self.blue_signal = blue_signal

    def use_packed_colors(self, rgb_signal: Signal):
        self.use_colors = True
        self.color_mode = 2
        self.packed_signal = rgb_signal

    def set_input_networks(self, red: bool = True, green: bool = True):
        self.red_input_network = red
        self.green_input_network = green

    def json(self) -> dict:
        result = {
            "entity_number": self.entity_number,
            "name": "small-lamp",
            "position": {
                "x": self.x + 0.5,
                "y": self.y + 0.5,
            },
            "always_on": self.always_on,
            "color": self.color,
            "control_behavior": {
                "circuit_enabled": self.circuit_enabled,
                "circuit_condition": self.circuit_condition.json(),
                "use_colors": self.use_colors,
                "color_mode": self.color_mode,
                "red_signal": self.red_signal.json(),
                "green_signal": self.green_signal.json(),
                "blue_signal": self.blue_signal.json(),
                "rgb_signal": self.packed_signal.json(),
            },
        }
        return result

if __name__ == "__main__":
    lamp = Lamp()
    lamp.set_position(1, 2)
    lamp.set_color(0.5, 0.5, 0.5, 1.0)
    lamp.set_input_networks(red=True, green=False)
    print(lamp.json())
