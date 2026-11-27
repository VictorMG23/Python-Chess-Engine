from piezas import *
from reglas import *
from evaluaciones import *

#Orden de preferencia de piezas
ordenPieza = {
    6 : 1,
    4 : 2,
    3 : 3,
    2 : 4,
    5 : 5,
    1 : 6
}

#Orden 1: Ordena según sea captura o no, luego la centralidad con respecto a las columnas del origen y por úlimo el tipo de pieza

def ordenarV1(posicion,movimientos):
    movimientos.sort(key=lambda x: 
                        (100  if posicion.tablero[x[2]]==0 
                        else (puntuacionPiezas(x[0])-puntuacionPiezas(posicion.tablero[x[2]])),
                        abs(x[1]%8-3.5)+abs(x[1]//8-3.5),
                        ordenPieza[x[0]%10],
                        ))
    return movimientos

#Orden 2: Ordena según la puntuación obtenida tras respuesta rival
nuevosnodos = 0
def minimaxOrden(posicion, profundidad):
    global nuevosnodos
    nuevosnodos+=1
    movLeg = posicion.movLegales()

    if len(movLeg) == 0:
        if posicion.jaque:
            return -1000 if posicion.turno == 1 else 1000
        return 0

    if profundidad == 0:
        return evaluacionV2(posicion)

    if posicion.turno == 1:
        valor = -float("inf")
        for pieza, origen, destino,prom in movLeg:
            posicion.mover(origen, destino, prom)
            valor = max(valor,minimaxOrden(posicion, profundidad - 1))
            posicion.deshacerMovimiento()
        return valor
    else:
        valor = float("inf")
        for pieza, origen, destino, prom in movLeg:
            posicion.mover(origen, destino, prom)
            valor = min(valor,minimaxOrden(posicion, profundidad - 1))
            posicion.deshacerMovimiento()
        return valor

def ordenarV2(posicion,movimientos):
    color = posicion.turno
    listamovs = []
    for m in movimientos:
        posicion.mover(m[1],m[2],m[3])
        listamovs.append([m,minimaxOrden(posicion,1)])
        posicion.deshacerMovimiento()

    listamovs.sort(key=lambda x:
                     x[1],reverse = (color==1))
    
    return [x[0] for x in listamovs]







# Orden3 : Jaques -> capturas -> ataques

def ordenarV3(posicion,movimientos):
    listamovs = []
    for p,o,d,r in movimientos:
        capturavalor = 1000
        capturadiferencia = 1000
        if posicion.tablero[d]//10 != 0:
            capturavalor = -puntuacionPiezas(posicion.tablero[d])
            capturadiferencia = puntuacionPiezas(p)-capturavalor
        posicion.mover(o,d,r)
        j=0
        if posicion.jaque:
            j=-1
        numCAt = 0
        cAt = posicion.casillasAtacadas()
        for _,_,cas in cAt:
            for ca in cas:
                if posicion.tablero[ca]//10 == 3-posicion.turno:
                    numCAt+=puntuacionPiezas(posicion.tablero[ca])
        listamovs.append([[p,o,d,r],j,capturavalor,capturadiferencia,numCAt])
        posicion.deshacerMovimiento()
    listamovs.sort(key=lambda x: (
                   x[1],
                   x[2],
                   x[3],
                   -x[4],
                   abs(x[0][1]%8-3.5)+abs(x[0][1]//8-3.5),  
                   -(x[0][2]//8-x[0][1]//8)*(-1)**(x[0][0]//10+1),   
                   ordenPieza[x[0][0]%10]))
    return [x[0] for x in listamovs]





#Ordenar según la mejora instantánea de la posición como V2 pero 1 nivel menor
def ordenarV4(posicion,movimientos):
    listamovs = []
    for p,o,d,r in movimientos:
        posicion.mover(o,d,r)
        evalV4 = evaluacionV2(posicion)
        posicion.deshacerMovimiento()
        listamovs.append([[p,o,d,r],evalV4])
    return [x[0] for x in listamovs]

    

def ordenarV5(posicion,movimientos,mA,semiturno):
    listamovs = []
    km0,km1 = mA.get(semiturno,[None,None])

    for p,o,d,r in movimientos:
        valor1 = 0
        valor2 = 0
        if posicion.tablero[d]!=0:
            valor = puntuacionPiezas(posicion.tablero[d])-(puntuacionPiezas(posicion.tablero[o]))
            valor1 = -max(valor,0)
            valor2 = -min(valor,0)
        posicion.mover(o,d,r)
        gratis = not posicion.jaqueACasilla(d,p//10)
        if gratis:
            g = -1
        if not gratis:
            g=0
        
        j=0
        if posicion.jaque:
            j=-1
        if [p,o,d,r] == km0:
            nmA = -2
        elif [p,o,d,r] == km1:
            nmA = -1
        else:
            nmA = 0
        listamovs.append([[p,o,d,r],valor1,-puntuacionPiezas(r),nmA,g,j,valor2])
        posicion.deshacerMovimiento()
    listamovs.sort(key=lambda x: (
                   x[1],
                   x[2],
                   x[3],
                   x[4],
                   x[5],
                   x[6],
                   abs(x[0][1]%8-3.5)+abs(x[0][1]//8-3.5),  
                   -(x[0][2]//8-x[0][1]//8)*(-1)**(x[0][0]//10+1),   
                   ordenPieza[x[0][0]%10]))
    return [x[0] for x in listamovs]



#ORDEN = JAQUE DECUBIERTO -> PROMOCIÓN -> CAPTURA MÁS ALTA -> MOVIMIENTOS ASESINOS -> JAQUE -> CENTRALIDAD
def ordenarV6(posicion, movimientos, mA, hA, semiturno):

    ma0, ma1 = mA.get(semiturno, [None, None])
    tab = posicion.tablero
    enemigo = 3 - posicion.turno

    def claveV6(m):
        pieza, origen, destino, prom = m
        captura = puntuacionPiezas(tab[destino])

        posicion.mover(origen, destino, prom)
        jaque = posicion.jaque
        descubierto = jaque and posicion.jaquedescubierto(posicion.reyes[enemigo - 1], origen, enemigo)
        posicion.deshacerMovimiento()

        return (
            -1 if descubierto else 0,
            -puntuacionPiezas(prom),                                      # promoción (reina primero)
            -(10 * captura - puntuacionPiezas(pieza)) if captura else 0,  
            -1 if (m == ma0 or m == ma1) else 0,                          # asesinos
            -1 if jaque else 0,
            -hA.get((pieza,destino),0),
            abs(destino % 8 - 3.5) + abs(destino // 8 - 3.5),             # centralidad del destino
        )

    movimientos.sort(key=claveV6)
    return movimientos