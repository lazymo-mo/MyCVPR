# 观颜听语论文配图

直接编译根目录的 `SaliencyCN.tex` 即可得到带图论文。LaTeX 通过 `\paperdiagram{图名}` 读取 `figures/gyty-图名.pdf`。这些 PDF 是论文的插图素材，包含嵌入字体和原始图片。日常编译无需运行 Python。以前的同名 TikZ 源文件仍保留，当前正文使用这里生成的图件。

## 修改一幅图

在项目根目录打开 PowerShell。本机已在 `artwork/.venv` 配好绘图环境。下面先单独检查图 11 和图 22，查看输出后再执行第二条命令更新论文配图。

```powershell
.\artwork\.venv\Scripts\python.exe artwork/draw.py 11 22
.\artwork\.venv\Scripts\python.exe artwork/draw.py 11 22 --publish
```

省略图号即可重绘全部 51 幅。默认输出到项目旁的 `figure-review`，可用 `--out 路径` 指定其他位置。检查 `单图` 中的 PDF 和 `预览` 中的 PNG。仅当本次所有图件均通过检查，`--publish` 才会将它们复制到项目的 `figures` 目录。这个选项只更新本地文件。之后按平时的方式在 VS Code 里重新编译。

例如，图 11 由 `methods.py` 中的 `@figure(11,'c2-modules',221,True)` 注册，对应 `figures/gyty-c2-modules.pdf`。若要调整用词，请同时核对引用处的图注。可用矢量编辑器直接打开 SVG，在 `panel-a`、`panel-b` 等分组中编辑文字和线条。若希望下次重绘仍保留修改，请同步更新 Python 源码。

## 源文件与数据

| 文件 | 图号 | 内容 |
| --- | --- | --- |
| `overview.py` | 1、2、4–10 | 发言边界、研究设计、系统架构、分歧与反馈 |
| `methods.py` | 11–24 | Light-MER、L/H/T 读出、共识、条件复核、收益边界 |
| `regulation.py` | 26–32 | 推荐、纠正、练习状态、局部修订与复测 |
| `results.py` | 33–44 | 类别构成、算法对照、转写、消融、样本与适用条件 |
| `systems.py` | 45、47–54 | 桌面端、异步事件、视频回放、处理时延与局限 |
| `art.py` | 通用 | 尺寸、字体、颜色、绘图元素、导出与检查 |
| `measurements.json` | 34–43、48、49、51–54 | 从已有核对记录整理的图表行，按论文显示精度保留 |
| `draw.py` | 入口 | 选择图号、检查绘图源码、导出和更新本地图件 |

图 3、25、46、55–62 沿用独立截图，尺寸和显示范围由 LaTeX 控制。图 27、31、49、50 中嵌入的截图、原片和原有的人脸裁剪来自 `figures/` 与 `figures/video/`。按比例放置，原文件不会被改写。

`measurements.json` 的键是图号，各行第一列是分组或行索引，其余列由相应图函数解包。构造案例、解析边界、计数示例和示意信号写在对应的函数中。图 34、37 等使用舍入前计算的差值，直接对显示到两位小数的得分相减可能相差 0.01 个百分点。图 38 的差值为本机转写减参考转写，只有完整和缺画面两种条件替换了文字。图 40 与图 41 分别表示缺失减完整、C2 减原 C。重新绘图不会重新训练模型或进行推理。

## 绘图环境与检查

若从压缩包或新仓库副本开始，请在包含 `artwork` 的目录执行以下命令。虚拟环境与本机相关，无需复制或提交。

```powershell
python -m venv --system-site-packages artwork/.venv
.\artwork\.venv\Scripts\python.exe -m pip install -r artwork/requirements.txt
```

本次导出使用 Python 3.14、Matplotlib 3.11、NumPy 2.5、Pillow 13 和本机安装的 `nature-figure` 检查脚本。若插件没有安装在标准缓存目录，请将环境变量 `FIGURE_TOOLS` 设为包含 `validate_figure.py` 的 `scripts` 目录。图中文字采用等线（DengXian）、Arial 和 DejaVu Sans。打开 SVG 时需有对应字体，跨机器查看建议用嵌入字体的 PDF。

白底、细线，灰色表示基线，蓝绿色突出 C2、反馈或改善，橙色标出风险、损失或错分。类别、分支和区间另用文字、形状或位置区分。具体含义见每幅图的图例及图注。

绘图坐标以 PDF 磅计，单栏 236.25 bp，通栏 495 bp。按 CVPR 中文模板的实测栏宽绘制，不另裁边。源检查器无法静态计算这些动态宽度，并会提示检查数学下标。多面板图先在最终尺寸上检查对齐，再导出 PDF、可编辑 SVG、360 dpi PNG 和 600 dpi TIFF。脚本检查 PDF 的最小文字、碰撞和 SVG 结构，并把记录写入输出目录的 `检查` 子目录。面板字母和层级标题大于普通刻度，SVG 报告会标出这些字号及与期刊栏宽的差异。截图内的原生像素文字需按原图单独查看。

完整性核对还应包含成稿中的图号、标签、图注、引用、嵌入图片和最终放置尺寸。改动数据时，请同时更新论文相关表格与结论，并复核样本、权重、差值方向和分母。
