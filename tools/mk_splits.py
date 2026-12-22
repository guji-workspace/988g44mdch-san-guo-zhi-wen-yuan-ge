"""转调全仓唯一正本（CV1 12-22）：ai-team 全书整理/二十四史/文渊阁开书工具/mk_splits.py。
本文件不再放实现；旧拷贝（缺外侧框只扩不缩、上下框裁全、拆后自检）已作废，别照旧版改。
用法同正本：mk_splits.py <djvu> <vol> <diag.json> <unsplit页,逗号> <out.json> <report.json>
找正本顺序：环境变量 GUJI_OPEN_BOOK_TOOLS，其次 /home/user/ai-team/全书整理/二十四史/文渊阁开书工具。"""
import os, sys, runpy
d = os.environ.get("GUJI_OPEN_BOOK_TOOLS") or "/home/user/ai-team/全书整理/二十四史/文渊阁开书工具"
src = os.path.join(d, "mk_splits.py")
if not os.path.exists(src):
    sys.exit(f"✗ 找不到正本 {src}：先 add_repo open-guji-core/ai-team 并 pull，或设 GUJI_OPEN_BOOK_TOOLS")
sys.path.insert(0, d)
runpy.run_path(src, run_name="__main__")
