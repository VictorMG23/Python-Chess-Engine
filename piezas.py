"Para señalar las distintas piezas del tablero, asignamos números a cada pieza. Si una casilla está libre, se representa como 0"

libre = 0

"Las piezas blancas las representamos con un 1 delante. Solo hay 6 tipos de piezas distintas, esto es, los 8 peones están representados por el mismo número y así con el resto"

peonBlanco = 16
reyBlanco = 11
reinaBlanca = 12
alfilBlanco = 13
caballoBlanco = 14
torreBlanca = 15

"Hacemos lo mismo para las piezas negras"

peonNegro = 26
reyNegro = 21
reinaNegra= 22
alfilNegro = 23
caballoNegro = 24
torreNegra = 25

"Observamos que el color de las piezas depende del número inicial."
"Para hallarlo siempre podemos tomar mod 10 y averiguar"

blanco= 1
negro= 2

def puntuacionPiezas(pieza):
    if pieza%10 ==6:
        return 1
    if pieza%10 ==5:
        return 5
    if pieza%10 ==4:
        return 3
    if pieza%10 ==3:
        return 3
    if pieza%10 ==2:
        return 9
    if pieza%10 ==1:
        return 0
    if pieza%10 ==0:
        return 0
    