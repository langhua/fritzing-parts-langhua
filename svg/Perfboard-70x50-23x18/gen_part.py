# -*- coding: utf-8 -*-
"""Perfboard 70x50 mm（23 列 x 18 行、短边各 16 个焊盘）—— 446 个连接器。

规格与几何规则见 `svg/_perfboards/perfboard.py`（六个规格共用，这里只报参数）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "_perfboards")))
import perfboard  # noqa: E402

if __name__ == "__main__":
    perfboard.build(HERE, "70x50", 23, 18, 16)
