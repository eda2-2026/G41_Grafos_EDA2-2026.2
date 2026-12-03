import math
import random

import pygame

from rede import CIDADE, SUBESTACAO, USINA, gerar_rede

WIDTH = 1240
HEIGHT = 800
FPS = 60
ANIMATION_INTERVAL = 420

BACKGROUND = (12, 18, 27)
PANEL = (22, 31, 43)
PANEL_BORDER = (40, 54, 70)
GRID = (28, 40, 54)
TEXT = (235, 242, 249)
MUTED = (145, 161, 179)
ENERGY = (61, 220, 151)
ENERGY_LINE = (48, 177, 130)
CURRENT = (255, 202, 87)
DOWN = (66, 78, 94)
TYPE_COLORS = {
    USINA: (249, 159, 58),
    SUBESTACAO: (75, 156, 222),
    CIDADE: (76, 190, 133),
}


def _draw_arrow(surface, start, end, color):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return

    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    line_start = (round(start[0] + ux * 22), round(start[1] + uy * 22))
    tip = (round(end[0] - ux * 24), round(end[1] - uy * 24))
    base = (round(tip[0] - ux * 10), round(tip[1] - uy * 10))
    pygame.draw.line(surface, color, line_start, base, 3)
    pygame.draw.polygon(
        surface,
        color,
        [
            tip,
            (round(base[0] + px * 5), round(base[1] + py * 5)),
            (round(base[0] - px * 5), round(base[1] - py * 5)),
        ],
    )


def _draw_network(surface, network, area, energized, current, fonts):
    pygame.draw.rect(surface, PANEL, area, border_radius=18)
    pygame.draw.rect(surface, PANEL_BORDER, area, width=1, border_radius=18)

    inner = area.inflate(-52, -58)
    for index in range(1, 5):
        x = inner.left + inner.width * index // 5
        pygame.draw.line(surface, GRID, (x, inner.top), (x, inner.bottom), 1)

    positions = {}
    for vertex in network.grafo.vertices():
        node = network.no(vertex)
        positions[vertex] = (
            int(inner.left + node.x * inner.width),
            int(inner.top + node.y * inner.height),
        )

    for u, v in network.linhas():
        line_color = (
            ENERGY_LINE
            if u in energized and v in energized and network.linha_ativa(u, v)
            else DOWN
        )
        _draw_arrow(surface, positions[u], positions[v], line_color)

    for vertex in network.grafo.vertices():
        node = network.no(vertex)
        center = positions[vertex]
        is_energized = vertex in energized
        color = TYPE_COLORS.get(node.tipo, (155, 165, 180))
        fill = color if is_energized else (54, 63, 76)

        if is_energized:
            pygame.draw.circle(surface, (*color, 45), center, 27)
            pygame.draw.circle(surface, color, center, 24, width=2)
        if vertex == current:
            pygame.draw.circle(surface, CURRENT, center, 29, width=3)
        pygame.draw.circle(surface, fill, center, 18)
        pygame.draw.circle(surface, (235, 242, 249), center, 18, width=1)

        id_text = fonts["small"].render(vertex, True, TEXT)
        surface.blit(id_text, id_text.get_rect(center=center))

        label = f"{node.nome}  {node.populacao}k" if node.tipo == CIDADE else node.nome
        label_color = TEXT if is_energized else MUTED
        label_surface = fonts["label"].render(label, True, label_color)
        if node.x > 0.78:
            label_rect = label_surface.get_rect(
                midright=(center[0] - 27, center[1])
            )
        else:
            label_rect = label_surface.get_rect(
                midleft=(center[0] + 27, center[1])
            )
        surface.blit(label_surface, label_rect)


