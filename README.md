# Iris

An English alpha layout for column-staggered keyboards, built on a fixed core: `s r n t` under the left hand, `a e i` under the right with `o u` above, `z x , . /` where QWERTY left them.

**Article:** https://grobakh.github.io/iris/ · [Русская версия](https://grobakh.github.io/iris/ru/)

![Iris](assets/iris.svg)

```
f l h w k  q p o u j
s r n t b  y c a e i
z x m d v  ' g , . /
```

## Numbers

[oxeylyzer](https://github.com/o-x-e-y/oxeylyzer), `shai` corpus, thirty letter keys:

| Sfb | Dsfb | Scissors | Lsbs | Pinky–ring | Alternates |
| --- | --- | --- | --- | --- | --- |
| 0.706 % | 6.052 % | 0.354 % | 1.060 % | 0.591 % | 31.103 % |

esfb on 100 000 characters of iweb: 0.874 %.

Erg, a physical typing simulator (100 000 characters of iweb at 150 wpm on a W-Corne model of one measured hand): **1st of 313 layouts**, 1 441.9 J.

## Files

- `layouts/iris.dof`: the layout in the `.dof` format read by [oxeylyzer](https://github.com/o-x-e-y/oxeylyzer) and other analyzers.
- `data/ratings.json`: the Erg and [oxeylyzer](https://github.com/o-x-e-y/oxeylyzer) figures the article quotes.
- `tools/render_figures.py`: draws every figure in `assets/` (`python3 tools/render_figures.py`).
- `index.html`, `ru/index.html`: the article, served by GitHub Pages.

## Keymap

Iris is the base layer of my [W-Corne keymap](https://grobakh.github.io/corne-layout/).
