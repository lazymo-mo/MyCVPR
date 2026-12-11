# 无论 Overleaf 的 Compiler 选项是 pdfLaTeX 还是 XeLaTeX，都强制用 xelatex 实际编译
# 中文模板依赖 ctex + 中文字体，用 pdfLaTeX 必定失败（unihei73 等字体报错）
$pdf_mode = 5;
$pdflatex = 'xelatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
$xelatex  = 'xelatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
