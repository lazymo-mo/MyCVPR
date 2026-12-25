# 观颜听语论文配图

直接编译根目录的 `SaliencyCN.tex` 即可得到带图论文。LaTeX 通过 `\paperdiagram{图名}` 读取 `figures/gyty-图名.pdf`。这些 PDF 是论文的插图素材，包含嵌入字体和原始图片。日常编译无需运行 Python。以前的同名 TikZ 源文件仍保留，当前正文使用这里生成的图件。

## 修改一幅图

在项目根目录打开 PowerShell。本机已在 `artwork/.venv` 配好绘图环境。下面先单独检查图 11 和图 22，查看输出后再执行第二条命令更新论文配图。

```powershell
.\artwork\.venv\Scripts\python.exe artwork/draw.py 11 22
.\artwork\.venv\Scripts\python.exe artwork/draw.py 11 22 --publish
```

省略图号即可重绘全部 58 幅。默认输出到项目旁的 `figure-review`，可用 `--out 路径` 指定其他位置。检查 `单图` 中的 PDF 和 `预览` 中的 PNG。仅当本次所有图件均通过检查，`--publish` 才会将它们复制到项目的 `figures` 目录。这个选项只更新本地文件。之后按平时的方式在 VS Code 里重新编译。

例如，图 11 由 `methods.py` 中的 `@figure(11,'c2-modules',221,True)` 注册，对应 `figures/gyty-c2-modules.pdf`。若要调整用词，请同时核对引用处的图注。可用矢量编辑器直接打开 SVG，在 `panel-a`、`panel-b` 等分组中编辑文字和线条。若希望下次重绘仍保留修改，请同步更新 Python 源码。

## 源文件与数据

| 文件 | 图号 | 内容 |
| --- | --- | --- |
| `overview.py` | 1–3、5–10 | 发言边界、用户纠正与改选、研究设计、系统架构、分歧与信息传递 |
| `methods.py` | 11–24 | Light-MER、L/H/T 读出、共识、条件复核、收益边界 |
| `branch-selection.json` | 14 及第 4.2 节选型表 | H 在两种训练规模下的开发集 Macro-F1（百分数），T 在七种组合与四种融合权重下的三折验证准则（原值）。两者均由冻结特征复算，只用于选型。 |
| `regulation.py` | 26、27、29–33 | 推荐、纠正、练习状态、局部修订与复测 |
| `support.py` | 28、46、47、49、50 | ECD-3 分层、活动改选、桌面练习与反馈对照、复测判据消融 |
| `results.py` | 34–45 | 类别构成、算法对照、转写、消融、样本与适用条件 |
| `systems.py` | 51、53–62 | 桌面端、异步事件、视频回放、处理时延、本人出镜与局限 |
| `art.py` | 通用 | 尺寸、字体、颜色、绘图元素、导出与检查 |
| `measurements.json` | 35–44、54、55、57–59、62 | 从已有核对记录整理的图表行，按论文显示精度保留 |
| `ecd3-counts.json`、`regulation-data.json` | 28、46、50 | 语料筛选计数、受控请求与调节机制回放结果 |
| `capture-practice.py` | 47–49 | 以同一个 C2 构造摘要驱动本机调节页，采集桌面截图 |
| `replay-on-camera.py` | 60、61 | 同句实测的本机复算、按时间点取帧与录音幅度计算 |
| `draw.py` | 入口 | 选择图号、检查绘图源码、导出和更新本地图件 |

图 4、25、48、52、63–70 使用独立截图，尺寸和显示范围由 LaTeX 控制。图 27、32、47、49、55、56、60、61 中嵌入的截图、原片和原有的人脸裁剪来自 `figures/`、`figures/practice/`、`figures/video/` 与 `figures/on-camera/`。按比例放置，原文件不会被改写。

`measurements.json` 的键是图号，各行第一列是分组或行索引，其余列由相应图函数解包。构造案例、解析边界、计数示例和示意信号写在对应的函数中。图 35、38 等使用舍入前计算的差值，直接对显示到两位小数的得分相减可能相差 0.01 个百分点。图 39 的差值为本机转写减参考转写，只有完整和缺画面两种条件替换了文字。图 41 与图 42 分别表示缺失减完整、C2 减原 C。重新绘图不会重新训练模型或进行推理。

## 第 8.3.6 节本人出镜实测

图 60 的四行按录制顺序排列。第 3、4 段来自同一份录像的两次发言。每行取原片本人音轨的 25%、50%、75% 处最邻近帧，以及发言完成后的逐句记录。`figures/on-camera/rms.json` 是 16 kHz 单声道录音按 512 点无重叠分窗所得的均方根幅度，四行使用同一纵轴。图 61 取文件复算与练习录像中的界面局部，复测分数用于流程演示。

重绘使用已裁好的图片和幅度数据。执行 `python artwork/draw.py 60 61` 即可，无需个人原片。仅在本机持有配套录像、程序和模型时才需要重新复算。从程序目录使用项目 Python 环境，分别传入原片目录和新的输出路径。

```powershell
python ../MyCVPR/artwork/replay-on-camera.py $originals $firstRun
python ../MyCVPR/artwork/replay-on-camera.py $originals $secondRun
python ../MyCVPR/artwork/replay-on-camera.py $originals $newCropFolder --panels
```

