import random

from data import (
    CHOICES, ENDING_IMAGES, INITIAL_STATS, MAX_AGE, SEASONS, STAT_MAX, STAT_NAMES, STATUSES,
)


game = {}


def new_game():
    game.clear()
    game["stats"] = dict(INITIAL_STATS)
    game["statuses"] = {}
    game["age"] = 0
    game["season"] = 0
    game["turn"] = 0
    game["history"] = []
    game["shown_fixed"] = []
    game["last_id"] = ""
    game["ending"] = ""
    game["choice"] = None
    pick_next_choice()


def change_stat(stat, delta):
    """스테이터스를 delta만큼 변경함. (0~10 범위 유지)"""
    value = game["stats"][stat] + delta
    game["stats"][stat] = max(0, min(STAT_MAX, value))


def season_name():
    return SEASONS[game["season"]]


def status_description(name):
    """상태 이름에 마우스를 올렸을 때 보여줄 설명 글을 만듦."""
    info = STATUSES[name]
    lines = []

    for stat, delta in info["per_turn"].items():
        if delta > 0:
            lines.append(f"매 턴마다 {STAT_NAMES[stat]}이(가) {delta} 증가합니다")
        else:
            lines.append(f"매 턴마다 {STAT_NAMES[stat]}이(가) {-delta} 감소합니다")

    if name == "예방접종":
        lines.append("'감기' 상태에 걸리지 않습니다")

    lines.append("")
    lines.append(info["flavor"])
    lines.append("")
    lines.append(f"남은 턴 수 : {game['statuses'][name]}")
    return "\n".join(lines)


def pet_image_name():
    """지금 상황에 맞는 강아지 이미지 이름을 반환함. (images 폴더의 파일 이름)

    위에 있는 조건일수록 우선순위가 높음.
    새 상태를 추가했다면 여기에 한 줄을 추가하여 이미지를 연결함.
    """

    if game["ending"] != "":
        return ENDING_IMAGES[game["ending"]]

    statuses = game["statuses"]
    stats = game["stats"]


    if "부상" in statuses:
        return "injured"
    if "감기" in statuses:
        return "sick"
    if "우울" in statuses:
        return "depressed"
    if "배고픔" in statuses:
        return "hungry"
    if "신남" in statuses:
        return "excited"
    if "배부름" in statuses:
        return "full"


    if stats["health"] <= 3:
        return "sick"
    if stats["happiness"] <= 3:
        return "sad"
    if stats["happiness"] >= 7:
        return "happy"


    if game["age"] <= 1:
        return "puppy"
    if game["age"] >= 7:
        return "senior"
    return "normal"


def can_appear(choice):
    """이 선택지가 지금 나올 수 있는지 검사함. (True / False)"""

    if "fixed_age" in choice:
        return False


    if choice["id"] == game["last_id"]:
        return False


    if "min_age" in choice and game["age"] < choice["min_age"]:
        return False


    if "seasons" in choice and season_name() not in choice["seasons"]:
        return False


    for name in choice.get("requires", []):
        if name not in game["statuses"]:
            return False


    for name in choice.get("forbids", []):
        if name in game["statuses"]:
            return False

    return True


def pick_next_choice():
    """다음에 보여줄 선택지를 정하여 game["choice"]에 저장함."""

    for choice in CHOICES:
        if choice.get("fixed_age") == game["age"]:
            if choice["id"] not in game["shown_fixed"]:
                game["shown_fixed"].append(choice["id"])
                game["choice"] = choice
                game["last_id"] = choice["id"]
                return


    candidates = []
    for choice in CHOICES:
        if can_appear(choice):
            candidates.append(choice)

    chosen = random.choice(candidates)
    game["choice"] = chosen
    game["last_id"] = chosen["id"]


def add_status(name, turns, log):
    """상태창에 상태를 추가함. (이미 있으면 남은 턴을 덮어씀)"""

    if name == "감기" and "예방접종" in game["statuses"]:
        log.append("예방접종 덕분에 '감기'를 막았다!")
        return
    game["statuses"][name] = turns


def apply_status_effects(log):
    """상태창에 있는 모든 상태의 효과를 발동한 뒤 남은 턴을 1 감소시킴."""

    for name in list(game["statuses"]):
        for stat, delta in STATUSES[name]["per_turn"].items():
            change_stat(stat, delta)
            if delta > 0:
                log.append(f"[{name}] {STAT_NAMES[stat]} {delta} 증가")
            else:
                log.append(f"[{name}] {STAT_NAMES[stat]} {-delta} 감소")

        game["statuses"][name] -= 1
        if game["statuses"][name] <= 0:
            del game["statuses"][name]
            log.append(f"[{name}] 상태가 끝났다.")


def check_stat_ending():
    """스테이터스가 0이 되어 발생하는 엔딩이 있는지 검사함."""
    if game["stats"]["health"] <= 0:
        return "sick"
    if game["stats"]["happiness"] <= 0:
        return "runaway"
    if game["stats"]["intimacy"] <= 0:
        return "strayed"
    return ""


def advance_season(log):
    """계절을 한 칸 진행하고 나이/엔딩을 처리함. 엔딩이 나면 엔딩 키를 반환함."""
    game["season"] += 1


    if game["season"] >= len(SEASONS):
        game["season"] = 0
        game["age"] += 1
        log.append(f"다마고치가 {game['age']}살이 되었다!")
        if game["age"] >= MAX_AGE:
            return "ten_years"

    log.append(f"계절이 {season_name()}(으)로 바뀌었다.")


    if game["age"] >= 7:
        chance = 0.06 * (game["age"] - 6)
        if game["stats"]["health"] >= 7:
            chance = chance / 2
        if random.random() < chance:
            if game["stats"]["intimacy"] >= 7:
                return "natural_warm"
            return "natural_lonely"

    return ""


def choose(index):
    """플레이어가 index번째(0부터) 선택지를 골랐을 때 한 턴을 진행함.

    반환값: {"text": 결과 문장, "log": [알림 문장들]}
    엔딩이 나면 game["ending"]에 엔딩 키가 저장됨.
    """
    option = game["choice"]["options"][index]
    log = []


    for stat, delta in option.get("stats", {}).items():
        change_stat(stat, delta)


    for name in option.get("remove", []):
        game["statuses"].pop(name, None)
    for name, turns in option.get("add", {}).items():
        add_status(name, turns, log)


    game["turn"] += 1
    game["history"].append({
        "turn": game["turn"],
        "age": game["age"],
        "season": season_name(),
        "prompt": game["choice"]["prompt"],
        "chosen": option["text"],
        "result": option.get("result", ""),
    })

    result = {"text": option.get("result", ""), "log": log}


    apply_status_effects(log)


    ending = check_stat_ending()
    if ending == "":
        ending = advance_season(log)

    if ending != "":
        game["ending"] = ending
    else:
        pick_next_choice()

    return result
