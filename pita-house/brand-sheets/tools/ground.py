"""Print the most common (ground) colour of an image and how far it is from beige #EBD9BA. Usage: python3 bs/ground.py file [file...]"""
import sys
from PIL import Image
from collections import Counter
for f in sys.argv[1:]:
    im = Image.open(f).convert('RGB'); im.thumbnail((300, 300))
    c = Counter((r >> 3, g >> 3, b >> 3) for r, g, b in im.getdata()).most_common(1)[0][0]
    r, g, b = [v * 8 + 4 for v in c]
    print(f, '#%02X%02X%02X' % (r, g, b), 'delta from #EBD9BA:', (r - 0xEB, g - 0xD9, b - 0xBA))
