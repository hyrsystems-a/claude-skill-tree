"""Build the interactive skill tree page from a data JSON.
usage: python3 build_tree.py <data.json> <out.html>
The JSON format is documented in data/example_tree.json and in SKILL.md."""
import json, sys, os
here = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(here, "..", "assets", "tree_template.html"), encoding="utf-8").read()
data = json.load(open(sys.argv[1], encoding="utf-8"))
# light validation
need = ["e","a1","a2","a3","b1","b2","b3","NA","NB","g1","g2","K"]
for b in data["branches"]:
    miss = [k for k in need if k not in b["nodes"]]
    if miss: sys.exit(f"branch {b['key']} is missing nodes: {miss}")
for c, ids in data.get("signatures", {}).items():
    if c not in data["careers"]: sys.exit(f"signature list for unknown career {c}")
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
a, b = tpl.index("/*DATA_START*/"), tpl.index("/*DATA_END*/")
out = tpl[:a] + "/*DATA_START*/" + js + tpl[b:]
open(sys.argv[2], "w", encoding="utf-8").write(out)
print("wrote", sys.argv[2])
