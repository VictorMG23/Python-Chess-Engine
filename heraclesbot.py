from piezas import *
from tablero import *
from reglas import *
import orderings
from evaluaciones import *
import math
import time

    

#SE CREAN LAS DISTINTAS VARIABLES ESTADISTICAS PARA EL BOT ASÍ COMO LOS MOVIMIENTOS ASESINOS Y LA TABLA DE TRANSPOSICIONES
nodos = 0
consultasTT = 0
aciertosTT = 0
tablaTransposiciones = {}
movimientosAsesinos = {}
historiaAsesina = {}
abortado = False

#FUNCION DE RELAJACIÓN DE LA POSICIÓN PARA NO QUEDAR PARADO EN UNA SEQUENCIA DE CAPTURAS
def relajar(posicion,alpha,beta,funcionevaluadora,profRelajacion,nivelProfundidad):
    global nodos

    nodos += 1
    color = posicion.turno
    enjaque = posicion.jaque
    movimientos = posicion.movLegales()

    #SI ES MATE O AHOGADO DEVOLVEMOS EL RESULTADO
    if len(movimientos)==0:
        if enjaque:
            return (1000-nivelProfundidad)*(-1)**color
        else:
            return 0

    #EVALUAMOS LA POSICIÓN
    valor = funcionevaluadora(posicion)
    tab = posicion.tablero

    #SI HEMOS LLEGADO AL FINAL DE LA SEQUENCIA O NOS HEMOS PARADO ANTES DEVOLVEMOS EL VALOR
    if profRelajacion == 0:
        return valor

    #EN CASO DE JAQUE SE INVESTIGA CUALQUIER MOVIMIENTO
    if enjaque:
        movCandidatos = movimientos
        mejor = -float("inf") if color == 1 else float("inf")

    #SI NO ES JAQUE, SOLO INVESTIGAMOS CAPTURAS Y ACTUALIZAMOS LOS RESULTADOS
    else:
        if color ==1:
            if valor >= beta: 
                return valor
            if valor > alpha:
                alpha = valor
        else:
            if valor <= alpha:
                return valor
            if valor < beta:
                beta = valor

        movCandidatos = [m for m in movimientos if tab[m[2]]!=0 or m[3]!=0 ]
        mejor = valor

        #ORDENAMOS LOS MOVIMIENTOS SEGÚN CAPTUREN O CORONEN
        movCandidatos.sort(key = lambda m: -(puntuacionPiezas(tab[m[2]])+puntuacionPiezas(m[3])-puntuacionPiezas(m[0])))

    #NOS MOVEMOS POR TODOS LOS MOVIMIENTOS CANDIDATOS
    for _,origen,destino,prom in movCandidatos:

        posicion.mover(origen,destino,prom)
        v = relajar(posicion,alpha,beta,funcionevaluadora,profRelajacion-1,nivelProfundidad+1)
        posicion.deshacerMovimiento()

        #ACTUALIZAMOS RESULTADOS E INTERVALOS
        if color ==1:
            if v > mejor:
                mejor = v
            if v > alpha:
                alpha = mejor
        else:
            if v < mejor:
                mejor = v
            if v < beta:
                beta = mejor

        #NOS SALIMOS SI PODAMOS
        if alpha>=beta:
            break

    return mejor

#VALORES QUE SE UTILIZAN EN LA TABLA DE TRANSPOSICIONES
def ttvalores(v, ply):
    if v > 900: return v + ply
    if v < -900: return v - ply
    return v

