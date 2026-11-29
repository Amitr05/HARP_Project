"""TrainedS1 — a genuinely trained typed-decision stand-in (not mock randomness).

Multinomial Naive Bayes over word tokens + character 3-5 grams. Trained on real labels
from bench train splits + downloaded training pools; answers ONLY typed contracts.
Confidence = temperature-scaled margin, with the temperature fitted PER FAMILY on a
held-out calibration slice (so the confidence gate sees honest numbers — a typed model
that is weak on a family must emit low confidence there). Swap for a fine-tuned
ModernBERT/SetFit encoder later — the adapter interface is identical.
"""
import math
import re
from collections import defaultdict

from bench import Contract, Item
from adapters import BaseAdapter, MechanismOutput, InadmissibleContract

TOKEN = re.compile(r"[a-z0-9']+")
_T_GRID = (0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0, 64.0)


def _features(text: str):
    toks = TOKEN.findall(text.lower())
    words = toks
    chars = []
    t = " " + text.lower() + " "
    for n in (3, 4, 5):
        chars.extend(t[i:i + n] for i in range(len(t) - n + 1))
    return words + chars


def _softmax_conf(scores, T):
    """P(top class) under temperature-scaled softmax. Range (1/K .. 1) — unlike a
    margin sigmoid it can express 'unconfident' honestly."""
    if len(scores) < 2:
        return 0.9
    T = max(1e-6, T)
    vals = list(scores.values()) if isinstance(scores, dict) else list(scores)
    mx = max(vals)
    exps = [math.exp((v - mx) / T) for v in vals]
    ssum = sum(exps)
    return round(max(exps) / ssum, 3)


def _fit_temperature(score_vecs, top_correct):
    """Pick T minimizing |mean softmax conf - accuracy| on the calibration slice."""
    if not score_vecs:
        return 1.0
    acc = sum(top_correct) / len(top_correct)
    best, best_err = 1.0, float("inf")
    for T in _T_GRID:
        mean_c = sum(_softmax_conf(v, T) for v in score_vecs) / len(score_vecs)
        err = abs(mean_c - acc)
        if err < best_err:
            best, best_err = T, err
    return best


class TrainedS1(BaseAdapter):
    name = "TrainedS1"

    def __init__(self, alpha: float = 0.5, price_per_call: float = 0.0004,
                 latency_ms: float = 250.0):
        self.alpha = alpha
        self.price = price_per_call
        self.latency = latency_ms
        self.logprior = defaultdict(float)
        self.loglik = defaultdict(lambda: defaultdict(float))
        self.vocab = set()
        self.classes = []
        self.T = defaultdict(lambda: 1.0)  # per-family temperature

    def fit(self, items, label_key=lambda it: it.gold_label,
            prompt_key=lambda it: it.prompt, family_key=lambda it: getattr(it, "family", "all")):
        import hashlib as _h
        items = list(items)
        tr = [it for it in items
              if int(_h.md5(prompt_key(it).encode()).hexdigest()[:4], 16) % 5 != 0]
        cal = [it for it in items if it not in tr] or items
        counts = defaultdict(lambda: defaultdict(float))
        class_n = defaultdict(float)
        for it in tr:
            lab = label_key(it)
            for f in _features(prompt_key(it)):
                counts[lab][f] += 1
                self.vocab.add(f)
            class_n[lab] += 1
        self.classes = sorted(class_n)
        total = sum(class_n.values()) or 1
        V = len(self.vocab) or 1
        for c in self.classes:
            self.logprior[c] = math.log(class_n[c] / total)
            denom = sum(counts[c].values()) + self.alpha * V
            for f, n in counts[c].items():
                self.loglik[c][f] = math.log((n + self.alpha) / denom)
        self._default = {c: math.log(self.alpha / (sum(counts[c].values()) + self.alpha * V))
                         for c in self.classes}
        # per-family temperature on the held-out calibration slice
        fam_s, fam_c = defaultdict(list), defaultdict(list)
        for it in cal:
            scores = self._scores(prompt_key(it))
            top = max(scores, key=scores.get)
            fam_s[family_key(it)].append(list(scores.values()))
            fam_c[family_key(it)].append(1.0 if top == label_key(it) else 0.0)
        for fam in fam_s:
            self.T[fam] = _fit_temperature(fam_s[fam], fam_c[fam])
        return self

    def _scores(self, text):
        feats = _features(text)
        return {c: self.logprior[c] + sum(self.loglik[c].get(f, self._default[c]) for f in feats)
                for c in self.classes}

    def _conf(self, scores, family="all"):
        return _softmax_conf(scores, self.T[family])

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not contract.is_typed():
            raise InadmissibleContract(f"TrainedS1 cannot express '{contract.output_type}'")
        scores = self._scores(item.prompt)
        top = max(scores, key=scores.get)
        # label-space admissibility: top must be in the contract's labels
        ls = list(contract.label_space or [])
        if ls and top not in ls:
            top = max(ls, key=lambda c: scores.get(c, -1e9))
        if contract.output_type == "label_rationale":
            raise InadmissibleContract("TrainedS1 is single-output; use HybridH3 for label_rationale")
        conf = self._conf(scores, getattr(item, "family", "all"))
        return MechanismOutput(answer=top, confidence=conf, cost_usd=self.price,
                               latency_ms=self.latency,
                               meta={"kind": "S1", "trained": True})


