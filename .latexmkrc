# 强制使用 XeLaTeX 编译（中文模板依赖 ctex + 中文字体）
# Overleaf 会自动读取本文件，无需在菜单里手动切换编译器
$pdf_mode = 5;
$xelatex = 'xelatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
