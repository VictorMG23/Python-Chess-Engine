from piezas import *
from tablero import *
from reglas import *
import heraclesbot
import evaluaciones
import tkinter as tk
import math

def imprimirEvaluacion(n):
    if abs(n)<900:
        return n
    if n>=900:
        return f"M{1000-n}"
    if n<=900: 
        return f"-M{n+1000}"


def casillaAIndice(casilla):
    columna = ord(casilla[0])-ord('a')
    fila = int(casilla[1])

    return columna + 8*(fila-1)

def indiceACasilla(indice):
    columna = chr(ord('a')+indice%8)
    fila = str(indice//8+1)

    return columna + fila

simbolos = {
    libre: "",
    peonBlanco: "♙",
    reyBlanco: "♔",
    reinaBlanca: "♕",
    alfilBlanco: "♗",
    caballoBlanco: "♘",
    torreBlanca: "♖",
    peonNegro: "♟",
    reyNegro: "♚",
    reinaNegra: "♛",
    alfilNegro: "♝",
    caballoNegro: "♞",
    torreNegra: "♜"
}



#Ahora vamos a creat una interfaz gráfica para poder interactuar con el motor y el bot


ventana = tk.Tk()
ventana.title("Juego de ajedrez")

tamTablero = 640                #Tamaño en pixeles del tablero
tamCasilla = tamTablero/8       #Tamaño en pixeles de las casillas

interfaz = tk.Canvas(           #Canvas permite editar la ventana como si fuese una pintura
    ventana,
    width=tamTablero,
    height=tamTablero
)
interfaz.pack()

#Procedemos a dibujar el tablero en la ventana y las piezas

casillaSeleccionada = None
movimientosLeg = []
posicion=posicionInicial
historial = {posicion.clave():1}
mL = posicion.movLegales()
origenes = list(set([o for [p,o,c,r] in mL]))
num = len(mL)
esBot =False
principalVariacion = []
heraclesbot.tablaTransposiciones = {}
lim = 40
limprof = 10

def dibujarTablero(interfaz,casillaSeleccionada,movs):
    for fila in range(8):
        for columna in range(8):
            x1 = tamCasilla*columna
            x2 = tamCasilla + x1
            y1 = tamCasilla*fila
            y2 = tamCasilla + y1

            indice = columna + 8 * (7 - fila)

            if indice == casillaSeleccionada:
                color = "yellow"
            elif indice in movs:
                color = "orange"

            elif (fila+columna)%2 ==0:
                color = "white"
            else:
                color = "grey"

            
            interfaz.create_rectangle(x1,y1,x2,y2,fill=color)

            # Coordenada de la columna
            if fila == 7:
                interfaz.create_text(
                    x2 - 10,
                    y2 - 10,
                    text=chr(ord("a") + columna),
                    anchor="se"
                )

            # Coordenada de la fila
            if columna == 0:
                interfaz.create_text(
                    x1 + 10,
                    y1 + 10,
                    text=str(8 - fila),
                    anchor="nw"
                )

def dibujarPiezas(interfaz,posicion):
    for fila in range(8):
        for columna in range(8):
            x1 = tamCasilla*columna
            x2 = tamCasilla + x1
            y1 = tamCasilla*fila
            y2 = tamCasilla + y1

            pieza = posicion.tablero[8*(7-fila)+columna]

            interfaz.create_text(
                x1 + tamCasilla/2,
                y1 + tamCasilla/2,
                text=simbolos[pieza],
                font=("Arial", 50)
            )

def pedirPromocion(color):
    global casillaSeleccionada

    ventanaProm = tk.Toplevel(ventana)
    ventanaProm.title("Promoción")
    ventanaProm.resizable(False,False)
    promocion = {"pieza": None}
    if color == 1: 
        piezas = { "Q": 12, "R": 15, "B": 13, "N": 14 } 
    else: 
        piezas = { "q": 22, "r": 25, "b": 23, "n": 24 } 

    def elegirPieza(pieza): 
        promocion["pieza"] = pieza 
        ventanaProm.destroy()

    

    for nombre, pieza in piezas.items(): 
        boton = tk.Button( ventanaProm, text=nombre, width=5, height=2, command=lambda p=pieza: elegirPieza(p) ) 
        boton.pack(side="left", padx=5, pady=5) 
    ventanaProm.grab_set()
    ventanaProm.wait_window()

    return promocion["pieza"]


def pantallaFinal(resultado):

    ventanaFinal = tk.Toplevel(ventana)
    ventanaFinal.title("FIN DE LA PARTIDA")
    ventanaFinal.resizable(False, False)

    if resultado == 1:
        texto = "JAQUE MATE\nGANAN BLANCAS"
    elif resultado == 2:
        texto = "JAQUE MATE\nGANAN NEGRAS"
    elif resultado ==0:
        texto = "TABLAS\nREY AHOGADO"
    elif resultado == 3:
        texto = "TABLAS\nPOR REPETICIÓN"
    else:
        texto = "TABLAS\nPOR REGLA DE LOS 50 MOVIMIENTOS"

    etiqueta = tk.Label(
        ventanaFinal,
        text=texto,
        font=("Arial", 20),
        padx=30,
        pady=20
    )
    etiqueta.pack()

    boton = tk.Button(
        ventanaFinal,
        text="Cerrar",
        command=ventana.destroy
    )
    boton.pack(pady=(0, 20))

    ventanaFinal.grab_set()    


def realizarMovimiento(origen,destino,promocion):
    global posicion
    global movimientosLeg
    global mL
    global origenes
    global num
    global esBot
    global principalVariacion
    global lim
    global limprof

    pieza = posicion.tablero[origen] 

    if pieza % 10 == 6 and destino // 8 in (0, 7) and not esBot: 
        promocion = pedirPromocion(pieza//10)
        posicion.mover(origen,destino,promocion)
    else:
        posicion.mover(origen,destino,promocion)


    numpiezas = len(origenes)
    mL = posicion.movLegales()
    origenes = list(set([o for [p,o,c,r] in mL]))
    num = len(mL)

    interfaz.delete("all")
    casillaSeleccionada = None
    movimientosLeg = []
    esBot = not esBot
    dibujarTablero(interfaz, casillaSeleccionada,movimientosLeg)
    dibujarPiezas(interfaz, posicion)

    #Chequeamos jaque y ahogado
    if num ==0:
        if posicion.jaque:
            pantallaFinal(3-posicion.turno)
        else:
            pantallaFinal(0)  #Ahogado
        return

    nuevaclave = posicion.clave()
    
    historial[nuevaclave] = historial.get(nuevaclave,0)+1

    if historial[posicion.clave()]==3:
        pantallaFinal(3) #Tablas por repeticion
        return

    if posicion.mov50>=100:
        pantallaFinal(4) #Regla de los 50 movimientos
        return
    


    if esBot:
        print("Bot pensando")
        if len(principalVariacion)>=3 and posicion.ultimoMov == principalVariacion[1]:
            principalVariacion = principalVariacion[2:]
        else:
            principalVariacion = []
        numpiezas = numpiezas +len(origenes)
        ventana.update_idletasks()

        profund = math.floor(10-math.log2(numpiezas))

        # ev, variante = heracles.evaluacionAlphaBeta(posicion,profund,evaluaciones.evaluarDinamica,orderings.ordenarV5,principalVariacion,lim,limprof)
        pr, ev_variante = heraclesbot.profiterativak(30,evaluaciones.evaluacionV3,posicion,profund,2,2,0,True)
        
        variante = ev_variante[1][0]

        if type(variante[0]) == int:
            variante = [variante]
        principalVariacion = variante
        print(numpiezas, profund,ev_variante[0][0],variante)
        print("Turno humano:")
        realizarMovimiento(*variante[0][-3:])



dibujarTablero(interfaz,casillaSeleccionada,movimientosLeg)
dibujarPiezas(interfaz,posicion)

#Añadimos ahora que detecte donde clicamos en el tablero

def clickCasilla(event):
    global casillaSeleccionada
    global posicion
    global movimientosLeg
    global mL
    global origenes
    global principalVariacion

    columna = event.x//tamCasilla
    fila = event.y//tamCasilla

    indice = int(columna + 8 * (7 - fila))
    if indice in movimientosLeg:
        realizarMovimiento(casillaSeleccionada,indice,0)

    else:
        if indice in origenes:
            casillaSeleccionada = indice
            movimientosLeg = [d  for [p,o,d,r] in mL if o == indice]
        else:
            casillaSeleccionada = None
            movimientosLeg = []
            
        interfaz.delete("all")

        dibujarTablero(interfaz, casillaSeleccionada,movimientosLeg)
        dibujarPiezas(interfaz, posicion)

interfaz.bind("<Button-1>", clickCasilla)

#Ya está dibujado el tablero, ahora abrimos la ventana
ventana.mainloop()


