import os
import tkinter as tk
from tkinter import scrolledtext

import game_logic
from game_logic import game
from data import ENDINGS, IMAGE_NAMES, MAX_AGE, STAT_MAX, STAT_NAMES


IMAGE_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "images")


images = {}

FONT = ("Malgun Gothic", 11)
FONT_BOLD = ("Malgun Gothic", 11, "bold")
FONT_BIG = ("Malgun Gothic", 16, "bold")


BG_COLOR = "oldlace"
PANEL_COLOR = "floralwhite"
BUTTON_COLOR = "wheat"
TIP_COLOR = "lightyellow"
TEXT_COLOR = "saddlebrown"
GUIDE_COLOR = "gray"


tooltip_windows = []


def click_1():
    play_turn(0)


def click_2():
    play_turn(1)


def click_3():
    play_turn(2)


def play_turn(index):
    """index번째 선택지를 골라 한 턴 진행한 뒤 화면을 새로 그림."""
    result = game_logic.choose(index)

    lines = []
    if result["text"] != "":
        lines.append("▶ " + result["text"])
    for message in result["log"]:
        lines.append("   " + message)
    result_label.config(text="\n".join(lines))

    refresh()


def start_new_game():
    game_logic.new_game()
    result_label.config(text="새로운 다마고치가 태어났다!")
    refresh()


def show_tooltip(event):
    hide_tooltip(event)
    status_name = event.widget.cget("text")

    window = tk.Toplevel(root)
    window.wm_overrideredirect(True)
    window.wm_geometry(f"+{event.x_root + 12}+{event.y_root + 12}")
    tk.Label(window, text=game_logic.status_description(status_name),
             justify="left", bg=TIP_COLOR, relief="solid", borderwidth=1,
             padx=10, pady=8, font=FONT).pack()
    tooltip_windows.append(window)


def hide_tooltip(event):
    for window in tooltip_windows:
        window.destroy()
    tooltip_windows.clear()


def draw_pet():
    """지금 상황에 맞는 강아지 이미지(images 폴더의 PNG)를 화면에 표시함."""
    name = game_logic.pet_image_name()
    pet_label.config(image=images[name])


def draw_stat_bars():
    """■■■■□□□□□□ 7/10 모양의 스테이터스 바를 그림."""
    for key in STAT_NAMES:
        value = game["stats"][key]
        bar = "■" * value + "□" * (STAT_MAX - value)
        stat_labels[key].config(text=f"{bar}   {value}/{STAT_MAX}")


def draw_status_window():
    """상태창: 보유한 상태를 작은 라벨로 나열함."""

    for widget in status_frame.winfo_children():
        widget.destroy()

    if len(game["statuses"]) == 0:
        tk.Label(status_frame, text="(특별한 상태 없음)", font=FONT).pack(side="left")
        return

    for name in game["statuses"]:
        label = tk.Label(status_frame, text=name, font=FONT_BOLD,
                         bg=BUTTON_COLOR, relief="ridge", padx=8, pady=2)
        label.pack(side="left", padx=3)
        label.bind("<Enter>", show_tooltip)
        label.bind("<Leave>", hide_tooltip)


def refresh():
    """화면 전체를 현재 game 상태에 맞게 다시 그림."""
    header_label.config(
        text=f"{game_logic.season_name()}  ·  {game['age']}살 / {MAX_AGE}살  ·  {game['turn']}턴")
    draw_pet()
    draw_stat_bars()
    draw_status_window()

    if game["ending"] != "":
        show_ending()
    else:
        show_choice()


def show_choice():
    """선택지 문장과 버튼을 표시함."""
    choice = game["choice"]
    prompt_label.config(text="* " + choice["prompt"])

    options = choice["options"]
    click_functions = [click_1, click_2, click_3]


    for button in buttons:
        button.pack_forget()
    for i in range(len(options)):
        buttons[i].config(text=f"{i + 1}. {options[i]['text']}", command=click_functions[i])
        buttons[i].pack(fill="x", pady=3)


