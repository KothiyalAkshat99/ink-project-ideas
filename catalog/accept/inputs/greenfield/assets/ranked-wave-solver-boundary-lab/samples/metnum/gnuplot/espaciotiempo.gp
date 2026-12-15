# espaciotiempo.gp -- diagrama espacio-tiempo a partir de la matriz (L. Ferrer, 2022)
# lo hacía con la salida del Fortran (una fila por paso); con el programa nuevo quiero directamente un PNG
set view map
set palette defined (-1 'blue', 0 'white', 1 'red')
set cbrange [-1:1]
set xlabel 'x (punto de malla)'
set ylabel 'paso de tiempo'
plot 'espaciotiempo.dat' matrix with image
pause -1
