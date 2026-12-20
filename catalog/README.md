[English](../README.md) · [Русский](../README.ru.md) · [简体中文](../README.zh-CN.md)

<img src="../docs/figures/mark.svg" align="right" width="74" alt="">

# Object Tracking

[Research map](https://romantrnt.github.io/object-tracking/research/?lang=en) · [Карта исследования](https://romantrnt.github.io/object-tracking/research/?lang=ru) · [研究地图](https://romantrnt.github.io/object-tracking/research/?lang=zh)

At [3.99 s](https://romantrnt.github.io/object-tracking/research/?lang=en#play/visits-first/399), OT-17 keeps drawing. OT-42 has no usable tip. Advance one frame, open the two messages and follow [the receiver](https://romantrnt.github.io/object-tracking/research/?lang=en#file/lab/experiments/paired/wire.py) to the [test log](https://romantrnt.github.io/object-tracking/research/?lang=en#note/86%20Read%20the%20wire). The [study](https://romantrnt.github.io/object-tracking/?lang=en#visits) explains the error at release.

| View | What runs |
|---|---|
| [Two devices](https://romantrnt.github.io/object-tracking/research/?lang=en#play/identity-swap/399) | Seek through recorded synthetic packets. Change the schedule or association rule by selecting another run. |
| [Registration](https://romantrnt.github.io/object-tracking/research/?lang=en#fixture) | Change four controls and recompute rigid fits from 120 measurement files. Sixteen independent points score each fit. |
| [Room](https://romantrnt.github.io/object-tracking/?lang=en#room) | The main page runs the Rust model in WebAssembly. |
| [Journal](https://romantrnt.github.io/object-tracking/research/?lang=en#journal) · [Graph](https://romantrnt.github.io/object-tracking/research/?lang=en#map/Device%20identity/1) | Follow outgoing links and backlinks. Select a node twice to open a note. Press `/` to search. |
| [Notebooks](https://romantrnt.github.io/object-tracking/research/?lang=en#book/01-Blackout@cell-2) | Inspect saved cells and results. Click an execution count to link to a cell. The reader never runs notebook code. |
| [Runs](https://romantrnt.github.io/object-tracking/research/?lang=en#runs) · [Files](https://romantrnt.github.io/object-tracking/research/?lang=en#files) | Inspect code, tables, images and logs. Small previews ship with Pages. Larger previews and downloads use the pinned Git objects. |
| [Scenes and recordings](https://romantrnt.github.io/object-tracking/research/?lang=en#instruments) | Inspect XML and screenshots in the browser. Open the original files locally in MuJoCo, Rerun or an MCAP reader. |

В браузере можно пройти от заметки к коду, перейти на нужный кадр и пересчитать привязку по четырём опорам. Блокноты показывают сохранённые результаты. Для запуска Python и работы с записями скачайте [архив экспериментов](https://github.com/romantrnt/object-tracking/tree/research) и откройте папку `vault` в Obsidian.

在浏览器中可从笔记追溯代码、逐帧回放两台设备的消息，并用四个控制点重新计算配准。笔记本展示已保存的结果。要运行 Python 或查看原生记录，请下载[实验档案](https://github.com/romantrnt/object-tracking/tree/research)，用 Obsidian 打开 `vault` 目录。

## Build the reader

Work at the root of a Git clone of the main branch. The checked-in HTML files are sufficient for the two embedded experiments. To rebuild those files too, follow the [study build](../README.md#build-and-reproduce) first. The reader uses its own Python environment. The tested toolchain uses Python 3.13, Node.js 26 and Git.

```sh
git fetch --no-tags origin research
git cat-file -e "$(cat catalog/research.rev)^{commit}"
python3 -m venv .venv-reader
. .venv-reader/bin/activate
python -m pip install -r catalog/requirements.txt
npm install --prefix catalog --ignore-scripts --no-save --no-package-lock katex@0.16.22 playwright-core@1.66.1
python catalog/build.py
python catalog/verify.py
python -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open [the local reader](http://127.0.0.1:8080/research/). In another shell, run the browser checks. Set `CHROMIUM` to the installed Chromium executable if it is outside the default location.

```sh
export NODE_PATH="$PWD/catalog/node_modules"
node catalog/check.cjs http://127.0.0.1:8080/research/
node docs/check_inline.cjs http://127.0.0.1:8080/
node docs/check_replay.cjs dist/lab.html
```

Add `--download` to the reader check to test real public GitHub downloads after publication. The reader does not need an API token or an account. It renders English source notes inside English, Russian or Chinese navigation.

## How an edition is made

[research.rev](research.rev) selects a reviewed commit of [research](https://github.com/romantrnt/object-tracking/tree/research). [build.py](build.py) reads only Git objects in that commit's `vault/` tree. It excludes working files and refuses symbolic links. The [source index](https://romantrnt.github.io/object-tracking/research/?lang=en#note/Sources) and [data manifest](https://romantrnt.github.io/object-tracking/research/?lang=en#file/lab/DATA.md) explain licences, separate downloads and measurement conditions.

The graph uses directed wiki links from the vault. Opposite directions share one visible edge. The layout seed is 142. Supporting documents and executable files are reachable from search and the file tree. The journal uses the original numbered log. The main study and reader embed the same [player](../dist/lab.html) and use the same [header controls](../web/header.js). KaTeX generates native MathML at build time. Code colouring uses Pygments. No live Python kernel or notebook HTML is loaded.

When updating the archive, review the proposed public tree, update the pin, and build into an empty `dist/research/`. The verifier checks internal destinations, figures, code, notebook inputs and output counts against the pinned sources. Recheck external citations separately. Only the finished `dist/` tree belongs on Pages. No copy of the vault is maintained here.
