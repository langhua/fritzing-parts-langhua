# checks 报告（fritzing-parts-langhua）

跑的时间：2027-01-01 01:46:01 ｜ python 3.13.14 ｜ 平台 win32
结果：**7 过 / 0 跳过 / 0 不合格**

| 闸门 | 结果 | 用时 |
|---|---|---|
| G1 文本卫生（全仓） | PASS | 1.1s |
| G2 README 一致性（全仓） | PASS | 0.1s |
| G3 生成器可重生成（全仓） | PASS | 20.6s |
| G4 fzpz 装箱一致（全仓） | PASS | 0.4s |
| G5 元件闸门（改动件） | PASS | 6.9s |
| G6 单位口径（全仓） | PASS | 0.2s |
| G7 元件箱小节覆盖（全仓） | PASS | 0.2s |

## 明细

### G1 文本卫生（全仓） -> PASS
- tracked 文件 1399 个；BOM 0、非 UTF-8 0、索引非 LF 0、垃圾路径 0

### G2 README 一致性（全仓） -> PASS
- check_readme_table.py rc=0；=== 全部通过 ===

### G3 生成器可重生成（全仓） -> PASS
- 带 gen_part.py 的件 123 个；逐字节不一致 0 个；已知例外 2 个
- 已知例外（允许清单，理由在代码里）：Capacitor-0402（入库那份 fzp 的 <description> 写的是 1 / 2，而生成器现在写 A generic capacitor（其余字节全同）⇒ 入库产物是旧版/手工版；要统一得重生成并提交该件（用户 2026-10-13 定：其它件先不动））：svg.pcb.C0402_b41d7c0a5e93f2d86a14c7b3f5e90d21_1-CapacitorModuleID_pcb.svg
- 已知例外（允许清单，理由在代码里）：T-Halow-RJ45（icon 与生成器产物不同（该件是 T-Halow-RJ45 仓的参考件，不进本库预览图/元件箱，见 AGENTS §10））：svg.icon.T-Halow-RJ45_icon.svg

### G4 fzpz 装箱一致（全仓） -> PASS
- 比对条目 920 条；外来包 1 个（整包都没有同名源 ⇒ 只提示）；条目对不上源 0 条；同名源不唯一 0 条；非零件条目 0 条
- 口径：与**入库那份**（LF）逐字节比 ✓ —— 工作区 CRLF 不算差异；zip 载荷本身必须是 LF（否则换平台解出来与 svg/ 不一致 ✗，跑 `py -3.13 tools\repack_fzpz.py` 修）
- 注（外来包，仓库里没有同名源文件 ⇒ 不判它）：LM393-A3144-HALL-3PINS.fzpz（5 条）

### G5 元件闸门（改动件） -> PASS
- B 档范围 = 本次改动到的件（基线 HEAD~1）；共 25 个件
- 已过：SH1.0-3P-cable / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR-IN / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR-IN-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR-OUT / fzp_check rc=0
- 已过：SH1.0-3P-cable-BLTR-OUT-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-IN / fzp_check rc=0
- 已过：SH1.0-3P-cable-IN-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-OUT / fzp_check rc=0
- 已过：SH1.0-3P-cable-OUT-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR-IN / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR-IN-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR-OUT / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-BLTR-OUT-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-IN / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-IN-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-NC / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-OUT / fzp_check rc=0
- 已过：SH1.0-3P-cable-S-OUT-NC / fzp_check rc=0
- 已过：SK-12D02VG3 / fzp_check rc=0
- 跳过：SH1.0-3P-cable / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR-IN / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR-IN-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR-OUT / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-BLTR-OUT-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-IN / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-IN-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-OUT / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-OUT-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR-IN / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR-IN-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR-OUT / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-BLTR-OUT-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-IN / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-IN-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-OUT / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SH1.0-3P-cable-S-OUT-NC / schem_check rc=2（跳过/提示）：=== 不适用：没找到符号框 —— 这看起来不是“矩形符号”原理图 ===
- 跳过：SK-12D02VG3 / schem_check rc=2（跳过/提示）：=== 不适用：只有 2/5 个脚的引线贴着框 —— 这套符号的脚不是沿方框四边排的 ===

### G6 单位口径（全仓） -> PASS
-    ⚠ ③ part_box.py:459 在说明文字里提到旧值（不算错 ✓，过一眼即可 ✓）：★★ 2026-09-27 修 ✓：`px` 由 **25.4/96 ✗ 改成 25.4/72** ✓（= 1/72 英寸 ✓）。
-    ⚠ ③ run_checks.py:203 在说明文字里提到旧值（不算错 ✓，过一眼即可 ✓）：★ 守什么 ✗：`px` 多长，这个量在库仓曾同时有 **25.4/96 ✗ / 25.4/72 ✓ / 25.4/90 ✗**
-    ⚠ ③ sch_box.py:38 在说明文字里提到旧值（不算错 ✓，过一眼即可 ✓）：#     ⇒ 同一个量（px 多长）在库里曾同时存在 **25.4/96 / 25.4/72 / 25.4/90** 三个值 ✗✗。

### G7 元件箱小节覆盖（全仓） -> PASS
- 合计：分类表 191 个本库零件（另 4 个无预览图的本库件、1 个第三方件），命中 196，未装 0；写成 0 个箱（--list：未写文件）

## 口径与边界

- rc 0 且无 FAIL 才算过；`rc 2` = **明确跳过，不算通过**（上面单独列了）。
- `tools/check_deploy.py`（要用本机 Fritzing 的 MINE 目录）**不在 CI 里**。
- ★ 本工具**不能**证明零件在 Fritzing / Inkscape 里的观感、能不能插面包板 —— 那是人眼验收。
