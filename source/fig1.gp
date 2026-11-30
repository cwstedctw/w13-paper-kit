# 圖 1：散點圖（每一點＝一個人）＋一條趨勢線（迴歸線）
# 讀：output/fig1_points.dat、fig1_line.dat、fig1_labels.gp（analyze.py 產生）
# 寫：output/fig1.png
# build.py 會在 output/ 資料夾裡執行這支，所以下面的檔名都從 output/ 算起。
# 圖裡的字用英文：中文字型每台電腦不同，先求圖出得來（W12 的做法）。

set encoding utf8
load 'fig1_labels.gp'
set terminal pngcairo size 1500,1000 font 'Arial,26'
set output 'fig1.png'

set title ttl
set xlabel xlab
set ylabel ylab
set grid
set key off
set yrange [ylo:yhi]
set offsets graph 0.05, graph 0.05, 0, 0

plot 'fig1_points.dat' using 1:2 with points pt 7 ps 2.2 lc rgb '#1f6f8b', \
     'fig1_line.dat'   using 1:2 with lines lw 4 lc rgb '#d55e00'

set output
