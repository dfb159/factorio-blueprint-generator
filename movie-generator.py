import subprocess
import numpy as np
import re
import pyperclip
import base64
import zlib
import enum
import json

def probe_conversion(filename, width):
    probe_command = [
        "ffmpeg",
        "-hide_banner",
        "-i", f"{filename}.mp4",
        "-vf", f"fps={fps},scale={width}:-1:flags=neighbor,setsar=1,showinfo",
        "-frames:v", "1",
        "-f", "null",
        "-"
    ]

    result = subprocess.run(
        probe_command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    match = re.search(r"s:(\d+)x(\d+)", result.stderr)

    if not match:
        raise RuntimeError("Could not determine filtered video dimensions")

    result_width, result_height = map(int, match.groups())
    return result_width, result_height

def convert_video(filename, width, fps, channels=3):
    result_width, result_height = probe_conversion(filename, width)
    frame_size = result_width * result_height * channels
    
    command = [
        "ffmpeg",
        "-loglevel", "error",
        "-i", f"{filename}.mp4",
        "-an",
        "-vf", f"fps={fps},scale={width}:{-1}:flags=neighbor,setsar=1",
        "-f", "rawvideo",
        "-pix_fmt", "rgb24",
        "pipe:1",
    ]
    process = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    def read_exact(stream, size):
        data = bytearray()

        while len(data) < size:
            chunk = stream.read(size - len(data))
            if not chunk:
                return None
            data.extend(chunk)

        return bytes(data)

    movie_frames = []
    while True:
        raw = read_exact(process.stdout, frame_size)

        if raw is None:
            break

        frame = np.frombuffer(raw, dtype=np.uint8)
        frame = frame.reshape((result_height, result_width, 3))
        movie_frames.append(frame)

    process.wait()

    if process.returncode != 0:
        error = process.stderr.read().decode(errors="replace")
        raise RuntimeError(error)
    
    return movie_frames

def json_decode(raw_string):
    b64_string = raw_string.strip()[1:]
    zlib_string = base64.b64decode(b64_string)
    bp_string = zlib.decompress(zlib_string).decode("utf-8")
    return bp_string

def json_encode(bp_string):
    zlib_string = zlib.compress(bp_string.encode("utf-8"))
    b64_string = base64.b64encode(zlib_string).decode("utf-8")
    return f"0{b64_string}"

class Color(enum.Enum):
    Red = "red"
    Green = "green"
    
ITEM_NAMES = ["accumulator", "active-provider-chest", "advanced-circuit", "agricultural-science-pack", "agricultural-tower", "arithmetic-combinator", "artificial-jellynut-soil", "artificial-yumako-soil", "artillery-shell", "artillery-targeting-remote", "artillery-turret", "artillery-wagon", "artillery-wagon-cannon", "assembling-machine-1", "assembling-machine-2", "assembling-machine-3", "asteroid-collector", "atomic-bomb", "automation-science-pack", "barrel", "battery", "battery-equipment", "battery-mk2-equipment", "battery-mk3-equipment", "beacon", "belt-immunity-equipment", "big-electric-pole", "big-mining-drill", "biochamber", "bioflux", "biolab", "biter-egg", "boiler", "buffer-chest", "bulk-inserter", "burner-generator", "burner-inserter", "burner-mining-drill", "calcite", "cannon-shell", "captive-biter-spawner", "capture-robot-rocket", "car", "carbon", "carbon-fiber", "carbonic-asteroid-chunk", "cargo-bay", "cargo-landing-pad", "cargo-wagon", "centrifuge", "chemical-plant", "chemical-science-pack", "cliff-explosives", "cluster-grenade", "coal", "coin", "combat-shotgun", "concrete", "constant-combinator", "construction-robot", "copper-bacteria", "copper-cable", "copper-ore", "copper-plate", "copper-wire", "copy-paste-tool", "crude-oil-barrel", "crusher", "cryogenic-plant", "cryogenic-science-pack", "cut-paste-tool", "decider-combinator", "deconstruction-planner", "defender-capsule", "depleted-uranium-fuel-cell", "destroyer-capsule", "discharge-defense-equipment", "discharge-defense-remote", "display-panel", "distractor-capsule", "efficiency-module", "efficiency-module-2", "efficiency-module-3", "electric-energy-interface", "electric-energy-interface-equipment", "electric-engine-unit", "electric-furnace", "electric-mining-drill", "electromagnetic-plant", "electromagnetic-science-pack", "electronic-circuit", "empty-module-slot", "energy-shield-equipment", "energy-shield-mk2-equipment", "engine-unit", "exoskeleton-equipment", "explosive-cannon-shell", "explosive-rocket", "explosive-uranium-cannon-shell", "explosives", "express-loader", "express-splitter", "express-transport-belt", "express-underground-belt", "fast-inserter", "fast-loader", "fast-splitter", "fast-transport-belt", "fast-underground-belt", "firearm-magazine", "fission-reactor-equipment", "flamethrower", "flamethrower-ammo", "flamethrower-turret", "fluid-wagon", "fluoroketone-cold-barrel", "fluoroketone-hot-barrel", "flying-robot-frame", "foundation", "foundry", "fusion-generator", "fusion-power-cell", "fusion-reactor", "fusion-reactor-equipment", "gate", "green-wire", "grenade", "gun-turret", "hazard-concrete", "heat-exchanger", "heat-interface", "heat-pipe", "heating-tower", "heavy-armor", "heavy-oil-barrel", "holmium-ore", "holmium-plate", "ice", "ice-platform", "infinity-cargo-wagon", "infinity-chest", "infinity-pipe", "inserter", "iron-bacteria", "iron-chest", "iron-gear-wheel", "iron-ore", "iron-plate", "iron-stick", "item-unknown", "jelly", "jellynut", "jellynut-seed", "lab", "land-mine", "landfill", "landing-pad-unloading-bay", "lane-splitter", "laser-turret", "light-armor", "light-oil-barrel", "lightning-collector", "lightning-rod", "linked-belt", "linked-chest", "lithium", "lithium-plate", "loader", "locomotive", "logistic-robot", "logistic-science-pack", "long-handed-inserter", "low-density-structure", "lubricant-barrel", "mech-armor", "medium-electric-pole", "metallic-asteroid-chunk", "metallurgic-science-pack", "military-science-pack", "modular-armor", "night-vision-equipment", "no-item", "nuclear-fuel", "nuclear-reactor", "nutrients", "offshore-pump", "oil-refinery", "one-way-valve", "overflow-valve", "overgrowth-jellynut-soil", "overgrowth-yumako-soil", "oxide-asteroid-chunk", "parameter-0", "parameter-1", "parameter-2", "parameter-3", "parameter-4", "parameter-5", "parameter-6", "parameter-7", "parameter-8", "parameter-9", "passive-provider-chest", "pentapod-egg", "personal-laser-defense-equipment", "personal-roboport-equipment", "personal-roboport-mk2-equipment", "petroleum-gas-barrel", "piercing-rounds-magazine", "piercing-shotgun-shell", "pipe", "pipe-to-ground", "pistol", "plastic-bar", "poison-capsule", "power-armor", "power-armor-mk2", "power-switch", "processing-unit", "production-science-pack", "productivity-module", "productivity-module-2", "productivity-module-3", "programmable-speaker", "promethium-asteroid-chunk", "promethium-science-pack", "proxy-container", "pump", "pumpjack", "quality-module", "quality-module-2", "quality-module-3", "quantum-processor", "radar", "rail", "rail-chain-signal", "rail-ramp", "rail-signal", "rail-support", "railgun", "railgun-ammo", "railgun-turret", "raw-fish", "recycler", "red-wire", "refined-concrete", "refined-hazard-concrete", "repair-pack", "requester-chest", "roboport", "rocket", "rocket-fuel", "rocket-launcher", "rocket-part", "rocket-silo", "rocket-turret", "science", "scrap", "selection-tool", "selector-combinator", "shotgun", "shotgun-shell", "simple-entity-with-force", "simple-entity-with-owner", "slowdown-capsule", "small-electric-pole", "small-lamp", "solar-panel", "solar-panel-equipment", "solid-fuel", "space-platform-foundation", "space-platform-hub", "space-platform-starter-pack", "space-science-pack", "speed-module", "speed-module-2", "speed-module-3", "spidertron", "spidertron-remote", "spidertron-rocket-launcher-1", "spidertron-rocket-launcher-2", "spidertron-rocket-launcher-3", "spidertron-rocket-launcher-4", "splitter", "spoilage", "stack-inserter", "steam-engine", "steam-turbine", "steel-chest", "steel-furnace", "steel-plate", "stone", "stone-brick", "stone-furnace", "stone-wall", "storage-chest", "storage-tank", "submachine-gun", "substation", "sulfur", "sulfuric-acid-barrel", "supercapacitor", "superconductor", "tank", "tank-cannon", "tank-flamethrower", "tank-machine-gun", "tesla-ammo", "tesla-turret", "teslagun", "thruster", "toolbelt-equipment", "top-up-valve", "train-stop", "transport-belt", "tree-seed", "tungsten-carbide", "tungsten-ore", "tungsten-plate", "turbo-loader", "turbo-splitter", "turbo-transport-belt", "turbo-underground-belt", "underground-belt", "upgrade-planner", "uranium-235", "uranium-238", "uranium-cannon-shell", "uranium-fuel-cell", "uranium-ore", "uranium-rounds-magazine", "utility-science-pack", "vehicle-machine-gun", "water-barrel", "wood", "wooden-chest", "yumako", "yumako-mash", "yumako-seed"]

class Item(enum.Enum):
    Blueprint = "blueprint"
    Blueprint_book = "blueprint-book"
    Deconstruction_planner = "deconstruction-planner"
    Selection_tool = "selection-tool"
    Upgrade_planner = "upgrade-planner"
    
class Wire:
    def __init__(self, color, A, B, portA, portB):
        self.color = color
        self.A = A
        self.portA = portA
        self.B = B
        self.portB = portB

    def to_json(self):
        portA = 2 * self.portA + (1 if self.color == Color.Red else 2)
        portB = 2 * self.portB + (1 if self.color == Color.Red else 2)
        return [self.A.id, portA, self.B.id, portB]
    
class Blueprint:
    def __init__(self):
        self.icons = []
        self.entities = []
        self.wires = []
        self.parameters = []
        
    def add(self, entity):
        self.entities.append(entity)
        
    def connect(self, color, A, B, portA=1, portB=1):
        self.wires.append(Wire(color, A, B, portA, portB))
    
    def to_json(self):
        icons = [{"signal": {"name": icon}, "index": i+1} for i, icon in enumerate(self.icons)]
        return {
            "version": 562954249502720,
            "item": Item.Blueprint,
            "icons": icons,
            "entities": [e.to_json() for e in self.entities],
            "wires": [w.to_json() for w in self.wires],
            "parameters": [p.to_json() for p in self.parameters]
        }

width = 50
fps = 10 # divisors of 60 are best mapped
filename = "media/factorio_walk"

movie_frames = convert_video(filename, width, fps)

print(f"Extracted {len(movie_frames)} frames from {filename}.mp4")
print("Starting blueprint generation...")

ID = 1
bp = Blueprint()
# we need a clock to match the fps of the video, python can use floats and precompute the time of each frame, then we just reset the counter after a full cycle.

# we need a memory for each frame and a combinator to pass the memory to the screen

# we need the screen, as an array of lamps. We need an optional electricity grid.



"""
raw_string = "0eNrNm+1u2koQhu9lfw+V99M2Uq8kQsjQTWodY3P8kTSKuPez40mbJuVETAExf/xurdjvs2vDEzfwojbNFPd93Y5q+aLqbdcOann3oob6oa0a3NdWu6iWathVTbNoqt1eHUDV7bf4Qy31AY78KJ5krNpxse12m7qtxq7/7RhzWIGK7ViPdaSu+R/P63babWKfTgpHOkHtuyEd0rVYlE6zKN0XD+pZLcsvPp09lY5916w38Xv1WKfG9GPTENfbrun61DP2UwTVP2zWf/A+dd232C623+MwqvlU6ZD1Lu1EWlBV81Q9D2usxrPgnD8gGyayzs5lrvvuLGLLJdbnEg9jjM05yI6LbM5H7vrqIS7SzfzP3zF7LrM9l3nsq3bYd/242MTmL1c6cKndudT31TAuLoGec9H9uejxx76Pw3AR+oJLH86+XaZ+012EvYTP3v8/m0Txv5MY4hYPGd6PkzJ++Wd1OBxh0dmJC2nlOERrJvPtJaINF/n2FtGWyyxAI9pxoUV4RHsuthyR6MBlF2USnXPxBalEF1yX2Cu6pDxxJY2g55GMyXx7lxjNRb69S4zhMgtwibFcaBEuMY6LLcclxnPZRbnEBC6+IJeYnOsScz2XmFMf8LQgl5RMZgH/uZVxkW/vEqu5zAJcYg0XWoRLrOViy3GJdVx2US6xnosvyCU2cF2ir+cSe+oTXibHJbZgMgtwSclFFvCXkozLLMAlTnOhRbjEGS62HJc4y2UX5RLnuPiCXOI81yXZ9VziTnzCK0o5LnE5k/n2LnEFF1mAS0ous4Q/u2dcaBEu8ZqLLccl3nDZRbnEWy6+IJd4x3TJ2ywu7xJ/4hNeUchxiQ9M5tu7xOdc5Nu7xBdcZgkuKbnQMj7DlXGx5bgkaC67KJcEw8UX5JJguS4prueScOITXpHLcUnwTObbuyQELvLtXRJyLrMAl4SCCy3DJSUXW9AHgjMuuyiX5JqLL8glueG6JL+AS0Dd180Y+497j7zzgPp3qpqEnPa3XZ8WWGHpbl/1M+FSfZ13TPj1GB3yPDf4mcZ6hwuzvu+7HR5YTY/1oHD+P7/iAkffMq7U9ibsD9fsSn1vTj72Ir1o6er9on56Xd+Zm0VhPOua/mZbVk3wpshYl/PYC5G7vlqHP1sfp2ZbtdO8wvib1wrUU93PX8e606DBgF7BXdqCnUdpC24epS34eZS2EOZR2kI+j9IWinmUtlDOI52lodY0xpNrOjsGaDo/BmhqwABNHRigqQUDNPVggKYmXSJwRsTYZajLzBN5nQl2GerCAENdGGCoCwMMdWGAoS6DUzE0Fwyw1IUBlrowwFKXnZftdd2wy1IXBljqwgBLXRbnYmkuGGCpCwMcdWGAoy4McNSFAY663HyRXq8SdjnqcjgXR3PBAEddGOCoCwM8dWGApy4M8NSFAZ66MMBTl8e5eJoLBnjqwgBPXRjgqQsDAnVhQKAuDAjUhQGBugLOJdBcwnzTvd512BWoCwMCdWFAoC4MyKkLA3LqwoAcu9KdX48RXxNvX4QE9ZjeZWYt+WBK74wrfWZykx0O/wH7uDvj"
raw_string = "0eNrNm9tum0oUht+Fy2q5Yo6ApX3Zp4giC9sTF20M3hzSRpXffc9i5dTETb1iW143rDGC+b8ZzHylMb+SZT2GXVc1QzL/lfRNuZsN7WzTVWv8/DOZ55A8JHOV7iEpl31bj0OY4WG7qtkk86EbAyS7tq+Gqm1mXajLoboPb/pQUx9F7KJatU2fzG9iVLVpyhoPaMptSOZJvy3relaX212CBzbrgGfu4cCh2MlQNsNs1W6XVVMObffqHL2/hSQ0Q0QKlDV9eFg043YZugnnfebLKJ6gvzoa+lcX+46RQ9fWi2X4Xt5XMS8eNPZhsWrrtuufJqLbLBfvaHdlFxtD6GZpMvUUz1hs23VA1Dir9Y/yoV9gLnaCA37Dq1m8+ny86nO8hsVrTuXthxDq2ep76IfP8VoWrz2dt+3KTbxHyubfzwE7FrA7FXjoyqbftd0wW4b6k3PsWcj+VOS7sh9m5+DOWNzZqdzh564LfX8W9JyFnp/8LRm7ZXsW8AI+Wuj/vFCnfxxCH1Z4Qv97O5rhWTO3+/0BEpUeNYdajCqUYgFf3xVKs4CvLwtlWMACbKEsi1iELpRjMcvxhfIscFHCUBmLXZAxVM5Thr6gMoqjJtHIebpIWcDXV4ZWLODrK0NrFrAAZWjDIhahDG1ZzHKUoR0LXJQytGexC1KGznjKMJdThj7uSc3KUUbBAhbwP1IpC/j6yjCKBSxAGUaziEUowxgWsxxlGMsCF6UM41jsgpRhPE8Z9nLKMMc9qjkxyjA5C1iAMgoWsIC/YqQsYAHKsIpFLEIZVrOY5SjDGha4KGVYy2IXpAzreMpwl1OGPe5RzYtRhs1YwNdXhs1ZwAKUUbCAJfzlO2URi1CGUyxmOcpwmgUuShnOsNgFKcNZnjL85ZThjntUy8Qow3kW8PWV4TIW8PWV4XIWsARlFCxiGb+WSlnMcpThFQtclDK8ZrELUoY3PGVkl1OGP+5RLRejDO9YwNdXhvcs4Osrw2csYAHK8DmLWIYyChazoF/YpixwUcrIFItdkDIyzVNGfgZlQHJX1XHle7v3wEIDyX9jWUfguL9puzi3CYZucfVEvnnyz7RjxPdWlM+yTONPBqstTsvirmu3eGI53ld9gqN/ejUEDi4SF0p7sfKbK3ahvBf1Hro5zxp6+/ukfnhdXyuaBaEd65K+Nisrxzudp6zLeeg25M6vUv596v1Yr8pmnGYY/4F1C8mPqpteY7pRoECDuoWbuAUzteIW7NSKW3BTK27BT624hWxqxS3kUytuoZhaKo1NpaiNnSvqHQso6h8LKErAAooysICiFCygKAcLKEpSBQKnRIxZmrL0NJDHkWCWpiwsoCkLC2jKwgKasrCApiyNQ9E0FixgKAsLGMrCAoayzDRtj/OGWYaysIChLCxgKMvgWAyNBQsYysIClrKwgKUsLGApCwtYyrLTRXq8SphlKcviWCyNBQtYysIClrKwgKMsLOAoCws4ysICjrKwgKMsh2NxNBYs4CgLCzjKwgKOsrCApyws4CkLC3jKwgKesjyOxdNY/PSle/zWYZanLCzgKQsLeMrCAhllYYGMsrBAhlnxm/98Q9PCMjzs8Oar1vE2wlcLDy8s0WLN+tlcf78lp4eYD7pWJ3SNryRuurCuonxn7d27x5Xn4Ecrw1NjnjwtwHHffdlV5bLG477Fj3cxbazL+El/+fZlpxaVjXvXYRfiMoVry2T8OH3VEHBJeXnBM3YV53LCd14XzmpbuFRnOt3v/wdsApjy"
raw_string = "0eNqtVU1v2zAM/SsDr1OK2LW31sB62XHYdhywIDAUm0mE2pJHycmMwP99lJ06n2uSojlJlN7j4wtFb2BW1FiR0g6SDajMaAvJZANWLbQsfEzLEiEBScotS3QqG2WmnCktnSFoBSid419IglacQeWYqRzpPCRspwJQO+UU9lm7TZPqupwhMad4PbuAylhGG+1TMuPoIbiLBTQMjTgPV+PIFOkMl3KlGMC3dkwpH+cd2vqDuSLr0l0Frql85pUiV3NkkNLfGH31hVj0HJ7IOukt5OSmQpK9JvjIMFO7qr6B2C7r+bxAaPknTiwJxSvWnvFjvO9Hrgiz/vjhvDtb0iNr9neTm536tufU1aA/tXGdi6NS0rNn2M+aanRrQ8+dOsIcEkc1ClgQIhc3l4XF46SnmO7aAPIMneM3lvcD+k7bdkAQ+V1ZSer+kgS+wCXt76Pj51tsnknnkJpRYdZ9GXvCn+AlgOmWRuoc/KPte/p4UlzIlZmCO6/LUjXcYbV26ZxMmSrNZIMNOyujw5FyTf3Xens1629+h35KMUv6pqp/Xar4JjlLlOS8JK4CqkI2/FZztBmpajtyvqvF0jUfDgbuyRS5H3hf3L52jMR38X8Gq+1Hiz1cs1XDB4JFey/XPIX8ySQQgbgXwVTwKhKhCHkVDrHQR0Q0ZYRyWLLW3adKwArJdgLjT+FjHIXRYzwOP4fjtv0HfNRc/Q=="

input = pyperclip.paste()
decoded = json_decode(input)
pyperclip.copy(decoded)
"""
