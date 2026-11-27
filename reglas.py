from piezas import *
from tablero import *
import tablasAtaque
import tablasPrimos

tableroInicial,bClaveNum,nClaveDen = posicion_inicial()
pruebaenemiga = False
"Acabamos de establecer el tablero, vamos a ver qué contiene cada posición y cómo se mueven las piezas"

class Posicion:
    def __init__(self,tablero,clavenumerica, turno, enroqueBlanco,enroqueNegro, enpassant, jaque, ultimoMov,ultimaCap,mov50,numeroMovimiento,historialMov,puntos):
        self.tablero = tablero                 #Situación actual de las piezas en el tablero
        self.turno = turno                     #blanco o negro siendo 1 blanco y 2 negro

        self.enroqueBlanco = enroqueBlanco     #lista de 4 bits [b1,b2,b3,b4,b5], 
                                                    #b1 = posibilidad de enrocar en un futuro, 
                                                    #b2= posibilidad de enrocar en este turno la torre de reina
                                                    #b3 = disponibilidad de la torre de reina para enrocar en el futuro, 
                                                    #b4 = disponibilidad de torre de rey para enrocar en este turno 
                                                    #b5 = disponibilidad de torre de rey para enrocar en el futuro
        self.enroqueNegro = enroqueNegro

        self.enpassant = enpassant             #lista de 3 bits [b1,b2,b3], b2 indica si se ha movido un peon 2 casillas, b1 = posibilidad de que haya un peón en la casilla de la izquierda,
                                                                    #b3 = posibilidad de que haya un peón en la casilla de la derecha, 

        self.jaque = jaque                          #True si estamos en jaque false si no
        self.ultimoMov = ultimoMov              #Indica el último movimiento [origen, destino, prom]
        self.ultimaCap = ultimaCap
        self.mov50 = mov50
        self.numeroMovimiento = numeroMovimiento
        self.historialMov =historialMov
        self.clavenumerica = clavenumerica
        self.puntos = puntos
        self.reyes = [self.tablero.index(11),self.tablero.index(21)]


    #ELEMENTOS ÚNICOS QUE DEFINEN A LA POSICIÓN PARA PODER COMPARAR
    def clave(self):
        return (tuple(self.clavenumerica),
                self.turno,
                tuple(self.enroqueBlanco),
                tuple(self.enroqueNegro),
                tuple(self.enpassant),
                tuple(self.ultimoMov) 
                if self.enpassant[0]==1 else None)

    #PERMITE COPIAR UNA POSICIÓN
    def copy(self):

        return Posicion(
            self.tablero.copy(),
            self.clavenumerica.copy(),
            self.turno,
            self.enroqueBlanco,
            self.enroqueNegro,
            self.enpassant.copy(),
            self.jaque,
            self.ultimoMov,
            self.ultimaCap,
            self.mov50,
            self.numeroMovimiento,
            self.historialMov.copy(),
            self.puntos
        )

    #CALCULA SI UNA CASILLA ESTÁ SIENDO ATACADA
    def jaqueACasilla(self,cR,col):

        caballoEnemigo = 10*(3-col)+4
        torreEnemiga = (3-col)*10+5
        reinaEnemiga = (3-col)*10+2
        alfilEnemigo =(3-col)*10+3
        
        for salto in tablasAtaque.tablaAtaqueCaballo[cR]:
            if self.tablero[salto] == caballoEnemigo:
                return True

        for i in tablasAtaque.tablaAtaqueNorte[cR]:            #Dirección N
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza == torreEnemiga or pieza ==reinaEnemiga:
                return True
            else:
                break
            

        for i in tablasAtaque.tablaAtaqueSur[cR]:            #Dirección S
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza == torreEnemiga or pieza == reinaEnemiga:
                return True
            else:
                break


        for i in tablasAtaque.tablaAtaqueEste[cR]:            #Dirección E
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza == torreEnemiga or pieza == reinaEnemiga:
                return True
            else:
                break

                
        for i in tablasAtaque.tablaAtaqueOeste[cR]:            #Dirección W
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza == torreEnemiga or pieza ==reinaEnemiga:
                return True
            else:
                break

        for i in tablasAtaque.tablaAtaqueNoroeste[cR]:            #Dirección NW
            pieza = self.tablero[i]
            if pieza ==0:
                continue
            elif (pieza == alfilEnemigo or pieza == reinaEnemiga) or (i==cR+7 and col == 1 and pieza == 26):
                return True
            else:
                break


        for i in tablasAtaque.tablaAtaqueNoreste[cR]:            #Dirección NE
            pieza = self.tablero[i]
            if pieza ==0:
                continue
            elif (pieza == alfilEnemigo or pieza == reinaEnemiga) or (i==cR+9 and col == 1 and pieza == 26):
                return True
            else:
                break

        for i in tablasAtaque.tablaAtaqueSureste[cR]:            #Dirección SE
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif (pieza == alfilEnemigo or pieza == reinaEnemiga) or (i==cR-7 and col == 2 and pieza == 16):
                return True
            else:
                break

        for i in tablasAtaque.tablaAtaqueSuroeste[cR]:            #Dirección SW
            pieza = self.tablero[i]
            if pieza ==0:
                continue
            elif (pieza == alfilEnemigo or pieza == reinaEnemiga) or (i==cR-9 and col == 2 and pieza == 16):
                return True
            else:
                break

        casillaReyEnemigo = self.reyes[2-col]
        if max(abs(casillaReyEnemigo//8-cR//8),abs(casillaReyEnemigo%8-cR%8))==1:
            return True
            
        return False

    #CALCULA LAS CASILLAS QUE CONTIENEN PIEZAS CLAVADAS
    def clavadas(self,cR,col):
        casillasclavadas = []

        torreEnemiga = (3-col)*10+5
        reinaEnemiga = (3-col)*10+2
        alfilEnemigo =(3-col)*10+3

        cc = -1
        for i in tablasAtaque.tablaAtaqueNorte[cR]:            #Dirección N
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == torreEnemiga or pieza == reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break


        cc = -1
        for i in tablasAtaque.tablaAtaqueSur[cR]:            #Dirección S
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc !=-1 and (pieza == torreEnemiga or pieza == reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueEste[cR]:            #Dirección E
            pieza = self.tablero[i]
            if pieza == 0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == torreEnemiga or pieza == reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueOeste[cR]:            #Dirección W
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == torreEnemiga or pieza ==reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueNoroeste[cR]:            #Dirección NW
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == alfilEnemigo or pieza ==reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueNoreste[cR]:            #Dirección NE
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == alfilEnemigo or pieza ==reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueSureste[cR]:            #Dirección SE
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == alfilEnemigo or pieza ==reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        cc = -1
        for i in tablasAtaque.tablaAtaqueSuroeste[cR]:            #Dirección SW
            pieza = self.tablero[i]
            if pieza==0:
                continue
            elif pieza//10 == col and cc == -1:
                cc = i
            elif cc != -1 and (pieza == alfilEnemigo or pieza ==reinaEnemiga):
                casillasclavadas.append(cc)
                break
            else:
                break

        return casillasclavadas

    #CALCULA SI EL REY ESTÁ SIENDO ATACADO DESDE LA DIRECCIÓN DE ALGUNA CASILLA EN PARTICULAR
    def jaquedescubierto(self,cR, origenpieza,color):

        torreEnemiga = (3-color)*10+5
        reinaEnemiga = (3-color)*10+2
        alfilEnemigo =(3-color)*10+3

        diferencia = origenpieza-cR

        if origenpieza//8 - cR//8 == 0:             #Pertenecen a la misma fila
            if diferencia>0:
                for i in tablasAtaque.tablaAtaqueEste[cR]:            #Dirección E
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == torreEnemiga or pieza == reinaEnemiga:
                        return True
                    else:
                        return False
            else:
                for i in tablasAtaque.tablaAtaqueOeste[cR]:            #Dirección O
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == torreEnemiga or pieza == reinaEnemiga:
                        return True
                    else:
                        return False

        elif diferencia%8 == 0:             #Pertenecen a la misma columna
            if diferencia>0:
                for i in tablasAtaque.tablaAtaqueNorte[cR]:             #Dirección N
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == torreEnemiga or pieza == reinaEnemiga:
                        return True
                    else:
                        return False
            else: 
                for i in tablasAtaque.tablaAtaqueSur[cR]:               #Dirección S
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == torreEnemiga or pieza == reinaEnemiga:
                        return True
                    else:
                        return False

        elif (cR//8-origenpieza//8)*(cR%8-origenpieza%8)<0:             #Pertenecen a la misma diagonal principal
            if diferencia>0:
                for i in tablasAtaque.tablaAtaqueNoroeste[cR]:            #Dirección NW
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == alfilEnemigo or pieza == reinaEnemiga:
                        return True
                    else:
                        return False
            else:
                for i in tablasAtaque.tablaAtaqueSureste[cR]:            #Dirección SE
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == alfilEnemigo or pieza == reinaEnemiga:
                        return True
                    else:
                        return False

        elif(cR//8-origenpieza//8)*(cR%8-origenpieza%8)>0:             #Pertenecen a la misma diagonal secundaria
            if diferencia>0:
                for i in tablasAtaque.tablaAtaqueNoreste[cR]:              #Dirección NE
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == alfilEnemigo or pieza == reinaEnemiga:
                        return True
                    else:
                        return False
            else: 
                for i in tablasAtaque.tablaAtaqueSuroeste[cR]:              #Dirección SW
                    pieza = self.tablero[i]
                    if pieza == 0:
                        continue
                    elif pieza == alfilEnemigo or pieza == reinaEnemiga:
                        return True
                    else:
                        return False
        else:
            return False

    #CALCULA LA DIRECCIÓN QUE TIENE UNA CASILLA (ORIGENPIEZA) CON RESPECTO A OTRA (CR)
    def rayodescubierto(self,cR,origenpieza):
        diferencia = origenpieza-cR

        if (origenpieza//8 - cR//8) == 0:             #Pertenecen a la misma fila
            if diferencia>0:
                return (tablasAtaque.tablaAtaqueEste,5)                  #Dirección E
            else:
                return (tablasAtaque.tablaAtaqueOeste,5)                 #Dirección W

        elif diferencia%8 == 0:             #Pertenecen a la misma columna
            if diferencia>0:
                return (tablasAtaque.tablaAtaqueNorte,5)                   #Dirección N
            else: 
                return (tablasAtaque.tablaAtaqueSur,5)                  #Dirección S
                    

        elif (cR//8-origenpieza//8)*(cR%8-origenpieza%8)<0:             #Pertenecen a la misma diagonal principal
            if diferencia>0:
                return (tablasAtaque.tablaAtaqueNoroeste,3)               #Dirección NW
            else:
                return (tablasAtaque.tablaAtaqueSureste,3)            #Dirección SE


        elif(cR//8-origenpieza//8)*(cR%8-origenpieza%8)>0:             #Pertenecen a la misma diagonal secundaria
            if diferencia>0:
                return (tablasAtaque.tablaAtaqueNoreste,3)              #Dirección NE
            else: 
                return (tablasAtaque.tablaAtaqueSuroeste,3)             #Dirección SW

        else:
            return ()

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE EL REY
    def casillasAtRey(self,origen):
        return tablasAtaque.tablaAtaqueRey[origen]

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE EL CABALLO
    def casillasAtCaballo(self,origen):
        return tablasAtaque.tablaAtaqueCaballo[origen]

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE LA TORRE
    def casillasAtTorre(self,origen):
        casillasAtacadas = []
        for i in tablasAtaque.tablaAtaqueNorte[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueSur[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueOeste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueEste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)

        return casillasAtacadas

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE EL ALFIL
    def casillasAtAlfil(self,origen):
        casillasAtacadas = []
        for i in tablasAtaque.tablaAtaqueNoroeste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueNoreste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueSuroeste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)
        for i in tablasAtaque.tablaAtaqueSureste[origen]:
            if self.tablero[i]!=0:
                casillasAtacadas.append(i)
                break
            casillasAtacadas.append(i)       

        return casillasAtacadas

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE LA REINA
    def casillasAtReina(self,origen):
        casillasReina = self.casillasAtAlfil(origen)
        casillasReina.extend(self.casillasAtTorre(origen))
        return casillasReina

    #CALCULA LAS CASILLAS A LAS QUE ATAQUE EL PEÓN
    def casillasAtPeon(self,origen,color):  
        return tablasAtaque.tablaAtaquePeonBlanco[origen] if color ==1 else tablasAtaque.tablaAtaquePeonNegro[origen]

    #CALCULA QUÉ CASILLAS ATACA CADA PIEZA
    def casillasAtPieza(self,pieza,origen,color):
        if pieza%10 ==1:
            return self.casillasAtRey(origen)
        if pieza%10 ==2:
            return self.casillasAtReina(origen)
        if pieza%10 == 3:
            return self.casillasAtAlfil(origen)
        if pieza%10 == 4:
            return self.casillasAtCaballo(origen)
        if pieza%10 ==5:
            return self.casillasAtTorre(origen)
        if pieza%10 == 6:
            return self.casillasAtPeon(origen,color)

    #SE DEFINEN LAS CASILLAS A LAS QUE UN JUGADOR ESTÁ ATACANDO DADA LA POSICION
    def casillasAtacadas(self): #Definimos las casillas que están siedo atacadas en ese turno por el jugador que le toca
        casillas = []
        color = self.turno
        tab = self.tablero
        limitepiezas = 0
        for i in range(64):
            pieza = tab[i]
            if pieza//10 == color:
                limitepiezas+=1
                casillas.append([pieza,i,self.casillasAtPieza(pieza,i,color)])
            if limitepiezas==16:
                break
        return casillas

    #SE DEFINEN LOS MOVIMIENTOS PSEUDOLEGALES (AQUELLOS QUE PUEDEN DEJAR AL REY EN JAQUE)
    def movPseudolegales(self): #Definimos primero los movimientos pseudo posibles, estos son los movimientos legales más aquellos que puedan dejar a su propio rey en jaque
        movPLeg=[]
        color = self.turno
        for pieza, origen, casillas in self.casillasAtacadas():   #Primero seleccionamos los movimientos posibles de las casillas atacadas

            if pieza %10 !=6:                                           #El peón va aparte pues se mueve distinto a atacar
                casillasPLeg = [cas for cas in casillas if self.tablero[cas]//10!=color]     #No podemos mover a casillas con piezas nuestras

                if pieza==11 and self.enroqueBlanco[1]==1: 
                    casillasPLeg.append(origen-2)
                if pieza==11 and self.enroqueBlanco[3]==1: 
                    casillasPLeg.append(origen+2)               

                if pieza==21 and self.enroqueNegro[1]==1: 
                    casillasPLeg.append(origen-2)
                if pieza==21 and self.enroqueNegro[3]==1: 
                    casillasPLeg.append(origen+2)
                movPLeg.append([pieza,origen,casillasPLeg])
  
            if pieza%10 ==6:                                  #Es un peón
                casillasPLeg = []
                if color ==1:
                    if origen//8 != 7:
                                                         #Si juegan blancas, mov hacia adelante
                        if self.tablero[origen+8] ==0:
                            casillasPLeg.append(origen+8)
                            if origen//8==1:
                                if self.tablero[origen+16]==0:
                                    casillasPLeg.append(origen+16)

                if color ==2:                                 #Si juegan negras, mov hacia adelante
                    if origen//8 != 0:

                        if self.tablero[origen-8] ==0:
                            casillasPLeg.append(origen-8)
                            if origen//8==6:
                                if self.tablero[origen-16]==0:
                                    casillasPLeg.append(origen-16)     

                for c in casillas:                             #posibilidad de captura solo cuando haya pieza enemiga
                    if self.tablero[c]//10 ==3-color:
                        casillasPLeg.append(c)

                if self.enpassant[0] ==1:               #Posibilidad de captura en passant
                    if self.enpassant[1] ==1 and origen == self.ultimoMov[1]+1:
                        casillasPLeg.append(origen-1+(-1)**(color+1)*8)
                    if self.enpassant[2] ==1 and origen == self.ultimoMov[1]-1:
                        casillasPLeg.append(origen+1+(-1)**(color+1)*8)         

                movPLeg.append([pieza,origen,casillasPLeg])    

        return  movPLeg

    #SE DEFINEN LOS MOVIMIENTOS LEGALES SEGÚN CADA POSICION
    def movLegales(self):  

        tab = self.tablero
        color = self.turno

        #HAY QUE MIRAR SI ESTAMOS YA EN JAQUE PARA SABER LOS MOVIMIENTOS 
        enjaque = self.jaque
        casillaRey = self.reyes[color-1]

        #LOS MOVIMIENTOS VAN A CONSISTIR EN UNA CUATERNA [P,O,D,C] DONDE P ES LA PIEZA QUE SE MUEVE; O, EL ORIGEN; D, EL DESTINO; Y C, LA PIEZA A LA QUE CORONA (SOLO PUEDEN LOS PEONES)
        movLeg = []

        #HAY QUE MIRAR QUE PIEZAS NO PODEMOS MOVER CON NATURALIDAD
        zonaReyC = self.casillasAtCaballo(casillaRey)
        zonaReyR = self.casillasAtReina(casillaRey)   
        casillasclavadas = self.clavadas(casillaRey,color)

        #RECORREMOS EL TABLERO EN BUSCA DE NUESTRAS PIEZAS
        limitepiezas = 0
        nummov = 0

        for i in range(64):
            pieza = tab[i]           
 
            #SOLO CALCULAMOS LOS MOVIMIENTOS DE LAS PIEZAS DEL TURNO DEL JUGADOR
            if pieza//10 == color:
                limitepiezas+=1
                casillas = self.casillasAtPieza(pieza,i,color)

                #MIRAMOS SI NUESTRA PIEZA ESTÁ CLAVADA
                estaclavada = i in casillasclavadas

                #PRIMERO MIRAMOS EL PEÓN, PUES SUS ATAQUES NO SON SUS MOVIMIENTOS
                if pieza%10 == 6:

                    for c in casillas:

                        #NO PODEMOS CAPTURAR EN CASILLAS CON PIEZAS PROPIAS
                        if tab[c]//10 == 3-color:

                            #SI EL PEÓN ESTÁ CLAVADO SE COMPRUEBA
                            if estaclavada:

                                piezacapturada = tab[c]
                                tab[c] = pieza
                                tab[i] = libre

                                #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                if not self.jaqueACasilla(casillaRey,color):

                                    #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                    if c//8 == 7*(2-color):
                                        movLeg.append([pieza,i,c,10*(color)+2])
                                        movLeg.append([pieza,i,c,10*(color)+3])
                                        movLeg.append([pieza,i,c,10*(color)+4])
                                        movLeg.append([pieza,i,c,10*(color)+5])

                                    else:
                                        movLeg.append([pieza,i,c,0])
                                
                                tab[i] = pieza
                                tab[c] = piezacapturada

                            elif enjaque:
                                #SI VAMOS A PARAR ENJAQUE A LA ZONA DEL REY SE COMPRUEBA, SI NO , PASAMOS
                                if c in zonaReyC or c in zonaReyR:

                                    piezacapturada = tab[c]
                                    tab[c] = pieza
                                    tab[i] = libre

                                    #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                    if not self.jaqueACasilla(casillaRey,color):

                                        #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                        if c//8 == 7*(2-color):
                                            movLeg.append([pieza,i,c,10*(color)+2])
                                            movLeg.append([pieza,i,c,10*(color)+3])
                                            movLeg.append([pieza,i,c,10*(color)+4])
                                            movLeg.append([pieza,i,c,10*(color)+5])

                                        else:
                                            movLeg.append([pieza,i,c,0])
                                    
                                    tab[i] = pieza
                                    tab[c] = piezacapturada

                                else:
                                    continue

                            #CAPTURA NORMAL             
                            else:
                                #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                if c//8 == 7*(2-color):
                                    movLeg.append([pieza,i,c,10*(color)+2])
                                    movLeg.append([pieza,i,c,10*(color)+3])
                                    movLeg.append([pieza,i,c,10*(color)+4])
                                    movLeg.append([pieza,i,c,10*(color)+5])

                                else:
                                    movLeg.append([pieza,i,c,0])

                    #AHORA CONSIDERAMOS LOS MOVIMIENTOS HABITUALES, SOLO NOS MOVEMOS HACIA ADELANTE SI ESTÁ LIBRE
                    destinoMovimientoSimple = i+8*(-1)**(color+1)
                    destinoMovimientoDoble = i+16*(-1)**(color+1)

                    #VEMOS SI LA CASILLA SIGUIENTE ESTÁ LIBRE
                    if tab[destinoMovimientoSimple] == 0:

                            #SI EL PEÓN ESTÁ CLAVADO
                            if estaclavada:
                                tab[destinoMovimientoSimple] = pieza
                                tab[i] = libre

                                #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                if not self.jaqueACasilla(casillaRey,color):

                                    #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                    if c//8 == 7*(2-color):
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+2])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+3])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+4])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+5])
                                    else:
                                        movLeg.append([pieza,i,destinoMovimientoSimple,0])
                                
                                tab[i] = pieza
                                tab[destinoMovimientoSimple] = 0 

                            #SI ESTAMOS EN JAQUE DEBEMOS BLOQUEAR
                            elif enjaque:
                                if destinoMovimientoSimple in zonaReyC or destinoMovimientoSimple in zonaReyR:
                                    tab[destinoMovimientoSimple] = pieza
                                    tab[i] = libre
    
                                    #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                    if not self.jaqueACasilla(casillaRey,color):
    
                                        #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                        if c//8 == 7*(2-color):
                                            movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+2])
                                            movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+3])
                                            movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+4])
                                            movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+5])
                                        else:
                                            movLeg.append([pieza,i,destinoMovimientoSimple,0])
                                    
                                    tab[i] = pieza
                                    tab[destinoMovimientoSimple] = 0

                            else:
                                #SI LA CASILLA DESTINO ESTÁ EN LA PRIMERA O ÚLTIMA FILA (DEPENDIENDO DEL COLOR) PODEMOS CORONAR.
                                    if c//8 == 7*(2-color):
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+2])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+3])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+4])
                                        movLeg.append([pieza,i,destinoMovimientoSimple,10*(color)+5])
                                    else:
                                        movLeg.append([pieza,i,destinoMovimientoSimple,0])
 


                    #CONSIDERAMOS QUE EL PEÓN SE PUEDE MOVER DOS CASILLAS EN SU PRIMER MOVIMIENTO
                    if i//8 == 6*(color-1)+(2-color) and tab[destinoMovimientoDoble]==0 and tab[destinoMovimientoSimple]==0:
                            
                            #SI EL PEÓN ESTÁ CLAVADO
                            if estaclavada:
                                tab[destinoMovimientoDoble] = pieza
                                tab[i] = libre

                                #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                if not self.jaqueACasilla(casillaRey,color):
                                    movLeg.append([pieza,i,destinoMovimientoDoble,0])
                                
                                tab[i] = pieza
                                tab[destinoMovimientoDoble] = 0

                            #SI ESTAMOS EN JAQUE DEBEMOS BLOQUEAR
                            elif enjaque:
                                if destinoMovimientoDoble in zonaReyC or destinoMovimientoDoble in zonaReyR:
                                    tab[destinoMovimientoDoble] = pieza
                                    tab[i] = libre
    
                                    #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                                    if not self.jaqueACasilla(casillaRey,color):
                                        movLeg.append([pieza,i,destinoMovimientoDoble,0])
                                    
                                    tab[i] = pieza
                                    tab[destinoMovimientoDoble] = 0
                                    
                            else:
                                movLeg.append([pieza,i,destinoMovimientoDoble,0])



                    #HAY QUE AÑADIR EL MOVIMIENTO DE ENPASSANT
                    if self.enpassant[0]==1:
                        if self.enpassant[1] ==1 and i == self.ultimoMov[1]+1:
                                
                            tab[destinoMovimientoSimple-1] = pieza
                            tab[i] = 0
                            tab[i-1] = 0

                            if not self.jaqueACasilla(casillaRey,color):
                                movLeg.append([pieza,i,destinoMovimientoSimple-1,0])

                            tab[destinoMovimientoSimple-1] = 0 
                            tab[i] = pieza
                            tab[i-1] = pieza+10*(-1)**(color+1)

                        if self.enpassant[2] ==1 and i == self.ultimoMov[1]-1:

                            tab[destinoMovimientoSimple+1] = pieza
                            tab[i] = 0
                            tab[i+1] = 0

                            if not self.jaqueACasilla(casillaRey,color):
                                movLeg.append([pieza,i,destinoMovimientoSimple+1,0])

                            tab[destinoMovimientoSimple+1] = 0 
                            tab[i] = pieza
                            tab[i+1] = pieza+10*(-1)**(color+1)


                #AHORA CALCULAMOS LOS DEMÁS MOVIMIENTOS, PRIMERO EL REY, PUES HAY QUE MANEJAR ENROQUE POR SEPARADO. HAY QUE VER QUE EL REY MUEVE A DONDE NO ESTÉ EN JAQUE
                elif pieza%10 == 1:

                    #MOVIMIENTOS NORMALES
                    for c in casillas:

                        #NO PODEMOS CAPTURAR NUESTRAS PROPIAS PIEZAS
                        if tab[c]//10 != color:

                            piezaCap = self.tablero[c]
                            tab[c] = pieza
                            self.reyes[color-1] = c
                            tab[i]=libre

                            #COMPROBAMOS SI ESTAMOS EN JAQUE TRAS MOVER
                            if not self.jaqueACasilla(c,color):
                                movLeg.append([pieza,i,c,0])

                            tab[i] = pieza
                            tab[c] = piezaCap
                            self.reyes[color-1]=casillaRey

                    #ENROQUE, LAS POSIBILIDADES DE ENROQUE FRENTE AL JAQUE YA ESTÁN CALCULADAS AL MOVER, LUEGO NO HACE FALTA VERIFICARLAS
                    if pieza==11 and self.enroqueBlanco[1]==1: 
                        movLeg.append([pieza,i,i-2,0])

                    if pieza==11 and self.enroqueBlanco[3]==1: 
                        movLeg.append([pieza,i,i+2,0]) 

                    if pieza==21 and self.enroqueNegro[1]==1: 
                        movLeg.append([pieza,i,i-2,0])

                    if pieza==21 and self.enroqueNegro[3]==1: 
                        movLeg.append([pieza,i,i+2,0])



                #CALCULAMOS LOS MOVIMIENTOS LEGALES DEL RESTO DE LAS PIEZAS
                else:

                    #SI NO ESTAMOS EN JAQUE NI CLAVADOS PODEMOS MOVERNOS A PRIORI DONDE QUERAMOS
                    if not enjaque and i not in casillasclavadas:
                            
                        #MOVIMIENTOS NORMALES
                        for c in casillas:

                            #NO PODEMOS CAPTURAR NUESTRAS PROPIAS PIEZAS
                            if tab[c]//10 != color:
                                movLeg.append([pieza,i,c,0])


                    #SI NO ESTAMOS EN JAQUE PERO SÍ CLAVADOS, SOLO NOS PRODREMOS MOVER POR RECTA CORRESPONDIENTE,
                    elif not enjaque:

                        for c in casillas:

                            #NOS MOVEMOS EN LA MISMA RECTA EN LA QUE ESTAMOS CLAVADOS
                            rectademovimiento = self.rayodescubierto(casillaRey,i)[0][casillaRey]
                            if c not in rectademovimiento:
                                continue

                            #NO PODEMOS CAPTURAR NUESTRAS PROPIAS PIEZAS
                            if tab[c]//10 != color:
                                movLeg.append([pieza,i,c,0])


                    #SI ESTAMOS EN JAQUE SOLO PODEMOS BLOQUEAR O CAPTURAR AL(LOS) ATACANTE(S)
                    else:

                        for c in casillas:

                            #UNA PIEZA DEBE BLOQUEAR O CAPTURAR
                            if c not in zonaReyC and c not in zonaReyR:
                                continue

                            piezacapturada = tab[c]
                            tab[c] = pieza
                            tab[i] = libre

                            #COMPROBAMOS SI SEGUIMOS ESTANDO EN JAQUE
                            if not self.jaqueACasilla(casillaRey,color):
                                movLeg.append([pieza,i,c,0])
                            
                            tab[i] = pieza
                            tab[c] = piezacapturada

            #CADA JUGADOR TIENE MÁXIMO 16 PIEZAS POR TANTO NO HACE FALTA BUSCAR MÁS ALLÁ
            if limitepiezas==16:
                break

        return movLeg

    #PROMOCIONA UN PEÓN A LA PIEZA INDICADA
    def promocionPeon(self,destino,piezaprom):      #Promoción del peón
        
        color = self.turno
        self.ultimoMov = (self.ultimoMov[0],self.ultimoMov[1],piezaprom)
        self.tablero[destino] = piezaprom
        self.clavenumerica[color-1]=self.clavenumerica[color-1]//(tablasPrimos.tablaPrimosPieza[6][destino])*(tablasPrimos.tablaPrimosPieza[piezaprom%10][destino])
        self.puntos += (-1)**(color+1)*(puntuacionPiezas(piezaprom)-1)
        
    #SE REALIZA UN MOVIMIENTO Y CALCULA LOS DERECHOS DE ENROQUE Y ENPASSANT DEL OPONENTE ADEMÁS DEL JAQUE
    def mover(self,origen,destino,prom):

        self.historialMov.append((
            self.clavenumerica[0],
            self.clavenumerica[1],
            self.turno,
            self.ultimoMov,
            self.ultimaCap,
            self.enroqueBlanco,
            self.enroqueNegro,
            self.enpassant.copy(),
            self.jaque,
            self.mov50,
            self.puntos
        ))


        color = self.turno

        piezaH = self.tablero[destino]

        pieza = self.tablero[origen]
        self.tablero[origen]=libre
        self.tablero[destino]=pieza
        if piezaH!= 0:
            self.puntos += puntuacionPiezas(piezaH)*(-1)**(color+1)

        self.ultimaCap = (piezaH,destino)

        self.clavenumerica[color-1]=self.clavenumerica[color-1]//(tablasPrimos.tablaPrimosPieza[pieza%10][origen])*(tablasPrimos.tablaPrimosPieza[pieza%10][destino])
        self.clavenumerica[2-color]=self.clavenumerica[2-color]//(tablasPrimos.tablaPrimosPieza[piezaH%10][destino])

        self.ultimoMov = (origen,destino,0)
        self.mov50 +=1
        if piezaH!=0:
            self.mov50 =0

        self.enpassant = [0,0,0]

        esEnpassant = False
        peonEnemigo = 10*(3-color)+6

        if pieza%10 ==6:
            self.mov50 =0
            if abs(origen-destino)==16:
                if self.tablero[destino-1] == peonEnemigo and destino%8 != 0:
                    self.enpassant[2]=1
                else:
                    self.enpassant[2]=0
                if self.tablero[destino+1] == peonEnemigo and destino%8 != 7:
                    self.enpassant[1]=1
                else:
                    self.enpassant[1]=0
                self.enpassant[0]=(self.enpassant[1]*self.enpassant[2]+self.enpassant[1]+self.enpassant[2])%2

            if abs(destino-origen)%8!=0:
                if piezaH == libre:
                    esEnpassant = True
                    self.tablero[destino+8*(-1)**(color)]=libre
                    self.clavenumerica[2-color]=self.clavenumerica[2-color]//(tablasPrimos.tablaPrimosPieza[6][destino+8*(-1)**color])
                    self.ultimaCap = [16+10*(2-color), destino+8*(-1)**color]
                    self.puntos += (-1)**(color+1)

            if destino//8 == 7*(2-color):
                self.promocionPeon(destino,prom)

        esEnroque = False
        if pieza%10 ==1:
            if color ==1:
                self.enroqueBlanco = (0,0,0,0,0)
            if color ==2:
                self.enroqueNegro = (0,0,0,0,0)
            if destino-origen ==2:
                esEnroque = True
                self.tablero[destino+1]=libre
                self.tablero[destino-1]=pieza+4
                self.clavenumerica[color-1]=self.clavenumerica[color-1]//(tablasPrimos.tablaPrimosPieza[5][destino+1])*(tablasPrimos.tablaPrimosPieza[5][destino-1])
            if destino-origen ==-2:
                esEnroque = True
                self.tablero[destino-2]=libre
                self.tablero[destino+1]=pieza+4
                self.clavenumerica[color-1]=self.clavenumerica[color-1]//(tablasPrimos.tablaPrimosPieza[5][destino-2])*(tablasPrimos.tablaPrimosPieza[5][destino+1])

        if color==1:
            if pieza == 15 and origen == 0 and self.enroqueBlanco[2] == 1:
                self.enroqueBlanco = (self.enroqueBlanco[0],0,0,self.enroqueBlanco[3],self.enroqueBlanco[4])
            if pieza == 15 and origen  ==7 and self.enroqueBlanco[4] == 1:
                self.enroqueBlanco = (self.enroqueBlanco[0],self.enroqueBlanco[1],self.enroqueBlanco[2],0,0)
            if destino == 56 and self.enroqueNegro[2] == 1:
                self.enroqueNegro = (self.enroqueNegro[0],0,0,self.enroqueNegro[3],self.enroqueNegro[4])
            if destino == 63 and self.enroqueNegro[4] == 1:
                self.enroqueNegro = (self.enroqueNegro[0],self.enroqueNegro[1],self.enroqueNegro[2],0,0)
        if color==2:
            if pieza == 25 and origen == 56 and self.enroqueNegro[2] == 1:
                self.enroqueNegro = (self.enroqueNegro[0],0,0,self.enroqueNegro[3],self.enroqueNegro[4])
            if pieza == 25 and origen  ==63 and self.enroqueNegro[4] == 1:
                self.enroqueNegro = (self.enroqueNegro[0],self.enroqueNegro[1],self.enroqueNegro[2],0,0)
            if destino == 0 and self.enroqueBlanco[2] == 1:
                self.enroqueBlanco = (self.enroqueBlanco[0],0,0,self.enroqueBlanco[3],self.enroqueBlanco[4])
            if destino == 7 and self.enroqueBlanco[4] == 1:
                self.enroqueBlanco = (self.enroqueBlanco[0],self.enroqueBlanco[1],self.enroqueBlanco[2],0,0)

        if self.enroqueBlanco[0] == 1:
            if self.enroqueBlanco[2]==0 and self.enroqueBlanco[4] ==0:
                self.enroqueBlanco = (0,0,0,0,0)
        if self.enroqueNegro[0] == 1:
            if self.enroqueNegro[2] == 0 and self.enroqueNegro[4] ==0:
                self.enroqueNegro = (0,0,0,0,0)
        
        
        self.jaque = False
        casillaReyEnemigo = self.reyes[2-color]

        if color ==1 and self.enroqueNegro[0]==1:

            if self.enroqueNegro[2] == 1:

                if (self.tablero[57]!=0 or self.tablero[58]!=0 or self.tablero[59]!=0 or self.jaqueACasilla(58,2) or self.jaqueACasilla(59,2) or self.jaqueACasilla(60,2)):
                    self.enroqueNegro = (1,0,1,self.enroqueNegro[3],self.enroqueNegro[4])
                else:
                    self.enroqueNegro = (1,1,1,self.enroqueNegro[3],self.enroqueNegro[4])

            if self.enroqueNegro[4] ==1:
                if (self.tablero[61]!=0 or self.tablero[62]!=0 or self.jaqueACasilla(60,2) or self.jaqueACasilla(61,2) or self.jaqueACasilla(62,2)):
                    self.enroqueNegro = (1,self.enroqueNegro[1],self.enroqueNegro[2],0,1)
                else:
                    self.enroqueNegro = (1,self.enroqueNegro[1],self.enroqueNegro[2],1,1)

        if color ==2 and self.enroqueBlanco[0]==1:

            if self.enroqueBlanco[2]==1:
                if (self.tablero[1]!=0 or self.tablero[2]!=0 or self.tablero[3]!=0 or self.jaqueACasilla(2,1) or self.jaqueACasilla(3,1) or self.jaqueACasilla(4,1)):
                    self.enroqueBlanco = (1,0,1,self.enroqueBlanco[3],self.enroqueBlanco[4])
                else:
                    self.enroqueBlanco = (1,1,1,self.enroqueBlanco[3],self.enroqueBlanco[4])
        
            if self.enroqueBlanco[4] ==1:
                if (self.tablero[5]!=0 or self.tablero[6]!= 0 or self.jaqueACasilla(4,1) or self.jaqueACasilla(5,1) or self.jaqueACasilla(6,1)):
                    self.enroqueBlanco = (1,self.enroqueBlanco[1],self.enroqueBlanco[2],0,1)
                else:
                    self.enroqueBlanco = (1,self.enroqueBlanco[1],self.enroqueBlanco[2],1,1)

        piezaRayo = self.tablero[destino]
        colorenemigo = 3-color
        if piezaRayo%10 != 1 and( (piezaRayo%10 != 6 and casillaReyEnemigo in tablasAtaque.tablaRayosPiezas[piezaRayo%10][destino]) or (piezaRayo%10==6 and casillaReyEnemigo in tablasAtaque.tablaRayosPeones[piezaRayo//10][destino])):
            self.jaque = casillaReyEnemigo in self.casillasAtPieza(self.tablero[destino],destino,color)
        if not self.jaque and origen in tablasAtaque.tablaAtaqueReina[casillaReyEnemigo]:
            self.jaque = self.jaquedescubierto(casillaReyEnemigo,origen,colorenemigo)
        if not self.jaque and esEnpassant:
            self.jaque = self.jaquedescubierto(casillaReyEnemigo,destino+8*(-1)**(color),colorenemigo)
        if not self.jaque and esEnroque:
            self.jaque = self.jaquedescubierto(casillaReyEnemigo,origen+(destino-origen)//2,colorenemigo)


        if pieza%10 ==1:
            self.reyes[color-1] = destino
        self.turno = colorenemigo
        self.numeroMovimiento +=1

    #DESHACE EL ÚLTIMO MOVIMIENTO HECHO
    def deshacerMovimiento(self):
        self.numeroMovimiento = self.numeroMovimiento-1
        estado = self.historialMov.pop()

        self.turno = estado[2]
        self.enroqueBlanco = estado[5]
        self.enroqueNegro = estado[6]
        self.enpassant = estado[7]
        self.mov50 = estado[9]
        self.puntos = estado[10]

        origen,destino,prom = self.ultimoMov
        p,d = self.ultimaCap
        piezaD = self.tablero[destino]
        if prom!=0:
            piezaD = 16+10*(piezaD//10-1)
        
        self.tablero[origen]=piezaD
        self.tablero[destino]=libre
        self.tablero[d] = p

        if piezaD%10 ==1:
            self.reyes[piezaD//10-1]=origen
            if origen-destino ==2:
                self.tablero[destino+1]=libre
                self.tablero[destino-2]=15+10*(piezaD//10-1)
                
            if origen-destino ==-2:
                self.tablero[destino-1]=libre
                self.tablero[destino+1]=15+10*(piezaD//10-1)

        self.clavenumerica = [estado[0],estado[1]]
        self.ultimoMov = estado[3]
        self.ultimaCap = estado[4]
        self.jaque = estado[8]


#ESTA ES LA POSICION INICIAL
posicionInicial = Posicion(
    tablero=tableroInicial,
    clavenumerica=[bClaveNum,nClaveDen],
    turno=1,
    enroqueBlanco=(1,0,1,0,1),
    enroqueNegro=(1,0,1,0,1),
    enpassant=[0,0,0],
    jaque = False,
    ultimoMov=(0,0,0),
    ultimaCap=(None,None),
    mov50=0,
    numeroMovimiento=0,
    historialMov=[],
    puntos = 0
    )   

#TRANSFORMA LA LISTA ME MOVIMIENTOS ESTILO [PIEZA,ORIGEN,[CASILLAS]] EN UNA LARGA LISTA SIN LISTAS ANIDADAS
def aplanarMovs(l):
    mov=[]
        #Juntar los movimientos
    for pieza, origen, casillas in l:
        for destino in casillas:
            if pieza %10 == 6:
                if destino//8 ==7:
                    piezasblancasProm = [12,15,13,14]
                    for p in piezasblancasProm:
                        mov.append([pieza,origen,destino,p])
                elif destino//8 == 0:
                    piezasnegrasProm = [22,25,23,24]
                    for p in piezasnegrasProm:
                        mov.append([pieza,origen,destino,p])
                else:
                    mov.append([pieza,origen,destino,0])
            else:
                mov.append([pieza,origen,destino,0])
    return mov