# About this build

This documentation was built on **2026-12-24 05:32 UTC** from commit c595ef1 on branch master, for **taped 0.1.15** (from setup.cfg).

#### NOTE
Nothing suggests a mismatch: the tree was clean at the commit above, and the documented version is the one on PyPI.

## Source

|                     |                                          |
|---------------------|------------------------------------------|
| Commit              | c595ef1161f0bb4eeb2336a9166d013651e939be |
| Branch              | master                                   |
| Tags at this commit | 0.1.15                                   |
| Working tree        | clean                                    |
| Remote              | https://github.com/i2mint/taped          |

## Continuous integration

|              |                                                                               |
|--------------|-------------------------------------------------------------------------------|
| Repository   | i2mint/taped                                                                  |
| Run          | 51518180564                                                                   |
| Ref          | refs/heads/master                                                             |
| Event commit | 9c84e07d38a627f3bdc6fc9d97031c11d8126463 (in the history of the built commit) |

## Tools

|          |         |
|----------|---------|
| epythet  | 0.2.32  |
| Sphinx   | 9.1.1   |
| docutils | 0.22.4  |
| Python   | 3.12.16 |

## Configuration as resolved

|               |                                         |
|---------------|-----------------------------------------|
| theme         | auto (Sphinx theme pydata_sphinx_theme) |
| accent        | #913146                                 |
| api_generator | autosummary                             |
| ignore        | tests/, scrap/, examples/               |
| agent_outputs | true                                    |
| aggregates    | md                                      |
| ai_artifacts  | true                                    |

## Package on PyPI

Latest release: 0.1.15, the same as the documented version.

## Reproduce

```bash
git clone https://github.com/i2mint/taped && cd taped
git checkout c595ef1161f0bb4eeb2336a9166d013651e939be
pip install "epythet==0.2.32"
epythet quickstart . --ignore tests/ scrap/ examples/
```

The same data, for machines: build_info.json (schema version 1).
