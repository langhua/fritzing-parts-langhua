#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把**第三方 Fritzing 元件**装进本机的「我的元件」（MINE）—— 不动本仓、不入库 ✓

为什么要这个工具 ✗（2026-12-11 用户提）：
  开发中需要的第三方件（如 miguelbalboa/rfid 的 `RFID-RC522-v3.fzpz`）**零散分布**在别人仓库里，
  每次换机器都要现找、现下、现拖进 Fritzing ✗；而把 `.fzpz` 收进本仓又违反 `AGENTS.md` §8
  （第三方素材入库 = 无授权传播）✗。
  ⇒ 本仓只留**清单**（`tools/ext_parts.py`：URL ＋ SHA-256 ＋ 许可），文件在**本机**下载、
  校验后装进 MINE ✓。换机器只要 `py tools\\deploy_ext_parts.py` 一句 ✓。

它做的三件事（与 `check_deploy.py` 同口径 ✓）：
  ① 下载到 `_extcache/`（已 gitignore），**先核 SHA-256**，不符就停 ✗（不静默跟着上游变）
  ② 解开 `.fzpz`（就是个 zip），读里面的 `part.<moduleId>.fzp`，把 fzp 按 Fritzing 的真实口径落位：
       fzp     → `<MINE>/user/<moduleId>.fzp`
       svg     → `<MINE>/svg/user/<image 的目录>/<image 的文件名>`（image 取自 fzp 里的 `layers image="…"`）
  ③ 覆盖前**自动备份**到 `<MINE>/../_deploy_backup_<时间戳>/`（不删 ✓）

用法：
    py -3.13 tools\\deploy_ext_parts.py --list          # 看清单（不联网）
    py -3.13 tools\\deploy_ext_parts.py --check         # 只核对 MINE 里是否已装/是否同版本（不联网）
    py -3.13 tools\\deploy_ext_parts.py                 # 全装
    py -3.13 tools\\deploy_ext_parts.py RFID-RC522-v3   # 只装指定条目
    py -3.13 tools\\deploy_ext_parts.py --force         # 已装也重装
    py -3.13 tools\\deploy_ext_parts.py --mine D:\\x    # 指定 MINE（默认 %USERPROFILE%\\Documents\\Fritzing\\parts）

退出码：0 = 全部就绪 ✓；1 = 有 ✗（许可不明 / 校验不符 / 下载失败 / 装完核对不一致）。
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import io
import os
import re
import shutil
import sys
import urllib.request
import zipfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CACHE = os.path.join(REPO, "_extcache")
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from ext_parts import EXT_PARTS  # noqa: E402

BAD_LICENSE = {"", "?", "unknown", "n/a", "none", "todo"}


def default_mine():
    return os.path.join(os.path.expanduser("~"), "Documents", "Fritzing", "parts")


