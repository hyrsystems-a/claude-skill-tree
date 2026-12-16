---
name: self-reflection-skill-tree
description: Turn what Claude knows about the user into an interactive ARPG-style passive skill tree artifact, plus a cover image and a short reflection video in 1:1, 4:5, 9:16 and 16:9.
---

# Self-Reflection Skill Tree

Build a Path of Exile–style passive skill tree of the user from what Claude already knows about them. If they want to share it, also make a cover image and a short motion video in the common social aspect ratios. The point is self-reflection: the skills they actually use, what those add up to, how they work, and what each habit costs them.

Everything needed is in this skill's folder:

| File | What it does |
| --- | --- |
| `assets/tree_template.html` | The interactive tree engine. Reads one JSON object. |
| `data/example_tree.json` | A complete example tree for a fictional person. Copy its shape. |
| `scripts/build_tree.py` | `python3 scripts/build_tree.py tree.json tree.html` |
| `assets/motion_template.html` | The motion video page. All text and timings live in `CONFIG` at the top. |
| `scripts/soundtrack.py` | `python3 scripts/soundtrack.py soundtrack.wav soundtrack.mp3` (synthesized, no samples) |
| `scripts/build_motion.py` | `python3 scripts/build_motion.py tree.html motion.html --audio soundtrack.mp3 [--config overrides.json]` |
| `scripts/render.py` | `python3 scripts/render.py motion.html out.mp4 --size 1080x1350 --audio soundtrack.wav` (add `--stills 3,20,42` to check frames first) |
| `scripts/cover.py` | `python3 scripts/cover.py motion.html cover.png --size 1080x1350` |

Requirements: Python 3 with numpy, scipy and playwright (Chromium), plus ffmpeg. Check they're available before starting the video steps. If something is missing and can't be installed, still deliver the tree and say which part couldn't be made.

## Step 0: Ask two things

Ask once, then proceed:
1. "Just the tree, or the tree plus a cover image and video to share?"
2. "Anything you want left out, like family, health, money, location or specific projects?"

If there's no answer, build the tree only and leave out sensitive material.

## Step 1: Gather the material

- Read the user's memory and search past chats for their work, projects, tools, side interests and how they make decisions. Read one or two chats per topic at most.
- Use only things the user actually said or did. Never invent certifications, numbers, roles or results.
- Write a short evidence line (`ev`) for each node saying where it came from. The tooltip shows it in the user's own tree. The shareable video hides it.
- Leave out health, finances, legal disputes, family details and exact locations unless the user asks for them.

## Step 2: Write the tree JSON

Follow `data/example_tree.json` exactly. Its structure:

- `heading`, `subheading`, `title`: what the side panel and browser tab show.
- `start`: the class node in the center (`name`, `stats`, `flavor`, `ev`).
- `branches`: 5 to 8 domains of their life and work. Each has a `key` (short id), a `title` (e.g. "THE FORGE"), a `col` (hex) and 12 `nodes`:
  - `e`: entry node. `a1`–`a3`, `b1`–`b3`: two lanes of small nodes, which are real skills, tools, techniques and certifications.
  - `NA`, `NB`: notables, which name what those skills add up to. Give each 1–2 `stats` and a one-line italic `flavor`.
  - `g1`, `g2`: unexplored growth nodes, i.e. adjacent skills they don't have yet. Set `ev` to "Not yet taken."
  - `K`: keystone, a way they work, with `trade` (the real cost, shown in red) and `mods` (career fit changes, e.g. `{"pm": 5, "edu": -2}`).
  - An optional `K2` adds a second keystone off `NA`.
- Every node has `tags`, a few of the user's own categories with weights 1–3 (e.g. `{"design": 2, "care": 1}`).
- `careers`: 6–8 paths they could grow into: `n` (name), `d` (one line), `t` (tag weights 0–3).
- `careerOrder`: the order around the outer ring.
- `signatures`: for each career, the 5–7 node ids that matter most, including some growth nodes, so spending points visibly moves the fits.
- `hideLabelsInShare`: node ids whose labels to hide in the shareable video (hobbies, family, anything personal).

Make some keystones pull against each other, e.g. "Automate everything" vs. "Fix it by hand". Names should be specific and fun. Flavor text should be plain-spoken, one line, with no stacked fragments.

Fit score = alignment of the allocated tags with the career + the share of its signature nodes held + keystone modifiers. It's a toy formula; tell the user so.

## Step 3: Build and publish the tree

```bash
python3 scripts/build_tree.py tree.json tree.html
```

Take a screenshot to check it renders, then publish `tree.html` as an artifact (or send it as a file if artifacts aren't available). It has pan and zoom, hover tooltips, 8 unspent points, refunds that keep the tree connected, a career-fit panel with deltas, and click-a-career highlighting.

## Step 4: Cover and video (only if asked)

```bash
python3 scripts/soundtrack.py soundtrack.wav soundtrack.mp3
python3 scripts/build_motion.py tree.html motion.html --audio soundtrack.mp3 --config overrides.json
for s in 1080x1080 1080x1350 1080x1920 1920x1080; do
  python3 scripts/render.py motion.html stills_$s.jpg --size $s --stills 2.5,15,26,37,42.3,45.3,49
done
# look at the stills, fix anything that overlaps, then:
for s in 1080x1080 1080x1350 1080x1920 1920x1080; do
  python3 scripts/render.py motion.html video_$s.mp4 --size $s --audio soundtrack.wav
  python3 scripts/cover.py motion.html cover_$s.png --size $s
done
```

- The video is aimed at the viewer, not the user. It goes: a hook, everyday chat bubbles, the prompt typing out, a generic tree with callouts, reflection questions, a walkthrough of the user's real tree (zooms, hovers, a refund and three point spends, planned automatically from the tree), then a call to action.
- `overrides.json` changes any `CONFIG` text, e.g. `{"s6": {"byline": "Shared by Sam Rivera"}}`. Leave the byline empty unless the user wants their name on it.
- Each MP4 renders in about a minute. Render once per size, after checking stills.
- If you change scene timings in `CONFIG`, shift the matching cue times in `scripts/soundtrack.py`.
- Publish `motion.html` as an artifact too. It plays in the browser with the soundtrack in sync, and its `CONFIG` block is where future edits go.
- You can't hear the soundtrack, so tell the user to give it a listen.

## The prompt shown in the video

> Take everything you know about me from our conversations and the things we've built together, and turn it into an interactive passive skill tree like the ones in ARPGs such as Path of Exile. Small nodes should be real skills, techniques, tools and certifications I use. They should build into named notables for what those skills add up to, and end in keystones that capture how I work, each with a real tradeoff. Put career paths I could grow into on the outer ring and show how well my tree fits each one. Let me click nodes, spend a few unspent points, and see the fits change. Have fun with the names and flavor text.

## Finishing

Deliver the tree link, plus the motion page link, MP4s and covers if made. Suggest three reflection questions:
- Which keystone is costing me the most right now?
- What would I need to unlock the path I actually want?
- Where am I spending points out of habit?

Offer one short social post in the user's voice, with the prompt in the first comment. Keep the reply short.
