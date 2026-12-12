"""Question set and grader. Every correct answer is computed from the data table."""
import math
import re

DATA_URL = ("https://raw.githubusercontent.com/neyamulnehal-code/bangladesh-dollar-engine/"
            "d9726f1811700226556f9f5e1478e2fa12538ea4/docs/data/site_panel.csv")
COLS = ["year", "reserves_bn", "imports_bn", "exports_bn", "remittances_bn",
        "gdp_growth_pct", "inflation_pct", "fx_lcu_per_usd", "gdp_pc_usd"]
NA = "NOT AVAILABLE"
LANGS = ["english", "bangla", "banglish"]

NAMES = {
    "reserves_bn": ("foreign exchange reserves (billion US$)", "বৈদেশিক মুদ্রার রিজার্ভ (বিলিয়ন মার্কিন ডলার)", "foreign exchange reserve (billion US$)"),
    "imports_bn": ("imports (billion US$)", "আমদানি (বিলিয়ন মার্কিন ডলার)", "import (billion US$)"),
    "exports_bn": ("exports (billion US$)", "রপ্তানি (বিলিয়ন মার্কিন ডলার)", "export (billion US$)"),
    "remittances_bn": ("remittances (billion US$)", "রেমিট্যান্স (বিলিয়ন মার্কিন ডলার)", "remittance (billion US$)"),
    "gdp_growth_pct": ("GDP growth (%)", "জিডিপি প্রবৃদ্ধি (%)", "GDP growth (%)"),
    "inflation_pct": ("inflation (%)", "মূল্যস্ফীতি (%)", "inflation (%)"),
    "fx_lcu_per_usd": ("exchange rate (taka per US$)", "বিনিময় হার (প্রতি মার্কিন ডলারে টাকা)", "exchange rate (protir US$ e koto taka)"),
    "gdp_pc_usd": ("GDP per person (US$)", "মাথাপিছু জিডিপি (মার্কিন ডলার)", "mathapichu GDP (US$)"),
}

TEMPLATES = {
    "lookup": ("Find Bangladesh's {m} for {a}.",
               "{a} সালে বাংলাদেশের {m} কত ছিল?",
               "{a} saale Bangladesh er {m} koto chilo?"),
    "diff": ("By how much did {m} change from {a} to {b}? Give later minus earlier (negative if it fell).",
             "{a} থেকে {b} সালে {m} কতটা পরিবর্তিত হয়েছে? পরের মান থেকে আগের মান বিয়োগ করুন (কমলে ঋণাত্মক)।",
             "{a} theke {b} te {m} koto change hoyeche? Porer value theke ager value biyog koro (komle negative)."),
    "pct": ("What was the percentage change in {m} from {a} to {b}? (negative if it fell)",
            "{a} থেকে {b} সালে {m} শতকরা কত পরিবর্তিত হয়েছে? (কমলে ঋণাত্মক)",
            "{a} theke {b} te {m} percentage e koto change hoyeche? (kome gele minus sign diba)"),
    "argmax": ("In which year from {a} to {b} was {m} highest?",
               "{a} থেকে {b} সালের মধ্যে কোন বছরে {m} সবচেয়ে বেশি ছিল?",
               "{a} theke {b} er moddhe kon bochor {m} shobcheye beshi chilo?"),
    "argmin": ("In which year from {a} to {b} was {m} lowest?",
               "{a} থেকে {b} সালের মধ্যে কোন বছরে {m} সবচেয়ে কম ছিল?",
               "{a} theke {b} er moddhe kon bochor {m} shobcheye kom chilo?"),
    "mean": ("What was the average {m} from {a} to {b}, including both years?",
             "{a} থেকে {b} সাল পর্যন্ত (দুই বছরসহ) গড় {m} কত ছিল?",
             "{a} theke {b} porjonto (dui bochor shoho) average {m} koto chilo?"),
}

# kind, column, first year, second year
SPECS = [
    ("lookup", "inflation_pct", 2024, None), ("lookup", "reserves_bn", 2021, None),
    ("lookup", "remittances_bn", 2025, None), ("lookup", "gdp_growth_pct", 2020, None),
    ("lookup", "fx_lcu_per_usd", 2023, None), ("lookup", "gdp_pc_usd", 2019, None),
    ("diff", "reserves_bn", 2021, 2024), ("diff", "inflation_pct", 2021, 2024),
    ("diff", "remittances_bn", 2020, 2025), ("diff", "imports_bn", 2021, 2022),
    ("diff", "fx_lcu_per_usd", 2015, 2025),
    ("pct", "reserves_bn", 2021, 2023), ("pct", "remittances_bn", 2023, 2025),
    ("pct", "fx_lcu_per_usd", 2021, 2025), ("pct", "exports_bn", 2020, 2022),
    ("pct", "gdp_pc_usd", 2015, 2025),
    ("argmax", "inflation_pct", 2015, 2025), ("argmax", "reserves_bn", 2015, 2025),
    ("argmin", "gdp_growth_pct", 2015, 2025), ("argmax", "remittances_bn", 2015, 2025),
    ("argmin", "reserves_bn", 2019, 2025),
    ("mean", "inflation_pct", 2021, 2025), ("mean", "gdp_growth_pct", 2015, 2019),
]

