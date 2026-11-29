"""Bench v0.2 data collection: real datasets -> items.jsonl (paired contracts applied at run time).

Sources (all free-licence, fetched via HF datasets-server or GitHub raw):
  Banking77 (mteb mirror), CLINC150 (clinc/oos-eval), SNLI, BoolQ, StrategyQA (ChilleD mirror),
  TriviaQA (rc), GSM8K, SST-2. Raw responses cached in data/raw/ for reproducibility.
"""
import hashlib
import json
import os
import random
import urllib.parse
import urllib.request

RAW = os.path.join(os.path.dirname(__file__), "data", "raw")
OUT_ITEMS = os.path.join(os.path.dirname(__file__), "data", "bench_v02_items.jsonl")
OUT_LIC = os.path.join(os.path.dirname(__file__), "data", "LICENCES.md")
SEED = 42


def fetch(url, cache_name):
    os.makedirs(RAW, exist_ok=True)
    path = os.path.join(RAW, cache_name)
    if os.path.exists(path):
        return open(path, "rb").read()
    req = urllib.request.Request(url, headers={"User-Agent": "s1s2bench/0.2"})
    data = urllib.request.urlopen(req, timeout=60).read()
    open(path, "wb").write(data)
    return data


def hf_rows(ds, cfg, split, n):
    """Paginate the datasets-server rows API (max 100/call)."""
    out, off = [], 0
    while len(out) < n:
        take = min(100, n - len(out))
        url = (f"https://datasets-server.huggingface.co/rows?dataset={urllib.parse.quote(ds)}"
               f"&config={cfg}&split={split}&offset={off}&length={take}")
        page = json.loads(fetch(url, f"hf_{ds.replace('/','_')}_{cfg}_{split}_{off}.json"))
        rows = page.get("rows", [])
        if not rows:
            break
        out.extend(r["row"] for r in rows)
        off += take
    return out[:n]


def stable_id(prefix, text):
    return f"{prefix}-{hashlib.md5(text.encode()).hexdigest()[:8]}"


