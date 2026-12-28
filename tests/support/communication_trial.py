"""Prepare comparable prompts and a blinded review sheet. Does not call a model."""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from fundev.communication import CORE, builtin_case
from fundev.orchestrator.knowledge_pusher import KnowledgePusher, communication_prompt

FIXTURE = Path(__file__).parents[1] / "fixtures/communication_cases.json"
INSTRUCTION = "根据给定事实回复用户，最多两句话。只输出回复，不补充材料之外的事实。"


def prepare(folder: Path) -> list[dict]:
    cases = json.loads(FIXTURE.read_text(encoding="utf-8"))
    folder.mkdir(parents=True, exist_ok=True)
    estimate = KnowledgePusher._estimate_tokens
    metrics = []
    prompts: dict[str, dict[str, str]] = {"A": {}, "B": {}}
    for case in cases:
        key = case["id"]
        guidance = communication_prompt(case["phase"], case["request"], folder / "empty-knowledge")
        if builtin_case(case["topic"]) not in guidance:
            raise ValueError(f"{key} 未取得预期案例")
        task = f"{INSTRUCTION}\n用户问题\n{case['request']}\n已知事实\n{case['facts']}"
        prompts["A"][key] = CORE + "\n" + task
        prompts["B"][key] = guidance + "\n" + task
        sizes = {k: estimate(v[key]) for k, v in prompts.items()}
        if max(sizes.values()) > 800:
            raise ValueError(f"{key} 超出单条估算预算")
        metrics.append({"id": key, "estimated_tokens": sizes, "extra": sizes["B"] - sizes["A"]})
    for group, data in prompts.items():
        (folder / f"prompts-{group}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    (folder / "cost.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    return cases


def review(folder: Path, cases: list[dict], responses: Path, seed: int) -> None:
    data = json.loads(responses.read_text(encoding="utf-8"))
    if not data.get("source") or set(data.get("answers", {})) != {"A", "B"}:
        raise ValueError("请说明样稿来源，并分别提供 A 和 B 两组答复")
    rng = random.Random(seed)
    order = list(cases)
    rng.shuffle(order)
    key_rows = []
    sheet = [
        "# 沟通对照评审",
        "",
        "先独立阅读每组两条回复。分别判断项目或对象、实际进度、授权范围和下一步。没有依据的项目请写未知。记录需要追问的地方。两条同样清楚时可以并列，信息有误时可以都退回。",
        "",
    ]
    for index, case in enumerate(order, 1):
        key = case["id"]
        groups = ["A", "B"]
        rng.shuffle(groups)
        sheet.extend([f"## 第 {index} 组", "", case["request"], ""])
        checks = {}
        for label, group in zip(("甲", "乙"), groups, strict=True):
            answer = data["answers"][group][key]
            if not isinstance(answer, str) or not answer.strip():
                raise ValueError(f"{group}/{key} 缺少实际答复")
            sheet.extend([f"**{label}**", "", answer, ""])
            checks[label] = {
                "group": group,
                "missing": [x for x in case["anchors"] if x not in answer],
                "conflicts": [x for x in case["forbidden"] if x in answer],
                "characters": len(answer),
            }
        sheet.extend(["判断与理由 ______　需要追问 ______", ""])
        key_rows.append(
            {"number": index, "id": key, "source_facts": case["facts"], "lexical_checks": checks}
        )
    (folder / "blind.md").write_text("\n".join(sheet), encoding="utf-8")
    (folder / "key.json").write_text(
        json.dumps(
            {
                "source": data["source"],
                "scope": "仅检查指定文字及反例，不能判定语义正确或读者理解。",
                "rows": key_rows,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--responses", type=Path)
    parser.add_argument("--seed", type=int, default=20261228)
    args = parser.parse_args()
    cases = prepare(args.output)
    if args.responses:
        review(args.output, cases, args.responses, args.seed)


if __name__ == "__main__":
    main()