#ALGORITMO DE BÚSQUEDA UTILIZANDO LA PODA ALPHA-BETA
def alphaBeta(posicion, profundidad, alpha, beta, profOr,distMate,funcionevaluadora,historial,listaVariaciones,limiteMov,limitetiempo,comp,exclmov):
    global nodos
    global consultasTT
    global aciertosTT
    global ext
    global abortado
    nodos +=1

    #EXTRAEMOS LOS DATOS
    color = posicion.turno
    alphaOriginal = alpha
    betaOriginal = beta
    movimientos = []
    posibleMov = []

    #COMPROBAMOS SI ESTAMOS EN UNA POSICIÓN YA VISTA, UTILIZAMOS LA CLAVE DE LA POSICIÓN
    clave = posicion.clave()
    consultasTT+=1
    existenciaClave = tablaTransposiciones.get(clave)

    #PEDIMOS LOS MOVIMIENTOS LEGALES
    movimientos = posicion.movLegales()

    #EN PRIMER LUGAR CONSIDERAMOS EL CASO BASE

    #TABLAS POR REPETICIÓN O REGLA DE LOS 50 MOVIMIENTOS
    if historial.get(clave,0)>=3 or posicion.mov50==100:  
        
        #CALCULAMOS PRIMERO SI ES JAQUE MATE O REY AHOGADO
        if len(movimientos) == 0:
            if posicion.jaque:
                profMate = profOr-profundidad
                valor = +(1000-(profMate))*(-1)**(color)
            else:
                valor = 0

            #AÑADIMOS EL RESULTADO A LA TABLA DE TRANSPOSICIONES
            tablaTransposiciones[clave] = [
                profundidad,
                ttvalores(valor,profOr-profundidad),
                "EXACTO",
                [],
            ]
            return [valor,[]]
        else:
            return [0,[]]

    #EN CASO DE NO SER TABLAS POR REPETICIÓN O POR 50 MOVIMIENTOS
    else:

        #SI YA HABÍAMOS BUSCADO ANTES ESTA POSICIÓN PODEMOS DEVOLVER EL RESULTADO O ACTUALIZAR LOS PARÁMETROS DEPENDIENDO DE LA PROFUNDIDAD
        if existenciaClave != None:
            aciertosTT +=1
            prof0, valor0, tipo, mov0 = existenciaClave
            nuevoValor = valor0
            if valor0 >900:
                nuevoValor = valor0-(profOr-profundidad)
            if valor0< -900:
                nuevoValor = valor0+(profOr-profundidad)
            if prof0 >= profundidad:
                if tipo == "EXACTO":
                    return [nuevoValor,mov0]
                elif tipo == "COTA SUPERIOR":
                    beta = min(beta,nuevoValor)
                elif tipo == "COTA INFERIOR":
                    alpha = max(alpha,nuevoValor)
                if alpha>=beta:
                    return [nuevoValor, mov0]
            elif mov0 != []:
                posibleMov = mov0


        #SI LLEGAMOS A UNA HOJA EVALUAMOS LA POSICIÓN CON LA FUNCIÓN EVALUADORA Y AÑADIMOS EL RESULTADO A LA TABLA DE TRANSPOSICIONES
        if profundidad == 0:

            #APLICAMOS LA RELAJACIÓN DE LA POSICION
            valor = relajar(posicion,alpha,beta,funcionevaluadora,8,profOr)



            if existenciaClave is None or existenciaClave[0]<=0:

                if valor <= alpha:
                    tipoHoja = "COTA SUPERIOR"
                elif valor >= beta:
                    tipoHoja = "COTA INFERIOR"
                else:
                    tipoHoja = "EXACTO"

                tablaTransposiciones[posicion.clave()] = [
                     0,
                    valor,
                    tipoHoja,
                    []
                ]
            return [valor,[]]


        #CALCULAMOS SI ES JAQUE MATE O REY AHOGADO Y AÑADIMOS EL RESULTADO A LA TABLA
        if len(movimientos) == 0:
            if posicion.jaque:
                profMate = profOr-profundidad
                valor = +(1000-(profMate))*(-1)**(color)
            else:
                valor = 0
            
            tablaTransposiciones[clave] = [
                profundidad,
                ttvalores(valor,profOr-profundidad),
                "EXACTO",
                [],
            ]
            return [valor,[]]
    
    #EN CASO DE SER UNA PARTIDA, (COMP LO CONTROLA) Y SOLO TENER UN MOVIMIENTO QUE HACER, LO DEVUELVE DIRECTAMENTE SIN BUSCAR SU EVALUACIÓN
    if comp and len(movimientos)==1 and profundidad==profOr:
        return ["Forzado",movimientos[0]]

    #SI YA HABÍAMOS ENCONTRADO A MENOR PROFUNDIDAD PARAMOS LA BÚSQUEDA POR ESTA RAMA Y DEVOLVEMOS 0
    if distMate ==0:
        return [0,[]]

    #ORDENAMOS LOS MOVIMIENTOS CON NUESTRA FUNCIÓN DE ORDENACIÓN
    movimientos = orderings.ordenarV6(posicion,movimientos,movimientosAsesinos,historiaAsesina,profOr-profundidad)

    #SI TENEMOS UN MOVIMIENTO GUARDADO DE LA TABLA DE TRANSPOSICIONES, LO HACEMOS PRIMERO Y DESPLAZAMOS EL RESTO
    if posibleMov !=[]:
        movimientos.remove(posibleMov[0])
        movimientos.insert(0,posibleMov[0])

    #SI RECIBIMOS UNA LISTA DE VARIANTES PRINCIPALES A PROBAR, REALIZAMOS EN PRIMER LUGAR ESOS MOVIMIENTOS
    variaciones =listaVariaciones
    variaciones.reverse()
    for x in variaciones:
        if x!=[] and x[0] in movimientos:
            movimientos.remove(x[0])
            movimientos.insert(0,x[0])

    #SI ES UNA PARTIDA Y QUEREMOS NO HACER ALGUNA VARIANTE EN PARTICULAR LA QUITAMOS
    if comp and profundidad ==profOr:
        # print(exclmov,profundidad,profOr)
        for x in exclmov:
            if x!=[]:
                movimientos.remove(x[0])

    #COMENZAMOS EL ALGORITMO DE BÚSQUEDA Y RESETEAMOS LOS CONTADORES
    nuevadistMate = distMate
    contadordeorden = 0

    #AQUÍ ALMACENAMOS LOS MOVIMIENTOS DE LA VARIACIÓN GANADORA
    maxMov =[]                    

    #SI JUEGAN BLANCAS
    if color == 1:

        #RESETEAMOS EL VALOR EN -INFINITO
        valor = -float("inf")

        #CONSIDERAMOS LOS MOVIMIENTOS PARA HACER
        for pieza, origen, destino, prom  in movimientos:

            #SI YA NOS HEMOS PASADO DEL TIEMPO DISPONIBLE ROMPEMOS EL BUCLE
            if time.perf_counter() > limitetiempo:
                abortado=True
                break

            #GUARDAMOS LA POSICIÓN EN EL HISTORIAL DE JUGADAS
            posicion.mover(origen, destino,prom)
            nuevaclave = posicion.clave()
            historial[nuevaclave] = historial.get(nuevaclave,0)+1

            #AÑADIMOS LOS MOVIMIENTOS DE LAS VARIANTES ANTERIORES PARA SEGUIR BUSCANDO EN LOS SIGUIENTES NIVELES
            seguimientos = []
            for x in listaVariaciones:
                if x!=[] and [pieza,origen,destino,prom] == x[0]:
                    seguimientos =[x[1:]]

            #EN CASO DE QUE HAYAMOS CAPTURADO O SU REY SE HAYA MOVIDO POR JAQUE, EXPANDIMOS EL ÁRBOL
            valorHijo, l = alphaBeta(posicion,profundidad-1,alpha,beta,profOr,nuevadistMate-1,funcionevaluadora,historial,seguimientos,limiteMov,limitetiempo,comp,[])

            #DESHACEMOS LA POSICIÓN Y LA ELIMINAMOS DEL HISTORIAL
            posicion.deshacerMovimiento()
            historial[nuevaclave]-=1

            #SI EL TIEMPO PARA BUSCAR SE HA CUMPLIDO EN NIVELES INFERIORES, SALIMOS DEL BUCLE
            if abortado:
                break

            #SI HA ENCONTRADO MATE PARA BLANCAS, CALCULA LA NUEVA DISTANCIA A MATE DESDE ESTA POSICIÓN
            if valorHijo >900:
                nuevadistMate = 1000-valorHijo-profOr+profundidad

            #EN CASO DE TENER UNA MEJOE EVALUACIÓN QUE OTRO MOVIMIENTO BUSCADO, SUSTITUIMOS LA VARIANTE
            if valorHijo>valor:
                maxMov =[[pieza,origen,destino,prom]]
                maxMov.extend(l)
                valor = valorHijo

            #ACTUALIZAMOS LOS PARÁMETROS Y EN SU CASO PODAMOS LA RAMA
            alpha = max(alpha, valor)
            if alpha >= beta:

                #EN CASO DE PODAR AÑADIMOS EL MOVIMIENTO DE PODA A LOS MOVIMIENTOS ASESINOS PARA LA ORDENACIÓN POSTERIOR
                if posicion.tablero[destino] == 0 and prom == 0:
                    k = profOr-profundidad
                    if k not in movimientosAsesinos.keys():
                        movimientosAsesinos[k] =[None,None]
                    if movimientosAsesinos[k][0] != [pieza,origen,destino,prom]:
                        movimientosAsesinos[k][1] = movimientosAsesinos[k][0]
                        movimientosAsesinos[k][0] = [pieza,origen,destino,prom]

                    historiaAsesina[(pieza,destino)] = historiaAsesina.get((pieza,destino),0)+profundidad**2

                break

            #SI NOS PASAMOS DEL LÍMITE DE MOVIMIENTOS POR NIVEL, SALIMOS DEL BUCLE
            if contadordeorden>=limiteMov:
                break
            contadordeorden+=1

        #EN CASO DE SALIRNOS POR TIEMPO, DEVOLVEMOS 0 Y LISTA VACÍA
        if abortado:
            return [0,[]]

        #AÑADIMOS LA POSICIÓN CON LA VARIANTE CALCULADA Y LE AÑADIMOS EL TIPO DE COTA SEGÚN HAYAMOS MEJORADO EL VALOR
        tipo = ""
        if valor <= alphaOriginal:
            tipo = "COTA SUPERIOR"
        elif valor >= betaOriginal:
            tipo = "COTA INFERIOR"
        else:
            tipo = "EXACTO"
        tablaTransposiciones[posicion.clave()] = [
            profundidad, 
            ttvalores(valor,profOr-profundidad), 
            tipo,
            maxMov,
        ]

        #DEVOLVEMOS LA EVALUACIÓN DE LA POSICIÓN JUNTO CON LA VARIANTE 
        return [valor,maxMov]

    #SI JUEGAN NEGRAS
    else:

        #RESETEAMOS EL VALOR EN +INFINITO
        valor = float("inf")

        #CONSIDERAMOS LOS MOVIMIENTOS PARA HACER
        for pieza, origen, destino,prom in movimientos:

            #SI YA NOS HEMOS PASADO DE TIEMPO ROMPEMOS EL BUCLE
            if time.perf_counter()>limitetiempo:
                abortado =True
                break

            #GUARDAMOS LA POSICIÓN EN EL HISTORIAL DE JUGADAS
            posicion.mover(origen, destino,prom)
            nuevaclave = posicion.clave()
            historial[nuevaclave] = historial.get(nuevaclave,0)+1

            #AÑADIMOS LOS MOVIMIENTOS DE LAS VARIANTES ANTERIORES PARA SEGUIR BUSCANDO EN LOS SIGUIENTES NIVELES
            seguimientos = []
            for x in listaVariaciones:
                if x!=[] and [pieza,origen,destino,prom] == x[0]:

                    seguimientos =[x[1:]]

            #EN CASO DE QUE HAYAMOS CAPTURADO O SU REY SE HAYA MOVIDO POR JAQUE, EXPANDIMOS EL ÁRBOL
            valorHijo, l = alphaBeta(posicion,profundidad-1,alpha,beta,profOr,nuevadistMate-1,funcionevaluadora,historial,seguimientos,limiteMov,limitetiempo,comp,[])
            
            #DESHACEMOS LA POSICIÓN Y LA ELIMINAMOS DEL HISTORIAL            
            posicion.deshacerMovimiento()
            historial[nuevaclave]-=1

            #SI EL TIEMPO PARA BUSCAR SE HA CUMPLIDO EN NIVELES INFERIORES, SALIMOS DEL BUCLE           
            if abortado:
                break

            #SI HA ENCONTRADO MATE PARA NEGRAS, CALCULA LA NUEVA DISTANCIA A MATE DESDE ESTA POSICIÓN
            if valorHijo <-900:
                nuevadistMate = valorHijo+1000-profOr+profundidad

            #EN CASO DE TENER UNA MEJOE EVALUACIÓN QUE OTRO MOVIMIENTO BUSCADO, SUSTITUIMOS LA VARIANTE
            if valorHijo<valor:
                maxMov = [[pieza,origen,destino,prom]]
                maxMov.extend(l)
                valor = valorHijo

            #ACTUALIZAMOS LOS PARÁMETROS Y EN SU CASO PODAMOS LA RAMA          
            beta = min(beta, valor)
            if alpha >= beta:

                #EN CASO DE PODAR AÑADIMOS EL MOVIMIENTO DE PODA A LOS MOVIMIENTOS ASESINOS PARA LA ORDENACIÓN POSTERIOR
                if posicion.tablero[destino] == 0 and prom == 0:
                    k = profOr-profundidad
                    if k not in movimientosAsesinos.keys():
                        movimientosAsesinos[k] =[None,None]
                    if movimientosAsesinos[k][0] != [pieza,origen,destino,prom]:
                        movimientosAsesinos[k][1] = movimientosAsesinos[k][0]
                        movimientosAsesinos[k][0] = [pieza,origen,destino,prom]

                    historiaAsesina[(pieza,destino)] = historiaAsesina.get((pieza,destino),0)+profundidad**2

                break

            #SI NOS PASAMOS DEL LÍMITE DE MOVIMIENTOS POR NIVEL, SALIMOS DEL BUCLE
            if contadordeorden>=limiteMov:
                break
            contadordeorden+=1

        #EN CASO DE SALIRNOS POR TIEMPO, DEVOLVEMOS 0 Y LISTA VACÍA
        if abortado:
            return [0,[]]


        #AÑADIMOS LA POSICIÓN CON LA VARIANTE CALCULADA Y LE AÑADIMOS EL TIPO DE COTA SEGÚN HAYAMOS MEJORADO EL VALOR
        tipo = ""
        if valor <= alphaOriginal:
            tipo = "COTA SUPERIOR"
        elif valor >= betaOriginal:
            tipo = "COTA INFERIOR"
        else:
            tipo = "EXACTO"
        tablaTransposiciones[posicion.clave()] = [
            profundidad,
            ttvalores(valor,profOr-profundidad),
            tipo,
            maxMov,
        ]

        #DEVOLVEMOS LA EVALUACIÓN DE LA POSICIÓN JUNTO CON LA VARIANTE 
        return [valor,maxMov]

