from factorio_model.Signal import Wire, Signal
from factorio_model.ControlBehaviour import ControlBehaviour
from factorio_model.Lamp import Lamp
from factorio_model.Item import Item

class Blueprint:
    def __init__(self):
        self.icons = []
        self.entities = []
        self.wires = []
        self.parameters = []
        self.version = 562954250027018
        
    def add(self, entity):
        entity.entity_number = len(self.entities) + 1
        self.entities.append(entity)
        
    def connect(self, color, A, B, portA=1, portB=1):
        wire = Wire(color, A, B, portA, portB)
        self.wires.append(wire)
    
    def json(self):
        icons = [{"signal": {"name": icon}, "index": i+1} for i, icon in enumerate(self.icons)]
        return {
            "blueprint": {
                "version": self.version,
                "item": "blueprint",
                "icons": icons,
                "entities": [e.json() for e in self.entities],
                "wires": [w.json() for w in self.wires],
                "parameters": [p.json() for p in self.parameters],
            }
        }

if __name__ == "__main__":
    blueprint = Blueprint()
    blueprint.icons = ["small-lamp"]
    lamp = Lamp()
    lamp.set_position(1, 2)
    lamp.set_color(0.5, 0.5, 0.5)
    lamp.set_input_networks(red=True, green=False)
    control = ControlBehaviour()
    control.set_comparator("=")
    control.set_first_signal(Signal("transport-belt"))
    control.set_constant(5)
    lamp.set_circuit_condition(control)
    lamp.use_rgb_colors(Signal("signal-red", True), Signal("signal-green", True), Signal("signal-blue", True))
    blueprint.add(lamp)
    print(blueprint.json())
