import pygame
import sys
import random

pygame.init()
pygame.mixer.init()

# =====================================
# CONFIGURAÇÕES
# =====================================

WIDTH = 1280
HEIGHT = 720

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Carnarcade")

clock = pygame.time.Clock()

# =====================================
# MÚSICAS
# =====================================

pygame.mixer.music.load("Musica1.mp3")
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)

musica_ratos_tocando = False

# =====================================
# FONTES
# =====================================

font = pygame.font.SysFont("arial", 28)
font_big = pygame.font.SysFont("arial", 60)

# =====================================
# ESTADOS
# =====================================

estado = "menu"

# =====================================
# MENU
# =====================================

menu_original = pygame.image.load("menu.png").convert()
menu_img = pygame.transform.scale(menu_original, (WIDTH, HEIGHT))

creditos_original = pygame.image.load("creditos.png").convert()
creditos_img = pygame.transform.scale(creditos_original, (WIDTH, HEIGHT))

gameover_original = pygame.image.load("gameover.png").convert()
gameover_img = pygame.transform.scale(gameover_original, (WIDTH, HEIGHT))

# =====================================
# BOTÕES DO MENU
# =====================================

botao_jogar = pygame.Rect(470, 170, 340, 110)

botao_sobre = pygame.Rect(470, 360, 340, 110)

botao_creditos = pygame.Rect(470, 550, 340, 110)

# =====================================
# MAPA
# =====================================

cenario = pygame.image.load("cenario.png").convert()
cenario = pygame.transform.scale(cenario, (WIDTH, HEIGHT))

# =====================================
# PLAYER
# =====================================