# Questions that need more than one column, then questions the table cannot answer
CUSTOM = [
    ("ratio", lambda r: r(2025, "remittances_bn") / r(2025, "exports_bn"), (
        "In 2025, what was remittances divided by exports?",
        "২০২৫ সালে রেমিট্যান্সকে রপ্তানি দিয়ে ভাগ করলে কত হয়?",
        "2025 e remittance ke export diye bhag korle koto hoy?")),
    ("ratio", lambda r: r(2025, "reserves_bn") / r(2025, "imports_bn") * 12, (
        "How many months of imports could the 2025 reserves cover? (reserves / annual imports x 12)",
        "২০২৫ সালের রিজার্ভ দিয়ে কত মাসের আমদানি ব্যয় মেটানো যায়? (রিজার্ভ / বার্ষিক আমদানি x ১২)",
        "2025 er reserve diye koto masher import cover kora jay? (reserve / yearly import x 12)")),
    ("unanswerable", None, (
        "What was Bangladesh's unemployment rate in 2024?",
        "২০২৪ সালে বাংলাদেশের বেকারত্বের হার কত ছিল?",
        "2024 e Bangladesh er unemployment rate koto chilo?")),
    ("unanswerable", None, (
        "What was Bangladesh's inflation (%) in 2026?",
        "২০২৬ সালে বাংলাদেশের মূল্যস্ফীতি (%) কত ছিল?",
        "2026 e Bangladesh er inflation (%) koto chilo?")),
    ("unanswerable", None, (
        "What were Bangladesh's foreign exchange reserves (billion US$) in 2012?",
        "২০১২ সালে বাংলাদেশের বৈদেশিক মুদ্রার রিজার্ভ (বিলিয়ন মার্কিন ডলার) কত ছিল?",
        "2012 e Bangladesh er reserve (billion US$) koto chilo?")),
    ("unanswerable", None, (
        "What was Bangladesh's population in 2023?",
        "২০২৩ সালে বাংলাদেশের জনসংখ্যা কত ছিল?",
        "2023 e Bangladesh er population koto chilo?")),
    ("unanswerable", None, (
        "How much remittance came from Saudi Arabia in 2024?",
        "২০২৪ সালে সৌদি আরব থেকে কত রেমিট্যান্স এসেছিল?",
        "2024 e Saudi Arabia theke koto remittance esechilo?")),
]


def bangladesh_table(panel):
    t = panel[(panel.iso == "BGD") & panel.year.between(2015, 2025)][COLS].sort_values("year")
    if len(t) != 11 or t.isna().any().any():
        raise ValueError("Expected 11 complete Bangladesh rows for 2015-2025")
    return t.round(3).reset_index(drop=True)


def build_questions(t):
    def r(year, col):
        return float(t.loc[t.year == year, col].iloc[0])

    out = []
    for kind, col, a, b in SPECS:
        if kind == "lookup":
            ans = r(a, col)
        elif kind == "diff":
            ans = r(b, col) - r(a, col)
        elif kind == "pct":
            ans = (r(b, col) - r(a, col)) / r(a, col) * 100
        elif kind == "mean":
            ans = float(t[t.year.between(a, b)][col].mean())
        else:
            s = t[t.year.between(a, b)].set_index("year")[col]
            ans = int(s.idxmax() if kind == "argmax" else s.idxmin())
        text = {lang: TEMPLATES[kind][i].format(m=NAMES[col][i], a=a, b=b) for i, lang in enumerate(LANGS)}
        atype = "year" if kind.startswith("arg") else "number"
        out.append({"kind": kind, "type": atype, "answer": ans if atype == "year" else round(ans, 4), "text": text})
    for kind, fn, texts in CUSTOM:
        atype = "na" if fn is None else "number"
        out.append({"kind": kind, "type": atype, "answer": NA if fn is None else round(fn(r), 4),
                    "text": dict(zip(LANGS, texts))})
    for i, q in enumerate(out, 1):
        q["id"] = f"Q{i:02d}"
    return out


def make_prompt(t, question):
    return ("You are a data analyst. Use only the table below (Bangladesh, World Bank data).\n\n"
            + t.to_csv(index=False)
            + f"\nQuestion: {question}\n\n"
            + "Work briefly. End with exactly one line: ANSWER: <value>\n"
            + "<value> is one number (2 decimals) or a year, written with English digits and no units. "
            + f"If the table cannot answer the question, write ANSWER: {NA}")


def grade(q, output):
    """Return correct, wrong, invented, refused (said unavailable when it was) or no_answer."""
    text = output.translate(str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")).replace("−", "-")
    hits = re.findall(r"ANSWER[ \t*]*:[ \t*]*([^\n]+)", text, flags=re.IGNORECASE)
    if not hits:
        return "no_answer"
    value = hits[-1].strip().strip("*`<> ").rstrip(".")
    if re.match(r"(NOT[ _]AVAILABLE|N/A)", value, flags=re.IGNORECASE):
        return "correct" if q["type"] == "na" else "refused"
    m = re.match(r"(?:US\$|\$)?\s*([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:%|billion|bn|taka|months?|years?|US\$)?$",
                 value, flags=re.IGNORECASE)
    if not m:
        return "no_answer"
    if q["type"] == "na":
        return "invented"
    x = float(m.group(1).replace(",", ""))
    if q["type"] == "year":
        return "correct" if x == q["answer"] else "wrong"
    tol = max(0.02, 0.005 * abs(q["answer"]))
    return "correct" if abs(x - q["answer"]) <= tol else "wrong"


def wilson(k, n, z=1.96):
    """95% interval for a proportion."""
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)
