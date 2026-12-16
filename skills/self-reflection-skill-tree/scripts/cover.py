"""Make a cover image from the motion page's generic tree plus a headline.
usage: python3 cover.py <motion.html> <out.png> --size 1080x1350 [--kicker ...] [--headline ...] [--sub ...] [--pill ...]
Wrap the words to highlight in the headline with *asterisks*."""
import asyncio, os, argparse, shutil, json, re
from playwright.async_api import async_playwright
ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("out"); ap.add_argument("--size", default="1080x1350")
ap.add_argument("--kicker", default="A SELF-REFLECTION EXPERIMENT")
ap.add_argument("--headline", default="Ask Claude to turn you into a *skill tree*")
ap.add_argument("--sub", default="One prompt, built from everything you've already told it.")
ap.add_argument("--pill", default="Prompt in the comments")
ap.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium"))
a = ap.parse_args(); W, H = map(int, a.size.split("x")); wide = W > H; square = W == H
head = re.sub(r"\*(.+?)\*", r"<em>\1</em>", a.headline)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**({"executable_path": a.chrome} if a.chrome else {}))
        pg = await b.new_page(viewport={"width": W, "height": H})
        await pg.goto("file://" + os.path.abspath(a.html) + f"#render-{W}x{H}"); await pg.wait_for_timeout(1500)
        await pg.evaluate("setT(CONFIG.tree.end - 2.2)")
        if wide:   tree = f"left:{W-900}px;top:{(H-860)//2}px;width:860px;height:860px"; box = f"left:0;top:0;bottom:0;width:{W-860}px;padding:0 0 0 110px;display:flex;flex-direction:column;justify-content:center"
        elif square: tree = f"left:{(W-700)//2}px;top:{H-720}px;width:700px;height:700px"; box = "left:0;right:0;top:0;padding:80px 90px 0"
        elif H / W > 1.5: tree = f"left:{(W-1000)//2}px;top:{H-1180}px;width:1000px;height:1000px"; box = "left:0;right:0;top:0;padding:150px 90px 0"
        else:      tree = f"left:{(W-900)//2}px;top:{H-940}px;width:900px;height:900px"; box = "left:0;right:0;top:0;padding:84px 90px 0"
        await pg.add_style_tag(content=f"""
          #callouts,#treecap,#tree circle[stroke='#fff']{{display:none!important}}
          #tsvg{{{";".join(x+"!important" for x in tree.split(";"))};transform:none!important}}
          #cov{{position:absolute;{box};z-index:9}}
          #cov .k{{font:500 24px 'DM Sans';letter-spacing:.28em;color:#d97757;margin-bottom:22px}}
          #cov .h{{font:500 {76 if square else 84}px/1.07 Gelasio,Georgia,serif;color:#f3ede2;letter-spacing:-.01em}}
          #cov .h em{{color:#f0a283}}
          #cov .s{{font:400 30px 'DM Sans';color:#a39a8c;margin-top:22px}}
          #cov .p{{display:inline-block;margin-top:26px;padding:14px 26px;border-radius:999px;background:#d97757;color:#1b1310;font:700 26px 'DM Sans'}}""")
        pill = "" if square or not a.pill else f"<div><span class=p>{a.pill}</span></div>"
        await pg.evaluate("h=>{const d=document.createElement('div');d.id='cov';d.innerHTML=h;document.getElementById('stage').appendChild(d);}",
                          f"<div class=k>{a.kicker}</div><div class=h>{head}</div><div class=s>{a.sub}</div>{pill}")
        await pg.wait_for_timeout(200); await pg.screenshot(path=a.out); await b.close()
asyncio.run(main()); print("wrote", a.out)
