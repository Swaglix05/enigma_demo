import pygame, sys
from string import ascii_uppercase

pygame.init()
W, H = 1800, 1800 * 600 / 1100
FONT = pygame.font.SysFont("dejavusansmono", W * 20 // 1100)
BIG = pygame.font.SysFont("dejavusansmono", W * 30 // 1100)
SMALL = pygame.font.SysFont("dejavusansmono", W * 15 // 1100)
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Simple Enigma Visualizer")

# --- Enigma setup ---
alphabet = ascii_uppercase
all_rotors = [
    "JGDQOXUSCAMIFRVTPNEWKBLZYH",  # Rotor I
    "NTZPSFBOKMWRCJDIVLAEYUXHGQ",  # Rotor II
    "JVIUBHTCDYAKEQZPOSGXNRMWFL",  # Rotor III
    "SLVGBTFXJQOHEWIRZYAMKPCNDU",  # Rotor IV
    "CJGDPSHKTURAWZXFMYNQOBVLIE"  # Rotor V
]

# this is not used in the code, but here for reference
turnover = ["R", "F", "W", "K", "A"]  # (for each rotor), whatever that means

usedRotors = [2, 5, 3]

rotors = [all_rotors[usedRotors[i]-1] for i in range(3)]

reflector = "YRUHQSLDPXNGOKMIEBFZCWVJAT"
plugged = ["AE", "QT", "BD", "PO", "KL"]
positions = [24, 8, 17]

col1 = (255, 0, 255)
col2 = (255, 255, 0)


plugged_colors = [
    (255, 0, 0),  # bright red
    (0, 255, 0),  # green
    (0, 0, 255),  # blue
    (255, 165, 0),  # orange
    (0, 255, 255),  # cyan
    (180, 0, 255),  # purple
    (255, 105, 180),  # hot pink
    (0, 200, 100),  # teal-green
    col2,  # magenta
    col1,  # yellow
    (200, 150, 0),  # mustard
    (100, 150, 255),  # light blue
    (220, 100, 80)  # coral red
]
def change_plug(ch: str, plugged: list[str]):
    for j in plugged:
        if ch in j:
            return j[(j.index(ch) + 1) & 1]
    return ch


def enc_letter(c):
    # Step rotors
    positions[0] = (positions[0] + 1) % 26
    if positions[0] == 0:
        positions[1] = (positions[1] + 1) % 26
        if positions[1] == 0:
            positions[2] = (positions[2] + 1) % 26

    path = {"KEY": c}

    c = change_plug(c, plugged)
    path["PLUG_OUT_PRE"] = c

    idx = alphabet.index(c)

    # through rotors forward
    for i in range(3):
        idx = (idx + positions[i]) % 26
        idx = alphabet.index(rotors[i][idx])
        idx = (idx - positions[i]) % 26
        path[f"ROT_{i + 1}_PRE"] = alphabet[idx]

    # reflector
    idx = alphabet.index(reflector[idx])
    path["Ref_OUT_POST"] = alphabet[idx]

    # backwards
    for i in reversed(range(3)):
        idx = (idx + positions[i]) % 26
        idx = rotors[i].index(alphabet[idx])
        idx = (idx - positions[i]) % 26
        path[f"ROT_{i + 1}_POST"] = alphabet[idx]

    c = change_plug(alphabet[idx], plugged)
    path["LAMP"] = c
    return c, path


def get_plugged_color(ch):
    for i in range(len(plugged)):
        if ch in plugged[i]:
            return plugged_colors[i]
    return 200, 200, 200


# --- Drawing helpers ---
def draw_text(txt, pos, color=(255, 255, 255), font=FONT):
    screen.blit(font.render(txt, True, color), pos)


def draw_line(pos1, pos2, color=(255, 255, 255)):
    pygame.draw.line(screen, color, pos1, pos2)


def draw_machine(letter_in=None, letter_out=None):
    # Left side = Enigma keyboard
    draw_text("ENIGMA MACHINE", (W * 70 / 1100, H * 20 / 600), col1, BIG)
    alphabet_displayed = ["QWERTZUIO", "ASDFGHJK", "PYXCVBNML"]

    # Rotor window
    y3 = H * 80 / 600
    draw_text("Rotors:", (W * 60 / 1100, H * 80 / 600))
    for i, p in enumerate(positions):
        draw_text(f"{usedRotors[i]}:%02d" % (p,), (W * 150 / 1100 + (2 - i) * W * 60 / 1100, y3), (0, 255, 255))

    y1 = H * 160 / 600
    draw_text("Lampboard:", (W * 60 / 1100, y1 - H * 45 / 600))
    for i, row in enumerate(alphabet_displayed):
        for j, ch in enumerate(row):
            x = W * 70 / 1100 + (j % 9) * W * 30 / 1100 + (i % 2) * W * 15 / 1100
            y = y1 + i * H * 40 / 600
            col = col1 if ch == letter_out else (200, 200, 200)
            pygame.draw.circle(screen, col, (x, y), 20, 2)
            draw_text(ch, (x - W * 4.3 / 1100, y - H * 9 / 600), font=SMALL)

    y0 = H * 310 / 600
    draw_text("Input:", (W * 60 / 1100, y0 - H * 35 / 600))
    for i, row in enumerate(alphabet_displayed):
        for j, ch in enumerate(row):
            x = W * 70 / 1100 + (j % 9) * W * 30 / 1100 + (i % 2) * W * 15 / 1100
            y = y0 + i * H * 40 / 600
            col = col2 if ch == letter_in else (200, 200, 200)
            pygame.draw.circle(screen, col, (x, y), 20, 2)
            draw_text(ch, (x - W * 4.3 / 1100, y - H * 9 / 600), font=SMALL)

    y2 = H * 460 / 600
    draw_text("Plugboard:", (W * 60 / 1100, y2 - H * 45 / 600))
    for i, row in enumerate(alphabet_displayed):
        for j, ch in enumerate(row):
            x = W * 70 / 1100 + (j % 9) * W * 30 / 1100 + (i % 2) * W * 15 / 1100
            y = y2 + i * H * 40 / 600
            col = get_plugged_color(ch)
            pygame.draw.circle(screen, col, (x, y), 20, 2)
            draw_text(ch, (x - W * 4.3 / 1100, y - H * 9 / 600), font=SMALL)


def get_rotated(text: str, amount: int):
    return text[amount:] + text[:amount]


def plug_alph(alph: str, plugged: list[str]) -> str:
    res = ""
    for i in alph:
        added = False
        for j in plugged:
            if i in j:
                added = True
                res += j[(j.index(i) + 1) & 1]
        if not added:
            res += i
    return res


def draw_rotors(path: dict):
    x0 = W * 380 / 1100
    draw_text("ROTOR PATH VIEW", (x0, H * 20 / 600), col1, BIG)
    labels = ["Key/Lamp", "Plugboard", f"Rotor {usedRotors[0]}", f"Rotor {usedRotors[1]}", f"Rotor {usedRotors[2]}",
              "Reflector"]
    labels.reverse()

    x_big = W * 120 / 1100
    for i, lab in enumerate(labels):
        draw_text(lab, (x0 + i * x_big, H * 60 / 600))

    x_off = W * 15 / 1100
    x_small = W * 40 / 1100
    x1 = x0 + x_off

    y0 = H * 90 / 600
    y_step = H * 18 / 600

    def draw_row(text: str, x0: float, y0: float):
        for i, ch in enumerate(text):
            draw_text(ch, (x0, y0 + y_step * i), (200, 200, 200))

    # reflextor
    draw_row(alphabet, x1, y0)
    draw_row(reflector, x1 + x_small, y0)

    # rotor 3
    r3_rotated = get_rotated(rotors[2], positions[2])
    r3_alph = get_rotated(alphabet, positions[2])
    draw_row(r3_alph, x1 + x_big, y0)
    draw_row(r3_rotated, x1 + x_big + x_small, y0)

    # rotor 2
    r3_rotated = get_rotated(rotors[1], positions[1])
    r3_alph = get_rotated(alphabet, positions[1])
    draw_row(r3_alph, x1 + x_big * 2, y0)
    draw_row(r3_rotated, x1 + x_big * 2 + x_small, y0)

    # rotor 1
    r3_rotated = get_rotated(rotors[0], positions[0])
    r3_alph = get_rotated(alphabet, positions[0])
    draw_row(r3_alph, x1 + x_big * 3, y0)
    draw_row(r3_rotated, x1 + x_big * 3 + x_small, y0)

    # plugboard
    alph_plugged = plug_alph(alphabet, plugged)
    draw_row(alph_plugged, x1 + x_big * 4, y0)
    draw_row(alphabet, x1 + x_big * 4 + x_small, y0)

    # lamp
    draw_row(alphabet, x1 + x_big * 5 + x_small / 2, y0)

    if path is None:
        return

    def pos(text: str, ch: str, column):
        letterSize = W * 15 // 1100
        if column == 10:
            x = x1 + x_big * (column // 2) + x_small / 2
        else:
            x = x1 + x_big * (column // 2) + x_small * (column & 1)
        return x + letterSize / 2, y0 + text.index(ch) * y_step + letterSize / 2
    a=alphabet
    draw_line(pos(a, path["KEY"], 10), pos(a, path["KEY"], 9), col2)
    draw_line(pos(a, path["KEY"], 9), pos(a, path["PLUG_OUT_PRE"], 8), col2)
    draw_line(pos(a, path["PLUG_OUT_PRE"], 8), pos(a, path["PLUG_OUT_PRE"], 7), col2)
    draw_line(pos(a, path["PLUG_OUT_PRE"], 7), pos(a, path["ROT_1_PRE"], 6), col2)
    draw_line(pos(a, path["ROT_1_PRE"], 6), pos(a, path["ROT_1_PRE"], 5), col2)
    draw_line(pos(a, path["ROT_1_PRE"], 5), pos(a, path["ROT_2_PRE"], 4), col2)
    draw_line(pos(a, path["ROT_2_PRE"], 4), pos(a, path["ROT_2_PRE"], 3), col2)
    draw_line(pos(a, path["ROT_2_PRE"], 3), pos(a, path["ROT_3_PRE"], 2), col2)
    draw_line(pos(a, path["ROT_3_PRE"], 2), pos(a, path["ROT_3_PRE"], 1), col2)
    draw_line(pos(a, path["ROT_3_PRE"], 1), pos(a, path["Ref_OUT_POST"], 0), (0, 255, 255))
    draw_line(pos(a, path["Ref_OUT_POST"], 0), pos(a, path["Ref_OUT_POST"], 1), (0, 255, 255))
    draw_line(pos(a, path["Ref_OUT_POST"], 1), pos(a, path["Ref_OUT_POST"], 2), col1)
    draw_line(pos(a, path["Ref_OUT_POST"], 2), pos(a, path["ROT_3_POST"], 3), col1)
    draw_line(pos(a, path["ROT_3_POST"], 3), pos(a, path["ROT_3_POST"], 4), col1)
    draw_line(pos(a, path["ROT_3_POST"], 4), pos(a, path["ROT_2_POST"], 5), col1)
    draw_line(pos(a, path["ROT_2_POST"], 5), pos(a, path["ROT_2_POST"], 6), col1)
    draw_line(pos(a, path["ROT_2_POST"], 6), pos(a, path["ROT_1_POST"], 7), col1)
    draw_line(pos(a, path["ROT_1_POST"], 7), pos(a, path["ROT_1_POST"], 8), col1)
    draw_line(pos(a, path["ROT_1_POST"], 8), pos(a, path["LAMP"], 9), col1)
    draw_line(pos(a, path["LAMP"], 9), pos(a, path["LAMP"], 10), col1)


# --- Main loop ---
pressed_letter = None
output_letter = None

path = None
text = ""

while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN:
            key = e.unicode.upper()
            if key in alphabet:
                pressed_letter = key
                output_letter, path = enc_letter(key)
                text += output_letter
        # if e.type == pygame.KEYUP:
            # pressed_letter = None
            # output_letter = None
    screen.fill((0, 0, 0))
    draw_machine(pressed_letter, output_letter)
    draw_rotors(path)
    if len(text) > 0:
        draw_text(f"Text: {text}", (W * 700 / 1100, H * 20 / 600), font = BIG)

    pygame.display.flip()
