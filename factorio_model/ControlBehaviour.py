from factorio_model.Signal import Signal

class ControlBehaviour:

    def __init__(self):
        self.comparator = "<"
        self.first_signal = Signal("")
        self.second_signal = Signal("")
        self.constant = 0
        self.use_constant = True

    def set_comparator(self, comparator: str):
        self.comparator = comparator

    def set_first_signal(self, signal: Signal):
        self.first_signal = signal

    def set_second_signal(self, signal: Signal):
        self.second_signal = signal
        self.use_constant = False

    def set_constant(self, constant: int):
        self.constant = constant
        self.use_constant = True

    def json(self) -> dict:
        result = {
            "comparator": self.comparator,
            "first_signal": self.first_signal.json(),
        }
        if self.use_constant:
            result["constant"] = self.constant
        else:
            result["second_signal"] = self.second_signal.json()
        return result

if __name__ == "__main__":
    control = ControlBehaviour()
    control.set_comparator("=")
    control.set_first_signal(Signal("signal-A", True))
    control.set_second_signal(Signal("signal-B", True))
    print(control.json())
