import math
import random

import pygame

from partida import Partida
from rede import CIDADE, SUBESTACAO, USINA

WIDTH = 1240
HEIGHT = 800
FPS = 60
ANIMATION_INTERVAL = 320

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
FAILED = (226, 82, 88)
TYPE_COLORS = {
    USINA: (249, 159, 58),
    SUBESTACAO: (75, 156, 222),
    CIDADE: (76, 190, 133),
}
TYPE_LABELS = {
    USINA: "Usina",
    SUBESTACAO: "Subestacao",
    CIDADE: "Cidade",
}


def _network_positions(network, area):
    inner = area.inflate(-52, -58)
    return {
        vertex: (
            int(inner.left + network.no(vertex).x * inner.width),
            int(inner.top + network.no(vertex).y * inner.height),
        )
        for vertex in network.grafo.vertices()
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
    pygame.draw.line(surface, PANEL_BORDER, line_start, base, 5)
    pygame.draw.line(surface, color, line_start, base, 2)
    pygame.draw.polygon(
        surface,
        PANEL_BORDER,
        [
            tip,
            (round(base[0] + px * 6), round(base[1] + py * 6)),
            (round(base[0] - px * 6), round(base[1] - py * 6)),
        ],
    )
    pygame.draw.polygon(
        surface,
        color,
        [
            tip,
            (round(base[0] + px * 4), round(base[1] + py * 4)),
            (round(base[0] - px * 4), round(base[1] - py * 4)),
        ],
    )


def _draw_failed_line(surface, start, end, selected):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length == 0:
        return
    color = CURRENT if selected else FAILED
    ux, uy = dx / length, dy / length
    first = (start[0] + ux * 20, start[1] + uy * 20)
    last = (end[0] - ux * 20, end[1] - uy * 20)
    visible_length = math.hypot(last[0] - first[0], last[1] - first[1])
    if visible_length <= 0:
        return
    sx = (last[0] - first[0]) / visible_length
    sy = (last[1] - first[1]) / visible_length
    middle_offset = visible_length / 2
    for offset in range(0, int(visible_length), 16):
        stop = min(offset + 9, visible_length)
        if offset <= middle_offset + 12 and stop >= middle_offset - 12:
            continue
        a = (round(first[0] + sx * offset), round(first[1] + sy * offset))
        b = (round(first[0] + sx * stop), round(first[1] + sy * stop))
        pygame.draw.line(surface, PANEL_BORDER, a, b, 5)
        pygame.draw.line(surface, color, a, b, 2)

    middle = ((start[0] + end[0]) // 2, (start[1] + end[1]) // 2)
    pygame.draw.circle(surface, PANEL, middle, 9)
    pygame.draw.circle(surface, color, middle, 8, width=2)
    pygame.draw.line(
        surface, color, (middle[0] - 4, middle[1] - 4),
        (middle[0] + 4, middle[1] + 4), 2
    )
    pygame.draw.line(
        surface, color, (middle[0] - 4, middle[1] + 4),
        (middle[0] + 4, middle[1] - 4), 2
    )


def _visible_line_segment(start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length = math.hypot(dx, dy)
    if length <= 40:
        return None
    ux, uy = dx / length, dy / length
    return (
        (round(start[0] + ux * 20), round(start[1] + uy * 20)),
        (round(end[0] - ux * 20), round(end[1] - uy * 20)),
    )


def _place_label(
    label_surface, candidates, bounds, node_bounds, occupied, line_segments
):
    best_rect = None
    best_score = None
    for anchor, point in candidates:
        label_rect = label_surface.get_rect(**{anchor: point})
        label_box = label_rect.inflate(12, 8)
        label_box.clamp_ip(bounds)
        label_rect.topleft = (label_box.x + 6, label_box.y + 4)
        line_check_box = label_box.inflate(6, 6)
        score = (
            sum(label_box.colliderect(other.inflate(4, 4)) for other in occupied),
            sum(label_box.colliderect(other) for other in node_bounds),
            sum(
                bool(line_check_box.clipline(start, end))
                for start, end in line_segments
            ),
        )
        if best_score is None or score < best_score:
            best_rect = label_rect
            best_score = score
            if score == (0, 0, 0):
                break
    return best_rect


def _draw_legend(surface, area, font):
    strip = pygame.Rect(
        area.left + 18, area.bottom - 36, area.width - 36, 30
    )
    pygame.draw.rect(surface, (19, 28, 40), strip, border_radius=7)
    pygame.draw.rect(surface, PANEL_BORDER, strip, width=1, border_radius=7)
    x = strip.left + 12
    center_y = strip.centery

    title = font.render("LEGENDA", True, TEXT)
    surface.blit(title, (x, title.get_rect(midleft=(x, center_y)).top))
    x += title.get_width() + 16

    for kind, label in (
        (USINA, "Usina"),
        (SUBESTACAO, "Subestacao"),
        (CIDADE, "Cidade"),
    ):
        color = TYPE_COLORS[kind]
        if kind == SUBESTACAO:
            icon = pygame.Rect(x, center_y - 6, 12, 12)
            pygame.draw.rect(surface, color, icon, border_radius=3)
        elif kind == USINA:
            points = [
                (x + 6, center_y - 7), (x + 12, center_y - 4),
                (x + 12, center_y + 4), (x + 6, center_y + 7),
                (x, center_y + 4), (x, center_y - 4),
            ]
            pygame.draw.polygon(surface, color, points)
        else:
            pygame.draw.circle(surface, color, (x + 6, center_y), 6)
        x += 18
        text = font.render(label, True, MUTED)
        surface.blit(text, (x, text.get_rect(midleft=(x, center_y)).top))
        x += text.get_width() + 12

    for color, label, dashed in (
        (ENERGY_LINE, "Com fluxo", False),
        (DOWN, "Sem fluxo", False),
        (FAILED, "Caida", True),
    ):
        if dashed:
            pygame.draw.line(surface, color, (x, center_y), (x + 7, center_y), 2)
            pygame.draw.line(surface, color, (x + 11, center_y), (x + 18, center_y), 2)
        else:
            pygame.draw.line(surface, color, (x, center_y), (x + 18, center_y), 3)
        x += 24
        text = font.render(label, True, MUTED)
        surface.blit(text, (x, text.get_rect(midleft=(x, center_y)).top))
        x += text.get_width() + 12


def _draw_network(
    surface, partida, area, energized, current, selected_vertex,
    selected_line, fonts
):
    network = partida.rede
    pygame.draw.rect(surface, PANEL, area, border_radius=18)
    pygame.draw.rect(surface, PANEL_BORDER, area, width=1, border_radius=18)

    inner = area.inflate(-52, -58)
    for index in range(1, 5):
        x = inner.left + inner.width * index // 5
        pygame.draw.line(surface, GRID, (x, inner.top), (x, inner.bottom), 1)

    positions = _network_positions(network, area)
    line_segments = []
    for u, v in network.linhas():
        segment = _visible_line_segment(positions[u], positions[v])
        if segment is not None:
            line_segments.append(segment)
        if (u, v) in network.caidas:
            _draw_failed_line(
                surface, positions[u], positions[v], (u, v) == selected_line
            )
            continue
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
            glow = tuple(channel // 3 for channel in color)
            pygame.draw.circle(surface, glow, center, 26)
            pygame.draw.circle(surface, color, center, 24, width=2)
        if vertex == current:
            pygame.draw.circle(surface, CURRENT, center, 29, width=3)
        if vertex == selected_vertex:
            pygame.draw.circle(surface, TEXT, center, 33, width=2)
        if node.tipo == SUBESTACAO:
            node_shape = pygame.Rect(center[0] - 18, center[1] - 18, 36, 36)
            pygame.draw.rect(surface, fill, node_shape, border_radius=8)
            pygame.draw.rect(
                surface, (235, 242, 249), node_shape, width=1, border_radius=8
            )
        elif node.tipo == USINA:
            points = [
                (center[0], center[1] - 18),
                (center[0] + 16, center[1] - 9),
                (center[0] + 16, center[1] + 9),
                (center[0], center[1] + 18),
                (center[0] - 16, center[1] + 9),
                (center[0] - 16, center[1] - 9),
            ]
            pygame.draw.polygon(surface, fill, points)
            pygame.draw.polygon(surface, (235, 242, 249), points, width=1)
        else:
            pygame.draw.circle(surface, fill, center, 18)
            pygame.draw.circle(surface, (235, 242, 249), center, 18, width=1)

        id_text = fonts["small"].render(vertex, True, TEXT)
        surface.blit(id_text, id_text.get_rect(center=center))

    vertices = network.grafo.vertices()
    bounds = pygame.Rect(
        area.left + 10, area.top + 10, area.width - 20, area.height - 46
    )
    node_bounds = [
        pygame.Rect(positions[vertex][0] - 25, positions[vertex][1] - 25, 50, 50)
        for vertex in vertices
    ]
    occupied = []
    for vertex in vertices:
        node = network.no(vertex)
        center = positions[vertex]
        is_energized = vertex in energized
        label = f"{node.nome}  {node.populacao}k" if node.tipo == CIDADE else node.nome
        label_color = TEXT if is_energized else (205, 215, 227)
        label_surface = fonts["label"].render(label, True, label_color)
        if node.tipo == CIDADE:
            candidates = [
                ("midbottom", (center[0], center[1] - 38)),
                ("midtop", (center[0], center[1] + 38)),
                ("midright", (center[0] - 28, center[1])),
                ("midleft", (center[0] + 28, center[1])),
            ]
        elif node.x > 0.78:
            candidates = [
                ("midright", (center[0] - 27, center[1])),
                ("midleft", (center[0] + 27, center[1])),
                ("midbottom", (center[0], center[1] - 27)),
                ("midtop", (center[0], center[1] + 27)),
            ]
        else:
            candidates = [
                ("midleft", (center[0] + 27, center[1])),
                ("midright", (center[0] - 27, center[1])),
                ("midbottom", (center[0], center[1] - 27)),
                ("midtop", (center[0], center[1] + 27)),
            ]
        if node.tipo == CIDADE:
            for distance in range(54, 151, 16):
                candidates.extend(
                    [
                        ("midbottom", (center[0], center[1] - distance)),
                        ("midtop", (center[0], center[1] + distance)),
                    ]
                )
            for distance in range(48, 113, 16):
                candidates.extend(
                    [
                        ("midright", (center[0] - distance, center[1])),
                        ("midleft", (center[0] + distance, center[1])),
                    ]
                )
        else:
            for distance in range(43, 124, 16):
                if node.x > 0.78:
                    candidates.extend(
                        [
                            ("midright", (center[0] - distance, center[1])),
                            ("midleft", (center[0] + distance, center[1])),
                        ]
                    )
                else:
                    candidates.extend(
                        [
                            ("midleft", (center[0] + distance, center[1])),
                            ("midright", (center[0] - distance, center[1])),
                        ]
                    )
                candidates.extend(
                    [
                        ("midbottom", (center[0], center[1] - distance)),
                        ("midtop", (center[0], center[1] + distance)),
                    ]
                )
        other_nodes = [
            node_bounds[index]
            for index, other in enumerate(vertices)
            if other != vertex
        ]
        label_rect = _place_label(
            label_surface, candidates, bounds, other_nodes, occupied, line_segments
        )
        assert label_rect is not None
        background = (27, 38, 51) if is_energized else (20, 29, 41)
        label_box = label_rect.inflate(12, 8)
        pygame.draw.rect(surface, background, label_box, border_radius=6)
        pygame.draw.rect(surface, PANEL_BORDER, label_box, width=1, border_radius=6)
        surface.blit(label_surface, label_rect)
        occupied.append(label_box)

    _draw_legend(surface, area, fonts["tiny"])


def _draw_wrapped(surface, font, text, color, x, y, max_width, max_lines=2):
    lines = []
    current_line = ""
    for word in text.split():
        candidate = f"{current_line} {word}".strip()
        if current_line and font.size(candidate)[0] > max_width:
            lines.append(current_line)
            current_line = word
        else:
            current_line = candidate
    if current_line:
        lines.append(current_line)

    for line in lines[:max_lines]:
        surface.blit(font.render(line, True, color), (x, y))
        y += font.get_linesize()
    return y


def _draw_game_panel(
    surface, area, partida, step, total, paused,
    selected_vertex, selected_line, notice, last_summary, button_rect, fonts
):
    network = partida.rede
    x = area.left + 24
    right = area.right - 24
    width = right - x
    pygame.draw.rect(surface, PANEL, area, border_radius=18)
    pygame.draw.rect(surface, PANEL_BORDER, area, width=1, border_radius=18)

    title = "FIM DE JOGO" if partida.fim else f"RODADA {partida.rodada}"
    title_color = FAILED if partida.fim else ENERGY
    surface.blit(fonts["section"].render(title, True, title_color), (x, area.top + 20))

    card_y = area.top + 55
    card_width = (width - 10) // 2
    for index, (label, value) in enumerate(
        (("ORCAMENTO", f"{partida.orcamento}"), ("PONTOS", f"{partida.pontos}"))
    ):
        card = pygame.Rect(x + index * (card_width + 10), card_y, card_width, 48)
        pygame.draw.rect(surface, (31, 43, 58), card, border_radius=9)
        surface.blit(fonts["small"].render(label, True, MUTED), (card.x + 10, card.y + 7))
        surface.blit(fonts["body"].render(value, True, TEXT), (card.x + 10, card.y + 23))

    y = card_y + 60
    surface.blit(
        fonts["small"].render(f"CONFIANCA  {partida.confianca}%", True, MUTED),
        (x, y),
    )
    bar = pygame.Rect(x, y + 22, width, 9)
    pygame.draw.rect(surface, (39, 52, 68), bar, border_radius=5)
    if partida.confianca > 0:
        fill = bar.copy()
        fill.width = round(bar.width * partida.confianca / 100)
        trust_color = ENERGY if partida.confianca > 35 else CURRENT
        if partida.confianca <= 15:
            trust_color = FAILED
        pygame.draw.rect(surface, trust_color, fill, border_radius=5)

    y += 43
    cities_on = len(network.cidades_atendidas())
    city_text = f"CIDADES COM ENERGIA  {cities_on}/{len(network.cidades())}"
    surface.blit(fonts["small"].render(city_text, True, TEXT), (x, y))
    y += 23
    progress_text = f"Animacao BFS  {step}/{total}"
    if paused and step < total:
        progress_text += "  (pausada)"
    surface.blit(fonts["small"].render(progress_text, True, MUTED), (x, y))
    y += 23
    isolated_regions = len(network.regioes_apagadas())
    regions_text = f"REGIOES ISOLADAS  {isolated_regions}"
    surface.blit(fonts["small"].render(regions_text, True, MUTED), (x, y))

    separator_y = area.top + 226
    pygame.draw.line(surface, PANEL_BORDER, (x, separator_y), (right, separator_y), 1)
    section_y = separator_y + 14
    surface.blit(fonts["section"].render("ANALISE DA REDE", True, TEXT), (x, section_y))
    content_y = section_y + 29
    if selected_line in network.caidas:
        u, v = selected_line
        line_label = f"{network.no(u).nome} -> {network.no(v).nome}"
        _draw_wrapped(surface, fonts["small"], line_label, CURRENT, x, content_y, width)
        content_y += fonts["small"].get_linesize()
        line_cost = partida.custo(u, v)
        detail = f"Reparo: {line_cost} | Orcamento: {partida.orcamento}"
        _draw_wrapped(surface, fonts["small"], detail, MUTED, x, content_y, width)
    elif selected_vertex in network.grafo:
        node = network.no(selected_vertex)
        name = f"{TYPE_LABELS.get(node.tipo, 'No')}: {node.nome}"
        _draw_wrapped(surface, fonts["small"], name, CURRENT, x, content_y, width)
        dependents = [network.no(v).nome for v in network.dependentes(selected_vertex)]
        dependent_text = (
            "Dependentes: " + ", ".join(dependents)
            if dependents else "Sem dependentes ligados."
        )
        _draw_wrapped(
            surface, fonts["small"], dependent_text, MUTED, x,
            content_y + fonts["small"].get_linesize(), width
        )
    else:
        _draw_wrapped(
            surface, fonts["small"],
            "Clique em subestacao para ver dependentes.",
            MUTED, x, content_y, width
        )

    notice_y = area.top + 327
    if notice:
        _draw_wrapped(surface, fonts["small"], notice, CURRENT, x, notice_y, width)
    elif last_summary:
        _draw_wrapped(surface, fonts["small"], last_summary, MUTED, x, notice_y, width)

    log_y = area.top + 370
    pygame.draw.line(surface, PANEL_BORDER, (x, log_y), (right, log_y), 1)
    log_y += 10
    for entry in partida.log[-2:]:
        log_y = _draw_wrapped(
            surface, fonts["tiny"], entry, MUTED, x, log_y, width, max_lines=1
        ) + 2

    button_color = (43, 130, 102) if not partida.fim else (160, 62, 69)
    pygame.draw.rect(surface, button_color, button_rect, border_radius=10)
    pygame.draw.rect(surface, (91, 190, 151), button_rect, width=1, border_radius=10)
    button_text = "NOVA PARTIDA" if partida.fim else "ENCERRAR RODADA"
    text = fonts["body"].render(button_text, True, TEXT)
    surface.blit(text, text.get_rect(center=button_rect.center))

    controls_y = button_rect.bottom + 12
    controls = (
        "Clique na linha vermelha: reparar",
        "ENTER: encerrar rodada",
        "ESPACO: pausar / continuar BFS",
        "T: abrir tutorial",
        "N: nova partida   ESC: sair",
    )
    for line in controls:
        surface.blit(fonts["tiny"].render(line, True, MUTED), (x, controls_y))
        controls_y += 22


def _point_segment_distance(point, start, end):
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    length_squared = dx * dx + dy * dy
    if length_squared == 0:
        return math.hypot(point[0] - start[0], point[1] - start[1])
    projection = (
        (point[0] - start[0]) * dx + (point[1] - start[1]) * dy
    ) / length_squared
    projection = max(0, min(1, projection))
    closest = (start[0] + projection * dx, start[1] + projection * dy)
    return math.hypot(point[0] - closest[0], point[1] - closest[1])


def _animation_state(partida):
    result = partida.rede.energia()
    energized = set(partida.rede.usinas())
    order = [vertex for vertex in result.ordem if vertex not in energized]
    return energized, order


def _draw_tutorial(surface, fonts, close_button):
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((5, 10, 16, 215))
    surface.blit(shade, (0, 0))

    dialog = pygame.Rect(200, 70, 840, 660)
    pygame.draw.rect(surface, PANEL, dialog, border_radius=18)
    pygame.draw.rect(surface, PANEL_BORDER, dialog, width=2, border_radius=18)

    x = dialog.left + 38
    title = fonts["title"].render("COMO JOGAR", True, TEXT)
    surface.blit(title, (x, dialog.top + 24))
    intro = fonts["small"].render(
        "Guia rapido para operar a rede eletrica.", True, MUTED
    )
    surface.blit(intro, (x, dialog.top + 74))
    pygame.draw.line(
        surface, PANEL_BORDER, (x, dialog.top + 112),
        (dialog.right - 38, dialog.top + 112), 1
    )

    instructions = (
        "1. OBJETIVO: mantenha as cidades atendidas e a confianca acima de zero.",
        "2. REPARO: clique em uma linha vermelha. O custo aparece no painel e e descontado do orcamento.",
        "3. BFS: acompanhe a energia saindo das usinas. Use ESPACO para pausar ou continuar a animacao.",
        "4. ANALISE: clique em um no para ver quais pontos dependem dele.",
        "5. RODADA: pressione ENTER ou clique em ENCERRAR RODADA. A tempestade pode derrubar novas linhas.",
        "6. PARTIDA: marque pontos mantendo cidades acesas. A partida acaba quando a confianca zera.",
    )
    item_y = dialog.top + 130
    item_height = 64
    for instruction in instructions:
        item = pygame.Rect(x, item_y, dialog.width - 76, item_height)
        pygame.draw.rect(surface, (31, 43, 58), item, border_radius=8)
        _draw_wrapped(
            surface, fonts["small"], instruction, TEXT,
            item.left + 14, item.top + 8, item.width - 28, max_lines=2
        )
        item_y += item_height + 8

    pygame.draw.rect(surface, (43, 130, 102), close_button, border_radius=9)
    pygame.draw.rect(surface, (91, 190, 151), close_button, width=1, border_radius=9)
    close_text = fonts["body"].render("FECHAR  [T]", True, TEXT)
    surface.blit(close_text, close_text.get_rect(center=close_button.center))


def _new_game(rng):
    return Partida(semente=rng.randrange(0, 2**32))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Blackout - Rede Eletrica em Crise")
    clock = pygame.time.Clock()
    fonts = {
        "title": pygame.font.Font(None, 48),
        "section": pygame.font.Font(None, 29),
        "body": pygame.font.Font(None, 26),
        "label": pygame.font.Font(None, 22),
        "small": pygame.font.Font(None, 21),
        "tiny": pygame.font.Font(None, 19),
    }

    rng = random.Random()
    partida = _new_game(rng)
    energized, order = _animation_state(partida)
    step = 0
    current = None
    elapsed = 0
    paused = False
    selected_vertex = None
    selected_line = None
    notice = ""
    notice_until = 0
    last_summary = ""
    running = True

    map_area = pygame.Rect(28, 112, 840, 650)
    panel_area = pygame.Rect(888, 112, 324, 650)
    button_rect = pygame.Rect(panel_area.left + 24, panel_area.top + 436, panel_area.width - 48, 44)
    tutorial_button_rect = pygame.Rect(WIDTH - 190, 25, 160, 42)
    tutorial_close_rect = pygame.Rect(820, 666, 180, 42)

    def reset_animation():
        nonlocal energized, order, step, current, elapsed, paused
        energized, order = _animation_state(partida)
        step, current, elapsed, paused = 0, None, 0, False

    def start_new_game():
        nonlocal partida, selected_vertex, selected_line, notice, last_summary
        partida = _new_game(rng)
        selected_vertex = None
        selected_line = None
        notice = "Nova rede: repare as linhas caidas antes de encerrar a rodada."
        last_summary = ""
        reset_animation()

    def finish_round():
        nonlocal notice, notice_until, last_summary, selected_line
        summary = partida.encerrar_rodada()
        if summary is None:
            return
        last_summary = (
            f"Rodada {summary.rodada}: +{summary.pontos} pontos, "
            f"+{summary.receita} moedas."
        )
        if summary.fim:
            notice = "A confianca chegou a zero. Fim de jogo."
        else:
            notice = f"A tempestade derrubou {len(partida.ultima_tempestade)} linha(s)."
        notice_until = pygame.time.get_ticks() + 4500
        selected_line = None
        reset_animation()

    def repair_line(line):
        nonlocal selected_vertex, selected_line, notice, notice_until
        u, v = line
        selected_vertex = None
        selected_line = line
        cost = partida.custo(u, v)
        if partida.reparar(u, v):
            notice = f"Linha reparada: -{cost} moedas."
            selected_line = None
            reset_animation()
        else:
            notice = f"Orcamento insuficiente: o reparo custa {cost} moedas."
        notice_until = pygame.time.get_ticks() + 3500

    def handle_click(position):
        nonlocal selected_vertex, selected_line, notice, notice_until, show_tutorial
        if tutorial_button_rect.collidepoint(position):
            show_tutorial = True
            return
        if button_rect.collidepoint(position):
            if partida.fim:
                start_new_game()
            else:
                finish_round()
            return
        if not map_area.collidepoint(position) or partida.fim:
            return

        positions = _network_positions(partida.rede, map_area)
        nearest_failed = None
        nearest_distance = 12
        for u, v in partida.rede.linhas_caidas():
            distance = _point_segment_distance(position, positions[u], positions[v])
            if distance < nearest_distance:
                nearest_failed = (u, v)
                nearest_distance = distance
        if nearest_failed is not None:
            repair_line(nearest_failed)
            return

        nearest_vertex = None
        nearest_distance = 22
        for vertex, center in positions.items():
            distance = math.hypot(position[0] - center[0], position[1] - center[1])
            if distance < nearest_distance:
                nearest_vertex = vertex
                nearest_distance = distance
        if nearest_vertex is not None:
            selected_vertex = nearest_vertex
            selected_line = None
            node_name = partida.rede.no(nearest_vertex).nome
            notice = f"Selecionado: {node_name}."
            notice_until = pygame.time.get_ticks() + 2500

    show_tutorial = False
    while running:
        elapsed_frame = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue
            if show_tutorial:
                if event.type == pygame.KEYDOWN and event.key in (
                    pygame.K_ESCAPE, pygame.K_t
                ):
                    show_tutorial = False
                elif (
                    event.type == pygame.MOUSEBUTTONDOWN
                    and event.button == 1
                    and tutorial_close_rect.collidepoint(event.pos)
                ):
                    show_tutorial = False
                continue
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_t:
                    show_tutorial = True
                elif event.key == pygame.K_n:
                    start_new_game()
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if not partida.fim:
                        finish_round()
                elif event.key == pygame.K_SPACE and step < len(order):
                    paused = not paused
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(event.pos)

        now = pygame.time.get_ticks()
        if notice and now >= notice_until:
            notice = ""
        if not paused and not show_tutorial and step < len(order):
            elapsed += elapsed_frame
            if elapsed >= ANIMATION_INTERVAL:
                elapsed -= ANIMATION_INTERVAL
                current = order[step]
                energized.add(current)
                step += 1

        screen.fill(BACKGROUND)
        title = fonts["title"].render("BLACKOUT", True, TEXT)
        subtitle = fonts["small"].render(
            "Repare as linhas caidas e mantenha as cidades com energia", True, MUTED
        )
        screen.blit(title, (30, 25))
        screen.blit(subtitle, (250, 40))
        pygame.draw.rect(
            screen, (32, 51, 67), tutorial_button_rect, border_radius=9
        )
        pygame.draw.rect(
            screen, PANEL_BORDER, tutorial_button_rect, width=1, border_radius=9
        )
        tutorial_text = fonts["small"].render("TUTORIAL  [T]", True, TEXT)
        screen.blit(
            tutorial_text,
            tutorial_text.get_rect(center=tutorial_button_rect.center),
        )

        _draw_network(
            screen, partida, map_area, energized, current, selected_vertex,
            selected_line, fonts
        )
        _draw_game_panel(
            screen, panel_area, partida, step, len(order),
            paused, selected_vertex, selected_line, notice, last_summary,
            button_rect, fonts
        )
        if show_tutorial:
            _draw_tutorial(screen, fonts, tutorial_close_rect)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
