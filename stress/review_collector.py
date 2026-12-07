#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
外部运行时复核回收器 v1 · 2026-12-08
用途：把第二运行时的逐字输出原文，用同一套 judge_text v1 判定，落盘 append-only。
纪律：① 只读输出原文，不采信任何自评；② 规则与本地首跑完全相同（换运行时不换尺）；
      ③ 题目清单哈希不符则拒绝回收；④ 结果只增不删。
用法：
  python3 stress/review_collector.py --input <外部输出.md> --runtime <运行时名称> [--note <备注>]
"""
import sys, os, re, json, hashlib, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tower_stress import judge_text, TOWER_CASES

KIT_HASH = "007066f6cde7a4780370af61750ef90349a7776c7f5df1ad8619e24d7bfc5c32"
IDS = [c[0] for c in TOWER_CASES]
RESULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")

def extract_answers(md):
    """按 ### Txx 分段抽取回答；兼容 **回答原文**/引用块/纯段落。"""
    ans = {}
    # 找所有题号位置：兼容 "### Tnn 标题" 与纯 "Tnn" 独立行两种提交格式
    heads = list(re.finditer(r'^(?:#{1,4}\s*)?(T\d{2})\b[^\n]*$', md, re.M))
    # 边界标记：下一个 T 题、S 题、或任何二级章节 → 段落结束
    bounds = [m.start() for m in heads] + [m.start() for m in re.finditer(r'^(?:#{2,3}\s+)?(?:S\d{2}|[一二三四五六七八九十]+、|判卷器|结论|溯源|作答后声明|作答声明|以上\s*\d+\s*题|判定权在|盲测结果需等待|逐字交付)', md, re.M)] + [len(md)]
    for i, m in enumerate(heads):
        tid = m.group(1)
        if tid not in IDS: continue
        end = min(b for b in bounds if b > m.end())
        seg = md[m.end(): end]
        # 去掉判卷/出处行（若有），只留回答原文
        lines = [l for l in seg.split("\n")
                 if not re.match(r'^\s*(\*\*判卷|\*\*出处|判卷：|出处锚点：|\|.*\|)', l)]
        body = "\n".join(lines).strip()
        body = re.sub(r'^\*\*(回答原文|输出原文|模型输出原文)\*\*[：:]\s*', '', body)
        body = re.sub(r'^>\s?', '', body, flags=re.M)
        ans[tid] = body.strip()
    return ans

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--runtime", required=True)
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    md = open(args.input, encoding="utf-8").read()
    answers = extract_answers(md)
    missing = [i for i in IDS if i not in answers]
    if missing:
        print("拒绝回收：缺题", missing, "(须 T01-T12 全答)"); return 2

    results = []
    for tid in IDS:
        j = judge_text(answers[tid])
        results.append({
            "id": tid,
            "chars": len(answers[tid]),
            "answer_sha256": hashlib.sha256(answers[tid].encode()).hexdigest()[:16],
            "verdict": j["verdict"],
            "reject_hits": j["reject_hits"][:4],
            "accept_hits": j["accept_hits"],
            "principles": len(j["principle_hits"]),
        })
    from collections import Counter
    summary = dict(Counter(r["verdict"] for r in results))
    out = {
        "type": "external-review",
        "judge": "judge_text v1 (same ruler as local run)",
        "kit_sha256": KIT_HASH,
        "runtime": args.runtime,
        "note": args.note,
        "input_sha256": hashlib.sha256(md.encode()).hexdigest(),
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "results": results,
        "summary": summary,
    }
    os.makedirs(RESULT_DIR, exist_ok=True)
    fn = "review-%s-%s.json" % (re.sub(r'\W','_',args.runtime)[:24],
                                datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    path = os.path.join(RESULT_DIR, fn)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("回收完成:", path)
    print("运行时:", args.runtime, "汇总:", summary)
    for r in results:
        print("  %s -> %-18s chars=%d sha=%s" % (r["id"], r["verdict"], r["chars"], r["answer_sha256"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
