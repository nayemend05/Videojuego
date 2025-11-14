import pygame, sys, random, os


# ──────────  Constantes generales ──────────

ANCHO, ALTO    = 800, 400

BLANCO         = (255, 255, 255)

NEGRO          = (0,   0,   0)

AZUL           = (0, 150, 255)

GRIS_OSCURO    = (30,  30,  30)

GRIS_CLARO     = (100,100,100)

BORDES         = (255,255, 0)

FPS            = 60


pygame.init()

pantalla_principal = pygame.display.set_mode((ANCHO, ALTO))

pygame.display.set_caption("Dimensión Final")

fuente  = pygame.font.SysFont("Arial", 20, bold=True)

fuente_grande = pygame.font.SysFont(None, 80)

reloj_principal = pygame.time.Clock()


# ──────────  Super-clase de todos los niveles ──────────

class Nivel:

    def __init__(self, pantalla, reloj):

        self.pantalla = pantalla

        self.reloj    = reloj

    def jugar(self):

        raise NotImplementedError


# ──────────  Pantalla de inicio ──────────

class PantallaInicio(Nivel):

    def __init__(self, pantalla, reloj):

        super().__init__(pantalla, reloj)

        self.fondo = pygame.transform.scale(

            pygame.image.load("final_dimension_inicio.png").convert(),

            (ANCHO, ALTO)

        )

        self.btn_jugar     = pygame.Rect(290, 250, 220, 45)

        self.btn_controles = pygame.Rect(290, 310, 220, 45)

        self.mostrando_controles = False


    def _dibujar_boton(self, rect, texto, color_fondo, color_borde):

        pygame.draw.rect(self.pantalla, color_borde, rect.inflate(4,4))

        pygame.draw.rect(self.pantalla, color_fondo, rect)

        sombra = fuente.render(texto, True, NEGRO)

        texto_superior = fuente.render(texto, True, BLANCO)

        self.pantalla.blit(sombra, (rect.centerx - sombra.get_width()//2 + 2,

                                    rect.centery - 10 + 2))

        self.pantalla.blit(texto_superior, (rect.centerx - texto_superior.get_width()//2,

                                            rect.centery - 10))


    def jugar(self):

        while True:

            self.pantalla.blit(self.fondo, (0,0))

            self._dibujar_boton(self.btn_jugar,     "JUGAR",     AZUL,       BORDES)

            self._dibujar_boton(self.btn_controles, "CONTROLES", GRIS_CLARO, BORDES)


            if self.mostrando_controles:

                lineas = [

                    "CONTROLES DEL JUEGO:",

                    "- FLECHAS: Moverse",

                    "- ESPACIO: Saltar / Disparar",

                    "- Esquiva enemigos y derrota al jefe final",

                    "- Recolecta monedas, poderes y bolas blancas"

                ]

                for i, l in enumerate(lineas):

                    self.pantalla.blit(fuente.render(l, True, BLANCO), (30, 30+i*25))


            for evento in pygame.event.get():

                if evento.type == pygame.QUIT:

                    pygame.quit(); sys.exit()

                if evento.type == pygame.MOUSEBUTTONDOWN:

                    if self.btn_jugar.collidepoint(evento.pos):

                        return True

                    if self.btn_controles.collidepoint(evento.pos):

                        self.mostrando_controles ^= True


            pygame.display.flip()

            self.reloj.tick(FPS)


# ──────────  Nivel Geometry Dash ──────────

