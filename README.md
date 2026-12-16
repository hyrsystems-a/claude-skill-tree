# Claude Self-Reflection Skill Tree

Turn your Claude history into an interactive passive skill tree, like the ones in Path of Exile.

If you've been using Claude as a sounding board for a while, it knows a lot about how you work. This plugin asks it to show you. You get a tree of the skills you actually use, what they add up to, the habits that shape how you work, what each of those habits costs you, and the career paths you could grow into.

![Example skill tree](examples/example-tree.jpg)

*The example above is a made-up person. Yours is built from your own conversations.*

## What you get

- **An interactive skill tree.** Hover any node to see what it means. Spend and refund points and watch your career fit scores change.
- **A cover image** in 1:1, 4:5, 9:16 and 16:9, if you want to share it.
- **A short reflection video** in the same four sizes, with music and sound effects.

<img src="examples/cover-4x5.png" width="360" alt="Cover image example">

## Install

**Claude (web or desktop):** go to Customize → Plugins → Add → Add marketplace, and enter:

```
hyrsystems-a/claude-skill-tree
```

**Claude Code:**

```
/plugin marketplace add hyrsystems-a/claude-skill-tree
/plugin install self-reflection-skill-tree@claude-skill-tree
```

**Or upload it directly:** click **Code → Download ZIP** on this page, then in Claude go to Customize → Plugins → Add → Upload a plugin and choose the zip.

## Use it

Ask Claude for your skill tree, or paste this prompt:

> Take everything you know about me from our conversations and the things we've built together, and turn it into an interactive passive skill tree like the ones in ARPGs such as Path of Exile. Small nodes should be real skills, techniques, tools and certifications I use. They should build into named notables for what those skills add up to, and end in keystones that capture how I work, each with a real tradeoff. Put career paths I could grow into on the outer ring and show how well my tree fits each one. Let me click nodes, spend a few unspent points, and see the fits change. Have fun with the names and flavor text.

Then use it to reflect. Ask Claude:

- Which keystone is costing me the most right now?
- What would I need to unlock the path I actually want?
- Where am I spending points out of habit?

## Good to know

- **It works best with memory and past chats turned on.** The tree can only use what Claude already knows about you.
- **Your data stays in your account.** The tree is built from your own conversations and published as a private artifact. Nobody sees it unless you share it.
- **Claude asks what to leave out** before building anything you might share. Health, money and family details are left out by default.
- **The fit scores are for fun.** They come from a simple made-up formula, not a real assessment.
- **The video needs** Python with numpy, scipy and Playwright, plus ffmpeg. Claude's own workspace usually has these. If yours doesn't, you still get the tree.

## What's inside

```
skills/self-reflection-skill-tree/
├── SKILL.md                  instructions Claude follows
├── assets/tree_template.html interactive tree engine
├── assets/motion_template.html  video page (edit text and timings in CONFIG)
├── data/example_tree.json    example tree for a fictional person
└── scripts/                  build_tree, soundtrack, build_motion, render, cover
```

## Credits

Inspired by a post from Jordan Carver at a16z. Built with Claude.

## License

MIT
