# rattle-stack.github.io

The front page and guides for [RattleStack](https://rattle-stack.github.io/), libraries and tools for [Rattle](https://github.com/anthropics/rattle).

The [package directory](https://rattle-stack.github.io/registry/) is built from [rattle-stack/registry](https://github.com/rattle-stack/registry). This repository holds the pages around it: the home page, short guides that each answer one question, `robots.txt`, a sitemap and an [llms.txt](https://rattle-stack.github.io/llms.txt) for coding agents.

## Change a page

All text lives in [build.py](build.py), which needs only Python 3.11+. The generated pages are committed because GitHub Pages serves this branch as it is.

```sh
python3 build.py
python3 build.py --check
```

Before adding a command to a guide, run it. Say what a result shows and what it does not. A lock check or a search is no evidence about a proof.

RattleStack is a community project independent of Anthropic. Licensed under [Apache 2.0](LICENSE).
