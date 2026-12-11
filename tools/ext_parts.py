# -*- coding: utf-8 -*-
"""**第三方 Fritzing 元件的清单**（只登记「从哪来 / 什么许可 / 校验值」，**不入库文件本体** ✗）

为什么单独放这张表 ✗（不是把 `.fzpz` 收进本仓）：
  · `AGENTS.md` §8：不是我创建的素材一律不入库（入库即无授权传播）；
  · 第三方件**零散分布**在别人的仓库/论坛里，收一份进本仓就得维护它的更新、还要跟许可打官司 ✗。
  ⇒ 本仓只记「**清单**」：URL ＋ SHA-256 ＋ 许可 ＋ 为什么需要它 ✓
    真正下载/安装由 `tools/deploy_ext_parts.py` 在**本机**完成（缓存写在 `_extcache/`，已 gitignore ✓）。

★ 许可纪律（与 `AGENTS.md` §4 同一条）：
  `license` 字段**必须**写具体标识（SPDX 或全名）。**许可不明的一律不收** ✗ ——
  `deploy_ext_parts.py` 看到 `license` 为空或写着 ?/unknown 会拒绝安装 ✓。

★ 校验值：新增条目时必须钉住 `sha256`（`工具链会核对` ✓）。
  上游更新文件时 SHA 会变 ⇒ 脚本报"校验不符" ⇒ **人工看一眼再改表** ✓（不静默跟着上游变 ✗）。
"""
from __future__ import annotations

# 每条：id（本表内的唯一名，只用于命令行选件）
#   title   显示名（便于人认）
#   url     直链（raw / releases 都行；必须是**稳定**链接，别用会变的下载页）
#   sha256  文件校验值（小写）；空字符串 = 尚未钉住（脚本会拒绝安装并提示怎么补）
#   license SPDX 或全名；空/unknown ⇒ 拒绝安装
#   why     为什么开发中需要它（一句话，说明用途）
#   used_by 哪个仓/哪一步用到（便于以后清理）
EXT_PARTS = [
    {
        "id": "RFID-RC522-v3",
        "title": "RFID-RC522-v3（MFRC522 读卡模块）",
        "url": "https://raw.githubusercontent.com/miguelbalboa/rfid/master/doc/fritzing/RFID-RC522-v3.fzpz",
        "sha256": "a095c611731e7df5a54fe995ba72623a84d1505df554dc217f28b0702fcc7c22",
        "license": "Unlicense",
        "why": "台架要画 RC522 场源（13.56 MHz 载波发生器）的面包板图 —— 本库没有这件的面包板视图",
        "used_by": "AuroraTessellation-NFC / hardware/pixel（bench-instruments §C3）",
    },
]