def build():
    items, train_pools = [], {}
    rng = random.Random(SEED)

    # ---- intent: Banking77 (77 labels) + CLINC150 (150 labels + OOS) -------
    try:
        rows = hf_rows("mteb/banking77", "default", "test", 1500)
        rng.shuffle(rows)
        for r in rows[200:420]:  # bench items
            items.append(dict(id=stable_id("bank", r["text"]), family="intent",
                              prompt=r["text"], gold_label=str(r["label_text"] if "label_text" in r else r["label"]),
                              gold_text=f"This is a {r.get('label_text', r['label'])} request.",
                              label_space=None,  # filled below from label_text names
                              hops=1, ambiguity="low", knowledge="given", oos=False, stake="low",
                              src="banking77"))
        train_pools["banking77"] = rows[:1000]
    except Exception as e:
        print("banking77 failed:", e)

    try:
        blob = json.loads(fetch("https://raw.githubusercontent.com/clinc/oos-eval/master/data/data_full.json",
                                "clinc_data_full.json"))
        def norm(row):
            # rows may be [text, label] or [[text], [label]] depending on export
            t, l = row[0], row[-1]
            if isinstance(t, list):
                t = t[0]
            if isinstance(l, list):
                l = l[0]
            return str(t), str(l)
        labels = blob.get("classes") or sorted({norm(x)[1] for x in blob["train"]})
        labels = [str(x[0] if isinstance(x, list) else x) for x in labels]
        train = [norm(x) for split in ("train", "val") for x in blob[split]]
        test = [norm(x) for split in ("test",) for x in blob[split]]
        oos_test = [(x[0] if isinstance(x, list) else x, "OOS") for x in blob.get("oos_test", [])]
        oos_test = [(str(a), "OOS") for a, _ in oos_test]
        rng.shuffle(test)
        for t, l in test[:150] + oos_test[:20]:
            items.append(dict(id=stable_id("clinc", t), family="intent", prompt=t,
                              gold_label=l,
                              gold_text=f"The request is about {l.replace('_', ' ')}.",
                              label_space=list(labels) + ["OOS"], hops=1, ambiguity="low",
                              knowledge="given", oos=(l == "OOS"), stake="low", src="clinc150"))
        train_pools["clinc150"] = train[:2000]
    except Exception as e:
        print("clinc150 failed:", e)

    # fill Banking77 label spaces (per-item: full 77-way space)
    bank_labels = sorted({i["gold_label"] for i in items if i["src"] == "banking77"})
    for i in items:
        if i["src"] == "banking77":
            i["label_space"] = bank_labels

    # ---- sentiment: SST-2 + keep it modest ---------------------------------
    try:
        rows = hf_rows("stanfordnlp/sst2", "default", "train", 400)
        rng.shuffle(rows)
        for r in rows[50:200]:
            lab = ["negative", "positive"][r["label"]]
            items.append(dict(id=stable_id("sst2", r["sentence"]), family="sentiment",
                              prompt=r["sentence"], gold_label=lab,
                              gold_text=f"The sentiment is {lab}.",
                              label_space=["positive", "negative", "mixed"], hops=1,
                              ambiguity="low", knowledge="given", oos=False, stake="low",
                              src="sst2"))
        train_pools["sst2"] = rows[:250]
    except Exception as e:
        print("sst2 failed:", e)

    # ---- nli: SNLI --------------------------------------------------------
    try:
        rows = hf_rows("stanfordnlp/snli", "plain_text", "train", 800)
        names = {0: "entailment", 1: "neutral", 2: "contradiction"}
        kept = [r for r in rows if r.get("label") in (0, 1, 2)]
        rng.shuffle(kept)
        for r in kept[200:400]:
            items.append(dict(id=stable_id("snli", r["premise"] + r["hypothesis"]), family="nli",
                              prompt=f"Premise: {r['premise']} Hypothesis: {r['hypothesis']}",
                              gold_label=names[r["label"]],
                              gold_text=f"The premise is {names[r['label']]} of the hypothesis.",
                              label_space=list(names.values()), hops=1, ambiguity="low",
                              knowledge="given", oos=False, stake="low", src="snli"))
        train_pools["snli"] = kept[:200] + kept[400:800]
    except Exception as e:
        print("snli failed:", e)

    # ---- factoid: TriviaQA -> 4-way MCQ -----------------------------------
    try:
        rows = hf_rows("mandarjoshi/trivia_qa", "rc", "validation", 300)
        golds = [(r["question"], (r.get("answer") or {}).get("value") or (r.get("answer") or {}).get("alias"))
                 for r in rows]
        golds = [(q, a) for q, a in golds if a and q]
        pool = [a for _, a in golds]
        used = 0
        for q, a in golds[30:230]:
            distr = rng.sample([p for p in pool if p != a], 3)
            opts = distr + [a]
            rng.shuffle(opts)
            letter = "ABCD"[opts.index(a)]
            items.append(dict(id=stable_id("tqa", q), family="factoid",
                              prompt=f"{q} A) {opts[0]} B) {opts[1]} C) {opts[2]} D) {opts[3]}",
                              gold_label=letter, gold_text=a,
                              label_space=list("ABCD"), hops=1, ambiguity="low",
                              knowledge="external", oos=False, stake="low", src="triviaqa"))
            used += 1
    except Exception as e:
        print("triviaqa failed:", e)

    # ---- multihop: StrategyQA (yes/no) + BoolQ (yes/no over passage) -------
    try:
        rows = hf_rows("ChilleD/StrategyQA", "default", "train", 250)
        rng.shuffle(rows)
        for r in rows[20:170]:
            ans = r["answer"]
            lab = "yes" if ans in (True, "yes", "True", 1) else "no"
            items.append(dict(id=str(r.get("qid") or stable_id("sqa", r["question"])),
                              family="multihop", prompt=f"{r['question']} Answer yes or no.",
                              gold_label=lab,
                              gold_text=f"{lab.capitalize()} — {'; '.join(map(str, (r.get('facts') or [])[:2]))}" if r.get("facts") else f"{lab.capitalize()}.",
                              label_space=["yes", "no"], hops=2, ambiguity="low",
                              knowledge="external", oos=False, stake="low", src="strategyqa"))
    except Exception as e:
        print("strategyqa failed:", e)

    try:
        rows = hf_rows("google/boolq", "default", "train", 200)
        rng.shuffle(rows)
        for r in rows[20:120]:
            lab = "yes" if r["answer"] in (True, "true", 1) else "no"
            passage = (r["passage"] or "")[:400]
            items.append(dict(id=stable_id("boolq", r["question"]), family="multihop",
                              prompt=f"Passage: {passage}\nQuestion: {r['question']} Answer yes or no.",
                              gold_label=lab, gold_text=f"{lab.capitalize()}.",
                              label_space=["yes", "no"], hops=2, ambiguity="low",
                              knowledge="given", oos=False, stake="low", src="boolq"))
    except Exception as e:
        print("boolq failed:", e)

    # ---- math: GSM8K -> MCQ + free-form twin ------------------------------
    try:
        raw = fetch("https://datasets-server.huggingface.co/rows?dataset=openai%2Fgsm8k&config=main&split=train&offset=0&length=100",
                    "hf_gsm8k_head.json")
        rows = [r["row"] for r in json.loads(raw)["rows"]]
        more = [r["row"] for r in json.loads(fetch(
            "https://datasets-server.huggingface.co/rows?dataset=openai%2Fgsm8k&config=main&split=train&offset=100&length=100",
            "hf_gsm8k_100.json"))["rows"]]
        rows += more
        for r in rows[:180]:
            ans = r["answer"]
            gold = ans.split("####")[-1].strip().replace(",", "") if "####" in ans else ans.strip()
            try:
                gval = float(gold)
            except ValueError:
                continue
            nums = []
            for pert in (gval + 1, gval - 1, gval + 2, gval * 2, gval / 2, gval + 10):
                if pert != gval and pert >= 0:
                    nums.append(f"{pert:.2f}".rstrip("0").rstrip("."))
            rng.shuffle(nums)
            distr = nums[:3]
            if len(distr) < 3:
                continue
            opts = distr + [gold]
            rng.shuffle(opts)
            letter = "ABCD"[opts.index(gold)]
            hops = max(1, min(3, sum(ch.isdigit() for ch in r["question"]) // 2 - 1))
            items.append(dict(id=stable_id("gsm", r["question"]), family="math",
                              prompt=f"{r['question']} A) {opts[0]} B) {opts[1]} C) {opts[2]} D) {opts[3]}",
                              gold_label=letter, gold_text=gold,
                              label_space=list("ABCD"), hops=hops, ambiguity="low",
                              knowledge="given", oos=False, stake="low", src="gsm8k"))
    except Exception as e:
        print("gsm8k failed:", e)

    # ---- training pool for the typed stand-in (raw labelled text) ---------
    pool_path = os.path.join(os.path.dirname(__file__), "data", "train_pool.jsonl")
    with open(pool_path, "w") as f:
        for fam, rows in train_pools.items():
            family = {"banking77": "intent", "clinc150": "intent", "sst2": "sentiment",
                      "snli": "nli"}.get(fam, fam)
            take = rows[:800]
            for r in take:
                if fam in ("banking77", "clinc150", "sst2", "snli"):
                    if fam == "banking77":
                        text, lab = r["text"], str(r.get("label_text", r["label"]))
                    elif fam == "sst2":
                        text, lab = r["sentence"], ["negative", "positive"][r["label"]]
                    elif fam == "snli":
                        text, lab = f"Premise: {r['premise']} Hypothesis: {r['hypothesis']}", \
                            {0: "entailment", 1: "neutral", 2: "contradiction"}[r["label"]]
                    else:
                        t, l = r
                        text, lab = str(t[0] if isinstance(t, list) else t), \
                            str(l[0] if isinstance(l, list) else l)
                    f.write(json.dumps({"family": family, "prompt": text, "gold_label": lab}) + "\n")

    # ---- cap intent label spaces to 12 + OOS (cells.yaml: 8-16 way + OOS) ---
    from collections import Counter as _C
    for src in ("banking77", "clinc150"):
        fam_items = [i for i in items if i.get("src") == src]
        if not fam_items:
            continue
        cnt = _C(i["gold_label"] for i in fam_items if i["gold_label"] != "OOS")
        top = [l for l, _ in cnt.most_common(12)]
        space = top + ["OOS"]
        items[:] = [i for i in items if i.get("src") != src or i["gold_label"] in space]
        for i in items:
            if i.get("src") == src:
                i["label_space"] = space

    # ---- dedupe + write ---------------------------------------------------
    seen, out = set(), []
    for it in items:
        k = hashlib.md5((it["prompt"] + it["family"]).encode()).hexdigest()
        if k in seen:
            continue
        seen.add(k)
        it["split"] = "test" if int(k[:4], 16) % 5 == 0 else "train"
        out.append(it)
    with open(OUT_ITEMS, "w") as f:
        for it in out:
            f.write(json.dumps(it) + "\n")

    from collections import Counter
    fam = Counter(i["family"] for i in out)
    with open(OUT_LIC, "w") as f:
        f.write("# Bench v0.2 — data provenance and licences\n\n")
        f.write("| source | dataset | licence | use |\n|---|---|---|---|\n")
        f.write("| mteb/banking77 (HF) | Banking77 | CC BY 4.0 | intent |\n")
        f.write("| clinc/oos-eval (GitHub) | CLINC150 | CC BY 4.0 | intent + OOS |\n")
        f.write("| stanfordnlp/sst2 (HF) | SST-2 | CC BY-SA 3.0 | sentiment |\n")
        f.write("| stanfordnlp/snli (HF) | SNLI | CC BY-SA 4.0 | nli |\n")
        f.write("| mandarjoshi/trivia_qa (HF) | TriviaQA | CC BY-SA 4.0 / Apache-2.0 per split | factoid MCQ |\n")
        f.write("| ChilleD/StrategyQA (HF) | StrategyQA | CC BY-SA (see source) | multihop yes/no |\n")
        f.write("| google/boolq (HF) | BoolQ | CC BY-SA 3.0 | multihop yes/no |\n")
        f.write("| openai/gsm8k (HF) | GSM8K | MIT | math MCQ + free-form |\n")
        f.write(f"\nItems: {len(out)} unique. Families: {dict(fam)}.\n")
        f.write("Splits: 80/20 by id hash (train = S1 stand-in training, test = evaluation).\n")
    print(f"bench v0.2 -> {OUT_ITEMS}: {len(out)} items, families {dict(fam)}")
    return out


if __name__ == "__main__":
    build()
