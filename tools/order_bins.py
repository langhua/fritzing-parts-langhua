# -*- coding: utf-8 -*-
"""把本库的 7 个元件箱（`fzh_*.fzb`）排到 **`Core Parts` 之后、其它分类之前** ✓

★ 为什么需要这个脚本（2026-12-14 用户定 ✓："我想把咱们库的元件分类，加到紧跟 Core 之后、
  其它分类之前，现在在最下部，操作不便"）—— 这不是改 `.fzb` 能解决的 ✗：

  Fritzing 的箱**顺序不来自文件名**，而是**把顺序存进了自己的设置**里 ✗
  （`BinManager::restoreStateAndGeometry()`：`QSettings` 的 `bins2\\<序号>\\{location,path,title}`；
   源码 `partsbinpalette/binmanager/binmanager.cpp` ✓）。逻辑是：
    · 第一次运行 ⇒ 读内置 `:/resources/bins/order.xml` 当"理论顺序"；
    · 以后 ⇒ 按**保存的**顺序一个个认；认不出的（新箱）**一律 append 到末尾** ✗✗
      （源码最后一句 `// catch the leftovers` 把剩下的全接在后面 ✓）
   ⇒ 我们的箱是"后来的新箱" ⇒ 永远落在最后 ✗，跟`.fzb` 怎么排没关系 ✓。

★ 做了什么：把 `bins2` 整个重写成新顺序 —— `Core Parts` 在最前，接着我们的 `fzh_*.fzb`，
  然后才是 Fritzing 存档里原来的其余项（Search / My Parts / Contrib / SparkFun… 顺序不变 ✓）。
★ 安全：① **Fritzing 必须先关掉**（它退出时会再存一次，覆盖我们的改动 ✗ —— 本脚本会检查并拒绝跑）；
  ② 改前把原顺序**备份成 JSON**（`Documents/Fritzing/_bins2_backup_<时间>.json`）✓；
  ③ 幂等：已经是这个顺序就什么都不写 ✓。

用法：
    py -3.13 tools/order_bins.py            # 只看会怎么改（dry-run）
    py -3.13 tools/order_bins.py --write    # 真写
    py -3.13 tools/order_bins.py --write --bins-dir <别处>   # 箱在别的目录
"""
import argparse
import json
import os
import sys
import winreg

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REG_PATH = r"Software\Fritzing\Fritzing\bins2"
FIRST_TITLE = "Core Parts"
OURS_PREFIX = "fzh_"


def default_bins_dir():
    home = os.environ.get("USERPROFILE") or os.path.expanduser("~")
    return os.path.join(home, "Documents", "Fritzing", "bins")


def fritzing_running():
    """Fritzing 在跑 ⇒ 它退出时会覆盖设置 ✗（Windows 才查得到；查不到就当没跑 ✓）"""
    try:
        import subprocess
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Fritzing.exe"],
                             capture_output=True, text=True, timeout=15).stdout
        return "Fritzing.exe" in out
    except Exception:                                   # noqa: BLE001
        return False


def read_saved():
    """读回保存的箱顺序：[(location, title, path), …]（按序号 ✓）"""
    out = []
    try:
        root = winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG_PATH)
    except FileNotFoundError:
        return out
    with root:
        n = winreg.QueryInfoKey(root)[0]
        for i in range(n):
            try:
                sub = winreg.OpenKey(root, str(i))
            except FileNotFoundError:
                continue
            with sub:
                def val(name):
                    try:
                        return winreg.QueryValueEx(sub, name)[0]
                    except FileNotFoundError:
                        return ""
                out.append((val("location"), val("title"), val("path")))
    return out


def write_saved(items):
    """整段重写 bins2（先删旧序号，再按新顺序写 0..N-1 ✓）"""
    root = winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH)
    with root:
        n = winreg.QueryInfoKey(root)[0]
        for i in range(n):
            try:
                winreg.DeleteKey(root, str(i))
            except FileNotFoundError:
                pass
        for i, (loc, title, path) in enumerate(items):
            sub = winreg.CreateKey(root, str(i))
            with sub:
                winreg.SetValueEx(sub, "location", 0, winreg.REG_SZ, loc)
                winreg.SetValueEx(sub, "path", 0, winreg.REG_SZ, path)
                winreg.SetValueEx(sub, "title", 0, winreg.REG_SZ, title)