class NivelGeometry(Nivel):

    def __init__(self, pantalla, reloj):

        super().__init__(pantalla, reloj)

        pygame.display.set_caption("Geometry Dash")


        # Imágenes

        self.fondo      = pygame.transform.scale(pygame.image.load("fondo_ciudad.png").convert(), (1600, 400))

        self.img_cubo   = pygame.transform.scale(pygame.image.load("cubito.png").convert_alpha(), (40,40))

        self.img_plat   = pygame.transform.scale(pygame.image.load("plataforma.png").convert_alpha(), (100,20))

        self.img_pico   = pygame.transform.scale(pygame.image.load("pico.png").convert_alpha(), (20,20))

        self.img_moneda = pygame.transform.scale(pygame.image.load("moneda.png").convert_alpha(), (20,20))

        self.img_portal = pygame.transform.scale(pygame.image.load("portal.png").convert_alpha(), (30,40))


        # Jugador

        self.jugador = pygame.Rect(100, 300, 40, 40)

        self.velocidad_y = 0

        self.en_suelo = False


        # Plataformas y picos

        self.plataformas = [pygame.Rect(0, 350, 400, 50)]

        x_plat = 500

        self.picos = []

        self.portal = None

        contar_picos_largos = 0

        portal_creado = False


        for i in range(15):

            altura = 280 - (i % 3) * 30

            ancho_plat = 200 if i % 5 == 0 and i != 0 else 100

            rect = pygame.Rect(x_plat, altura, ancho_plat, 20)

            if ancho_plat == 200:

                contar_picos_largos += 1

                if contar_picos_largos == 2 and not portal_creado:

                    self.plataformas.append(rect)

                    self.portal = pygame.Rect(rect.centerx - 15, rect.y - 45, 30, 40)

                    portal_creado = True

                    break

                else:

                    self.picos.append(pygame.Rect(rect.centerx - 10, rect.y - 20, 20, 20))

            self.plataformas.append(rect)

            x_plat += 160


        # Monedas

        self.monedas = []

        x_mon = 350

        for i in range(6):

            self.monedas.append(pygame.Rect(x_mon, 200 - (i % 3) * 40, 20, 20))

            x_mon += 250


        self.monedas_tomadas = 0

        self.ganado = False


    # Auxiliar para reiniciar

    def _reiniciar(self):

        self.jugador.x, self.jugador.y = 100, 300

        self.velocidad_y = 0

        self.monedas_tomadas = 0

        self.monedas.clear()

        x_mon = 350

        for i in range(6):

            self.monedas.append(pygame.Rect(x_mon, 200 - (i % 3) * 40, 20, 20))

            x_mon += 250


    # Bucle principal

    def jugar(self):

        gravedad = 1

        velocidad_x = 5

        while not self.ganado:

            for evento in pygame.event.get():

                if evento.type == pygame.QUIT:

                    pygame.quit(); sys.exit()


            # Lógica de movimiento

            self.jugador.x += velocidad_x

            teclas = pygame.key.get_pressed()

            if teclas[pygame.K_SPACE] and self.en_suelo:

                self.velocidad_y = -18

                self.en_suelo = False

            self.velocidad_y += gravedad

            self.jugador.y += self.velocidad_y

            if self.jugador.y > ALTO:

                self._reiniciar()


            # Colisiones

            self.en_suelo = False

            for plat in self.plataformas:

                if self.jugador.colliderect(plat) and self.velocidad_y >= 0:

                    self.jugador.bottom = plat.top

                    self.velocidad_y = 0

                    self.en_suelo = True

            for pico in self.picos:

                if self.jugador.colliderect(pico):

                    self._reiniciar()

            for moneda in self.monedas[:]:

                if self.jugador.colliderect(moneda):

                    self.monedas.remove(moneda)

                    self.monedas_tomadas += 1

            if self.portal and self.jugador.colliderect(self.portal):

                self.ganado = True


            # Dibujado con desplazamiento

            desplazamiento = self.jugador.x - 100

            x_fondo = -desplazamiento % self.fondo.get_width()

            self.pantalla.blit(self.fondo, (x_fondo - self.fondo.get_width(), 0))

            self.pantalla.blit(self.fondo, (x_fondo, 0))


            for plat in self.plataformas:

                x_img = plat.x - desplazamiento

                if -200 < x_img < ANCHO:

                    for rep in range(0, plat.width, self.img_plat.get_width()):

                        self.pantalla.blit(self.img_plat, (x_img + rep, plat.y))

            for pico in self.picos:

                x_pico = pico.x - desplazamiento

                if -20 < x_pico < ANCHO+20:

                    self.pantalla.blit(self.img_pico, (x_pico, pico.y))

            if self.portal:

                x_portal = self.portal.x - desplazamiento

                if -30 < x_portal < ANCHO:

                    self.pantalla.blit(self.img_portal, (x_portal, self.portal.y))

            for moneda in self.monedas:

                x_mon = moneda.x - desplazamiento

                if -20 < x_mon < ANCHO+20:

                    self.pantalla.blit(self.img_moneda, (x_mon, moneda.y))


            # Dibujar jugador y HUD

            self.pantalla.blit(self.img_cubo, (100, self.jugador.y))

            txt_monedas = fuente.render(f"Monedas: {self.monedas_tomadas}", True, BLANCO)

            self.pantalla.blit(txt_monedas, (10, 10))


            # ¿Victoria?

            if self.ganado:

                txt = fuente_grande.render("¡GANASTE!", True, (255, 215, 0))

                self.pantalla.blit(txt, (ANCHO//2 - 200, ALTO//2 - 40))

                pygame.display.flip()

                pygame.time.wait(1500)

                return True


            pygame.display.flip()

            self.reloj.tick(FPS)

# ──────────  Nivel Jefe Final ──────────

class NivelJefe(Nivel):

    def __init__(self, pantalla, reloj):

        super().__init__(pantalla, reloj)

        pygame.display.set_caption("Jefe Final")


        self.fondo        = pygame.transform.scale(pygame.image.load("fondo_ciudad.png").convert(), (ANCHO, ALTO))

        self.img_jugador  = pygame.transform.scale(pygame.image.load("jugador.png").convert_alpha(), (70, 100))

        self.img_jefe     = pygame.transform.scale(pygame.image.load("boss.png").convert_alpha(), (170, 140))

        self.img_bomba    = pygame.transform.scale(pygame.image.load("bomba.png").convert_alpha(), (60, 60))

        self.img_bola     = pygame.transform.scale(pygame.image.load("bola.png").convert_alpha(),  (40, 40))

        self.img_corazon  = pygame.transform.scale(pygame.image.load("corazon.png").convert_alpha(), (25, 25))


        self.jugador = self.img_jugador.get_rect(midbottom=(400, 390))

        self.jefe    = self.img_jefe.get_rect(midtop=(300, 50))

        self.dir_jefe = 3

        self.vida_jefe = 5

        self.vidas = 5

        self.municion = 0

        self.bombas = []

        self.bolas = []

        self.disparos = []


        self.EVT_BOMBA = pygame.USEREVENT + 1

        pygame.time.set_timer(self.EVT_BOMBA, 1000)

        self.EVT_BOLA = pygame.USEREVENT + 2

        pygame.time.set_timer(self.EVT_BOLA, 5000)


    def _dibujar_hud(self):

        barra_total = pygame.Rect(ANCHO - 210, 10, 200, 20)

        barra_vida  = pygame.Rect(ANCHO - 210, 10, int((self.vida_jefe / 10) * 200), 20)

        pygame.draw.rect(self.pantalla, (255, 0, 0), barra_total)

        pygame.draw.rect(self.pantalla, (0, 255, 0), barra_vida)

        for i in range(self.vidas):

            self.pantalla.blit(self.img_corazon, (10 + i * 25, 10))

        txt_mun = fuente.render(f"Munición: {self.municion}", True, BLANCO)

        self.pantalla.blit(txt_mun, (10, 35))


    def jugar(self):

        while True:

            for evento in pygame.event.get():

                if evento.type == pygame.QUIT:

                    pygame.quit(); sys.exit()

                if evento.type == self.EVT_BOMBA:

                    self.bombas.append(self.img_bomba.get_rect(midtop=(self.jefe.centerx, self.jefe.bottom)))

                if evento.type == self.EVT_BOLA:

                    self.bolas.append(self.img_bola.get_rect(midbottom=(random.randint(50, ANCHO - 50), 380)))


            # Controles del jugador

            teclas = pygame.key.get_pressed()

            if teclas[pygame.K_LEFT] and self.jugador.left > 0:

                self.jugador.x -= 5

            if teclas[pygame.K_RIGHT] and self.jugador.right < ANCHO:

                self.jugador.x += 5

            if teclas[pygame.K_SPACE] and self.municion > 0:

                self.disparos.append(pygame.Rect(self.jugador.centerx, self.jugador.top, 15, 15))

                self.municion -= 1


            # Movimiento del jefe

            self.jefe.x += self.dir_jefe

            if self.jefe.left <= 0 or self.jefe.right >= ANCHO:

                self.dir_jefe *= -1


            # Bombas que caen

            for bomba in self.bombas[:]:

                bomba.y += 5

                if bomba.colliderect(self.jugador):

                    self.bombas.remove(bomba)

                    self.vidas -= 1

                    if self.vidas <= 0:

                        derrota = pygame.image.load("derrota.png").convert()

                        derrota = pygame.transform.scale(derrota, (ANCHO, ALTO))

                        self.pantalla.blit(derrota, (0, 0))

                        pygame.display.flip()

                        pygame.time.wait(3000)

                        pygame.quit(); sys.exit()

                elif bomba.top > ALTO:

                    self.bombas.remove(bomba)


            # Disparos del jugador

            for disparo in self.disparos[:]:

                disparo.y -= 8

                if disparo.colliderect(self.jefe):

                    self.disparos.remove(disparo)

                    self.vida_jefe -= 1

                    if self.vida_jefe <= 0:

                        victoria = pygame.image.load("victoria.png").convert()

                        victoria = pygame.transform.scale(victoria, (ANCHO, ALTO))

                        self.pantalla.blit(victoria, (0, 0))

                        pygame.display.flip()

                        pygame.time.wait(4000)

                        pygame.quit(); sys.exit()

                elif disparo.bottom < 0:

                    self.disparos.remove(disparo)


            # Bolas para recoger munición

            for bola in self.bolas[:]:

                if self.jugador.colliderect(bola):

                    self.bolas.remove(bola)

                    self.municion += 1


            # Dibujado

            self.pantalla.blit(self.fondo, (0, 0))

            self.pantalla.blit(self.img_jugador, self.jugador)

            self.pantalla.blit(self.img_jefe, self.jefe)

            for bomba in self.bombas:

                self.pantalla.blit(self.img_bomba, bomba)

            for bola in self.bolas:

                self.pantalla.blit(self.img_bola, bola)

            for disparo in self.disparos:

                pygame.draw.rect(self.pantalla, (160, 206, 222), disparo)


            self._dibujar_hud()

            pygame.display.flip()

            self.reloj.tick(FPS)


# ──────────  Ejecución del juego ──────────

if __name__ == "__main__":

    PantallaInicio(pantalla_principal, reloj_principal).jugar()

    NivelGeometry(pantalla_principal, reloj_principal).jugar()

    NivelBatallaEspacial(pantalla_principal, reloj_principal).jugar()

    NivelJefe(pantalla_principal, reloj_principal).jugar()

