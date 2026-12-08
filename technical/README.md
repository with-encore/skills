# Technical skills

Skills for engineering and data work: code, data pipelines, analysis, infrastructure, tooling.

Each skill lives in its own folder with a `SKILL.md`:

```
technical/
└── my-skill/
    ├── SKILL.md        # required
    ├── scripts/        # optional helper scripts
    └── references/     # optional docs the skill loads on demand
```

Start from [`../template/SKILL.md`](../template/SKILL.md).

## Skills

| Skill | Description | Adapted from |
|-------|-------------|--------------|
| [blast-radius](blast-radius/) | Finds what a change could break outside the diff and proves the one fact it's safe because of by running code. Invoked with `/blast-radius` | pstack |
| [correct](correct/) | Turns mistakes agents keep repeating into architecture, types, lints or tests that make them impossible. Invoked with `/correct` | pstack |
| [diagnosing-bugs](diagnosing-bugs/) | Debugging discipline: build a fast failing check first, then reproduce, hypothesise, instrument, fix and clean up | Matt Pocock |
| [engineering-principles](engineering-principles/) | Eight short working principles: fix root causes, attack the premise, prove it works, subtract before you add, and more | pstack |
| [grilling](grilling/) | Interviews you in rounds, with recommended answers, until a plan or design is fully settled | Matt Pocock |
| [handoff](handoff/) | Writes a handoff document so a fresh agent session can continue the work. Invoked with `/handoff` | Matt Pocock |
| [security-and-hardening](security-and-hardening/) | Threat modeling and secure-by-default patterns while building features that touch input, auth, data or third parties | Addy Osmani |
| [source-driven-development](source-driven-development/) | Checks official docs for the exact library versions in use before writing framework code, and cites them | Addy Osmani |
| [tdd](tdd/) | Writes a failing regression test before a bug fix when that's cheap, and the closest useful check when it isn't. Invoked with `/tdd` | pstack |
| [wizard](wizard/) | Generates a step-by-step bash script that walks a human through manual setup (dashboards, API keys, secrets) | Matt Pocock |
| [constraint-driven-development](constraint-driven-development/) | Interviews you for the project's quality bar, writes it to `CONSTRAINTS.md` with real numbers, and flags changes that quietly lower it | Addy Osmani |
| [interrogate](interrogate/) | Three adversaries in separate git worktrees try to break a change; only findings proven by a run survive. Invoked with `/interrogate` | pstack (rewritten to stand alone) |
| [web-quality-audit](web-quality-audit/) | Lighthouse-style audit of a site across performance, accessibility, SEO and best practices. Install the six web skills together | Addy Osmani |
| [web-performance](web-performance/) | Speeds up page loads: resources, images, fonts, caching, JavaScript | Addy Osmani |
| [core-web-vitals](core-web-vitals/) | Fixes LCP, INP and CLS using field and lab measurements | Addy Osmani |
| [web-accessibility](web-accessibility/) | WCAG 2.2 audit and fixes: keyboard, screen readers, contrast, forms | Addy Osmani |
| [web-seo](web-seo/) | Search visibility: meta tags, structured data, sitemaps, crawlability | Addy Osmani |
| [web-best-practices](web-best-practices/) | Modern web security, compatibility and code-quality practices | Addy Osmani |
| [decisions-and-docs](decisions-and-docs/) | Keeps the project's GLOSSARY.md, architecture decision records (ADRs) and docs true, and detects docs that drifted from the code | Addy Osmani and Matt Pocock (merged) |
