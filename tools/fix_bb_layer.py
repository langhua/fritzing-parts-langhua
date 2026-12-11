# -*- coding: utf-8 -*-
r"""把面包板 svg 的**全部图形并进 `<g id="breadboard">` 图层**（Fritzing 导出只画具名图层 ✓）

用法: py -3.13 -u fix_bb_layer.py <svg> [<svg> ...]

为什么需要（2026-12-11 用户报「SVG 导出错误」后查出来的真因 ✗）：
  Fritzing 的**屏幕渲染**会把整个 svg 画出来，而**导出 SVG** 只画 `layers image=` 指定的
  **具名图层**（`<g id="breadboard">` / `icon` / `schematic` / `copper0`…）✗
  ⇒ 件的图形若散在图层外，导出后就只剩连接器（针脚圈）✗（实测：ESP 件图层内只有 30 个焊盘、
  210 个本体图形在图层外；第三方 RC522 件连图层都没有）。
  对照实验：同一台 Fritzing 导出我们 `gen_part.py` 做的件（图形全在图层内）完全正常 ✓
  ⇒ 所以这不是运行库问题 ✓，是**件的 svg 结构**问题 ✓。

本脚本只做一件事：把**根元素里的全部内容**包进一层 `<g id="breadboard">` ✓
  · 若已存在 `<g ... id="breadboard">`：把它的 `id` 去掉（避免重复 id ✗），再整体包一层；
  · 图形**一个都不动**（不移动、不改属性、不改叠放次序 ✓）；
  · 不碰 `<defs>` 等（它们跟着一起进图层，渲染结果不变 ✓）。

⚠ 只对**手写/外来**的件用 ✓。`gen_part.py` 生成的件本来就合规（闸门 G3 会逐字节重生成，
  手改会被覆盖 ✗）。
"""
import io
import re
import sys

LAYER = "breadboard"


def fix(text):
    m = re.search(r"<svg\b[^>]*>", text, re.S)
    end = text.rfind("</svg>")
    if not m or end < 0:
        raise SystemExit("不是正常的 svg ✗")
    head, body, tail = text[:m.end()], text[m.end():end], text[end:]
    # 已有的同名图层：只摘掉它的 id（内容/次序不动）
    body2, n = re.subn(r'(<g\b[^>]*?)\sid="%s"' % LAYER, r"\1", body)
    if n:
        print("   已有 %d 个 `<g id=\"%s\">` ⇒ 摘掉 id 后再整体包一层" % (n, LAYER))
    return "%s\n<g id=\"%s\">%s</g>\n%s" % (head, LAYER, body2, tail)


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    for p in argv:
        text = io.open(p, encoding="utf-8", errors="replace").read()
        new = fix(text)
        io.open(p, "w", encoding="utf-8", newline="\n").write(new)
        n = len(re.findall(r"<(path|circle|rect|line|polyline|polygon|text)\b", new))
        print("✓ %s（图形 %d 个已全在 `%s` 图层内）" % (p, n, LAYER))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
