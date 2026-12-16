"""Render the motion page to MP4 by stepping its clock and capturing JPEG frames.
usage: python3 render.py <motion.html> <out.mp4> --size 1080x1350 [--audio soundtrack.wav] [--fps 30] [--duration N] [--stills 2,20,40]
Needs: playwright (Chromium) and ffmpeg."""
import asyncio, subprocess, os, sys, argparse, shutil
from playwright.async_api import async_playwright
ap = argparse.ArgumentParser(); ap.add_argument("html"); ap.add_argument("out")
ap.add_argument("--size", default="1080x1350"); ap.add_argument("--audio"); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--duration", type=float); ap.add_argument("--stills", help="comma-separated times: save JPEG stills instead of a video")
ap.add_argument("--chrome", default=shutil.which("google-chrome") or shutil.which("chromium"))
a = ap.parse_args()
W, H = map(int, a.size.split("x"))
url = "file://" + os.path.abspath(a.html) + f"#render-{W}x{H}"

async def main():
    async with async_playwright() as p:
        kw = {"executable_path": a.chrome} if a.chrome else {}
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": W, "height": H})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(url); await pg.wait_for_timeout(1500)
        if a.stills:
            base = os.path.splitext(a.out)[0]
            for t in a.stills.split(","):
                await pg.evaluate(f"setT({float(t)})"); await pg.wait_for_timeout(50)
                await pg.screenshot(path=f"{base}_{t}.jpg", type="jpeg", quality=85)
        else:
            dur = a.duration or await pg.evaluate("CONFIG.duration")
            tmp = a.out + ".video.tmp.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(a.fps), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(a.fps), tmp], stdin=subprocess.PIPE)
            for i in range(int(dur * a.fps)):
                await pg.evaluate(f"setT({i / a.fps})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() != 0: sys.exit("ffmpeg failed")
            if a.audio:
                tmp2 = a.out + ".tmp.mp4"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                                "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", tmp2], check=True)
                os.replace(tmp2, a.out); os.remove(tmp)
            else:
                os.replace(tmp, a.out)
        if errs: print("page errors:", errs)
        await b.close()
asyncio.run(main())
print("done", a.out)
