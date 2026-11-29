import math
from piezas import *
from reglas import *
import tablasEvaluacion


def sigmoid(x,rate,phase):
    return 1/(1+math.e**(rate*x-phase))


#DEVUELVE LA PUNTUACIÓN SOLO EN BASE A LAS PIEZAS
def evaluarEstatica(posicion):
    return posicion.puntos



#VERSIÓN 2 DE LA FUNCIÓN DE EVALUACIÓN
def evaluacionV2(posicion):
    p1 = posicion.puntos #puntuación basica de las piezas
    p2 = [0,0]           #movilidad 
    p3 = [0,0]           #Seguridad del rey
    color = posicion.turno
    tab = posicion.tablero
    casillaRey = tab.index(1+10*color)
    casillaReyEnemigo = tab.index(31-10*color)
    p3[color-1] = -len(posicion.clavadas(casillaRey,color))/4
    p3[2-color] = -len(posicion.clavadas(casillaReyEnemigo,3-color))/4

    for i in range(64):
        pieza = tab[i]
        colpieza = pieza//10
        if pieza!=0:
            if pieza%10 != 6 and pieza%10 != 1:
                fila = i//8
                poscol = (2-colpieza)*fila+(colpieza-1)*(7-fila)
                n = len(posicion.casillasAtPieza(tab[i],i,colpieza))
                p2[colpieza-1] += sigmoid(n,0.5,2.5)+0.15*poscol

            elif pieza%10 == 6:
                fila = i//8
                poscol = (2-colpieza)*fila+(colpieza-1)*(7-fila)
                p2[colpieza-1] += math.e**(poscol*0.4)/10
                for x in posicion.casillasAtPeon(i,colpieza):
                    if tab[x]//10==colpieza:
                        p2[colpieza-1] += 0.02
            else:
                for x in posicion.casillasAtRey(i):
                    if tab[x]//10 == colpieza:
                        p3[colpieza-1] += 0.01
                        if tab[x]%10 ==6:
                            p3[colpieza-1]+=0.08


    puntuacion = p1+p2[0]-p2[1]+p3[0]-p3[1]
    return round(puntuacion,3)





#VERSIÓN 3 DE LA FUNCION DE EVALUACIÓN USANDO LAS TABLAS DE EVALUACIÓN
tablaApertura = [None]*27
tablaFinal = [None]*27

def registro(pieza, apertura, final, signo):
    tablaApertura[pieza] = [signo*v for v in apertura]
    tablaFinal[pieza] = [signo*v for v in final]

for p,t in ((12,tablasEvaluacion.tablaEvaluacionReinaBlanca), (13,tablasEvaluacion.tablaEvaluacionAlfilBlanco),
            (14,tablasEvaluacion.tablaEvaluacionCaballoBlanco), (15,tablasEvaluacion.tablaEvaluacionTorreBlanca)):
    registro(p, t, t, 1)

for p,t in ((22,tablasEvaluacion.tablaEvaluacionReinaNegra), (23,tablasEvaluacion.tablaEvaluacionAlfilNegro),
            (24,tablasEvaluacion.tablaEvaluacionCaballoNegro), (25,tablasEvaluacion.tablaEvaluacionTorreNegra)):
    registro(p, t, t, -1)

registro(16, tablasEvaluacion.tablaEvaluacionPeonBlancoApertura, tablasEvaluacion.tablaEvaluacionPeonBlancoFinal, 1)
registro(26, tablasEvaluacion.tablaEvaluacionPeonNegroApertura,  tablasEvaluacion.tablaEvaluacionPeonNegroFinal, -1)
registro(11, tablasEvaluacion.tablaEvaluacionReyBlancoApertura,  tablasEvaluacion.tablaEvaluacionReyBlancoFinal, 1)
registro(21, tablasEvaluacion.tablaEvaluacionReyNegroApertura,   tablasEvaluacion.tablaEvaluacionReyNegroFinal, -1)

def evaluacionV3(posicion):
    peonesBlancos = [0]*8
    peonesNegros = [0]*8
    torresB = []
    torresN = []
    puntosApertura = puntosFinal = numeroPiezasNP = 0

    for i, pz in enumerate(posicion.tablero):
        if pz:
            if pz%10 != 6:
                numeroPiezasNP += 1
                if pz == 15:
                    torresB.append(i%8)
                elif pz == 25:
                    torresN.append(i%8)
            elif pz == 16:
                peonesBlancos[i%8] += 1
            else:
                peonesNegros[i%8] += 1
                
            puntosApertura += tablaApertura[pz][i]
            puntosFinal += tablaFinal[pz][i]

    doblados = 0
    for i in range(8):
        pB = peonesBlancos[i]
        pN = peonesNegros[i]
        if pB > 1: 
            doblados -= 0.18*(pB-1)
        if pN > 1: 
            doblados += 0.18*(pN-1)

    torres = 0
    for f in torresB:          # semi-abierta: no hay peón enemigo; abierta: sin peones
        if peonesBlancos[f] == 0:
            torres += 0.18
            if peonesNegros[f] == 0:
                torres += 0.18
    for f in torresN:
        if peonesNegros[f] == 0:
            torres -= 0.18
            if peonesBlancos[f] == 0:
                torres -= 0.18

    return ((numeroPiezasNP*puntosApertura + (16-numeroPiezasNP)*puntosFinal)/16000
            + posicion.puntos + doblados + torres)

