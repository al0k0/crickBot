from bs4 import BeautifulSoup
from telegram_test import send_msg
from meme_ai import make_meme
import requests
import time


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/122.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}


def get_live_match_url():

    url = "https://www.espncricinfo.com/series/ipl-2026-1510719/match-schedule-fixtures-and-results"

    response = requests.get(url, headers=HEADERS)

    soup = BeautifulSoup(response.text, "html.parser")
    all_links = soup.find_all("a", href=True)

    print("TOTAL LINKS:", len(all_links))


    for a in all_links[:50]:
        print(a["href"])

        href = a["href"]

        if (
            "ipl-2026-1510719" in href
            and (
    "live-cricket-score" in href
    or "live-match-blog" in href
)
        ):

            if href.startswith("/"):
                return "https://www.espncricinfo.com" + href

            return href

    return None


# ---------- GET MATCH ----------
match_url = get_live_match_url()
print("LIVE MATCH:", match_url)

if not match_url:
    send_msg("😴 No IPL match live right now")
    exit()


commentary_url = (
    match_url
    .replace("/live-cricket-score", "/ball-by-ball-commentary")
    .replace("/live-match-blog", "/ball-by-ball-commentary")
)

print("COMMENTARY:", commentary_url)


# ---------- OPEN ----------
response = requests.get(commentary_url, headers=HEADERS)
soup = BeautifulSoup(response.text, "html.parser")

balls = soup.find_all("div", class_="ds-text-overline-1")

if not balls:
    print("No ball data found")
    exit()


# ---------- MEMORY ----------
last_ball = balls[0].text
celebrated_50 = set()
celebrated_100 = set()
last_out_bowler = []


# ---------- LOOP ----------
while True:

    print("checking...")
    time.sleep(10)

    response = requests.get(commentary_url, headers=HEADERS)
    soup = BeautifulSoup(response.text, "html.parser")

    balls = soup.find_all("div", class_="ds-text-overline-1")
    details = soup.find_all("p", class_="ci-v2-html-content")

    if not balls or not details:
        continue

    new_ball = balls[0].text

    if new_ball == last_ball:
        continue

    special = ""
    message = ""

    # ---------- LIVE CARD ----------
    live_card = soup.find(
        "div",
        class_="ds-flex ds-bg-raw-blue/20 ds-p-3"
    )

    score_line = ""
    need_line = ""
    over = ""

    if live_card:

        spans = [
            x.text.strip()
            for x in live_card.find_all("span")
            if x.text.strip()
        ]

        for i, txt in enumerate(spans):

            if txt == "Over" and i + 1 < len(spans):
                over = spans[i + 1]

            if "/" in txt:
                score_line = txt

            if "Need" in txt:
                need_line = txt

        if score_line:
            message += f"📊 *{score_line} | Over {over}*\n"

        if need_line:
            message += f"🎯 *{need_line}*\n"

    # ---------- BATTERS ----------
    batters = soup.find(
        "div",
        class_="ds-flex ds-items-center ds-flex-wrap ds-gap-x-4 ds-gap-y-1 ds-text-color-text-secondary"
    )

    if batters:

        for item in batters.find_all("span", class_="ds-text-body-3"):

            player = item.text.strip()
            parts = player.split()

            name = []
            runs = None
            balls_faced = None

            for part in parts:

                if part.isdigit():
                    runs = int(part)
                    break

                name.append(part)

            for part in parts:

                if "b" in part:
                    balls_faced = (
                        part.replace("(", "")
                        .replace(")", "")
                        .replace("b", "")
                    )
                    break

            player_name = " ".join(name)

            # ---------- 100 ----------
            if runs and runs >= 100 and player_name not in celebrated_100:

                celebrated_100.add(player_name)

                special = (
                    f" | 💯 {player_name} "
                    f"{runs} ({balls_faced})"
                )

            # ---------- 50 ----------
            elif runs and runs >= 50 and player_name not in celebrated_50:

                celebrated_50.add(player_name)

                special = (
                    f" | 🎉 {player_name} "
                    f"{runs} ({balls_faced})"
                )

    # ---------- EMOJI ----------
    ball_text = new_ball.lower()
    detail_text = details[0].text.lower()

    if "out" in ball_text:
        emoji = "🚨"

    elif "six" in ball_text:
        emoji = "🚀"

    elif "four" in ball_text:
        emoji = "🔥"

    elif "wide" in ball_text:
        emoji = "🟢"

    elif "no-ball" in detail_text:
        emoji = "🔴"

    else:
        emoji = "🏏"

    # ---------- HATTRICK ----------
    if "out" in ball_text:

        bowler = new_ball.split(" to ")[0]

        last_out_bowler.append(bowler)

        if len(last_out_bowler) > 3:
            last_out_bowler.pop(0)

        if (
            len(last_out_bowler) == 3
            and len(set(last_out_bowler)) == 1
        ):
            special = " | 🎩 HAT-TRICK!"

    # ---------- AI MEME ----------
    meme = make_meme(
        ball=new_ball,
        commentary=details[0].text,
        score=score_line,
        need=need_line,
        special=special,
        over=over
    )

    # ---------- FINAL MESSAGE ----------
    message += (
        f"\n{emoji} *{new_ball}{special}*"
        f"\n\n😂 _{meme}_"
    )

    send_msg(message)

    print(message)
    print("-" * 50)

    last_ball = new_ball