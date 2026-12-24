# Contributing to Connect-Me

We welcome improvements to the examples, templates, guides, and local tools. Show us where someone might get stuck and how your change helps them continue.

## Before opening a pull request

- [ ] Use fictional examples and temporary folders. Exclude real notes, transcripts, account details, absolute paths, screenshots, and generated notebooks.
- [ ] Preserve chat-only use. Make it clear what the assistant may read, where a preference would be saved, and what would change in existing notes.
- [ ] Keep the [English](README.md) and [Chinese](README.zh-CN.md) READMEs, the [quick start](skills/connect-me/START.txt), and the affected skill instructions consistent. Add regression tests for script changes.
- [ ] List each new public path explicitly in [.gitignore](.gitignore). Also add new skill files to `FILES` in [tools/package.py](tools/package.py). Leave everything else excluded by default.

## Local checks

Run these commands from the repository root with Python 3.9 or later. The `-B` flag prevents bytecode caches.

```sh
python3 -B -m unittest discover -s tests
python3 tools/package.py
python3 -m zipfile -l dist/Connect-Me.zip
```

Verify that the archive contains only the skill files and license under `connect-me/`. If packaging stops, look for caches, unexpected files, or sensitive content.

Include a short before-and-after example, what you checked, and what remains unverified. Follow the [security policy](SECURITY.md) for security or privacy reports.

---

## 参与 Connect-Me

欢迎改进对话示例、模板、说明和本地工具。请用一个具体场景讲清楚，原来哪句话让人卡住，改完后怎样继续。

### 提交前

- [ ] 只用虚构内容和临时目录做演示。不要提交个人笔记、聊天记录、账号、绝对路径、截图或生成的笔记库。
- [ ] 保留「只聊天」的选择。读取范围、保存位置、偏好原文和已有笔记的改动都应清楚可选。
- [ ] 改动用户能看到的行为时，同步核对 [英文首页](README.md)、[中文首页](README.zh-CN.md)、[快速开始](skills/connect-me/START.txt) 和对应的技能说明。脚本改动请加回归测试。
- [ ] 新的公开文件需要单独加入 [.gitignore](.gitignore) 的允许清单。新增技能文件时，还要更新 [打包脚本](tools/package.py) 的 `FILES`。保留其他文件的默认排除规则。

### 本地验证

请在仓库根目录使用 Python 3.9 或更高版本，运行上面「Local checks」里的命令。加上 `-B` 可以避免生成字节码缓存。

确认压缩包只有 `connect-me/` 下的技能文件和许可证。若打包中止，先检查是否夹带缓存、额外文件或敏感内容。请说明改动前后的例子、实际验证结果和未验证的部分。涉及安全或隐私问题，请走[安全反馈](SECURITY.md)。
