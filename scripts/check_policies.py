#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
校验 policies.json 的格式与必填字段。
用途：在 GitHub 网页改完 json 后，如果格式写坏了，这个脚本会告诉你错在第几条、哪个字段。
本地运行：python3 scripts/check_policies.py
"""

import json
import sys
from pathlib import Path

JSON_PATH = Path(__file__).resolve().parent.parent / "policies.json"

REQUIRED = ["id", "title", "issuer", "date", "effectiveDate",
            "type", "category", "tags", "summary", "keyPoints",
            "fullText", "affectedProvinces", "impact"]

CATEGORIES = {"carbon-green", "energy-eff", "industry-dev", "intl-region"}
TYPES = {"electricity", "tax", "greenEnergy", "compliance", "industry"}
IMPACTS = {"positive", "negative", "mixed"}
TAG_TYPES = {"risk", "opportunity", "neutral"}


def fail(msg):
    print(f"[失败] {msg}")


def main():
    errors = []

    if not JSON_PATH.exists():
        fail(f"找不到文件：{JSON_PATH}")
        return 1

    raw = JSON_PATH.read_text(encoding="utf-8")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        fail(f"JSON 语法错误：第 {e.lineno} 行第 {e.colno} 列 —— {e.msg}")
        fail("最常见原因：某条记录结尾少了逗号，或多了一个逗号，或引号/括号没配对。")
        return 1

    if not isinstance(data, dict) or "policies" not in data:
        fail("顶层必须是对象，且包含 policies 数组")
        return 1

    policies = data["policies"]
    if not isinstance(policies, list) or not policies:
        fail("policies 必须是非空数组")
        return 1

    ids = set()
    for i, p in enumerate(policies, 1):
        where = f"第 {i} 条（id={p.get('id', '?') if isinstance(p, dict) else '?'}）"
        if not isinstance(p, dict):
            errors.append(f"{where} 不是对象")
            continue

        for k in REQUIRED:
            if k not in p:
                errors.append(f"{where} 缺少字段 {k}")
            elif p[k] in ("", None, [], {}):
                errors.append(f"{where} 字段 {k} 为空")

        pid = p.get("id")
        if pid:
            if pid in ids:
                errors.append(f"{where} id 重复：{pid}")
            ids.add(pid)

        if p.get("category") not in CATEGORIES:
            errors.append(f"{where} category 必须是 {'/'.join(sorted(CATEGORIES))} 之一，当前为 {p.get('category')}")
        if p.get("type") not in TYPES:
            errors.append(f"{where} type 必须是 {'/'.join(sorted(TYPES))} 之一，当前为 {p.get('type')}")
        if p.get("impact") not in IMPACTS:
            errors.append(f"{where} impact 必须是 {'/'.join(sorted(IMPACTS))} 之一，当前为 {p.get('impact')}")

        for dk in ("date", "effectiveDate"):
            v = p.get(dk, "")
            if not (isinstance(v, str) and len(v) == 10 and v[4] == "-" and v[7] == "-"):
                errors.append(f"{where} {dk} 应为 YYYY-MM-DD 格式，当前为 {v}")

        tags = p.get("tags")
        if not isinstance(tags, list) or not tags:
            errors.append(f"{where} tags 必须是非空数组")
        else:
            for t in tags:
                if not isinstance(t, dict) or "label" not in t or "type" not in t:
                    errors.append(f"{where} tags 每项必须含 label 与 type")
                elif t["type"] not in TAG_TYPES:
                    errors.append(f"{where} 标签 {t.get('label')} 的 type 必须是 risk/opportunity/neutral")

        kps = p.get("keyPoints")
        if not isinstance(kps, list) or not kps:
            errors.append(f"{where} keyPoints 必须是非空数组")
        else:
            for kp in kps:
                if not isinstance(kp, dict) or "title" not in kp or "content" not in kp:
                    errors.append(f"{where} keyPoints 每项必须含 title 与 content")

        ap = p.get("affectedProvinces")
        if not isinstance(ap, list) or not ap:
            errors.append(f"{where} affectedProvinces 必须是非空数组")

    if errors:
        print(f"发现 {len(errors)} 处问题：\n")
        for e in errors:
            print(f"  · {e}")
        return 1

    counts = {}
    for p in policies:
        counts[p["category"]] = counts.get(p["category"], 0) + 1

    print(f"[通过] 共 {len(policies)} 条政策，格式与字段完整。")
    print(f"        板块分布：{counts}")
    print(f"        版本号：{data.get('version', '未填')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