def _draw_panel(surface, area, network, result, energized, current, step, total, paused, fonts):
    pygame.draw.rect(surface, PANEL, area, border_radius=18)
    pygame.draw.rect(surface, PANEL_BORDER, area, width=1, border_radius=18)

    x = area.left + 24
    y = area.top + 24
    surface.blit(fonts["section"].render("PROPAGACAO BFS", True, ENERGY), (x, y))
    y += 42

    if current is None:
        status = "Pronto para iniciar" if step == 0 else "Propagacao concluida"
        detail = "Usinas sao as origens da busca."
    else:
        node = network.no(current)
        status = f"{current} - {node.nome}"
        detail = f"Distancia da usina: {result.dist[current]} salto(s)"
    if paused and step < total:
        detail = "Pausado - pressione ESPACO para continuar"

    surface.blit(fonts["body"].render(status, True, TEXT), (x, y))
    y += 34
    surface.blit(fonts["small"].render(detail, True, MUTED), (x, y))
    y += 38

    progress_width = area.width - 48
    pygame.draw.rect(
        surface, (39, 52, 68), (x, y, progress_width, 10), border_radius=5
    )
    progress = 1.0 if total == 0 else step / total
    pygame.draw.rect(
        surface,
        ENERGY,
        (x, y, int(progress_width * progress), 10),
        border_radius=5,
    )
    y += 30

    cities_on = sum(1 for city in network.cidades() if city in energized)
    metrics = [
        ("Nos energizados", f"{len(energized)} / {len(network.grafo)}"),
        ("Cidades atendidas", f"{cities_on} / {len(network.cidades())}"),
        ("Saltos exibidos", f"{step} / {total}"),
    ]
    for label, value in metrics:
        surface.blit(fonts["small"].render(label, True, MUTED), (x, y))
        value_surface = fonts["body"].render(value, True, TEXT)
        surface.blit(value_surface, value_surface.get_rect(topright=(area.right - 24, y - 3)))
        y += 31

    y += 12
    pygame.draw.line(surface, PANEL_BORDER, (x, y), (area.right - 24, y), 1)
    y += 18
    surface.blit(fonts["section"].render("LEGENDA", True, TEXT), (x, y))
    y += 33
    legend = [
        (USINA, "Usina"),
        (SUBESTACAO, "Subestacao"),
        (CIDADE, "Cidade"),
    ]
    for kind, label in legend:
        pygame.draw.circle(surface, TYPE_COLORS[kind], (x + 7, y + 8), 7)
        surface.blit(fonts["small"].render(label, True, MUTED), (x + 22, y))
        y += 27

    y += 8
    pygame.draw.line(surface, PANEL_BORDER, (x, y), (area.right - 24, y), 1)
    y += 18
    surface.blit(fonts["section"].render("CONTROLES", True, TEXT), (x, y))
    y += 31
    for label in ("ESPACO  Pausar / continuar", "R  Reiniciar animacao", "N  Nova rede", "ESC  Sair"):
        surface.blit(fonts["small"].render(label, True, MUTED), (x, y))
        y += 25


def _estado_bfs(network):
    result = network.energia()
    sources = set(network.usinas())
    order = [vertex for vertex in result.ordem if vertex not in sources]
    return result, sources, order


def _nova_animacao(rng):
    network = gerar_rede(rng)
    result, sources, order = _estado_bfs(network)
    return network, result, sources, order


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Blackout - Propagacao de Energia")
    clock = pygame.time.Clock()
    fonts = {
        "title": pygame.font.Font(None, 42),
        "section": pygame.font.Font(None, 25),
        "body": pygame.font.Font(None, 23),
        "label": pygame.font.Font(None, 19),
        "small": pygame.font.Font(None, 18),
    }

    rng = random.Random()
    network, result, energized, order = _nova_animacao(rng)
    step = 0
    current = None
    elapsed = 0
    paused = False
    running = True

    map_area = pygame.Rect(28, 112, 840, 650)
    panel_area = pygame.Rect(888, 112, 324, 650)

    while running:
        elapsed_frame = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE and step < len(order):
                    paused = not paused
                elif event.key == pygame.K_r:
                    result, energized, order = _estado_bfs(network)
                    step, current, elapsed, paused = 0, None, 0, False
                elif event.key == pygame.K_n:
                    network, result, energized, order = _nova_animacao(rng)
                    step, current, elapsed, paused = 0, None, 0, False

        if not paused and step < len(order):
            elapsed += elapsed_frame
            if elapsed >= ANIMATION_INTERVAL:
                elapsed -= ANIMATION_INTERVAL
                current = order[step]
                energized.add(current)
                step += 1

        screen.fill(BACKGROUND)
        title = fonts["title"].render("BLACKOUT", True, TEXT)
        subtitle = fonts["small"].render(
            "A energia se propaga pela rede, camada por camada", True, MUTED
        )
        screen.blit(title, (30, 25))
        screen.blit(subtitle, (250, 40))

        _draw_network(screen, network, map_area, energized, current, fonts)
        _draw_panel(
            screen,
            panel_area,
            network,
            result,
            energized,
            current,
            step,
            len(order),
            paused,
            fonts,
        )
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
