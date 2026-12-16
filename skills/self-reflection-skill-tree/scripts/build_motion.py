"""Build the motion page: embeds the user's tree (for the walkthrough) and the soundtrack.
usage: python3 build_motion.py <tree.html> <out.html> [--audio soundtrack.mp3] [--config overrides.json]
overrides.json can replace any CONFIG text, e.g. {"s6": {"byline": "Shared by Sam"}}."""
import base64, json, sys, os, argparse
here = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument("tree"); ap.add_argument("out")
ap.add_argument("--audio"); ap.add_argument("--config")
a = ap.parse_args()
s = open(os.path.join(here, "..", "assets", "motion_template.html"), encoding="utf-8").read()
inj = '<script>const DEMO_B64="' + base64.b64encode(open(a.tree, "rb").read()).decode() + '";</script>\n'
if a.audio:
    inj += '<script>const SOUNDTRACK="data:audio/mpeg;base64,' + base64.b64encode(open(a.audio, "rb").read()).decode() + '";</script>\n'
if a.config:
    ov = json.load(open(a.config, encoding="utf-8"))
    inj += "<script>window.CONFIG_OVERRIDES=" + json.dumps(ov, ensure_ascii=False).replace("</", "<\\/") + ";</script>\n"
marker = '<audio id="aud" preload="auto"></audio>\n<script>'
assert marker in s
s = s.replace(marker, '<audio id="aud" preload="auto"></audio>\n' + inj + "<script>", 1)
open(a.out, "w", encoding="utf-8").write(s)
print("wrote", a.out)