player_img = pygame.image.load("player.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (90, 90))

player = pygame.Rect(100, 350, 90, 90)

vel_player = 5

# =====================================
# JOYSTICK VIRTUAL
# =====================================

joystick_ativo = False
joystick_finger_id = None
joystick_base = pygame.Vector2(120, HEIGHT - 120)
joystick_thumb = pygame.Vector2(120, HEIGHT - 120)
JOYSTICK_RAIO_BASE = 65
JOYSTICK_RAIO_THUMB = 30

def get_direcao_joystick():
    if not joystick_ativo:
        return 0, 0
    dx = joystick_thumb.x - joystick_base.x
    dy = joystick_thumb.y - joystick_base.y
    dist = (dx**2 + dy**2) ** 0.5
    if dist < 8:
        return 0, 0
    return dx / dist, dy / dist

def desenhar_joystick():
    base_surf = pygame.Surface((JOYSTICK_RAIO_BASE * 2, JOYSTICK_RAIO_BASE * 2), pygame.SRCALPHA)
    pygame.draw.circle(base_surf, (255, 255, 255, 50), (JOYSTICK_RAIO_BASE, JOYSTICK_RAIO_BASE), JOYSTICK_RAIO_BASE)
    pygame.draw.circle(base_surf, (255, 255, 255, 130), (JOYSTICK_RAIO_BASE, JOYSTICK_RAIO_BASE), JOYSTICK_RAIO_BASE, 3)
    screen.blit(base_surf, (int(joystick_base.x - JOYSTICK_RAIO_BASE), int(joystick_base.y - JOYSTICK_RAIO_BASE)))

    thumb_surf = pygame.Surface((JOYSTICK_RAIO_THUMB * 2, JOYSTICK_RAIO_THUMB * 2), pygame.SRCALPHA)
    pygame.draw.circle(thumb_surf, (255, 255, 255, 200), (JOYSTICK_RAIO_THUMB, JOYSTICK_RAIO_THUMB), JOYSTICK_RAIO_THUMB)
    screen.blit(thumb_surf, (int(joystick_thumb.x - JOYSTICK_RAIO_THUMB), int(joystick_thumb.y - JOYSTICK_RAIO_THUMB)))

# =====================================
# LIXO
# =====================================

lixo_img = pygame.image.load("lixo.png").convert_alpha()
lixo_img = pygame.transform.scale(lixo_img, (50, 50))

lixos = []

# =====================================
# LIXEIRA
# =====================================

lixeira_img = pygame.image.load("lixeira.png").convert_alpha()
lixeira_img = pygame.transform.scale(lixeira_img, (120, 120))

lixeira = pygame.Rect(1080, 540, 120, 120)

# =====================================
# RATOS
# =====================================

rato_img = pygame.image.load("rato.png").convert_alpha()
rato_img = pygame.transform.scale(rato_img, (50, 50))

ratos = []

# =====================================
# PARTES DO GALO
# =====================================

parte1_img = pygame.image.load("parte1.png").convert_alpha()
parte2_img = pygame.image.load("parte2.png").convert_alpha()
parte3_img = pygame.image.load("parte3.png").convert_alpha()

parte1_img = pygame.transform.scale(parte1_img, (90, 90))
parte2_img = pygame.transform.scale(parte2_img, (90, 90))
parte3_img = pygame.transform.scale(parte3_img, (90, 90))

parte1 = pygame.Rect(250, 300, 90, 90)
parte2 = pygame.Rect(620, 300, 90, 90)
parte3 = pygame.Rect(980, 300, 90, 90)

# =====================================
# COLISÕES
# =====================================

colisoes = [

    # postes cima
    pygame.Rect(230, 70, 35, 110),
    pygame.Rect(520, 70, 35, 110),
    pygame.Rect(810, 70, 35, 110),
    pygame.Rect(1110, 70, 35, 110),

    # postes baixo
    pygame.Rect(430, 580, 35, 110),
    pygame.Rect(760, 580, 35, 110),
    pygame.Rect(1060, 580, 35, 110),

]

# =====================================
# SISTEMA
# =====================================

pontuacao = 0

lixos_carregados = 0

lixos_depositados = 0

MAX_LIXOS = 10

vitoria = False

# =====================================
# FUNÇÕES
# =====================================

def spawn_lixo():

    if len(lixos) < 10:

        for _ in range(200):

            x = random.randint(50, WIDTH - 100)
            y = random.randint(50, HEIGHT - 100)

            novo = pygame.Rect(x, y, 50, 50)

            if not any(novo.colliderect(c) for c in colisoes):

                lixos.append(novo)
                break


def spawn_rato():

    for _ in range(200):

        x = random.randint(50, WIDTH - 100)
        y = random.randint(50, HEIGHT - 100)

        novo = pygame.Rect(x, y, 50, 50)

        longe = abs(x - player.x) > 200 or abs(y - player.y) > 200

        if not any(novo.colliderect(c) for c in colisoes) and longe:

            vel_x = random.choice([-3, 3])
            vel_y = random.choice([-3, 3])

            ratos.append([novo, vel_x, vel_y])
            break


def resetar_jogo():

    global pontuacao
    global lixos_carregados
    global lixos_depositados
    global vitoria
    global musica_ratos_tocando
    global joystick_ativo
    global joystick_finger_id

    player.x = 100
    player.y = 350

    pontuacao = 0
    lixos_carregados = 0
    lixos_depositados = 0

    vitoria = False

    musica_ratos_tocando = False

    joystick_ativo = False
    joystick_finger_id = None
    joystick_thumb.update(joystick_base)

    lixos.clear()
    ratos.clear()

    pygame.mixer.music.stop()

    pygame.mixer.music.load("Musica1.mp3")
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)

    for _ in range(10):
        spawn_lixo()

# =====================================
# TELAS
# =====================================

def desenhar_menu():

    screen.blit(menu_img, (0, 0))

    # DEBUG
    # pygame.draw.rect(screen, (255,0,0), botao_jogar, 3)
    # pygame.draw.rect(screen, (0,255,0), botao_sobre, 3)
    # pygame.draw.rect(screen, (0,0,255), botao_creditos, 3)


def desenhar_creditos():

    screen.blit(creditos_img, (0, 0))


