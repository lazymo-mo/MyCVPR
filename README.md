# CVPR 中文论文模板（MyCVPR）

一套可直接在 **Overleaf** 或本地编译的 CVPR 论文 LaTeX 模板，含**中文版**与**英文版**两份正文。
本模板以 Cheng 等人 CVPR'11 论文 *Global Contrast based Salient Region Detection* 的中文翻译为示例排版，主要用于学习 LaTeX 排版与论文写作。

---

## 目录结构

```
.
├── SaliencyCN.tex        # 中文版主文件（推荐，默认主文档）
├── Saliency.tex          # 英文版主文件
├── Saliency.bib          # 参考文献数据库
├── cvpr.cls              # CVPR 文档类
├── ieee.bst              # 参考文献样式
├── figures/              # 所有插图（PDF 矢量图）
├── .latexmkrc            # 强制使用 XeLaTeX 编译
└── README.md
```

---

## 编译方式

**必须使用 XeLaTeX**（中文版依赖 `ctex` 宏包与中文字体，pdfLaTeX 会直接报错）。
仓库内的 `.latexmkrc` 已把编译器锁定为 XeLaTeX，正常情况下无需额外设置。

### Overleaf

1. 上传项目后，确认主文件是 **`SaliencyCN.tex`**（中文版）或 `Saliency.tex`（英文版）
2. 点 **Recompile** 即可

本项目用 `.latexmkrc` 兜住了编译器：即使 Overleaf 的 Compiler 选项停在默认的 **pdfLaTeX**，实际执行的也是 `xelatex`。原理是把 `$pdflatex` 这个变量本身替换成 xelatex 命令——只在 `.latexmkrc` 里写 `$pdf_mode = 5` 是**无效**的，因为 Overleaf 会传 `-pdf` 参数覆盖它。

若想从界面改：新版 Overleaf 没有 "Menu" 按钮，设置移到了**左侧边栏最底部的齿轮 ⚙**。

用 pdfLaTeX 编译会报：

```
Critical Package ctex Error: CTeX fontset `fandol' is unavailable in current (ctex) mode.
pdfTeX error (file unihei73): Font unihei73 at 723 not found
```

### 本地编译

```bash
latexmk SaliencyCN.tex          # 读 .latexmkrc，自动用 xelatex
```

或手动执行：

```bash
xelatex SaliencyCN.tex
bibtex SaliencyCN
xelatex SaliencyCN.tex
xelatex SaliencyCN.tex
```

Linux 下若提示缺少中文字体，`ctex` 默认回退到 TeX Live 自带的 Fandol 字体，一般无需额外安装。

### GitHub 自动编译与中文显示

合并到 `main` 后，打开 **Actions → Build PDF**，从成功运行的 **Artifacts** 下载 **观颜听语-PDF**，解压后直接打开 `SaliencyCN.pdf`。也可以通过 **Run workflow** 选择分支试编译。历史构建保留当时的文件。

部分 XeLaTeX 输出虽然嵌入了 Fandol 字体，仍需要阅读器提供外部字符映射。上传前，`tools/pdf/embed_cjk.py` 从本次实际嵌入的 Adobe-GB1 字体子集中读取字符编号，为缺少 `ToUnicode` 的字体补入映射，保留原有图文、书签与链接。已具有完整映射的文件原样复制。

`tools/pdf/check_offline.mjs` 用 PDF.js 逐页比较两份文件。原始文件使用配套字符映射，待发布文件禁用外部映射和系统字体。若编译报告缺字，或离线文字、页面像素与原件不一致，工作流会停止上传。

如需在本地复验，可在已编译出 `SaliencyCN.pdf` 和 `SaliencyCN.log` 的项目根目录用 Python 3.12 和 Node.js 24 运行以下命令。日常编辑和提交无需执行这些步骤。

```bash
python -m pip install -r tools/pdf/requirements.txt
npm ci --prefix tools/pdf --ignore-scripts --no-audit --no-fund
python tools/pdf/embed_cjk.py SaliencyCN.pdf publish/SaliencyCN.pdf --log SaliencyCN.log
node tools/pdf/check_offline.mjs SaliencyCN.pdf publish/SaliencyCN.pdf
```

---

## 协作修改流程

多人同时改稿时，**不要直接改主分支**，按下面的流程走，避免互相覆盖：

```bash
# 1. 拉取最新代码
git pull

# 2. 新建自己的分支（名字随意，建议带上你的名字和改动内容）
git checkout -b feat/你的名字-摘要部分

# 3. 修改 .tex 文件……

# 4. 提交并推送
git add .
git commit -m "补充摘要部分的实验数据"
git push -u origin feat/你的名字-摘要部分
```

然后在 GitHub 上发起 **Pull Request**，由维护者审核合并。

> `main` 分支已开启保护：**必须通过 PR 才能合并**（不强制批准，PR 可自行合并），禁止强推和删分支。
> 所以直接 `git push origin main` 会失败，这是预期行为，请按上面的分支流程操作。

> 建议：多人协作时按「文件/章节」分工，例如一人负责 Introduction、一人负责 Experiments，减少冲突。

---

## 授权与来源

- 论文原文：Ming-Ming Cheng, Guo-Xin Zhang, Niloy J. Mitra, Xiaolei Huang, Shi-Min Hu.
  *Global Contrast based Salient Region Detection*. CVPR 2011.
- 本仓库中的中文正文为该论文的中文翻译，仅用于学习与排版演示，**版权归原作者所有**。
- `cvpr.cls` / `ieee.bst` 来自 CVPR 官方模板，遵循其原始授权。
