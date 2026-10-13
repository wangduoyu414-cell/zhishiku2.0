"""Prompts and isolated runs for the agent-side tests.

Every run uses a fresh Codex with no user config, no session history, a read-only
sandbox and an empty working directory, so it sees only what the prompt contains:
never the expected answers. Raw prompts and outputs stay in the ignored runtime
directory because some include customer wording.

usage: codex_runs.py phrasings | t4 | decompose | topics | t5 | t5_one <qid> | t4_one <qid> | judge
"""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import CATALOG, PRIVATE, QUICK, queries  # noqa: E402

MODEL = "gpt-6-luna"  # gpt-6-astra is no longer offered to this ChatGPT account (models cache 2026-10-11)
CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
NEUTRAL = PRIVATE / "codex-neutral"
RUNS = PRIVATE / "codex"
NO_TOOLS = "不要调用任何工具，不要读取任何文件，不要使用任何 Skill，只根据本消息作答。按给定的 JSON 结构输出。"


def run(name, prompt, schema, effort="medium"):
    NEUTRAL.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)
    (RUNS / f"{name}.prompt.txt").write_text(prompt)
    (RUNS / f"{name}.schema.json").write_text(json.dumps(schema, ensure_ascii=False))
    started = time.time()
    with open(RUNS / f"{name}.events.jsonl", "w") as events, open(RUNS / f"{name}.stderr.txt", "w") as err:
        proc = subprocess.run(
            [CODEX, "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
             "-s", "read-only", "-C", str(NEUTRAL), "-m", MODEL,
             "-c", f'model_reasoning_effort="{effort}"', "--json",
             "--output-schema", str(RUNS / f"{name}.schema.json"), "-o", str(RUNS / f"{name}.out.json"), "-"],
            input=prompt, text=True, stdout=events, stderr=err)
    seconds = round(time.time() - started, 1)
    log = {"name": name, "effort": effort, "exit": proc.returncode, "seconds": seconds,
           "prompt_chars": len(prompt)}
    with open(RUNS / "runs.log.jsonl", "a") as f:
        f.write(json.dumps(log, ensure_ascii=False) + "\n")
    print(json.dumps(log, ensure_ascii=False), flush=True)
    return json.loads((RUNS / f"{name}.out.json").read_text())


def obj(props, required=None):
    return {"type": "object", "additionalProperties": False,
            "required": required or list(props), "properties": props}


STR_LIST = {"type": "array", "items": {"type": "string"}}


def phrasings():
    digests = json.loads((PRIVATE / "digests.json").read_text())
    schema = obj({"items": {"type": "array", "items": obj({"title": {"type": "string"}, "phrasings": STR_LIST})}})
    head = ("你在帮一位企业 AI 服务顾问整理知识库。下面是若干篇知识文章的摘要卡（标题、类别、开头字段、章节标题）。\n\n"
            "任务：为每篇文章写 8 句“客户在拜访交流中可能会怎么说”。用中小企业老板、经理或员工的口吻，口语化，"
            "可以含糊、零碎，不用专业术语；8 句要覆盖这篇文章能处理的不同情况，例如正在头疼的问题、想要的结果、"
            "顾虑、对 AI 的疑问。每句 8 到 30 个字。不要写文章没有覆盖的业务。title 必须一字不改地使用给出的标题。\n\n"
            + NO_TOOLS + "\n\n【摘要卡】\n")
    for i in range(0, len(digests), 51):
        batch = digests[i:i + 51]
        body = "\n".join(json.dumps(d, ensure_ascii=False) for d in batch)
        run(f"phrasings_{i // 51 + 1}", head + body, schema)


def question_block(ids=None):
    return "\n".join(f"{q['id']}：{q['text']}" for q in queries() if ids is None or q["id"] in ids)


T4_RULE = ("任务：对每条原话，从目录中挑出顾问这时最值得读的文章，帮助他说清“AI 能在哪些工作上起作用、交出什么”，"
           "以及“怎样了解客户、问什么、看什么材料”。挑选规则：\n"
           "1. 宽泛的问题要沿互补的职责和上下游工作展开，覆盖可能涉及的不同具体工作；问题很具体时只挑相关的。\n"
           "2. 区分两类：concrete 是能说明具体工作怎么做、交出什么的文章；method 是帮助判断价值、条件、取舍或怎样了解客户的方法文章。"
           "方法文章不能挤掉具体工作。\n"
           "3. 不设固定篇数上限，相关又互补的都列出，但不要用重复或勉强相关的文章凑数；每条合计最多 40 篇，按相关程度排序。\n"
           "4. 只能使用目录中出现的标题原文，一字不改，不带“｜”后面的内容。\n")


