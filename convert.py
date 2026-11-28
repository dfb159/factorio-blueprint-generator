import base64
import zlib

def json_decode(raw_string):
    b64_string = raw_string.strip()[1:]
    zlib_string = base64.b64decode(b64_string)
    bp_string = zlib.decompress(zlib_string).decode("utf-8")
    return bp_string

def json_encode(bp_string):
    zlib_string = zlib.compress(bp_string.encode("utf-8"))
    b64_string = base64.b64encode(zlib_string).decode("utf-8")
    return f"0{b64_string}"

if __name__ == "__main__":
    input_str = pyperclip.paste()

    try:
        decoded = json_decode(input_str)
    except Exception as e:
        decoded = json_encode(input_str)
    pyperclip.copy(decoded)
