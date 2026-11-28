# -*- coding: utf-8 -*-
"""把 东方 冷笑话.md 规范化成：

##### 东方冷笑话N #角色1 #角色2
问题/起句
笑点

（条目之间一个空行，去掉 --- 分隔线与正文内多余空行）
"""
import re
import sys
from pathlib import Path

SRC = Path(__file__).with_name("东方 冷笑话.md")

# 原文 138-152 缺「角色：」行，按梗补齐
INFERRED = {
    138: ["宇佐见堇子"],
    139: ["摩多罗隐岐奈", "西行寺幽幽子"],
    140: ["易者（非官方角色名单）"],
    141: ["风见幽香"],
    142: ["琪露诺"],
    143: ["秋穰子"],
    144: ["鬼人正邪"],
    145: ["古明地恋"],
    146: ["琪露诺", "古明地觉"],
    147: ["古明地恋"],
    148: ["橙", "八云蓝"],
    149: ["饕餮尤魔"],
    150: ["琪露诺"],
    151: ["八云紫", "西行寺幽幽子"],
    152: ["埴安神袿姬"],
}


def split_roles(body: str) -> list[str]:
    """按顿号/逗号拆角色，括号内的分隔符不拆。"""
    out, buf, depth = [], "", 0
    for ch in body:
        if ch in "（(":
            depth += 1
        elif ch in "）)":
            depth = max(0, depth - 1)
        if depth == 0 and ch in "、,，/":
            out.append(buf)
            buf = ""
        else:
            buf += ch
    out.append(buf)
    roles = []
    for p in out:
        p = re.sub(r"[ \t\u3000]+", " ", p).strip()
        p = p.replace("(", "（").replace(")", "）")
        if p:
            roles.append(p)
    return roles


def main() -> int:
    text = SRC.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\ufeff", "")
    header = re.compile(r"^#####\s*东方冷笑话\s*(\d+)\s*(.*)$")

    items: list[tuple[int, list[str], list[str]]] = []
    cur_no = None
    cur_tag: list[str] = []
    cur_body: list[str] = []

    def flush():
        nonlocal cur_no
        if cur_no is None:
            return
        roles: list[str] = list(cur_tag)
        body: list[str] = []
        for ln in cur_body:
            m = re.match(r"^角色\s*[：:]\s*(.*)$", ln)
            if m:
                if not roles:
                    roles = split_roles(m.group(1))
            else:
                body.append(ln)
        items.append((cur_no, body, roles))
        cur_no = None

    for raw in text.split("\n"):
        ln = raw.strip()
        m = header.match(ln)
        if m:
            flush()
            cur_no = int(m.group(1))
            cur_tag = split_roles(m.group(2).replace("#", "、")) if m.group(2).strip() else []
            cur_body = []
            continue
        if cur_no is None:
            continue
        if re.fullmatch(r"-{3,}", ln):  # 分隔线
            continue
        cur_body.append(ln)
    flush()

    blocks, missing = [], []
    for no, body, roles in items:
        if not roles:
            roles = INFERRED.get(no, [])
        if not roles:
            missing.append(no)
        paras = [p for p in body if p]
        tag = "".join(" #" + r for r in roles)
        blocks.append("\n".join([f"##### 东方冷笑话{no}{tag}", *paras]))

    SRC.write_text("\n\n".join(blocks) + "\n", encoding="utf-8", newline="\n")

    nos = [n for n, _, _ in items]
    gaps = sorted(set(range(nos[0], nos[-1] + 1)) - set(nos))
    dup = sorted(n for n in set(nos) if nos.count(n) > 1)
    print(f"条目数: {len(items)}  序号 {nos[0]}-{nos[-1]}")
    print("序号缺口:", gaps or "无")
    print("重复序号:", dup or "无")
    print("无角色:", missing or "无")
    print("无正文:", [n for n, b, _ in items if not [p for p in b if p]] or "无")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