RECALL_RULE = ("任务：对每条原话，挑出顾问这时最值得读的文章，帮助他说清“AI 能在哪些工作上起作用、交出什么”，"
               "以及“怎样了解客户、问什么、看什么材料”。按以下步骤：\n"
               "1. 先判断这句话是宽泛的（涉及一个部门、全公司或一个经营目标）还是具体的（一项明确工作）。\n"
               "2. 宽泛的：先把它涉及的不同具体工作全部列出来，包括相关部门的主要工作、上下游交接、人员与岗位安排、价值与成本核算，"
               "宁可多列也不要漏；具体的：只挑这项工作及直接相关的。\n"
               "3. 区分 concrete（说明具体工作怎么做、交出什么）和 method（判断价值、条件、取舍或怎样了解客户）；方法文章不能挤掉具体工作。\n"
               "4. 每条合计最多 40 篇，按相关程度排序。只能使用标题原文，一字不改，不带“｜”后面的内容。\n")
NAV_RULE = ("可以先用【问题拆解表】把客户的话对应到诉求类别，参考其中的具体工作和方法文章；涉及【主题页】已覆盖的方向时，"
            "用主题页找出全库里相关的文章（主题页按文章列出相关小节）。拆解表和主题页只是线索，最终挑选以这条原话为准。\n")


def nav_block(with_topics=True):
    text = "\n\n【问题拆解表】\n" + (PRIVATE / "nav/问题拆解表.md").read_text()
    if with_topics:
        pages = sorted((PRIVATE / "nav/主题页").glob("*.md"), key=lambda p: (p.stem[0], int(p.stem[1:])))
        text += "\n\n【主题页】\n" + "\n\n".join(p.read_text() for p in pages)
    return text


def t_variant(name, rule, nav=False, topics=False, ids=None):
    schema = obj({"items": {"type": "array", "items": obj({"id": {"type": "string"},
                                                            "concrete": STR_LIST, "method": STR_LIST})}})
    prompt = ("你在帮一位企业 AI 服务顾问查资料。下面给出知识库的全库目录"
              + ("、现场速查、问题拆解表" + ("和主题页" if topics else "") if nav else "")
              + "，然后是客户在拜访中说的原话（每条有编号）。\n\n" + rule + (NAV_RULE if nav else "")
              + NO_TOOLS + "每个编号都要有。\n\n【全库目录】\n" + CATALOG.read_text(encoding="utf-8")
              + ("\n\n【现场速查】\n" + QUICK.read_text(encoding="utf-8") + nav_block(topics) if nav else "")
              + "\n\n【客户原话】\n" + question_block(ids))
    return run(name, prompt, schema)


def t4(ids=None, name="t4_catalog"):
    schema = obj({"items": {"type": "array", "items": obj({"id": {"type": "string"},
                                                            "concrete": STR_LIST, "method": STR_LIST})}})
    prompt = ("你在帮一位企业 AI 服务顾问查资料。下面先给出知识库的全库目录（每行一篇，标题后是定位或开头摘录、常见说法），"
              "然后是客户在拜访中说的原话（每条有编号）。\n\n" + T4_RULE + NO_TOOLS + "每个编号都要有。\n\n【全库目录】\n"
              + CATALOG.read_text(encoding="utf-8") + "\n\n【客户原话】\n" + question_block(ids))
    return run(name, prompt, schema)


def decompose():
    schema = obj({"goals": {"type": "array", "items": obj({
        "goal": {"type": "string"}, "phrasings": STR_LIST, "questions": STR_LIST,
        "concrete": STR_LIST, "method": STR_LIST, "cross_links": STR_LIST})}})
    prompt = ("你在帮一位企业 AI 服务顾问做一张“问题拆解表”，供他在客户现场快速把客户的话翻译成要看的工作方向。"
              "下面是知识库的现场速查和全库目录。\n\n"
              "任务：列出中小企业客户在 AI 咨询拜访中最常提出的 25 到 35 类诉求或抱怨，不限部门，"
              "既包括具体部门的问题，也包括老板层面的目标（如成本、人员、增长、发展方向、管理）和交流中的顾虑。对每一类给出：\n"
              "- goal：一句话概括；\n- phrasings：客户可能的 3 到 5 种说法，口语化；\n"
              "- questions：背后真正要回答的 2 到 4 个业务问题；\n"
              "- concrete：应该展开查看的具体工作文章。按这类诉求涉及的每个部门、上下游交接和人员安排逐项列全，"
              "宽泛的诉求通常在十篇以上；只是字面相关的不要列；\n"
              "- method：需要配合看的判断方法文章；\n- cross_links：容易漏掉的跨部门线索，一句话一条。\n"
              "concrete 和 method 只能使用目录中出现的标题原文，一字不改。\n\n" + NO_TOOLS
              + "\n\n【现场速查】\n" + QUICK.read_text(encoding="utf-8")
              + "\n\n【全库目录】\n" + CATALOG.read_text(encoding="utf-8"))
    out = run("decompose", prompt, schema, effort="high")
    lines = ["# 问题拆解表（测试原型）", "",
             "由全新 Codex 依据现场速查和全库目录生成，未见测试题。每类诉求列出客户说法、背后问题、要看的具体工作和方法文章。", ""]
    for g in out["goals"]:
        lines += [f"## {g['goal']}", "", "说法：" + "；".join(g["phrasings"]), "",
                  "要回答：" + "；".join(g["questions"]), "",
                  "具体工作：" + "、".join(g["concrete"]), "", "方法：" + "、".join(g["method"]), ""]
        if g["cross_links"]:
            lines += ["跨部门：" + "；".join(g["cross_links"]), ""]
    (PRIVATE / "nav").mkdir(exist_ok=True)
    (PRIVATE / "nav/问题拆解表.md").write_text("\n".join(lines))