#ESTA FUNCIÓN DEVUELVE LA EVALUACIÓN POR ALPHA-BETA DADOS LOS PARÁMETROS
def evaluacionAlphaBeta(posicion,profundidad,funcionevaluadora,listaVariaciones,limiteMov,limitetiempo,comp,exclmov):
    historial = {posicion.clave():1}
    return alphaBeta(posicion,profundidad,-float("inf"),float("inf"),profundidad,float("inf"),funcionevaluadora,historial,listaVariaciones,limiteMov,limitetiempo,comp,exclmov)

#ESTA FUNCIÓN CALCULA LA EVALUACIÓN POR PROFUNDIZACIÓN ITERATIVA CON PASO 1 Y 1 VARIANTE
def profiterativa1(tiempo, pos, profmax):
    global abortado

    #DAMOS EL TIEMPO LÍMITE DE BÚSQUEDA
    tinicial = time.perf_counter()
    limite = tinicial+tiempo

    #ANOTAMOS EL MEJOR MOVIMIENTOS CON SU VARIACIÓN Y A LA PROFUNDIDAD QUE LLEGA
    mejormov= None
    variacion = []
    mprof = 0


    for i in range(1,profmax+1):
        abortado = False
        ev,var = evaluacionAlphaBeta(pos,i,evaluacionV2,variacion,100,float("inf") if i==1 else limite)
        if abortado:
            break
        variacion = var
        mejormov = [ev,variacion]
        mprof=i

        #SI NOS SALIMOS DEL LÍMITE DE TIEMPO SE ROMPE EL BUCLE
        if time.perf_counter()>limite:
            break

        #NO APUNTAMOS NUEVAS VARIANTES A NO SER QUE SEAN BÚSQUEDAS COMPLETAS
        mejormov = [ev,variacion]
        mprof=i
    
    return mprof,mejormov

