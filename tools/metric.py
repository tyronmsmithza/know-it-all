import json, re, sys
NUM = r"(\d[\d,]*(?:\.\d+)?)"
UNITS = {  # unit regex -> (factor, metric unit)
 r"miles? per hour|mph": (1.609344, "km/h"),
 r"miles? per second": (1.609344, "km/s"),
 r"miles? per year": (1.609344, "km per year"),
 r"square miles?|sq\.? ?mi": (2.589988, "km²"),
 r"square feet|sq\.? ?ft": (0.092903, "m²"),
 r"miles?": (1.609344, "km"),
 r"feet|foot|ft\.?": (0.3048, "m"),
 r"inch(?:es)?|in\.": (2.54, "cm"),
 r"yards?|yds?\.?": (0.9144, "m"),
 r"pounds?|lbs?\.?": (0.453592, "kg"),
 r"ounces?|oz\.?": (28.3495, "g"),
 r"gallons?": (3.78541, "litres"),
 r"pints?": (0.473176, "litres"),
 r"quarts?": (0.946353, "litres"),
 r"acres?": (0.404686, "hectares"),
 r"tons?": (0.907185, "tonnes"),
}
ALT = "|".join(f"(?:{k})" for k in UNITS)
MEAS = re.compile(NUM + r"(?:\s?(?:-|to|–)\s?" + NUM + r")?\s?(" + ALT + r")\b(?!\s*\()", re.I)
TEMP = re.compile(NUM + r"\s?°?\s?(?:F|degrees Fahrenheit)\b", re.I)
WORDY = re.compile(r"\b(how many|in) (miles|feet|inches|yards|pounds|ounces|gallons|acres)\b", re.I)

def nice(v):
    if v >= 1000: return f"{round(v, -int(len(str(int(v))) - 3)):,.0f}"
    if v >= 100: return f"{round(v):,.0f}"
    if v >= 10: return f"{round(v):.0f}" if abs(v-round(v))<0.25 or v>=20 else f"{v:.1f}"
    return f"{v:.1f}".rstrip("0").rstrip(".") if v >= 1 else f"{v:.2f}".rstrip("0").rstrip(".")

def unit_of(u):
    for k, val in UNITS.items():
        if re.fullmatch(k, u, re.I): return val
def conv(s):
    s0 = s
    # "X imperial (Y metric)" or "X imperial / Y metric": keep metric part only
    s = re.sub(NUM + r"(?:\s?-\s?" + NUM + r")?\s?(?:" + ALT + r")\.?\s*\(([^)]*?(?:km|m|cm|kg|g|°?C|litres?|liters?|hectares?|km/h|m²)[^)]*)\)", lambda m: m.group(3).strip().lstrip("~"), s, flags=re.I)
    s = re.sub(NUM + r"\s?(?:mph|miles? per hour)\s?/\s?", "", s, flags=re.I)
    s = re.sub(r"\((" + NUM + r"[\d,.\s]*\s?(?:" + ALT + r"))\)", "", s, flags=re.I)  # "2335 metres (7660 ft)" -> drop imperial note
    s = re.sub(NUM + r"\s?F\s?\(" + NUM + r"\s?C\)", lambda m: f"{m.group(2)} °C", s)
    def rep(m):
        f, u = unit_of(m.group(3))
        a = float(m.group(1).replace(",", "")) * f
        if m.group(2):
            b = float(m.group(2).replace(",", "")) * f
            return f"{nice(a)}–{nice(b)} {u}"
        return f"{nice(a)} {u}"
    s = MEAS.sub(rep, s)
    s = TEMP.sub(lambda m: f"{round((float(m.group(1).replace(',',''))-32)*5/9)} °C", s)
    s = re.sub(r"(\d)\s?(kilo|centi|milli)?meters?\b", lambda m: f"{m.group(1)} {(m.group(2) or '')}metre{'s'}", s)
    s = re.sub(r"\b(kilo|centi|milli)meters?\b", lambda m: m.group(1)+"metres", s)
    s = re.sub(r"\bliters?\b", "litres", s)
    s = s.replace("58 °C (about 58°C)", "58 °C")
    s = re.sub(r"(\d) (g|kg)\.$", r"\1 \2", s)
    s = re.sub(r"  +", " ", s).strip()
    return s

def imperial_left(s):
    return bool(re.search(NUM + r"\s?(?:" + ALT + r")\b", s, re.I) or WORDY.search(s) or re.search(r"\bfahrenheit\b(?! 451)", s, re.I) and re.search(r"\d", s))

if __name__ == "__main__":
    d = json.load(open(sys.argv[1]))
    out, changed, dropped = [], [], []
    DROP = ["A windspeed of","How fast is a mile a minute","mudpuppy","domestic cat sprint","how many square feet","lid (","longest fingernails","Triceratops thought","fluid ounces","Little Beer","one gallon of ice cream","8 Mile","Kentucky Derby"]
    for x in d:
        if any(k.lower() in x[1].lower() for k in DROP): dropped.append(x); continue
        y = [x[0], conv(x[1]), conv(x[2]), [conv(w) for w in x[3]], x[4], x[5]]
        texts = [y[1], y[2], *y[3]]
        if any(imperial_left(t) for t in texts) or len(set([y[2], *y[3]])) < 4:
            dropped.append(x); continue
        if y != x: changed.append((x, y))
        out.append(y)
    json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, separators=(",", ":"))
    print("changed", len(changed), "dropped", len(dropped), "kept", len(out))
    for a, b in changed: print("  ~", b[1][:90], "|", b[2], "|", b[3])
    for x in dropped: print("  x", x[1][:90], "|", x[2])
