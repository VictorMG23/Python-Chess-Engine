
def distanciaChevychev(a,b):
    return max(abs(a//8-b//8),abs(a%8-b%8))

tablaAtaqueCaballo = []
tablaAtaqueNorte = []
tablaAtaqueSur = []
tablaAtaqueEste = []
tablaAtaqueOeste = []
tablaAtaqueNoroeste = []
tablaAtaqueNoreste = []
tablaAtaqueSuroeste = []
tablaAtaqueSureste = []
tablaAtaqueRey = []
tablaAtaqueTorre = []
tablaAtaqueAlfil = []
tablaAtaqueReina = []
tablaAtaquePeonBlanco = []
tablaAtaquePeonNegro = []
tablaRayosPiezas = []
tablaRayosPeones = []

def cargarTablasAtaque():
    global tablaAtaqueCaballo
    global tablaAtaqueNorte
    global tablaAtaqueSur
    global tablaAtaqueEste
    global tablaAtaqueOeste
    global tablaAtaqueNoroeste
    global tablaAtaqueNoreste
    global tablaAtaqueSuroeste
    global tablaAtaqueSureste
    global tablaAtaqueRey
    global tablaAtaqueTorre
    global tablaAtaqueAlfil
    global tablaAtaqueReina
    global tablaAtaquePeonBlanco
    global tablaAtaquePeonNegro
    global tablaRayosPiezas
    global tablaRayosPeones

    for origen in range(0,64):

        #TABLA DE ATAQUE CABALLO
        cAtacadaProvisional = [origen+15,origen+17,origen+10,origen-6,origen-15,origen-17,origen+6,origen-10]
        cAtacadaCaballo = [x for x in cAtacadaProvisional if (x//8 >=0 and x//8<=7 and abs(x%8-origen%8)<3)]
        tablaAtaqueCaballo.append(tuple(cAtacadaCaballo))

        #TABLA DE ATAQUE NORTE
        cAtacadaNorte = []
        casilla = origen+8
        while(casilla<=63):
            cAtacadaNorte.append(casilla)
            casilla+=8
        tablaAtaqueNorte.append(tuple(cAtacadaNorte))
        
        #TABLA DE ATAQUE SUR
        cAtacadaSur = []
        casilla = origen-8
        while(casilla>=0):
            cAtacadaSur.append(casilla)
            casilla-=8
        tablaAtaqueSur.append(tuple(cAtacadaSur))

        #TABLA DE ATAQUE ESTE
        cAtacadaEste = []
        casilla = origen+1
        while(casilla//8-origen//8==0):
            cAtacadaEste.append(casilla)
            casilla+=1
        tablaAtaqueEste.append(tuple(cAtacadaEste))

        #TABLA DE ATAQUE OESTE    
        cAtacadaOeste = []
        casilla = origen-1
        while(casilla//8-origen//8==0):
            cAtacadaOeste.append(casilla)
            casilla-=1
        tablaAtaqueOeste.append(tuple(cAtacadaOeste))

        #TABLA DE ATAQUE NOROESTE
        cAtacadaNoroeste = []
        casilla = origen+7
        casillaAnterior = origen
        while(casilla<=63 and distanciaChevychev(casilla,casillaAnterior)==1):
            cAtacadaNoroeste.append(casilla)
            casilla += 7
            casillaAnterior+=7
        tablaAtaqueNoroeste.append(tuple(cAtacadaNoroeste))

        #TABLA DE ATAQUE NORESTE
        cAtacadaNoreste = []
        casilla = origen+9
        casillaAnterior = origen
        while(casilla<=63 and distanciaChevychev(casilla,casillaAnterior)==1):
            cAtacadaNoreste.append(casilla)
            casilla += 9
            casillaAnterior+=9
        tablaAtaqueNoreste.append(tuple(cAtacadaNoreste))

        #TABLA DE ATAQUE SUROESTE
        cAtacadaSuroeste = []
        casilla = origen-9
        casillaAnterior = origen
        while(casilla>=0 and distanciaChevychev(casilla,casillaAnterior)==1):
            cAtacadaSuroeste.append(casilla)
            casilla -=9
            casillaAnterior -=9
        tablaAtaqueSuroeste.append(tuple(cAtacadaSuroeste))

        #TABLA DE ATAQUE SURESTE
        cAtacadaSureste = []
        casilla = origen-7
        casillaAnterior = origen
        while(casilla>=0 and distanciaChevychev(casilla,casillaAnterior)==1):
            cAtacadaSureste.append(casilla)
            casilla -= 7
            casillaAnterior -=7
        tablaAtaqueSureste.append(tuple(cAtacadaSureste))

        #TABLA DE ATAQUE REY
        cAtacadaProv = [origen+8,origen+9,origen+1,origen-7,origen-8,origen-9,origen-1,origen+7]
        cAtacadaRey = [x for x in cAtacadaProv if (x//8 >=0 and x//8<=7 and abs(x%8-origen%8)<2)]
        tablaAtaqueRey.append(tuple(cAtacadaRey))
        
        #TABLA DE ATAQUE TORRE
        cAtacadaTorre = cAtacadaNorte+cAtacadaSur+cAtacadaEste+cAtacadaOeste
        tablaAtaqueTorre.append(tuple(cAtacadaTorre))

        #TABLA DE ATAQUE ALFIL
        cAtacadaAlfil = cAtacadaNoroeste+cAtacadaNoreste+cAtacadaSureste+cAtacadaSuroeste
        tablaAtaqueAlfil.append(tuple(cAtacadaAlfil))

        #TABLA DE ATAQUE REINA
        cAtacadaReina = cAtacadaTorre+cAtacadaAlfil
        tablaAtaqueReina.append(tuple(cAtacadaReina))

        #TABLA DE ATAQUE PEÓN BLANCO 
        cAtacadaPB=[] 
        if origen>7 and origen <56:  
            if origen%8>0:
                cAtacadaPB.append(origen+7)
            if origen%8<7:
                cAtacadaPB.append(origen+9)
        tablaAtaquePeonBlanco.append(tuple(cAtacadaPB))

        #TABLA DE ATAQUE PEÓN NEGRO
        cAtacadaPN=[] 
        if origen>7 and origen <56:  
            if origen%8>0:
                cAtacadaPN.append(origen-9)
            if origen%8<7:
                cAtacadaPN.append(origen-7)
        tablaAtaquePeonNegro.append(tuple(cAtacadaPN))

    tablaAtaqueCaballo    = tuple(tablaAtaqueCaballo)
    tablaAtaqueNorte      = tuple(tablaAtaqueNorte)
    tablaAtaqueSur        = tuple(tablaAtaqueSur)
    tablaAtaqueEste       = tuple(tablaAtaqueEste)
    tablaAtaqueOeste      = tuple(tablaAtaqueOeste)
    tablaAtaqueNoroeste   = tuple(tablaAtaqueNoroeste)
    tablaAtaqueNoreste    = tuple(tablaAtaqueNoreste)
    tablaAtaqueSuroeste   = tuple(tablaAtaqueSuroeste)
    tablaAtaqueSureste    = tuple(tablaAtaqueSureste)
    tablaAtaqueRey        = tuple(tablaAtaqueRey)
    tablaAtaqueTorre      = tuple(tablaAtaqueTorre)
    tablaAtaqueAlfil      = tuple(tablaAtaqueAlfil)
    tablaAtaqueReina      = tuple(tablaAtaqueReina)
    tablaAtaquePeonBlanco = tuple(tablaAtaquePeonBlanco)
    tablaAtaquePeonNegro  = tuple(tablaAtaquePeonNegro)

    tablaRayosPiezas = (
        None,
        tablaAtaqueRey,
        tablaAtaqueReina,
        tablaAtaqueAlfil,
        tablaAtaqueCaballo,
        tablaAtaqueTorre,
    )

    tablaRayosPeones = (
        None,
        tablaAtaquePeonBlanco,
        tablaAtaquePeonNegro
    )

cargarTablasAtaque()