def topics():
    cands = json.loads((PRIVATE / "topic_candidates.json").read_text())
    codes = list(cands)
    schema = obj({"pages": {"type": "array", "items": obj({
        "code": {"type": "string"},
        "keep": {"type": "array", "items": obj({"id": {"type": "string"}, "use": {"type": "string"}})}})}})
    head = ("你在帮一位企业 AI 服务顾问整理“主题页”。每个主题是一项常见工作方向（来自现场速查）。下面给出每个主题的候选段落"
            "（来自知识库全库检索，含文章名、小节标题和开头摘录）。\n\n任务：对每个主题，从候选中留下真正能帮顾问处理这项工作的段落："
            "能说明 AI 能做什么、交出什么、有什么作用，适用条件和风险，怎么问、看什么材料，不同回答怎么改变判断，以及完整实例或交接要求。"
            "去掉只是字面相关、离题或与已留段落完全重复的。留下的每段写一句用途（不超过 30 字，说清这段能拿来干什么）。"
            "不同文章里讲同一工作不同侧面的段落都要留。只能使用给出的候选 id。\n\n" + NO_TOOLS + "\n\n")
    pages = {}
    for i in range(0, len(codes), 6):
        part = {c: cands[c] for c in codes[i:i + 6]}
        body = "\n\n".join(
            f"【主题 {c}：{v['work']}】\n" + "\n".join(
                f"{x['id']}｜{x['article']}｜{x['heading']}｜{x['excerpt']}" for x in v["candidates"])
            for c, v in part.items())
        out = run(f"topics_{i // 6 + 1}", head + body, schema, effort="high")
        for p in out["pages"]:
            pages[p["code"]] = p["keep"]
    (PRIVATE / "nav/主题页").mkdir(parents=True, exist_ok=True)
    index = {x["id"]: x for v in cands.values() for x in v["candidates"]}
    summary = {}
    for code, keep in pages.items():
        items = [(index[k["id"]], k["use"]) for k in keep if k["id"] in index]
        by_article = {}
        for sec, use in items:
            by_article.setdefault(sec["article"], []).append(f"- {sec['heading']}：{use}")
        lines = [f"# {code} {cands[code]['work']}：全库相关段落", "",
                 "由全新 Codex 从全库检索候选中筛选，未见测试题。每条指回原文小节，正文仍是依据。", ""]
        for art, rows in by_article.items():
            lines += [f"## 《{art}》", *rows, ""]
        (PRIVATE / f"nav/主题页/{code}.md").write_text("\n".join(lines))
        summary[code] = {"kept": len(items), "articles": len(by_article)}
    (PRIVATE / "nav/主题页/summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    print(json.dumps(summary, ensure_ascii=False))


def live_one(qid, with_nav):
    """T6: one customer sentence, files on disk, the model opens what it needs (cold start)."""
    import shutil
    work = PRIVATE / ("workdir-nav" if with_nav else "workdir-catalog")
    if not work.exists():
        work.mkdir(parents=True)
        shutil.copy(CATALOG, work / "全库目录.md")
        shutil.copy(QUICK, work / "现场速查.md")
        if with_nav:
            shutil.copy(PRIVATE / "nav/问题拆解表.md", work / "问题拆解表.md")
            shutil.copytree(PRIVATE / "nav/主题页", work / "主题页",
                            ignore=shutil.ignore_patterns("summary.json"))
    q = next(x for x in queries() if x["id"] == qid)
    files = "全库目录.md、现场速查.md" + ("、问题拆解表.md 和 主题页/ 目录（每个文件一个工作方向）" if with_nav else "")
    prompt = (f"你在客户现场辅助一位企业 AI 服务顾问。客户刚说：“{q['text']}”\n\n"
              f"当前目录里有知识库的导航文件：{files}。请自己读取需要的文件，按以下规则找出顾问这时最值得读的文章。\n\n"
              + RECALL_RULE + (NAV_RULE if with_nav else "")
              + "只读当前目录里的文件，不要修改任何文件，不要联网。最后按给定的 JSON 结构输出，id 填 " + qid + "。")
    schema = obj({"items": {"type": "array", "items": obj({"id": {"type": "string"},
                                                            "concrete": STR_LIST, "method": STR_LIST})}})
    global NEUTRAL
    saved, NEUTRAL = NEUTRAL, work
    try:
        return run(f"t6_{'nav' if with_nav else 'catalog'}_{qid}", prompt, schema)
    finally:
        NEUTRAL = saved


def judge(qids=("Q01", "Q02", "Q03", "Q33")):
    """T8: blind relevance rating of every article any method picked for the real sentences."""
    digests = {d["title"]: d for d in json.loads((PRIVATE / "digests.json").read_text())}
    pool = json.loads((PRIVATE / "judge_pool.json").read_text())
    schema = obj({"ratings": {"type": "array", "items": obj({
        "id": {"type": "string"}, "title": {"type": "string"}, "rating": {"type": "integer"}})}})
    for qid in qids:
        q = next(x for x in queries() if x["id"] == qid)
        cards = []
        for t in sorted(pool[qid]):
            d = digests.get(t, {})
            cards.append(json.dumps({"title": t, "fields": d.get("fields", {}),
                                     "headings": d.get("headings", [])[:14]}, ensure_ascii=False))
        prompt = (f"一位企业 AI 服务顾问在客户现场，客户说：“{q['text']}”。顾问需要尽快弄清两件事：AI 能在哪些具体工作上起作用、"
                  "能交出什么；以及怎样了解客户、问什么、看什么材料。\n\n下面是知识库里的一批候选文章（顺序无意义）。"
                  "请逐篇打分：2 = 必要，缺了会漏掉一个重要方向或关键判断；1 = 有用，值得参考；0 = 无关或只是字面相关。"
                  "宽泛的话可能涉及多个部门和人员安排，具体的话只看直接相关的。每篇都要打分，title 一字不改。\n\n"
                  + NO_TOOLS + "id 填 " + qid + "。\n\n" + "\n".join(cards))
        run(f"judge_{qid}", prompt, schema, effort="high")


LEGACY = PRIVATE.parent / "field-tests-20261007/codex"


def t4_legacy(new_catalog=False):
    """10/7 prompt C (pick at most 12 from the catalog) on today's model, as a control."""
    prompt = (LEGACY / "prompt_C.txt").read_text()
    schema = json.loads((LEGACY / "schema_C.json").read_text())
    name = "t4_legacy_oldcat"
    if new_catalog:
        head, rest = prompt.split("【全库目录】\n", 1)
        _, questions = rest.split("【客户原话】", 1)
        prompt = head + "【全库目录】\n" + CATALOG.read_text(encoding="utf-8") + "\n\n【客户原话】" + questions
        name = "t4_legacy_newcat"
    out = run(name, prompt, schema)
    converted = {"items": [{"id": it["id"], "concrete": it["picks"], "method": []} for it in out["items"]]}
    (RUNS / f"{name}.out.json").write_text(json.dumps(converted, ensure_ascii=False))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "live":
        for qid in ("Q01", "Q02", "Q03", "Q33"):
            live_one(qid, with_nav=False)
            live_one(qid, with_nav=True)
    if cmd == "judge":
        judge()
    if cmd == "topics":
        topics()
    if cmd == "grid":
        suffix = sys.argv[2] if len(sys.argv) > 2 else ""
        t_variant("t4r_catalog" + suffix, RECALL_RULE)
        t_variant("t5v6_nav_topics" + suffix, T4_RULE, nav=True, topics=True)
        t_variant("t5r_nav_topics" + suffix, RECALL_RULE, nav=True, topics=True)
        t_variant("t5r_nav_only" + suffix, RECALL_RULE, nav=True, topics=False)
    if cmd == "legacy":
        t4_legacy(new_catalog=False)
        t4_legacy(new_catalog=True)
    if cmd == "decompose":
        decompose()
    if cmd == "phrasings":
        phrasings()
    elif cmd == "t4":
        t4()
    elif cmd == "t4_one":
        t4({sys.argv[2]}, f"t4_one_{sys.argv[2]}")
