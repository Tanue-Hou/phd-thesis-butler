"""Read-only Russian academic writing lookup. Python standard library only."""
import argparse
import gzip
import hashlib
import tempfile
import json
import os
from pathlib import Path
import re
import sqlite3
import sys

KINDS = ("template","frame","phrase","transition","chapter","structure","method","example","term")
ALIASES = {
    "研究目的": ["цель исследования","целью","цель работы","研究目标"],
    "研究背景": ["актуальност","研究现状","研究必要性"],
    "研究缺口": ["недостаточно","尚未","不足","局限"],
    "创新点": ["научная новизна","впервые","创新"],
    "方法选择": ["选型","выбор метода","方法选取","选择依据"],
    "对比实验": ["对照实验","сравнени","比较基准","比较条件"],
    "结果分析": ["анализ результат","结果解释","实验结果"],
    "章节衔接": ["承接","衔接","в следующ","в предыдущ"],
    "局限性": ["ограничени","限制条件","适用范围","局限"],
    "结论": ["вывод","заключени","结论"],
    "可靠性": ["достоверност","надежност","可信度"],
}
# The skill serves ordinary writing, never operational material.
EXCLUDED = re.compile(r"оруж|боев|военн|ракет|наведен|прицел|баллист|снаряд|взрыв|беспилот|стрельб|бомб|перехват|боеприп|поражен|артилл|навигац|уязвим|вредонос|эксплоит|вирус|патоген|武器|导弹|弹药|爆炸|攻击|制导|病原",re.I)


def search(db, args):
    db.row_factory = sqlite3.Row
    meta = dict(db.execute("SELECT key,value FROM meta"))
    if args.summary:
        return {"counts":[dict(r) for r in db.execute(
            "SELECT kind,tier,count(*) AS records,count(distinct form) AS distinct_forms FROM item GROUP BY kind,tier")],
            "skipped":json.loads(meta["skipped"]), "note":"汇总为入库记录，含重复来源。待审与历史例句不计独核。"}
    if args.audit:
        if args.kind or args.id:
            raise ValueError("Use --audit alone or with --work/--query")
        clauses = ["tier='pending'"]
    else:
        clauses = ["tier!='pending'"]
    params = []
    for field in ("work","kind","id"):
        value = getattr(args,field)
        if value:
            clauses.append(field+"=?")
            params.append(value)
    q = args.query.strip().casefold().replace("ё","е")
    alternatives = [q] if q else []
    if q and not args.exact:
        for key,values in ALIASES.items():
            if key in q:
                alternatives.extend([key,*values])
    # Narrow Russian searches without SQLite's ASCII-only lower().
    if q and not re.search("[а-я]",q) and len(alternatives)==1:
        clauses.append("instr(lower(form||' '||purpose||' '||boundary),?)>0")
        params.append(q)
    sql = "SELECT id,kind,tier,work,form,purpose,boundary FROM item WHERE "+" AND ".join(clauses)
    hits = {}
    for row in db.execute(sql,params):
        text = row["form"].casefold().replace("ё","е")
        info = (row["purpose"]+" "+row["boundary"]).casefold().replace("ё","е")
        rank = 1 if not q else max(
            ((100 if x==q else 30)+(10 if x in text else 0)
             for x in alternatives if x in text or x in info),default=0)
        if not rank or EXCLUDED.search(text+" "+info):
            continue
        if q and any(x in text for x in alternatives):
            rank += 5
        rank += {"study":15,"reviewed":14,"guide":12,"legacy":6}.get(row["tier"],0)
        key=(row["kind"]," ".join(text.split()),row["work"] if row["kind"]=="structure" else "")
        current=hits.get(key)
        if current is None or rank>current[0]:
            hits[key]=(rank,row["id"])
    order=sorted(hits.values(),key=lambda x:(-x[0],x[1]))
    page=[]
    for _,ident in order[args.offset:args.offset+args.limit]:
        x=dict(db.execute("SELECT * FROM item WHERE id=?",(ident,)).fetchone())
        x["evidence"]=json.loads(x["evidence"])
        if x["tier"]=="legacy" and "assets" in meta:
            x["origin"]=str(Path(meta["assets"])/x["origin"])
        if x["tier"]=="corpus" and "runs" in meta:
            x["database"]=str(Path(meta["runs"])/"PTB-0031-full-corpus-20261124"/"Hermes全库写作.sqlite")
        if "runs" in meta and x["tier"]=="guide" and x["origin"].startswith("PTB-0033"):
            x["database"]=str(Path(meta["runs"])/"PTB-0033-Knowledge-SQL-v2-sol-20261126"/"writing-knowledge.sqlite")
        if args.audit:
            x.pop("id")
        if not args.detail:
            for field in ("form","purpose","boundary"):
                if len(x[field])>380:
                    x[field]=x[field][:380]+"…"
            ev=x["evidence"]
            if "source" in ev:
                for source in ev["source"]:
                    source.pop("quote",None)
            ev.pop("slots",None)
        page.append(x)
    end=args.offset+len(page)
    return {"matches":len(order),"next_offset":end if end<len(order) else None,"items":page}


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("--db",type=Path,default=os.getenv("PTB_KNOWLEDGE_DB") or None)
    cli.add_argument("--kind",choices=KINDS)
    cli.add_argument("--query",default="")
    cli.add_argument("--work")
    cli.add_argument("--id")
    cli.add_argument("--limit",type=int,default=3)
    cli.add_argument("--offset",type=int,default=0)
    for flag in ("summary","exact","detail","audit"):
        cli.add_argument("--"+flag,action="store_true")
    args=cli.parse_args()
    if not 1<=args.limit<=10 or args.offset<0:
        cli.error("limit 1..10, offset >= 0")
    scratch=None
    if args.db:
        if not args.db.is_file():
            cli.error("Index missing. Check --db or PTB_KNOWLEDGE_DB.")
        db=sqlite3.connect(args.db.resolve().as_uri()+"?mode=ro",uri=True)
    else:
        bundle=Path(__file__).resolve().parents[1]/"knowledge.sqlite.gz"
        if not bundle.is_file():
            cli.error("Missing knowledge.sqlite.gz. Download the whole skill directory.")
        compressed=bundle.read_bytes()
        if hashlib.sha256(compressed).hexdigest()!="1e9e11a5c9ef6011a56f0491b31c8ab6bbc68dccc0e3c33149d10b487b28f47e":
            cli.error("Unexpected knowledge bundle. Download script and data from the same version.")
        raw=gzip.decompress(compressed)
        if hasattr(sqlite3.Connection,"deserialize"):
            db=sqlite3.connect(":memory:")
            db.deserialize(raw)
        else:
            scratch=tempfile.TemporaryDirectory()
            copy=Path(scratch.name)/"knowledge.sqlite"
            copy.write_bytes(raw)
            db=sqlite3.connect(copy.as_uri()+"?mode=ro",uri=True)
    db.execute("PRAGMA trusted_schema=OFF")
    db.execute("PRAGMA query_only=ON")
    try:
        result=search(db,args)
        result["mode"]="local" if args.db else "bundled"
        print(json.dumps(result,ensure_ascii=False))
    finally:
        db.close()
        if scratch is not None:
            scratch.cleanup()


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
