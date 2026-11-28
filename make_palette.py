from PIL import Image

colors = [
    "#909f8a",
    "#734726",
    "#9c6d3b",
    "#676b45",
    "#66785e",
    "#2c2218",
    "#6d3c26",
    "#a76243",
    "#000000",
    "#ae7716",
    "#e4a128",
    "#f9c94e",
    "#7a420e",
    "#d5741a",
    "#f6a650",
    "#35312c",
    "#81766b",
    "#15100e",
    "#494444",
    "#7c7875",
    "#bbb6b2",
    "#381604",
    "#efbd93",
    "#e18a55",
    "#2e1813",
    "#5c3b30",
    "#8b5f4f",
]

if len(colors) > 256:
    raise ValueError("GIF palettes can contain at most 256 colors")

colors += ["#000000"] * (256 - len(colors))

rgb = [
    tuple(bytes.fromhex(color.removeprefix("#")))
    for color in colors
]

palette = Image.new("RGB", (16, 16))
palette.putdata(rgb)
palette.save("palette.png")
