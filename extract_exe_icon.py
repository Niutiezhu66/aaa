"""从 PyInstaller 单文件 exe 的 PE 资源里抽出图标，存成 png 以便肉眼核对。

仅用于本机验证，不参与打包流程。
资源目录里每个条目的 OffsetToData：最高位为 1 表示指向子目录（偏移相对资源目录基址 res_rva），
为 0 表示指向数据项（同样相对 res_rva）。数据项本身是 IMAGE_RESOURCE_DATA_ENTRY(RVA,size,...)。
"""
import struct
import sys
from PIL import Image


def parse_pe(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:2] == b"MZ"
    e_lfanew = struct.unpack("<I", data[60:64])[0]
    assert data[e_lfanew:e_lfanew + 4] == b"PE\x00\x00"
    fh = e_lfanew + 4
    (_, num_sections, _, _, _, opt_size, _) = struct.unpack("<HHIIIHH", data[fh:fh + 20])
    oh = fh + 20
    magic = struct.unpack("<H", data[oh:oh + 2])[0]
    if magic == 0x20B:
        # PE32+：数据目录从可选头偏移 112 开始，资源目录是第 3 个(索引 2) => 112+16 = 128
        res_rva = struct.unpack("<I", data[oh + 128:oh + 132])[0]
    else:
        # PE32：数据目录从可选头偏移 96 开始，资源目录索引 2 => 96+16 = 112
        res_rva = struct.unpack("<I", data[oh + 112:oh + 116])[0]

    sections = []
    sec_tbl = oh + opt_size
    for i in range(num_sections):
        s = sec_tbl + i * 40
        vsize, vaddr, _, rawoff = struct.unpack("<IIII", data[s + 8:s + 24])
        sections.append({"VirtualAddress": vaddr, "PointerToRawData": rawoff,
                         "VirtualSize": vsize, "SizeOfRawData": vsize})

    def r2o(rva):
        for sec in sections:
            if sec["VirtualAddress"] <= rva < sec["VirtualAddress"] + max(sec["VirtualSize"], sec["SizeOfRawData"]):
                return sec["PointerToRawData"] + (rva - sec["VirtualAddress"])
        return rva

    def get_dir(rva):
        off = r2o(rva)
        (_, _, _, _, nNamed, nId) = struct.unpack("<IIHHHH", data[off:off + 16])
        out = []
        for i in range(nNamed + nId):
            eo = off + 16 + i * 8
            Name1, OffsetToData = struct.unpack("<II", data[eo:eo + 8])
            is_sub = (OffsetToData & 0x80000000) != 0
            child = res_rva + (OffsetToData & 0x7FFFFFFF)
            out.append((Name1, is_sub, child))
        return out

    root = get_dir(res_rva)
    group_off = None
    icon_data = {}  # id -> file offset of raw icon bytes
    for (Name1, is_sub, child) in root:
        type_id = Name1 & 0x7FFFFFFF
        if type_id == 14:  # RT_GROUP_ICON
            for (n2, _, child2) in get_dir(child):
                for (n3, _, child3) in get_dir(child2):
                    # child3 指向 IMAGE_RESOURCE_DATA_ENTRY
                    do = r2o(child3)
                    (drva, dsize, _, _) = struct.unpack("<IIII", data[do:do + 16])
                    group_off = r2o(drva)
        elif type_id == 3:  # RT_ICON
            for (n2, _, child2) in get_dir(child):
                icon_id = n2 & 0x7FFFFFFF
                for (n3, _, child3) in get_dir(child2):
                    do = r2o(child3)
                    (drva, dsize, _, _) = struct.unpack("<IIII", data[do:do + 16])
                    if icon_id not in icon_data:
                        icon_data[icon_id] = r2o(drva)
    return data, group_off, icon_data


def main(exe_path, out_png):
    data, group_off, icon_data = parse_pe(exe_path)
    if group_off is None:
        print("未找到 RT_GROUP_ICON")
        return
    (_, _, count) = struct.unpack("<HHH", data[group_off:group_off + 6])
    entries = []
    for i in range(count):
        eo = group_off + 6 + i * 14
        (bW, bH, bC, bR, wP, wB, dwBytes, wId) = struct.unpack("<BBBBHHIH", data[eo:eo + 14])
        entries.append((bW, bH, icon_data.get(wId & 0x7FFFFFFF)))
    best = max(entries, key=lambda x: (x[0] or 256))
    off = best[2]
    w = best[0] or 256
    h = best[1] or 256
    img = Image.new("RGBA", (w, h))
    for y in range(h):
        src_y = h - 1 - y
        row = data[off + 40 + src_y * w * 4: off + 40 + src_y * w * 4 + w * 4]
        for x in range(w):
            b, g, r, a = row[x * 4:x * 4 + 4]
            img.putpixel((x, y), (r, g, b, a))
    img.save(out_png)
    print(f"已保存 {out_png} ({w}x{h})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
