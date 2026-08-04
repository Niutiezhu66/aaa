"""把 ico.jpeg 转成经典 BMP 格式的 ico.ico（未压缩 32 位 BGRA）。

为什么不用 Pillow 默认的 ICO 保存？
Pillow 默认把 ICO 条目存成 PNG 压缩，而 Windows 资源管理器渲染
文件图标时经常不识别 PNG 压缩的 ICO，会回退成默认白板图标。
经典、所有 Windows 都可靠显示的是「未压缩 32 位 BMP」条目。
"""
from PIL import Image
import struct

SRC = "ico.jpeg"
OUT = "ico.ico"
SIZES = [16, 24, 32, 48, 64, 128, 256]


def make_bmp_bytes(img: Image.Image) -> bytes:
    """把 RGBA 图像转成 ICO 用的 BITMAPINFOHEADER + XOR(BGRA, 自下而上) + AND 掩码(全 0)。"""
    w, h = img.size
    px = img.load()
    xor = bytearray()
    for y in range(h - 1, -1, -1):  # 自下而上
        for x in range(w):
            r, g, b, a = px[x, y]
            xor += bytes((b, g, r, a))  # BGRA
    and_mask = bytearray(h * ((w + 31) // 32) * 4)  # 全 0 透明掩码
    dib = struct.pack("<IiiHHIIiiII", 40, w, h * 2, 1, 32, 0, len(xor), 0, 0, 0, 0)
    return bytes(dib) + bytes(xor) + bytes(and_mask)


def main():
    src = Image.open(SRC).convert("RGBA")
    w, h = src.size
    side = min(w, h)
    sq = src.crop(((w - side) // 2, (h - side) // 2,
                   (w + side) // 2, (h + side) // 2))

    entries = []
    for s in SIZES:
        im = sq.resize((s, s), Image.LANCZOS)
        entries.append((s, make_bmp_bytes(im)))

    ico = bytearray()
    ico += struct.pack("<HHH", 0, 1, len(entries))
    offset = 6 + 16 * len(entries)
    for s, data in entries:
        bw = s if s < 256 else 0
        ico += struct.pack("<BBBBHHII", bw, bw, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    for _, data in entries:
        ico += data

    with open(OUT, "wb") as f:
        f.write(ico)
    print(f"已写入 {OUT}（BMP 格式，{len(entries)} 个尺寸：{SIZES}）")


if __name__ == "__main__":
    main()
