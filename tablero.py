from piezas import *
import tablasPrimos

"Vamos a crear un codigo especial para cada posicion basado en el teorema fundamental de la aritmética"
primeros64primos = tablasPrimos.primeros64


nClaveDen =1
bClaveNum =1


"Primero creamos el tablero, este es una lista de 64 huecos en el que vamos a ir metiendo las piezas y se harán todos los movimientos"

tablero = [None]*64


"Creamos una función que establezca la posición inicial de las pieza en el tablero"

def posicion_inicial():
    global bClaveNum
    global nClaveDen

    "Creamos el tablero vacío"
    tablero = [libre]*64

    "Añadimos las piezas"
    tablero[0]= torreBlanca
    bClaveNum*=primeros64primos[0]**(torreBlanca-10)
    tablero[1]= caballoBlanco
    bClaveNum*=primeros64primos[1]**(caballoBlanco-10)
    tablero[2]= alfilBlanco
    bClaveNum*=primeros64primos[2]**(alfilBlanco-10)
    tablero[3]= reinaBlanca
    bClaveNum*=primeros64primos[3]**(reinaBlanca-10)
    tablero[4]= reyBlanco
    bClaveNum*=primeros64primos[4]**(reyBlanco-10)
    tablero[5]= alfilBlanco
    bClaveNum*=primeros64primos[5]**(alfilBlanco-10)
    tablero[6]= caballoBlanco
    bClaveNum*=primeros64primos[6]**(caballoBlanco-10)
    tablero[7]= torreBlanca
    bClaveNum*=primeros64primos[7]**(torreBlanca-10)

    for i in range(8,16):
        tablero[i]= peonBlanco
        bClaveNum*=primeros64primos[i]**(peonBlanco-10)
        tablero[i+40]= peonNegro
        nClaveDen*=primeros64primos[i+40]**(peonNegro-20)

    tablero[56]= torreNegra
    nClaveDen*=primeros64primos[56]**(torreNegra-20)
    tablero[57]= caballoNegro
    nClaveDen*=primeros64primos[57]**(caballoNegro-20)
    tablero[58]= alfilNegro
    nClaveDen*=primeros64primos[58]**(alfilNegro-20)
    tablero[59]= reinaNegra
    nClaveDen*=primeros64primos[59]**(reinaNegra-20)
    tablero[60]= reyNegro
    nClaveDen*=primeros64primos[60]**(reyNegro-20)
    tablero[61]= alfilNegro
    nClaveDen*=primeros64primos[61]**(alfilNegro-20)
    tablero[62]= caballoNegro
    nClaveDen*=primeros64primos[62]**(caballoNegro-20)
    tablero[63]= torreNegra
    nClaveDen*=primeros64primos[63]**(torreNegra-20)


    return tablero,bClaveNum,nClaveDen


    