class TrainedMCQ(BaseAdapter):
    """Binary (stem, option) matcher for lettered multiple-choice contracts.

    Letter position cannot be learned (options are shuffled per item), so this is
    trained as binary classification over concatenated (stem + option text).
    """
    name = "TrainedS1"

    def __init__(self, alpha: float = 0.5, price_per_call: float = 0.0004,
                 latency_ms: float = 250.0):
        self.alpha = alpha
        self.price = price_per_call
        self.latency = latency_ms
        self.logprior = defaultdict(float)
        self.loglik = defaultdict(lambda: defaultdict(float))
        self.vocab = set()
        self.T = defaultdict(lambda: 1.0)

    def fit(self, items):
        import hashlib as _h
        pos, neg = defaultdict(float), defaultdict(float)
        n_pos = n_neg = 0
        fam_s, fam_c = defaultdict(list), defaultdict(list)
        cal, tr = [], []
        for it in items:
            (cal if int(_h.md5(it.prompt.encode()).hexdigest()[:4], 16) % 5 == 0 else tr).append(it)
        cal = cal or items
        for it in tr:
            text = it.prompt
            # gold letter known via gold_label; option texts are parsed from the prompt.
            for opt_text, is_gold in _mcq_pairs(it):
                tgt = pos if is_gold else neg
                for f in _features(opt_text):
                    tgt[f] += 1
                    self.vocab.add(f)
                if is_gold:
                    n_pos += 1
                else:
                    n_neg += 1
        V = len(self.vocab) or 1
        for name, tab, n in (("pos", pos, n_pos), ("neg", neg, n_neg)):
            denom = sum(tab.values()) + self.alpha * V
            self.logprior[name] = math.log(max(1, n) / max(1, n_pos + n_neg))
            for f, c in tab.items():
                self.loglik[name][f] = math.log((c + self.alpha) / denom)
        self._default = {
            "pos": math.log(self.alpha / (sum(pos.values()) + self.alpha * V)),
            "neg": math.log(self.alpha / (sum(neg.values()) + self.alpha * V)),
        }
        # temperature on held-out MCQ items (softmax over option scores)
        for it in cal:
            try:
                opts = _parse_options(it.prompt)
                gold = str(it.gold_label).strip().upper()
                scores = [self._score_pair(it.prompt, txt) for _, txt in opts]
                if scores:
                    best_i = max(range(len(scores)), key=lambda i: scores[i])
                    fam_s[getattr(it, "family", "all")].append(scores)
                    fam_c[getattr(it, "family", "all")].append(
                        1.0 if opts[best_i][0] == gold else 0.0)
            except Exception:
                pass
        for fam in fam_s:
            self.T[fam] = _fit_temperature(fam_s[fam], fam_c[fam])
        return self

    def _score_pair(self, stem, opt_text):
        text = stem + " || " + opt_text
        s = self.logprior["pos"]
        for f in _features(text):
            s += self.loglik["pos"].get(f, self._default["pos"])
            s -= self.loglik["neg"].get(f, self._default["neg"])
        return s

    def predict(self, item: Item, contract: Contract) -> MechanismOutput:
        if not contract.is_typed():
            raise InadmissibleContract(f"TrainedMCQ cannot express '{contract.output_type}'")
        if contract.output_type == "label_rationale":
            raise InadmissibleContract("TrainedMCQ is single-output; use HybridH3")
        opts = _parse_options(item.prompt)
        if len(opts) < 2:
            raise InadmissibleContract("MCQ options not parseable")
        scored = [(self._score_pair(item.prompt, txt), letter) for letter, txt in opts]
        scored.sort(reverse=True)
        best_s, best_l = scored[0]
        conf = _softmax_conf([s for s, _ in scored], self.T[getattr(item, "family", "all")])
        return MechanismOutput(answer=best_l, confidence=conf, cost_usd=self.price,
                               latency_ms=self.latency,
                               meta={"kind": "S1", "trained": True, "matcher": "binary"})


# ---- MCQ parsing helpers (also used for training pairs) ----------------------
_MCQ_MARK = re.compile(r"(?:^|\s)([A-Ea-e1-5])\s*[\).:\-]\s+")


def _parse_options(prompt: str):
    """Extract (letter, text) options — supports both 'A. ...' per-line and inline
    'A) ... B) ... C) ...' formats."""
    ms = list(_MCQ_MARK.finditer(prompt))
    opts = []
    for j, m in enumerate(ms):
        start = m.end()
        end = ms[j + 1].start() if j + 1 < len(ms) else len(prompt)
        txt = prompt[start:end].strip()
        if txt:
            opts.append((m.group(1).upper(), txt))
    return opts


def _mcq_pairs(it):
    """Yield (option_text, is_gold) training pairs for an MCQ item."""
    gold = str(it.gold_label).strip().upper()
    out = []
    for letter, txt in _parse_options(it.prompt):
        out.append((it.prompt + " || " + txt, letter == gold))
    return out
