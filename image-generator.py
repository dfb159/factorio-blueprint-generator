from PIL import Image
import numpy as np
import pyperclip
import json

from convert import json_decode, json_encode
from factorio_model.Blueprint import Blueprint
from factorio_model.Lamp import Lamp

def convert_image(image_path, ignore_alpha=True):
    pixels = np.array(Image.open(image_path))
    print(pixels.shape)  # (height, width, channels)
    if pixels.shape[2] == 3:
        ignore_alpha = False

    blueprint = Blueprint()
    blueprint.icons = ["small-lamp"]
    for y in range(pixels.shape[0]):
        for x in range(pixels.shape[1]):
            pixel = pixels[y, x]
            if ignore_alpha and pixel[3] < 50:
                continue  # Skip transparent pixels
            lamp = Lamp()
            lamp.set_position(x, y)
            lamp.set_color(pixel[0] / 255, pixel[1] / 255, pixel[2] / 255)
            blueprint.add(lamp)
    
    json_dir = blueprint.json()
    json_str = json.dumps(json_dir, indent=4)
    encoded_str = json_encode(json_str)
    return encoded_str

if __name__ == "__main__":
    encoded = convert_image("terraria_minecart.png")
    pyperclip.copy(encoded)
