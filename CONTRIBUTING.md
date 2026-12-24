# Contributing to Connect-Me

We welcome improvements to the examples, templates, guides, and local tools. Show us where someone might get stuck and how your change helps them continue.

## Before opening a pull request

- [ ] Use fictional examples and temporary folders. Exclude real notes, transcripts, account details, absolute paths, screenshots, and generated notebooks.
- [ ] Preserve chat-only use. Make it clear what the assistant may read, where a preference would be saved, and what would change in existing notes.
- [ ] Check both [English](README.md) and [Chinese](README.zh-CN.md) READMEs, both guides ([English](docs/guide.md), [Chinese](docs/guide.zh-CN.md)), the [quick start](skills/connect-me/START.txt) and the affected skill instructions. Keep the two blank recipes in `skills/connect-me/assets/` consistent. Add regression tests for script changes.
- [ ] List each public path explicitly in [.gitignore](.gitignore). For approved ZIP changes, update the skill list (`FILES`) or guide list (`DOCS`) in [tools/package.py](tools/package.py) and the [archive tests](tests/test_package.py). Keep diagrams static and self-contained.

## Local checks

Run these commands from the repository root with Python 3.9 or later. The `-B` flag prevents bytecode caches.

```sh
python3 -B -m unittest discover -s tests
python3 -B tools/package.py
python3 -B -m zipfile -l dist/Connect-Me.zip
python3 -B -m zipfile -t dist/Connect-Me.zip
```

Check that the ZIP has one top-level folder, `connect-me/`. It should contain only the reviewed skill files, `LICENSE` and four files in `docs/` (`guide.md`, `guide.zh-CN.md`, `flow.svg`, `flow.zh-CN.svg`). Open both guides after extraction and check their diagrams. Rebuild with unchanged inputs and compare the printed SHA-256 values.

If packaging stops, check for unexpected skill files, caches, links, active SVG content or sensitive data. Review the contents yourself. Automated checks can miss personal details.

Include a short before-and-after example, what you checked, and what remains unverified. Follow the [security policy](SECURITY.md) for security or privacy reports.

---

## 参与 Connect-Me

欢迎改进对话示例、模板、说明和本地工具。请用一个具体场景讲清楚，原来哪句话让人卡住，改完后怎样继续。

### 提交前

- [ ] 只用虚构内容和临时目录做演示。不要提交个人笔记、聊天记录、账号、绝对路径、截图或生成的笔记库。
- [ ] 保留「只聊天」的选择。读取范围、保存位置、偏好原文和已有笔记的改动都应清楚可选。
- [ ] 同步核对[英文首页](README.md)、[中文首页](README.zh-CN.md)、[英文教程](docs/guide.md)、[中文教程](docs/guide.zh-CN.md)、[快速开始](skills/connect-me/START.txt) 和对应的技能说明。确保 `skills/connect-me/assets/` 下的两份空白配置一致。脚本改动请加回归测试。
- [ ] 每个公开文件都要单独列入 [.gitignore](.gitignore) 的允许清单。确认调整压缩包内容后，同步更新[打包脚本](tools/package.py) 的技能清单（`FILES`）或教程清单（`DOCS`）以及[打包测试](tests/test_package.py)。流程图只用静态图形，不加载外部资源。

### 本地验证

请在仓库根目录使用 Python 3.9 或更高版本，运行上面「Local checks」里的命令。加上 `-B` 可以避免生成字节码缓存。

确认压缩包顶层只有 `connect-me/`，里面只放审核过的技能文件、`LICENSE` 和 `docs/` 下的四份文件（`guide.md`、`guide.zh-CN.md`、`flow.svg`、`flow.zh-CN.svg`）。解压后打开两份教程，检查各自的流程图。保持源文件不变再打包一次，确认两次显示的 SHA-256 校验值一致。

若打包中止，检查技能目录里是否混入其他文件、缓存或链接，流程图是否加载了动态内容，以及文件中有无敏感信息。自动检查可能漏掉个人资料，请逐份核对。

请说明改动前后的例子、实际验证结果和未验证的部分。涉及安全或隐私问题，请走[安全反馈](SECURITY.md)。
