# -*- coding: utf-8 -*-
"""docs/TIPS-AND-HINTS.md → docs/TIPS-AND-HINTS-PLAIN.txt (texto plano para el campo Hints del .pbix / Partner Center)."""
import os, re
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs")
out, tabla = [], []


def volcar():
    if not tabla:
        return
    n = max(len(f) for f in tabla)                                    # Histogram: tablas de 2 o 3 columnas
    w = [max(len(f[i]) if i < len(f) else 0 for f in tabla) for i in range(n)]
    out.extend(("  " + "".join((f[i] if i < len(f) else "").ljust(w[i] + 2) for i in range(n - 1)) + (f[n - 1] if len(f) == n else "")).rstrip() for f in tabla)
    tabla.clear()


texto = re.sub(r"\*\*(.+?)\*\*", r"\1", open(os.path.join(D, "TIPS-AND-HINTS.md"), encoding="utf-8").read(), flags=re.S)
for l in texto.split("\n"):
    l = re.sub(r"<(https?://[^>]+)>", r"\1", l).replace("—", "--").replace("→", "->").replace("…", "...")
    l = re.sub(r"\*\*(.+?)\*\*", r"\1", l)                       # Histogram: negritas y cursivas fuera
    l = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"\1", l)
    l = l.replace("`", "")
    if l.startswith("|"):
        c = [x.strip() for x in l.strip("|").split("|")]
        if not set(c[0]) <= {"-"}:
            tabla.append(c)
        continue
    volcar()
    m = re.match(r"(#+) (.*)", l)
    if m:
        t = m.group(2).upper()
        out += [t, ("=" if len(m.group(1)) == 1 else "-") * len(t)]
    else:
        out.append(l)
volcar()
open(os.path.join(D, "TIPS-AND-HINTS-PLAIN.txt"), "w", encoding="utf-8").write("\n".join(out))