def our_titles(bins_dir):
    """我们的箱：{绝对路径: 标题} ✓（按文件名排序，标题取自 `.fzb` 自己的 `<title>`）

    ★ 用**路径**当键而不是标题（2026-12-14 ✓）：改箱标题是常事（比如这次"面包板"改名 ✗），
      而 Fritzing 存的是旧标题 ⇒ 按标题匹配会把改名后的箱当成"新箱"接在最后 ✗。
    """
    out = {}
    if not os.path.isdir(bins_dir):
        return out
    for name in sorted(os.listdir(bins_dir)):
        if not (name.startswith(OURS_PREFIX) and name.endswith(".fzb")):
            continue
        path = os.path.abspath(os.path.join(bins_dir, name))
        title = ""
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                if "<title>" in line:
                    title = line.split("<title>", 1)[1].split("</title>", 1)[0].strip()
                    break
        out[path] = title
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="把本库的 fzh_*.fzb 排到 Core 之后、其它分类之前")
    ap.add_argument("--write", action="store_true", help="真写（缺省只 dry-run）")
    ap.add_argument("--bins-dir", default=default_bins_dir(), help="箱目录（默认 Documents/Fritzing/bins）")
    ap.add_argument("--force", action="store_true", help="Fritzing 还在跑也硬写（不推荐 ✗）")
    args = ap.parse_args()

    if fritzing_running() and not args.force:
        print("✗ Fritzing 正在运行 —— 先关掉它！否则它退出时会把顺序再存回去（覆盖本次改动）✗")
        print("  确实要硬写就加 --force（不推荐）。")
        return 1

    ours = our_titles(args.bins_dir)
    if not ours:
        print("✗ %s 里没有 %s*.fzb —— 先跑 tools/make_fzb.py" % (args.bins_dir, OURS_PREFIX))
        return 1
    print("我们的箱（按文件名序，共 %d 个）：" % len(ours))
    for path, title in ours.items():
        print("   %-28s %s" % (os.path.basename(path), title))

    saved = read_saved()
    if not saved:
        print("✗ 注册表里没有 bins2 —— 先启动一次 Fritzing 让它把顺序存下来，再回来跑本脚本 ✗")
        return 1
    print("\n当前保存顺序（%d 项）：" % len(saved))
    for i, (loc, title, _p) in enumerate(saved):
        print("   %2d %-8s %s" % (i, loc, title))

    # ★ 按**路径**认我们那批箱（并顺手把标题改成文件里现在的那个 ⇒ 改名也能接上 ✓）；
    #   路径已经不存在的存档项直接丢掉（Fritzing 自己也认不出来 ✗）
    def norm(p):
        return os.path.normcase(os.path.abspath(p)) if p else ""

    ours_by_norm = {norm(p): (p, t) for p, t in ours.items()}
    core, mine, rest, seen = [], [], [], set()
    for loc, title, path in saved:
        p = norm(path)
        if p in ours_by_norm:
            real_path, real_title = ours_by_norm[p]
            if p in seen:
                continue
            seen.add(p)
            mine.append(("user", real_title, real_path))
        elif title == FIRST_TITLE:
            core.append((loc, title, path))
        elif path and not os.path.exists(path):
            continue                      # 存档里的失效项 ⇒ 丢
        else:
            rest.append((loc, title, path))
    new = core[:1] + mine + rest

    missing = [t for p, t in ours.items() if norm(p) not in seen]
    if missing:
        print("\n⚠ 这些箱还没被 Fritzing 记过（第一次跑 make_fzb 后要先启动一次 Fritzing）：")
        for m in missing:
            print("     ", m)
        print("  ⇒ 没记过的等下次启动后会被 Fritzing 接在末尾（再跑一次本脚本即可排好）✓")

    if [x[:2] for x in new] == [x[:2] for x in saved]:
        print("\n✓ 已经是目标顺序（Core → 我们的箱 → 其余），不用改。")
        return 0

    print("\n新顺序：")
    our_set = {t for t in ours.values()}
    for i, (loc, title, _p) in enumerate(new):
        mark = "  ←" if title in our_set else ("  (Core)" if title == FIRST_TITLE else "")
        print("   %2d %-8s %s%s" % (i, loc, title, mark))

    if not args.write:
        print("\n（dry-run；加 --write 才真写）")
        return 0

    home = os.path.dirname(args.bins_dir)
    import datetime
    backup = os.path.join(home, "_bins2_backup_%s.json"
                          % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    with open(backup, "w", encoding="utf-8", newline="\n") as f:
        json.dump([{"location": a, "title": b, "path": c} for a, b, c in saved],
                  f, ensure_ascii=False, indent=1)
    print("\n备份：%s" % backup)
    write_saved(new)
    print("✓ 已写入注册表 HKCU\\%s（共 %d 项）—— 现在启动 Fritzing 就是新顺序 ✓" % (REG_PATH, len(new)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
