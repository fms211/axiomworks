"""Produce a local routing suggestion. This program never executes a task."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REF = Path(__file__).resolve().parents[1] / "references"
OPTIONS = {
    "scenario": ("S1", "S2", "S3"),
    "scope": ("point", "section", "chapter", "topic", "product", "family", "site"),
    "mode": ("I", "II", "III"),
    "research": ("A", "B", "C"),
    "technical": ("T1", "T2", "T3"),
    "writing": ("W1", "W2", "W3", "W4", "W5"),
    "visual": ("V1", "V2", "V3", "V4", "V5"),
    "team": ("solo", "split", "review", "debate"),
    "knowledge": ("manual", "proposal", "authorized"),
    "review": ("chat", "checklist", "center"),
}
SCENARIOS = {
    "S1": [
        "识别产品开放能力、资料范围和目标读者",
        "设计首次成功路径、目录和样章",
        "按确认的版本验证示例及交付页面",
    ],
    "S2": [
        "并排核对母型和新型号的版本及交付资料",
        "逐节判断共用、差异、独有及冲突",
        "复核共享配置、独立资源和跨型号入口",
    ],
    "S3": [
        "在当前版本定位原文、读者问题与修改范围",
        "提交有依据的逐项改法",
        "按同一条件复查原问题及关联位置",
    ],
}
MODES = {
    "I": "仅形成讨论稿与所需依据",
    "II": "交付本阶段成果并集中评审",
    "III": "按已确认范围实施并验证，汇总待决定事项",
}


def catalog():
    skills = json.loads((REF / "registry.json").read_text(encoding="utf-8"))["skills"]
    roles = json.loads((REF / "roles.json").read_text(encoding="utf-8"))["roles"]
    return {s["id"]: s for s in skills}, {r["id"]: r for r in roles}


def contains(text, term):
    if term.isascii() and term[0].isalnum():
        return bool(
            re.search(r"(?<![a-z0-9])" + re.escape(term.casefold()) + r"(?![a-z0-9])", text)
        )
    return term.casefold() in text


def infer(text, overrides):
    def has(*terms):
        return any(contains(text, t) for t in terms)

    if has(
        "同系列",
        "衍生",
        "新增型号",
        "新系列",
        "继承",
        "新增机型",
        "sibling",
        "variant",
        "derivative",
        "extend the family",
        "型号扩展",
        "产品系列扩展",
        "追加机型",
        "新型号",
        "机型扩展",
    ):
        scenario = "S2"
    elif has("从零", "新产品", "新建", "从头", "new product", "from scratch", "greenfield"):
        scenario = "S1"
    else:
        scenario = "S3"
    scenario = overrides.get("scenario", scenario)
    discuss = has(
        "先讨论",
        "先研究",
        "暂不",
        "只读",
        "先看",
        "等我确认",
        "先给",
        "不要改",
        "仅评审",
        "仅讨论",
        "read-only",
        "plan only",
        "discuss",
        "before editing",
        "do not edit",
    )
    mode = (
        "I"
        if discuss
        else "III"
        if has("自主完成", "全部完成", "自行完成", "autonomously")
        else "II"
    )
    scope = "product" if scenario != "S3" else "topic"
    for size, keywords in [
        ("site", ["全站", "site-wide", "entire site"]),
        ("family", ["全系列", "产品族", "whole family"]),
        (
            "product",
            [
                "全产品",
                "整套文档",
                "全部影响",
                "全篇",
                "whole product",
                "entire guide",
                "whole SDK",
            ],
        ),
        (
            "point",
            ["一句", "这个词", "这句话", "单元格", "这个参数", "one sentence", "typo", "one cell"],
        ),
        ("section", ["这个小节", "这一节", "这一段", "这段", "paragraph", "subsection"]),
        ("chapter", ["章", "页面", "page", "chapter"]),
    ]:
        if has(*keywords):
            scope = size
            break
    scope = overrides.get("scope", scope)
    writing = {"S1": "W5", "S2": "W3", "S3": "W2"}.get(scenario)
    if has("排版", "只调整格式", "format only"):
        writing = "W1"
    elif has("重写", "从头编写", "rebuild"):
        writing = "W5"
    elif has("重构", "重新组织", "restructure"):
        writing = "W4"
    elif has("补充", "细化", "迁移", "补全", "expand", "migration", "upgrade"):
        writing = "W3"
    writing = overrides.get("writing", writing)
    technical = "T1" if writing == "W1" or scope == "point" else "T2"
    if has("发布物", "编译", "实机", "动态库", "binary", "compile", "device test", "REA"):
        technical = "T3"
    research = "A" if scope in ("point", "section") else "B"
    if has("深度调研", "系统调研", "跨行业", "deep research"):
        research = "C"
    visual = None
    for level, keywords in [
        ("V5", ("仿真", "三维", "3D", "simulation")),
        ("V4", ("交互演示", "可交互", "interactive")),
        ("V3", ("动图", "动画", "GIF", "animate")),
        ("V2", ("架构图", "流程图", "时序图", "拓扑", "diagram")),
        ("V1", ("标注", "annotation")),
    ]:
        if has(*keywords):
            visual = level
            break
    team = "solo" if scope in ("point", "section") else "split"
    if has(
        "试读",
        "reader",
        "独立终审",
        "独立验收",
        "终审",
        "final review",
        "模拟读者",
        "联合评审",
        "交叉评审",
        "peer review",
        "joint review",
    ):
        team = "review"
    if has("多轮", "质询", "深度论证", "debate"):
        team = "debate"
    review = (
        "center"
        if has("评审中心", "全站", "review center")
        else "checklist"
        if has("清单", "checklist")
        else "chat"
    )
    choices = {
        "scenario": scenario,
        "scope": scope,
        "mode": mode,
        "technical": technical,
        "writing": writing,
        "research": research,
        "visual": visual,
        "team": team,
        "knowledge": "manual" if has("手动入库", "manual only") else "proposal",
        "review": review,
    }
    choices.update(overrides)
    return choices


def explicit_options(request, args):
    text = request.casefold()
    overrides = {}
    for dimension in ("writing", "technical", "visual", "scenario"):
        pattern = r"(?<![a-z0-9])(" + "|".join(OPTIONS[dimension]) + r")(?![a-z0-9]|\.\d)"
        # Lower-case v1/v2 are common SDK releases. Upper-case V is the visual dial.
        if dimension == "visual":
            tokens = re.findall(pattern, request, re.ASCII)
            version_range = re.search(r"\bv\d+\s*(?:→|->|至|到|to)\s*v\d+", text)
            if version_range and not any(
                word in text for word in ("图", "可视化", "visual", "diagram")
            ):
                tokens = []
        else:
            tokens = re.findall(pattern, text, re.IGNORECASE)
        if tokens:
            overrides[dimension] = tokens[-1].upper()
    grades = re.findall(r"(?<![a-z])([abc])\s*级(?:行业)?调研", text)
    if grades:
        overrides["research"] = grades[-1].upper()
    for key, value in args.items():
        if value is None:
            continue
        if key not in OPTIONS or value not in OPTIONS[key]:
            raise ValueError(f"Unknown setting: {key}={value}")
        overrides[key] = value
    return overrides


def plan(request, **selected):
    request = request.strip()
    if not request:
        raise ValueError("A non-empty task is required")
    text = request.casefold()
    choices = infer(text, explicit_options(request, selected))
    skills, roles = catalog()
    named = [
        code.upper() for code in re.findall(r"(?<![a-z0-9])a(?:0[0-9]|1[0-5])(?![a-z0-9])", text)
    ]
    named.extend(
        code
        for code, role in roles.items()
        if role["name"] in text or role["title"].casefold() in text
    )
    if set(named) - {"A00"} and not selected.get("team") and choices["team"] == "solo":
        choices["team"] = "split"
    reasons = {}
    for code, meta in skills.items():
        if code == "CORE":
            continue
        hits = [term for term in meta["triggers"] if contains(text, term)]
        if meta["name"] in text:
            hits.insert(0, meta["name"])
        if hits:
            reasons[code] = " / ".join(hits[:3])
    for role_id in named:
        if role_id != "A00":
            reasons.setdefault(roles[role_id]["skills"][0], "明确指定 " + role_id)
    scenario = choices["scenario"]
    if scenario in ("S1", "S2"):
        reasons.setdefault("A01", "核对产品能力或机型差异")
        reasons.setdefault("C01", "规划章节与读取路径")
    if choices["visual"]:
        reasons.setdefault("D01", choices["visual"])
    if choices["research"] == "C":
        reasons.setdefault("A02", "跨来源对照")
    if choices["writing"] == "W4":
        reasons.setdefault("C01", "重构信息组织")
    if choices["writing"] == "W1" or not reasons:
        reasons.setdefault("C02", "当前正文")
    if any(term in text for term in ("采纳", "保留项", "review decisions", "accepted findings")):
        reasons.setdefault("E02", "对照已确认的修改边界复验")
    if choices["scope"] in ("site", "product", "family"):
        reasons.setdefault("E02", "验证关联影响")
    if any(v in text for v in ("终审", "联合评审", "独立验收", "final review", "joint review")):
        reasons.setdefault("E02", "独立验收")
    assigned = list(dict.fromkeys(skills[c]["role"] for c in reasons))
    if "A03" in reasons or any(v in text for v in ("试读", "reader test", "模拟读者")):
        assigned.append("A14")
    if (
        choices["scope"] in ("product", "site", "family")
        or "F02" in reasons
        or choices["team"] in ("review", "debate")
        or any(v in text for v in ("终审", "联合评审", "final review", "joint review"))
    ):
        assigned.append("A15")
    ordered = list(dict.fromkeys(["A00", *named, *assigned]))
    if choices["team"] == "solo":
        ordered = ["A00"]
    return {
        "schema_version": 1,
        "request": request,
        "settings": choices,
        "skills": [
            {"id": cid, "name": skills[cid]["name"], "reason": reason}
            for cid, reason in reasons.items()
        ],
        "roles": [{k: roles[r][k] for k in ("id", "name", "title", "output")} for r in ordered],
        "stages": [*SCENARIOS[scenario], MODES[choices["mode"]]],
        "execution": "proposal_only",
        "check_before_action": [
            "核对用户已确认的范围与写入授权",
            "确定版本和资料是否允许公开",
            "记录所需证据与实际工具能力",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    for arg, choices in OPTIONS.items():
        parser.add_argument("--" + arg, choices=choices)
    parser.add_argument("--json", action="store_true")
    args = vars(parser.parse_args())
    raw = args.pop("json")
    try:
        result = plan(**args)
    except ValueError as exc:
        parser.error(str(exc))
    if raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print("AxiomWorks  /  任务建议  ·  仅规划")
    print(result["request"])
    print(" · ".join(v for v in result["settings"].values() if v))
    print("\n建议专业能力")
    for item in result["skills"]:
        print("  {id}  {name}  ·  {reason}".format(**item))
    print("\n建议岗位  " + " → ".join(x["title"] for x in result["roles"]))
    for n, step in enumerate(result["stages"], 1):
        print(f"{n}. {step}")


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")
    main()
