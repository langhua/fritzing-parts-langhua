# -*- coding: utf-8 -*-
r"""Generate **`IdealDiode-Ada7510`** —— `SOT23-Adapter-7510` 转接小板 ＋ 板上一颗
**3 脚理想二极管芯片**（`CH213` 这一类）✓

★ 为什么要有它（2026-12-14 用户定 ✓）：
  台架要给"外部电源 → 板内 5V"加**防倒灌**。查过三种做法（见
  `AuroraTessellation-NFC/hardware/pixel/README.md` §七十一.8b/8c/8d）：
    · 串联肖特基 `BAT54`：能挡，但掉 0.3–0.4 V ⇒ 读数偏小 ≈7% ✗
    · P-MOS ＋ 一个栅极电阻：**挡不住** ✗（体二极管是 D→S，且拔电时 `Vgs` 反而让沟道导通）
    · **3 脚理想二极管芯片（`CH213K`）**：17 mV @200 mA、反向漏 0.01 µA ⇒ **正是这个用途** ✓
  ⇒ 用户手头就有 `CH213K`，要的是**通用**件：型号写进 `mpn` / `part number`，
    以后换 `CH213D`（0.5A）/ `CH213E`（1A）/ 别家同构的件都不用重新画 ✓

★★ 为什么做"通用"而不是"CH213K 专件" ✓（用户 2026-12-14 原话：
   "你做一个通用的这类理想二极管的元件吧？实际型号可以在 Fritzing 的 mpn 或元件号里注明"）
   · `SOT23-3` 的理想二极管芯片引脚**就这一个排法**（`1=GND、2=VO−、3=VI+`），
     沁恒 `CH213C/D/E/F/K` 全部照此（官方封装图 ✓）；别家同类件也基本同构 ✓
   · 所以件名用 `IdealDiode-Ada7510`（**功能名**），实际型号写在 `mpn` 与 `part number` ✓

★★ 引脚（与实物丝印一致 ✓，与裸件 `svg/CH213K/part.CH213K_….fzp` **同号同义** ✓）：
```
   面包板（转接板丝印左→右 = 1 3 2）
        ●     ●     ●
        1     3     2
      GND   VI+   VO-
              ^     ^
          阳极(3)  阴极(2)     ⇒ 电流只准 3 -> 2 ✓
```
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "_adapters")))
import ada7510  # noqa: E402

CONN = {"connector0": "GND", "connector1": "VO-", "connector2": "VI+"}

SPEC = {
    "part_id": "IdealDiode-Ada7510",
    "title": "Ideal diode (SOT23-3) on Adapter 7.5x10",
    "label": "D",
    "date": "2026-12-14",
    "family": "diode",
    "silk": "ID",
    "mark": "ID",
    "part_number": "CH213K",
    "extra_props": [
        ("mpn", "CH213K"),
        ("manufacturer", "WCH (Nanjing Qinheng Microelectronics)"),
        ("variant", "CH213C/D/E/F/K (SOT23-3); D=0.5A, E=1A, F=1.6A"),
        ("notes", "pin1=GND, pin2=VO- (cathode), pin3=VI+ (anode); "
                  "17 mV @200 mA, 0.01 uA reverse leakage, 2.2-5.5 V"),
    ],
    "conn_name": CONN,
    "tags": ["diode", "ideal diode", "ORing", "reverse blocking", "SOT-23",
             "SOT23-3", "CH213K", "CH213", "adapter", "low dropout"],
    "description": (
        "Generic single ideal-diode chip in SOT-23 (WCH CH213 family; the mpn "
        "property says which one is fitted - here CH213K) soldered on a SOT-23 to "
        "2.54 mm breakout carrier (7.5 x 10 mm). Pin order on the board, left to "
        "right: 1-3-2; pin 1 = GND, pin 3 = VI+ (anode, supply in), pin 2 = VO- "
        "(cathode, load out).\\n"
        "Use it in series with a 5 V supply to stop the board from feeding current "
        "back into a switched-off adapter: about 17 mV drop at 200 mA (versus 350 mV "
        "for a Schottky) and 0.01 uA reverse leakage when off.\\n"
        "Any other SOT23-3 ideal diode with the same pinout can use this part - only "
        "the mpn / part number properties need editing."),
    "schematic": lambda: ada7510.schematic_ideal_diode(CONN),
}

if __name__ == "__main__":
    ada7510.build(HERE, SPEC)