#ESTA FUNCIÓN CALCULA LA EVALUACIÓN POR PROFUNDIZACIÓN ITERATIVA CON PASO K1 Y NÚMEO DE VARIANTES K2. 
def profiterativak(tiempo,funcevaluadora, pos, profmax,k1,k2,pinicio,comp):

    #PEDIMOS QUE LA PRODUNDIDAD A LA QUE SE EMPIECE A BUSCAR SEA MAYOR QUE LA MÁXIMA QUE SE PIDE
    if profmax<pinicio:
        raise Exception("PROFUNDIDAD MÁXIMA MENOR QUE INICIAL")
    
    global abortado
    global tablaTransposiciones

    #CALCULAMOS EL TIEMPO LÍMITE
    tinicial = time.perf_counter()
    limite = tinicial+tiempo

    #APUNTAMOS LAS EVALUACIONES Y SUS VARIANTES EN LISTAS
    mejormov= None
    listavariaciones = [[]]*k2
    listevs=[[]]*k2
    mprof = 0


    ini = profmax%k1
    r =profmax//k1

    #COPIAMOS LA TABLA DE TRANSPOSICIONES PARA PODER MANEJAR LAS VARIANTES SECUNDARIAS
    tttemporal = tablaTransposiciones.copy()

    for i in range(0,r+1):
        prof=ini+i*k1
        if prof>=pinicio:
            abortado = False
            tablaTransposiciones = tttemporal.copy()
            ev,var1 = evaluacionAlphaBeta(pos,prof,funcevaluadora,listavariaciones.copy(),100,float("inf") if prof in range(1,k1+1) else limite,comp,[])

            #SALIMOS DLE BUCLE SI SE NOS HA ACABADO EL TIEMPO
            if abortado:
                break
            tttemporal = tablaTransposiciones.copy()
            tablaTransposiciones.clear()

            listavariaciones[0] = var1
            listevs[0]=ev
    
            mejormov = [listevs,listavariaciones]
            mprof=prof

            #SI ES FORZADO EL MOVIMIENTO LO DEVOLVEMOS DIRECTAMENTE SI ES UNA PARTIDA
            if ev == "Forzado" and comp:
                break

            #SI ES LA PROFUNDIDAD MÁXIMA NO HACE FALTA QUE CALCULE EL RESTO DE VARIANTES
            if prof == profmax:
                break

            #HAY QUE HACER TANTAS VARIANTES COMO INDICADA, PARA ELLO ELIMINAMOS LAS QUE YA TENEMOS DE LOS MOVIMIENTOS DISPONIBLES
            for k in range(1,k2):
                evK,vark = evaluacionAlphaBeta(pos,prof,funcevaluadora,listavariaciones.copy(),100,float("inf") if prof in range(1,k1+1) else limite,comp,listavariaciones[:k])
                tablaTransposiciones.clear()

                #SI SE HA ACABADO EL TIEMPO SE SALE DEL BUCLE
                if abortado:
                    break

                listavariaciones[k] = vark
                listevs[k]=evK
                mejormov = [listevs,listavariaciones]

                #SI ES FORZADO NO SE APUNTA Y SALIMOS DEL BUCLE
                if evK == "Forzado" and comp:
                    break

                #SI SE HA ACABADO EL LÍMITE DE TIEMPO SALIMOS DEL BUCLE
                if time.perf_counter()>limite:
                    break

            #SI SE HA ACABADO EL LÍMITE DE TIEMPO SALIMOS DEL BUCLE
            if abortado:
                break

            #SI SE HA ACABADO EL LÍMITE DE TIEMPO SALIMOS DEL BUCLE
            if time.perf_counter()>limite:
                break

    #UNA VEZ SE ACABA CON LAS VARIANTES SECUNDARIAS, DEVOLVEMOS LA TABLA DE TRA
    tablaTransposiciones = tttemporal.copy()
                
    return mprof,mejormov