def show_ending():
    """엔딩 문장과 버튼(돌아보기 / 새로 시작)을 표시함."""
    info = ENDINGS[game["ending"]]
    prompt_label.config(text=f"엔딩: {info['title']}\n\n{info['text']}")

    for button in buttons:
        button.pack_forget()
    buttons[0].config(text="우리의 선택들 돌아보기", command=show_history)
    buttons[1].config(text="새 다마고치 키우기", command=start_new_game)
    buttons[0].pack(fill="x", pady=3)
    buttons[1].pack(fill="x", pady=3)


def show_history():
    """엔딩 후 지금까지의 선택 기록을 새 창에 표시함."""
    window = tk.Toplevel(root)
    window.title("다마고치와 함께한 선택들")
    window.geometry("520x560")

    text_box = scrolledtext.ScrolledText(window, wrap="word", font=FONT)
    text_box.pack(fill="both", expand=True, padx=10, pady=10)

    for record in game["history"]:
        text_box.insert("end", f"[{record['turn']}턴 · {record['age']}살 {record['season']}]\n")
        text_box.insert("end", record["prompt"] + "\n")
        text_box.insert("end", "→ " + record["chosen"] + "\n")
        if record["result"] != "":
            text_box.insert("end", "   " + record["result"] + "\n")
        text_box.insert("end", "\n")

    text_box.config(state="disabled")


root = tk.Tk()
root.title("다마고치 키우기")
root.geometry("560x760")
root.configure(bg=BG_COLOR)


header_label = tk.Label(root, font=FONT_BIG, bg=BG_COLOR)
header_label.pack(pady=(14, 4))


for image_name in IMAGE_NAMES:
    images[image_name] = tk.PhotoImage(file=os.path.join(IMAGE_FOLDER, image_name + ".png"))


pet_label = tk.Label(root, bg=BG_COLOR)
pet_label.pack(pady=4)


stat_frame = tk.Frame(root, bg=BG_COLOR)
stat_frame.pack(pady=6)
stat_labels = {}
row = 0
for key in STAT_NAMES:
    tk.Label(stat_frame, text=STAT_NAMES[key], font=FONT_BOLD, bg=BG_COLOR,
             width=7, anchor="w").grid(row=row, column=0)
    stat_labels[key] = tk.Label(stat_frame, font=FONT, bg=BG_COLOR)
    stat_labels[key].grid(row=row, column=1)
    row += 1


status_box = tk.LabelFrame(root, text=" 상태창 ", font=FONT_BOLD, bg=BG_COLOR, padx=8, pady=6)
status_box.pack(fill="x", padx=20, pady=6)
status_frame = tk.Frame(status_box, bg=BG_COLOR, height=34)
status_frame.pack(fill="x")
tk.Label(status_box, text="상태에 마우스를 올려보세요.", font=("Malgun Gothic", 9),
         bg=BG_COLOR, fg=GUIDE_COLOR).pack(anchor="w")


result_label = tk.Label(root, font=FONT, bg=BG_COLOR, fg=TEXT_COLOR, wraplength=500,
                        justify="left", height=4, anchor="nw")
result_label.pack(fill="x", padx=24, pady=(4, 0))


choice_frame = tk.Frame(root, bg=PANEL_COLOR, highlightthickness=1)
choice_frame.pack(fill="both", expand=True, padx=20, pady=(4, 16))
prompt_label = tk.Label(choice_frame, font=FONT, bg=PANEL_COLOR, wraplength=480, justify="left")
prompt_label.pack(padx=14, pady=(14, 8), anchor="w")

button_frame = tk.Frame(choice_frame, bg=PANEL_COLOR)
button_frame.pack(fill="x", padx=14, pady=(0, 12))


buttons = []
for i in range(3):
    button = tk.Button(button_frame, font=FONT, wraplength=440, justify="left",
                       anchor="w", bg=BUTTON_COLOR, padx=8, pady=6)
    buttons.append(button)


start_new_game()
root.mainloop()
