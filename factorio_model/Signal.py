import enum

class Signal:

    def __init__(self, signal_name: str, virtual: bool = False):
        self.signal_name = signal_name
        self.virtual = virtual
    
    def json(self):
        result = {
            "name": self.signal_name,
        }
        if self.virtual:
            result["type"] = "virtual"
        return result

if __name__ == "__main__":
    signal = Signal("signal-red", True)
    print(signal.json())

class Color(enum.Enum):
    Red = "red"
    Green = "green"

class Wire:
    def __init__(self, color, A, B, portA, portB):
        self.color = color
        self.A = A
        self.portA = portA
        self.B = B
        self.portB = portB

    def json(self):
        portA = 2 * self.portA + (1 if self.color == Color.Red else 2)
        portB = 2 * self.portB + (1 if self.color == Color.Red else 2)
        return [self.A.id, portA, self.B.id, portB]