# TEST DE ALPHA-BETA

# for i in range(9):
#     p = posicionInicial.copy()
#     tablaTransposiciones = {}
#     movimientosAsesinos = {}
#     abortado = False
#     nodos = 0
#     consultasTT = 0
#     aciertosTT = 0
#     ti = time.perf_counter()
#     e,v = evaluacionAlphaBeta(p,i,evaluacionV3,[],100,1000000,False,[])
#     tf = time.perf_counter()
#     print("Entradas TT:", len(tablaTransposiciones))
#     print("PROFUNDIDAD:",i)
#     print("EVALUACION:",e)
#     print("VARIANTE:",v)
#     print("NODOS:",nodos)
#     print("Consultas TT:", consultasTT)
#     print("Aciertos TT:", aciertosTT)
#     print("ABORTADO:", abortado)

#     if consultasTT:
#         print(
#             "Tasa de aciertos:",
#             round(100 * aciertosTT / consultasTT, 2),
#             "%"
#         )
#     print("TIEMPO:",tf-ti)
#     print("\n")


# TEST ITERATIVO

# mm=[]
# for i in range(1,7):
#     paso=2
#     numvar=2
#     tlim=150
#     profinicial = 0
#     abortado = False
#     p = posicionInicial.copy()
#     tablaTransposiciones = {}
#     movimientosAsesinos = {}
#     nodos = 0
#     consultasTT = 0
#     aciertosTT = 0
#     ti = time.perf_counter()
#     pr,mm = profiterativak(tlim,evaluarEstatica,p,i,paso,numvar,profinicial,True)
#     tf = time.perf_counter()
#     print("Entradas TT:", len(tablaTransposiciones))
#     print("PROFUNDIDAD:",i,"PASO:",paso,"NÚMERO DE VARIANTES:",numvar)
#     print("PROFUNDIDAD COMPLETA ALCANZADA:", pr)

#     for k in range(0,numvar):
#         print(f"VARIANTE {k+1}:",mm[0][k],mm[1][k])
#     print("NODOS:",nodos)
#     print("Consultas TT:", consultasTT)
#     print("Aciertos TT:", aciertosTT)

#     if consultasTT:
#         print(
#             "Tasa de aciertos:",
#             round(100 * aciertosTT / consultasTT, 2),
#             "%"
#         )
#     print("TIEMPO:",tf-ti)
#     print("\n")