`$originals` 指向本机的 `真人原片` 文件夹，界面演示录像位于同级的 `剪辑素材`。前两次运行分别写入新的 JSONL 文件。按 `take` 和 `mode` 配对，比较转写、输入模态、L/H/T 分数、C2 方向与返回规则。表 33 的 HT 用未舍入的 H、T 分数逐类等权平均，完整输入另以自动转写核对。每轮 20 次推理共用四段原片，不扩充独立样本数。第三条命令只向新目录导出裁图与幅度，不运行模型。原始音视频、现场窗口全图与逐次推理记录保留在论文仓库外。

## 重现第 6.5 节桌面截图

以下命令在论文仓库根目录运行。`$python` 应指向安装了观颜听语依赖的 Python 解释器。桌面端与图形排版使用各自的环境。本机复验使用 Windows 11、Python 3.12.6、PySide6 6.8.3，程序版本与下节相同。

```powershell
$python = '..\人工智能\.venv\Scripts\python.exe'
& $python -B artwork/capture-practice.py --project '..\观颜听语' --out '../figure-review/practice'
```

脚本直接启动桌面项目的 Qt 调节页，在内存中创建空档案，关闭页面音频输出，使用本地引导。先用第 4 节的构造分数复算 R4，随后分别确认偏负向、改报紧张、改报紧张后手选任务拆解。最后一条路径按表 25 走三遍，对照后测 4 分且有帮助、4 分但更不舒服、7 分且有帮助。合计五次独立运行，任务拆解的第一条路径同时用于图 47、48 和 49。分数、操作和发言均由脚本给定，未调用在线模型。

输出中每个局部截图均有对应的 `-full.png` 整页和所在会话的 JSON 校验记录。核对界面状态后，图 48 取 `task-assess.png`，在论文中保存为 `figures/gyty-practice-assess.png`。其余 13 个局部截图同名存放在 `figures/practice/` 下。图 47 使用练习的 `-ready`、`-active` 和暂停对话，图 49 使用实际的 `-scores` 与 `-reply`。计时进度和整页中的时间戳会随运行改变。无需替换素材即可直接执行 `artwork/draw.py 47 49` 检查排版。

## 复核调节实验与语料统计

第 6.5 节的程序回放使用 Node.js 24 和[观颜听语本机集成版](https://github.com/dianxingaoshou/GuanYanTingYu/tree/a71034576070b0a5ceafca6d05232eb422c8271a)。在论文根目录运行下列命令。默认程序目录为论文仓库旁的 `观颜听语`，也可在 `--verify` 前传入程序根目录。

```powershell
node artwork/check-regulation.mjs --verify
```

脚本创建临时回环网关，拦截模型请求并返回固定内容。它核对六份请求中列出的策略与示范，遍历 256 组推荐输入，撤去生效的手选或档案偏好后再创建会话。矩阵的行是档案偏好，列是手选，顺序均为未指定、声音休息、感官引导、任务拆解。未指定两项时没有可撤去的设置，记为空值。表 25 从第 5 节的构造摘要开始，核对纠正、改选、调整、暂停、跳过、结算和重选各步的会话状态与版本号。复测回放用简化控件调用调节页的实际函数，比较 540 组输入对应的记录和提示，并将未跳过的 528 组按两项暂停判据交叉计数。去掉 `--verify` 可直接查看汇总。脚本不连接外部服务，不读取用户档案。论文中的一对真实 DeepSeek 回复来自 2026 年 12 月 18 日的虚构发言联测，未计入六份受控请求。

感受自述的配对分析复用上述 256 组输入。固定偏负向判断，对每种档案偏好与本次手选的组合，将不带自述的结果分别与十种预设自述的结果配对。各次手选均在刷新建议后给定。160 对比较中，两项都不变、仅建议改变、仅实际活动改变、二者都改变的对数依次为 136、18、0、6。各对共用参照，不另计样本。

第 8 节的程序测试按测试运行器的用例数统计。下列第一条命令选取 21 项（7、9、5 项），前两组也在附录的 39 项中。第二条运行完整的 85 项，已包含这两个子集。两条命令均从论文根目录运行，默认两个仓库相邻。

```powershell
node --test ../观颜听语/regulation/tests/c2-integration.test.js ../观颜听语/regulation/tests/checkin.test.js ../观颜听语/regulation/tests/support-guide.test.js
node --test "../观颜听语/regulation/tests/*.test.js"
```

图 28 的逐级排除条件依据[上游筛选脚本](https://github.com/li-111111/emotion-regulation-studio/blob/deac0fdc3a5dc4855098f31f7cea58b50f676b93/tools/screen-support.mjs)。本仓库只保留汇总计数。可将 [Wang 等的论文](https://www.jmir.org/2026/1/e95603/)公开的 Multimedia Appendix 9 保存在仓库外，向下列命令传入 ZIP 或其中 JSON 的路径。脚本核对原文件 SHA-256 并复算九组计数，不打印对话、人员标识或抽查原句。27 组问答的人工核读与 13 类策略的编写归属上游[资料筛选记录](https://github.com/li-111111/emotion-regulation-studio/blob/deac0fdc3a5dc4855098f31f7cea58b50f676b93/reports/support-materials.md)。

```powershell
python artwork/check-ecd3.py '../jmir_v28i1e95603_app9.zip'
.\artwork\.venv\Scripts\python.exe artwork/draw.py 28 46 47
```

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
