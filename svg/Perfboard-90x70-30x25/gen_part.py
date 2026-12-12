# -*- coding: utf-8 -*-
"""Perfboard 90x70 mm（30 列 x 25 行、短边各 24 个焊盘）—— 798 个连接器。

规格与几何规则见 `svg/_perfboards/perfboard.py`（六个规格共用，这里只报参数）。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "_perfboards")))
import perfboard  # noqa: E402

if __name__ == "__main__":
    perfboard.build(HERE, "90x70", 30, 25, 24)
