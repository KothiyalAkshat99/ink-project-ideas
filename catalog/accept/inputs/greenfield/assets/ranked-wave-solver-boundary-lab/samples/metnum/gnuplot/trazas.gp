# trazas.gp -- lo que uso en clase para las trazas de sensores (L. Ferrer)
set datafile separator ','
set key autotitle columnhead
set xlabel 't'
set ylabel 'u'
set grid
plot 'sensor_x0.3000.csv' using 1:2 with lines lw 2, \
     'sensor_x0.7000.csv' using 1:2 with lines lw 2
pause -1