def desenhar_sobre():

    screen.fill((15, 15, 15))

    linhas = [

        "CARNARCADE",
        "",

        "Durante o Carnaval de Olinda,",
        "o Galo da Madrugada foi destruido.",

        "",

        "Agora voce precisa limpar a cidade",
        "e recuperar as partes perdidas.",

        "",

        "Colete lixo, enfrente ratos",
        "e reconstrua o simbolo do Carnaval.",

        "",

        "Pressione ESC para voltar"

    ]

    y = 120

    for linha in linhas:

        texto = font.render(
            linha,
            True,
            (255, 255, 255)
        )

        screen.blit(
            texto,
            (WIDTH // 2 - texto.get_width() // 2, y)
        )

        y += 40


def desenhar_gameover():

    screen.blit(gameover_img, (0, 0))


def desenhar_jogo():

    global pontuacao
    global lixos_carregados
    global lixos_depositados
    global vitoria
    global musica_ratos_tocando
    global estado
    global joystick_ativo
    global joystick_finger_id

    # =====================================
    # MOVIMENTO
    # =====================================

    teclas = pygame.key.get_pressed()

    vel_x = 0
    vel_y = 0

    if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
        vel_x = -vel_player

    if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
        vel_x = vel_player

    if teclas[pygame.K_UP] or teclas[pygame.K_w]:
        vel_y = -vel_player

    if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
        vel_y = vel_player

    # joystick virtual
    jx, jy = get_direcao_joystick()
    if jx != 0 or jy != 0:
        vel_x = jx * vel_player
        vel_y = jy * vel_player

    # mover X

    player.x += vel_x

    for c in colisoes:

        if player.colliderect(c):

            if vel_x > 0:
                player.right = c.left

            if vel_x < 0:
                player.left = c.right

    # mover Y

    player.y += vel_y

    for c in colisoes:

        if player.colliderect(c):

            if vel_y > 0:
                player.bottom = c.top

            if vel_y < 0:
                player.top = c.bottom

    # limites

    player.x = max(0, min(player.x, WIDTH - 90))
    player.y = max(0, min(player.y, HEIGHT - 90))

    # =====================================
    # COLETAR LIXO
    # =====================================

    for lixo in lixos[:]:

        if player.colliderect(lixo):

            if lixos_carregados < MAX_LIXOS:

                lixos.remove(lixo)

                lixos_carregados += 1

                spawn_lixo()

    # =====================================
    # DEPOSITAR
    # =====================================

    if player.colliderect(lixeira):

        if lixos_carregados > 0:

            pontuacao += lixos_carregados * 10

            lixos_depositados += lixos_carregados

            lixos_carregados = 0

    # =====================================
    # RATOS
    # =====================================

    if lixos_depositados >= 30:

        if len(ratos) < 3:
            spawn_rato()

        if not musica_ratos_tocando:

            pygame.mixer.music.stop()

            pygame.mixer.music.load("Musica2.mp3")

            pygame.mixer.music.set_volume(0.6)

            pygame.mixer.music.play(-1)

            musica_ratos_tocando = True

    if lixos_depositados >= 60:

        if len(ratos) < 5:
            spawn_rato()

    # =====================================
    # FUNDO
    # =====================================

    screen.blit(cenario, (0, 0))

    # =====================================
    # LIXOS
    # =====================================

    for lixo in lixos:

        screen.blit(lixo_img, (lixo.x, lixo.y))

    # =====================================
    # LIXEIRA
    # =====================================

    screen.blit(lixeira_img, (lixeira.x, lixeira.y))

    # =====================================
    # PARTES
    # =====================================

    if lixos_depositados >= 30:

        screen.blit(parte1_img, (parte1.x, parte1.y))

    if lixos_depositados >= 60:

        screen.blit(parte2_img, (parte2.x, parte2.y))

    if lixos_depositados >= 90:

        screen.blit(parte3_img, (parte3.x, parte3.y))

        if player.colliderect(parte3):

            vitoria = True

    # =====================================
    # RATOS
    # =====================================

    for r in ratos:

        r[0].x += r[1]
        r[0].y += r[2]

        if r[0].x <= 0 or r[0].x >= WIDTH - 50:
            r[1] *= -1

        if r[0].y <= 0 or r[0].y >= HEIGHT - 50:
            r[2] *= -1

        for c in colisoes:

            if r[0].colliderect(c):

                r[1] *= -1
                r[2] *= -1

                break

        if player.colliderect(r[0]):

            estado = "gameover"

            pygame.mixer.music.stop()

            return

        screen.blit(rato_img, (r[0].x, r[0].y))

    # =====================================
    # PLAYER
    # =====================================

    screen.blit(player_img, (player.x, player.y))

    # =====================================
    # HUD
    # =====================================

    txt1 = font.render(
        f"Pontos: {pontuacao}",
        True,
        (255, 255, 255)
    )

    txt2 = font.render(
        f"Lixo: {lixos_carregados}/{MAX_LIXOS}",
        True,
        (255, 255, 255)
    )

    txt3 = font.render(
        f"Depositados: {lixos_depositados}/90",
        True,
        (255, 255, 255)
    )

    screen.blit(txt1, (20, 20))
    screen.blit(txt2, (20, 60))
    screen.blit(txt3, (20, 100))

    # =====================================
    # JOYSTICK
    # =====================================

    desenhar_joystick()

    # =====================================
    # ALERTA
    # =====================================

    if lixos_depositados >= 30:

        alerta = font.render(
            "Os ratos chegaram...",
            True,
            (255, 80, 80)
        )

        screen.blit(alerta, (450, 20))

    # =====================================
    # VITÓRIA
    # =====================================

    if vitoria:

        overlay = pygame.Surface((WIDTH, HEIGHT))

        overlay.set_alpha(180)

        overlay.fill((0, 0, 0))

        screen.blit(overlay, (0, 0))

        msg = font_big.render(
            "GALO RECONSTRUIDO!",
            True,
            (255, 255, 255)
        )

        sub = font.render(
            "Pressione ESC para voltar ao menu",
            True,
            (255, 255, 255)
        )

        screen.blit(msg, (250, 280))
        screen.blit(sub, (370, 360))

# =====================================
# INICIAR
# =====================================

resetar_jogo()

# =====================================
# LOOP PRINCIPAL
# =====================================

rodando = True

while rodando:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            rodando = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                estado = "menu"

        elif event.type == pygame.FINGERDOWN:

            if estado == "jogo":
                fx = event.x * WIDTH
                fy = event.y * HEIGHT
                dist = ((fx - joystick_base.x)**2 + (fy - joystick_base.y)**2) ** 0.5
                if dist < JOYSTICK_RAIO_BASE * 2:
                    joystick_ativo = True
                    joystick_finger_id = event.finger_id
                    joystick_thumb.update(fx, fy)

        elif event.type == pygame.FINGERMOTION:

            if estado == "jogo" and event.finger_id == joystick_finger_id:
                fx = event.x * WIDTH
                fy = event.y * HEIGHT
                dx = fx - joystick_base.x
                dy = fy - joystick_base.y
                dist = (dx**2 + dy**2) ** 0.5
                if dist > JOYSTICK_RAIO_BASE:
                    dx = dx / dist * JOYSTICK_RAIO_BASE
                    dy = dy / dist * JOYSTICK_RAIO_BASE
                joystick_thumb.update(joystick_base.x + dx, joystick_base.y + dy)

        elif event.type == pygame.FINGERUP:

            if event.finger_id == joystick_finger_id:
                joystick_ativo = False
                joystick_finger_id = None
                joystick_thumb.update(joystick_base)

        elif event.type == pygame.MOUSEBUTTONDOWN:

            if estado == "menu":

                if botao_jogar.collidepoint(event.pos):

                    resetar_jogo()

                    estado = "jogo"

                elif botao_sobre.collidepoint(event.pos):

                    estado = "sobre"

                elif botao_creditos.collidepoint(event.pos):

                    estado = "creditos"

    # =====================================
    # ESTADOS
    # =====================================

    if estado == "menu":

        desenhar_menu()

    elif estado == "jogo":

        desenhar_jogo()

    elif estado == "sobre":

        desenhar_sobre()

    elif estado == "creditos":

        desenhar_creditos()

    elif estado == "gameover":

        desenhar_gameover()

    pygame.display.flip()

    clock.tick(60)

pygame.quit()
sys.exit()