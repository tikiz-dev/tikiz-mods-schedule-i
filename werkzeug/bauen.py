# Baut aus den Quelldateien (Englisch ⇒ Deutsch) die Uebersetzungsdateien fuer XUnity.AutoTranslator und prueft sie.
# Aufruf: python -I bauen.py <Ordner quelle> <Ordner ziel> [<korpus-Ordner fuer Abdeckung>]
import os, re, sys, io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
src, dst = sys.argv[1], sys.argv[2]
SEP = " ⇒ "
esc = lambda s: s.replace("=", "\\=")
os.makedirs(dst, exist_ok=True)
seen, problems, total = {}, [], 0
tags = lambda s: sorted(re.findall(r"</?[a-zA-Z]+[^>]*>", s))
nums = lambda s: sorted(re.findall(r"\{\d+\}|\$\d+(?![\d.,])", s))

# The game writes its highlights as <h1>..</h>, <h2>..</h>, <h3>..</h> in its data and turns them into colours when showing them.
# Which colour it uses is not in the data, so every candidate is written out. To be checked in the game.
COLOURS = {"h1": ["#4CB0FF", "#4CBFFF", "#88CBFF"], "h2": ["#FF5555", "#F86266", "#FF6666", "#FF6455"], "h3": ["#54E717", "#46CB4F", "#16F01C", "#93FF58", "#50E65A"]}


def expand(en, de):
    # A line with highlights becomes a pattern that takes whatever colour tag the game puts there and hands it on.
    seq = re.findall(r"<(h[123])>", en)
    if not seq:
        return [(en, de)]
    group = {}
    for i, h in enumerate(seq, 1):
        group.setdefault(h, i)
    parts = re.split(r"(<h[123]>|</h>|\\n)", en)
    pat = ""
    for p in parts:
        if re.fullmatch(r"<h[123]>", p):
            pat += "(<color=[^>]+>)"
        elif p == "</h>":
            pat += "</color>"
        elif p == "\\n":
            pat += "\\n"
        else:
            pat += re.escape(p).replace("\\ ", " ")
    val = de.replace("$", "$$")
    for h, i in group.items():
        val = val.replace("<%s>" % h, "${%d}" % i)
    val = val.replace("</h>", "</color>")
    return [('r:"^' + pat + '$"', val)]


def name_groups(pat, de):
    # XUnity fills "sr:" templates by plain text replacement, highest group first. A price like "$195" put in for $2
    # then gets its "$1" replaced as well. Named groups (${g1}) cannot collide with anything the game shows.
    out, i, n, in_class = "", 0, 0, False
    while i < len(pat):
        c = pat[i]
        if c == "\\":
            out += pat[i:i + 2]
            i += 2
            continue
        if in_class:
            in_class = c != "]"
        elif c == "[":
            in_class = True
        elif c == "(" and pat[i + 1:i + 2] != "?":
            n += 1
            out += "(?<g%d>" % n
            i += 1
            continue
        out += c
        i += 1
    return out, re.sub(r"\$(\d+)", lambda m: "${g%s}" % m.group(1), de)


for name in sorted(os.listdir(src)):
    if not name.endswith(".txt"):
        continue
    out = []
    bold = False
    for n, line in enumerate(open(os.path.join(src, name), encoding="utf-8-sig").read().split("\n"), 1):
        line = line.rstrip("\r")
        if not line.strip() or line.startswith("#"):
            if line.startswith("#!fett"):
                # Entries after "#!fett an" are written a second time wrapped in <b>, as the game sends meeting places.
                bold = line.strip().endswith("an")
            elif line.startswith("##"):
                out.append("")
                out.append("//" + line[2:])
            continue
        if SEP not in line:
            problems.append("%s:%d ohne Trenner: %s" % (name, n, line[:60]))
            continue
        en, de = line.split(SEP, 1)
        if SEP in de:
            problems.append("%s:%d zwei Trenner" % (name, n))
        kind = ""
        if en.startswith(("r:", "sr:")):
            kind = en.split(":", 1)[0]
            pat = en.split(":", 1)[1]
            body = pat[1:-1] if pat.startswith('"') and pat.endswith('"') else pat
            try:
                rx = re.compile(re.sub(r"\(\?<(?![=!])", "(?P<", body).replace("\\z", "\\Z"))  # .NET writes named groups as (?<name>...)
                used = [int(x) for x in re.findall(r"\$(\d+)", de)]
                if used and max(used) > rx.groups:
                    problems.append("%s:%d Gruppe $%d fehlt im Muster" % (name, n, max(used)))
            except re.error as e:
                problems.append("%s:%d Muster kaputt: %s" % (name, n, e))
        else:
            if [t for t in tags(en)] != [t for t in tags(de)] and len(tags(en)) != len(tags(de)):
                problems.append("%s:%d Tags verschieden: %s" % (name, n, en[:50]))
            if en.count("\\n") != de.count("\\n") and abs(en.count("\\n") - de.count("\\n")) > 2:
                problems.append("%s:%d Zeilenumbrueche sehr verschieden: %s" % (name, n, en[:50]))
            if not de.strip():
                problems.append("%s:%d leer: %s" % (name, n, en[:50]))
        if en in seen and seen[en][0] != de:
            problems.append("%s:%d doppelt, anders als %s: %s" % (name, n, seen[en][1], en[:50]))
        elif en in seen:
            continue
        seen[en] = (de, "%s:%d" % (name, n))
        if kind == "sr":
            pat2, de2 = name_groups(body, de)
            out.append(esc('sr:"' + pat2 + '"') + "=" + esc(de2))
        else:
            for a, b in expand(en, de):
                out.append(esc(a) + "=" + esc(b))
            if bold and not kind:
                out.append(esc("<b>" + en + "</b>") + "=" + esc("<b>" + de + "</b>"))
        total += 1
    with open(os.path.join(dst, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("// Tikiz Deutsch fuer Schedule I. Eigene Uebersetzung, github.com/tikiz-dev\n" + "\n".join(out) + "\n")

print("Eintraege:", total)
print("Auffaelligkeiten:", len(problems))
for p in problems[:60]:
    print("  ", p)

if len(sys.argv) > 3:
    kor = sys.argv[3]
    norm = lambda s: re.sub(r"\s+", " ", s.replace("\\n", " ")).strip()
    have = {norm(k) for k in seen if not k.startswith(("r:", "sr:"))}
    for g in sorted(os.listdir(kor)):
        items = [l.rstrip("\n") for l in open(os.path.join(kor, g), encoding="utf-8") if l.strip()]
        done = sum(1 for s in items if norm(s) in have)
        print("  Abdeckung %-12s %4d von %4d" % (g, done, len(items)))