# ── 小工具 ─────────────────────────────────────────────────────────────────
def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def fetch(url, dest, timeout=120):
    """下载到 dest（已存在就直接用缓存 ✓）；返回 bytes。"""
    if os.path.exists(dest):
        with open(dest, "rb") as f:
            return f.read()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    print(f"      下载 {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "fritzing-parts-langhua/deploy_ext_parts"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    with open(dest, "wb") as f:
        f.write(data)
    return data


def parse_fzp(text):
    """返回 (moduleId, [(view, basename)…])；view 是 image 里的目录名（breadboard/icon/…）。"""
    mid = re.search(r'moduleId\s*=\s*"([^"]+)"', text)
    imgs = re.findall(r'layers\s+image\s*=\s*"([^"]+)"', text)
    views = []
    for img in imgs:
        parts = img.replace("\\", "/").split("/")
        if len(parts) == 2:
            views.append((parts[0], parts[1]))
    return (mid.group(1) if mid else None), views


# ★ 2026-12-11 加 ✓：**图层归一化**（第三方件的 svg 常常没有具名图层 ✗）
#   为什么必须做 ✗：Fritzing 的**屏幕渲染**画整个 svg，但**导出 SVG** 只画 `layers image=` 指定的
#   **具名图层**（`<g id="breadboard">` / `icon` / `schematic` / `copper0`）⇒ 图形散在图层外的件
#   一导出就只剩针脚圈 ✗（实测：RC522 第三方件连图层都没有，188 个图形全在图层外）。
#   ⇒ 安装前把这些视图的内容整体包一层具名 `<g id="…">` ✓（**一个图形都不动** ✓）。
#   `pcb` 不用这个办法（它要 copper0/copper1 两层，硬包会放错层 ✗）⇒ 明确跳过 ✓。
LAYER_OF = {"breadboard": "breadboard", "icon": "icon", "schematic": "schematic"}


def with_layer(text, layer):
    """把 svg 的全部内容包进 `<g id="layer">`（已有同名图层就先摘掉它的 id，避免重复 ✗）。"""
    m = re.search(r"<svg\b[^>]*>", text, re.S)
    end = text.rfind("</svg>")
    if not m or end < 0:
        return text, False                     # 结构认不出来 ⇒ 原样放过（不猜 ✓）
    head, body, tail = text[:m.end()], text[m.end():end], text[end:]
    changed = False
    if re.search(r'<g\b[^>]*?\sid="%s"' % layer, body):
        body, n = re.subn(r'(<g\b[^>]*?)\sid="%s"' % layer, r"\1", body)
        changed = n > 0
    return "%s\n<g id=\"%s\">%s</g>\n%s" % (head, layer, body, tail), True


def normalize_svgs(views):
    """把 (view, base, blob) 列表里的 svg 做图层归一化（**幂等** ✓：装/核对都走这一份）。"""
    out, notes = [], []
    for view, base, blob in views:
        layer = LAYER_OF.get(view)
        if layer is None:
            out.append((view, base, blob))
            continue
        txt = blob.decode("utf-8", "replace")
        fixed, ok = with_layer(txt, layer)
        if ok and fixed != txt:
            notes.append("%s/%s ← 补 `%s` 图层" % (view, base, layer))
        out.append((view, base, fixed.encode("utf-8")))
    return out, notes



def backup(mine, files):
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    dst = os.path.join(os.path.dirname(mine.rstrip("\\/")), f"_deploy_backup_{stamp}")
    n = 0
    for p in files:
        if os.path.exists(p):
            rel = os.path.relpath(p, mine)
            t = os.path.join(dst, rel)
            os.makedirs(os.path.dirname(t), exist_ok=True)
            shutil.copy2(p, t)
            n += 1
    if n:
        print(f"      备份 {n} 个被覆盖的文件 → {dst}")
    return dst if n else None


# ── 单条安装 ───────────────────────────────────────────────────────────────
def plan(entry, inside):
    """从 zip 里挑出要落位的文件：返回 (module_id, fzp_bytes, [(view, basename, bytes)…], zip 里多余的条目)"""
    fzp_name = next((n for n in inside if re.fullmatch(r"part\..*\.fzp", n)), None)
    if fzp_name is None:
        fzp_name = next((n for n in inside if n.endswith(".fzp")), None)
    if fzp_name is None:
        raise SystemExit(f"  ✗ {entry['id']}：zip 里没有 .fzp ✗")
    fzp_bytes = inside[fzp_name]
    mid, views = parse_fzp(fzp_bytes.decode("utf-8", "replace"))
    if not mid:
        raise SystemExit(f"  ✗ {entry['id']}：fzp 里读不到 moduleId ✗")
    out = []
    missing = []
    for view, base in views:
        # `.fzpz` 里 svg 的条目名是 `svg.<view>.<basename>`（Fritzing 打包口径），
        # 而 fzp 的 `layers image=` 只写 <basename> ⇒ 按"后缀匹配"找 ✓（别按全等 ✗）
        hit = next((n for n in inside
                    if n.split("/")[-1] == base
                    or (n.split("/")[-1].endswith(base) and ".svg" in n.split("/")[-1])), None)
        if hit is None:
            missing.append(f"{view}/{base}")
            continue
        out.append((view, base, inside[hit]))
    if missing:
        raise SystemExit(f"  ✗ {entry['id']}：zip 里缺 svg：{', '.join(missing)} ✗")
    extra = [n for n in inside if n not in (fzp_name,)]
    used = {b for _v, b, _d in out}
    extra = [n for n in extra
             if not any(n.split("/")[-1] == b or n.split("/")[-1].endswith(b) for b in used)]
    return mid, fzp_bytes, out, extra


def install(entry, mine, force):
    lic = str(entry.get("license", "")).strip()
    if lic.lower() in BAD_LICENSE:
        print(f"  ✗ {entry['id']}：许可不明（license={lic!r}）⇒ 拒绝安装 ✗（AGENTS §4）")
        return False
    pinned = (entry.get("sha256") or "").strip().lower()
    if not pinned:
        print(f"  ✗ {entry['id']}：清单里没有 sha256 ⇒ 拒绝安装 ✗")
        print("      补法：先 --pin 生成校验值，人工确认后写回 tools/ext_parts.py")
        return False

    url = entry["url"]
    dest = os.path.join(CACHE, entry["id"] + ".fzpz")
    try:
        data = fetch(url, dest)
    except Exception as e:  # noqa: BLE001
        print(f"  ✗ {entry['id']}：下载失败（{e}）✗")
        return False

    got = sha256_bytes(data)
    if got != pinned:
        print(f"  ✗ {entry['id']}：**SHA-256 不符** ✗")
        print(f"      清单 = {pinned}")
        print(f"      实际 = {got}")
        print("      ⇒ 上游换过文件。先 --diff-manifest 看一眼，确认后用 --pin 更新清单再装 ✓")
        return False

    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        print(f"  ✗ {entry['id']}：不是合法的 zip / fzpz ✗")
        return False
    with zf:
        inside = {i.filename: zf.read(i.filename) for i in zf.infolist() if not i.is_dir()}
    mid, fzp_bytes, views, extra = plan(entry, inside)
    views, notes = normalize_svgs(views)        # ★ 图层归一化（Fritzing 导出只画具名图层 ✓）

    user_dir = os.path.join(mine, "user")
    fzp_path = os.path.join(user_dir, mid + ".fzp")
    targets = [(fzp_path, fzp_bytes)]
    for view, base, blob in views:
        targets.append((os.path.join(mine, "svg", "user", view, base), blob))

    todo = [(p, b) for p, b in targets if force or not os.path.exists(p)]
    same = [(p, b) for p, b in targets if os.path.exists(p) and not force]
    stale = [p for p, b in same if sha256_bytes(open(p, "rb").read()) != sha256_bytes(b)]

    if not todo and not stale:
        print(f"  ✓ {entry['id']}：已装且一致（{mid}）✓ —— 加 --force 可重装")
        return True
    if stale and not force:
        print(f"  ✗ {entry['id']}：MINE 里的版本与清单不同 ✗（{len(stale)} 个文件）")
        print("      ⇒ 加 --force 覆盖（会先备份 ✓）")
        return False

    backup(mine, [p for p, _b in todo])
    for path, blob in todo:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(blob)
        print(f"      + {os.path.relpath(path, mine)}  ({len(blob)} B)")
    for note in notes:
        print(f"      · {note}（第三方件的 svg 没按 Fritzing 的图层约定组织 ⇒ 补一层，"
              f"否则**导出 SVG** 里只剩针脚 ✗）")
    if extra:
        print(f"      · zip 里另有 {len(extra)} 个非引用条目，已跳过（{', '.join(extra[:3])}）")
    print(f"  ✓ {entry['id']}：装好（moduleId = {mid}）✓")
    return True


def check(entry, mine):
    """只核对：MINE 里有没有、和清单那版是否一致（需要缓存里已有文件才比得出来）。"""
    dest = os.path.join(CACHE, entry["id"] + ".fzpz")
    if not os.path.exists(dest):
        print(f"  · {entry['id']}：本机没缓存 ⇒ 还没装过（跑一次不带参数的即可）")
        return True
    data = open(dest, "rb").read()
    if (entry.get("sha256") or "").strip().lower() != sha256_bytes(data):
        print(f"  ✗ {entry['id']}：缓存文件的 SHA 与清单不符 ✗")
        return False
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        inside = {i.filename: zf.read(i.filename) for i in zf.infolist() if not i.is_dir()}
    mid, fzp_bytes, views, _extra = plan(entry, inside)
    views, _notes = normalize_svgs(views)       # 与 install 同一份变换 ⇒ 比对才有意义 ✓
    problems = 0
    fzp_path = os.path.join(mine, "user", mid + ".fzp")
    if not os.path.exists(fzp_path):
        print(f"  ✗ {entry['id']}：MINE 里没有 {mid}.fzp ✗")
        problems += 1
    elif sha256_bytes(open(fzp_path, "rb").read()) != sha256_bytes(fzp_bytes):
        print(f"  ✗ {entry['id']}：MINE 里的 {mid}.fzp 与清单版不同 ✗")
        problems += 1
    for view, base, blob in views:
        p = os.path.join(mine, "svg", "user", view, base)
        if not os.path.exists(p):
            print(f"  ✗ {entry['id']}：MINE 里没有 svg/user/{view}/{base} ✗")
            problems += 1
        elif sha256_bytes(open(p, "rb").read()) != sha256_bytes(blob):
            print(f"  ✗ {entry['id']}：MINE 里的 svg/user/{view}/{base} 与清单版不同 ✗")
            problems += 1
    if not problems:
        print(f"  ✓ {entry['id']}：已装且一致（{mid}）✓")
    return problems == 0


def pick(ids):
    if not ids:
        return EXT_PARTS
    out = []
    for want in ids:
        hit = [e for e in EXT_PARTS if e["id"].lower() == want.lower()]
        if not hit:
            print(f"  ✗ 清单里没有 `{want}` ✗（--list 看看有哪些）")
            continue
        out.append(hit[0])
    return out


def main(argv):
    ap = argparse.ArgumentParser(description="把第三方 Fritzing 元件装进本机 MINE（清单在 tools/ext_parts.py）")
    ap.add_argument("ids", nargs="*", help="只处理清单里的这些 id（缺省 = 全部）")
    ap.add_argument("--mine", default=default_mine(), help="Fritzing 的 parts 目录")
    ap.add_argument("--list", action="store_true", help="只列清单（不联网、不装）")
    ap.add_argument("--check", action="store_true", help="只核对 MINE 里是否已装且一致")
    ap.add_argument("--force", action="store_true", help="已装也重装（先备份 ✓）")
    ap.add_argument("--pin", action="store_true", help="下载并打印 SHA-256（用于往清单里补校验值）")
    args = ap.parse_args(argv)

    mine = os.path.abspath(args.mine)
    sel = pick(args.ids)

    if args.list or args.pin:
        print(f"第三方元件清单（{len(EXT_PARTS)} 条）：{os.path.join(HERE, 'ext_parts.py')}")
        ok = True
        for e in sel:
            print(f"\n  {e['id']}")
            print(f"    名称   {e.get('title', '')}")
            print(f"    许可   {e.get('license') or '（空 ✗）'}")
            print(f"    用途   {e.get('why', '')}")
            print(f"    用于   {e.get('used_by', '')}")
            print(f"    URL    {e['url']}")
            if args.pin:
                try:
                    data = fetch(e["url"], os.path.join(CACHE, e["id"] + ".fzpz"))
                    print(f"    SHA256 {sha256_bytes(data)}")
                except Exception as exc:  # noqa: BLE001
                    print(f"    SHA256 下载失败：{exc}")
                    ok = False
            else:
                print(f"    SHA256 {e.get('sha256') or '（未钉住 ✗）'}")
        return 0 if ok else 1

    print(f"仓库：{REPO}")
    print(f"MINE：{mine} 存在={os.path.isdir(mine)}")
    if not os.path.isdir(mine):
        print("  ✗ MINE 目录不存在 ⇒ 先启动一次 Fritzing（它会建好 parts/ 目录）✗")
        return 1
    print(f"待处理：{len(sel)} 个第三方件\n")

    if args.check:
        ok = True
        for e in sel:
            ok &= check(e, mine)
        print(f"\n=== {'全部就绪 ✓' if ok else '有 ✗（见上）'} ===")
        return 0 if ok else 1

    ok = True
    for e in sel:
        ok &= install(e, mine, args.force)
    print(f"\n=== {'全部就绪 ✓' if ok else '有 ✗（见上）'} ===")
    if ok:
        print("提示：装完重启 Fritzing 就能在「我的元件」里搜到 ✓（元件箱见 tools/make_fzb.py）")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
