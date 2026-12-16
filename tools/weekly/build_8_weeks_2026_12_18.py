"""Event, auction and Daily Question posts for Dec 18 2026 to Feb 14 2027 (8 weeks).

Built on 16 Dec 2026 from the live FoundHer app: event records (title, subtitle, dates, time,
place, prices, speakers, description), the two active auction listings and the published
Daily Questions. Nothing is invented. Rhythm (from the existing calendar): events Monday and
Friday, auctions Wednesday and Sunday, one Daily Question post on Sundays.
Jess's auction rules: prize only, no end dates or countdowns, sponsor credit only when known.
Every post is status "review" until Jess approves it. Slots with nothing real to promote
(auctions after the Swig and Target auctions close on Jan 15) stay as placeholders.
Each event has one Reel; repeat promotions reuse it with a new caption.

Usage: python3 tools/weekly/build_8_weeks_2026_12_18.py [--no-render]
"""
import json, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "tools/reels/specs"
SIGN = "Where you find your people."
TODAY = "16 Dec 2026"

def links(path, campaign):
    u = f"https://foundhertribe.app{path}"
    return {"instagram": f"{u}?utm_source=instagram&utm_medium=social&utm_campaign={campaign}",
            "facebook": f"{u}?utm_source=facebook&utm_medium=social&utm_campaign={campaign}"}

def H(size, *lines, gap=None):
    d = {"kind": "headline", "size": size, "lines": [list(l) for l in lines]}
    if gap: d["gap"] = gap
    return d
def B(text, size=40): return {"kind": "body", "text": text, "size": size}
def E(text): return {"kind": "eyebrow", "text": text, "rule": True, "gap": 46}
def L(text): return {"kind": "bullet", "text": text}
def P(src, height=640, focus=0.5): return {"kind": "image", "src": src, "height": height, "focus": focus, "gap": 48}
SWIG_PHOTO = "tools/reels/photos/auction-swig-card.jpg"      # the photo on the app's Swig auction listing
TARGET_PHOTO = "tools/reels/photos/auction-target-card.jpg"  # the photo on the app's Target auction listing

def spec(theme, category, scenes, end):
    t, out = 0.0, []
    for i, (dur, items) in enumerate(scenes):
        s = {"start": round(t, 1), "end": round(t + dur, 1), "top": 600, "items": items}
        if i == 0: s["instant"] = True
        else: s["stagger"] = 0.45
        out.append(s); t += dur
    end = dict(end); end["start"] = round(t - 0.4, 1)
    total = round(end["start"] + 2.5, 1)
    stills = [0] + [round(s["start"] + 1.8, 1) for s in out[1:]] + [round(total - 0.5, 1)]
    return {"theme": theme, "category": category, "duration": total, "still_times": stills,
            "photo_source": ("Photos are the images on the app's own Swig and Target auction listings."
                             if any(it["kind"] == "image" for sc in out for it in sc["items"])
                             else "Text-only layout on FoundHer brand plates; no third-party photos."),
            "scenes": [dict(sc, top=440) if any(it["kind"] == "image" for it in sc["items"]) else sc for sc in out],
            "end_card": end}

# ---------- Reels (one per event / auction / question) ----------
REELS = {
 "event-becoming-her": spec("sage", "Events", [
    (4.0, [H(100, ("New year.", False), ("More deeply you.", True))]),
    (4.2, [E("BECOMING HER"), B("A 7-week FoundHer Academy with Kimberly Rash. Join online from home.")]),
    (4.2, [E("TOGETHER WE'LL EXPLORE"), L("Stillness and self-awareness"), L("Core values"), L("Emotional resilience"), L("The power of your thoughts")])],
    dict(title="Becoming HER", summary="Starts Wednesday, January 13. Wednesdays, 12 to 2 PM MT. Online.",
         eyebrow="SAVE YOUR SEAT, IN THE APP", button="SAVE MY SEAT")),
 "event-art-of-thriving": spec("terracotta", "Events", [
    (4.0, [H(100, ("An evening", False), ("just for you.", True))]),
    (4.2, [E("THE ART OF THRIVING"), B("Creating a Life of Health, Balance & Joy, with Kara Elmore and Jen Krebs.")]),
    (4.2, [H(84, ("Come alone.", False), ("Leave with friends.", True), gap=56)])],
    dict(title="The Art of Thriving", summary="Thursday, January 7, 6:30 PM at TribeHouse, Pleasant Grove.",
         eyebrow="RESERVE YOUR SPOT, IN THE APP", button="RESERVE MY SPOT")),
 "event-lefrandt": spec("rose", "Events", [
    (4.0, [H(96, ("More connection", False), ("in our relationships.", True))]),
    (4.2, [E("FOUNDHER SPEAKER SERIES"), B("Jon and Ashley Lefrandt join us at TribeHouse.")]),
    (4.2, [H(80, ("Come for", False), ("the conversation.", False), ("Stay to meet", True), ("the women around you.", True), gap=56)])],
    dict(title="Creating More Connection in Our Relationships", summary="Wednesday, February 17, 12 to 2 PM at TribeHouse, Pleasant Grove.",
         eyebrow="RESERVE YOUR SPOT, IN THE APP", button="RESERVE MY SPOT")),
 "event-renew": spec("sage", "Retreat", [
    (4.0, [H(104, ("Reconnect.", False), ("Rediscover.", False), ("Renew.", True))]),
    (4.2, [E("RENEW RETREAT"), B("Three days in Park City to nourish your mind, body, heart and soul.")]),
    (4.4, [E("WHAT'S INCLUDED"), L("Guided meditations and Kundalini yoga"), L("Inspiring speakers and meaningful conversations"), L("Delicious, healthy food"), L("Curated welcome bags")])],
    dict(title="RENEW Retreat", summary="March 2 to 4, 2027 in Park City, Utah.",
         eyebrow="SAVE YOUR SPOT, IN THE APP", button="SAVE MY SPOT")),
 "event-kelli-france": spec("terracotta", "Events", [
    (4.0, [H(96, ("Make space", False), ("for the new.", True))]),
    (4.2, [E("FOUNDHER SPEAKER SERIES"), B("Kelli France on getting rid of the old to make space for the new.")]),
    (4.2, [H(80, ("Come for", False), ("the conversation.", False), ("Stay to meet", True), ("the women around you.", True), gap=56)])],
    dict(title="Getting Rid of the Old to Make Space for the New!", summary="Wednesday, March 17, 12 to 2 PM at TribeHouse, Pleasant Grove.",
         eyebrow="RESERVE YOUR SPOT, IN THE APP", button="RESERVE MY SPOT")),
 "auction-swig": spec("terracotta", "Auctions", [
    (4.0, [H(100, ("Your coins could", False), ("win you Swig.", True)), P(SWIG_PHOTO, 700, 0.55)]),
    (4.2, [E("UP FOR BIDS"), B("A $50 Swig gift card. Bid your coins, not cash.", 42)]),
    (4.2, [E("HOW IT WORKS"), L("Highest bid when the auction closes wins"), L("Outbid? Your coins come straight back"), L("Pick it up at TribeHouse on Tuesdays, 10 AM to 3 PM")])],
    dict(title="$50 Swig gift card", summary="Bid your coins in the FoundHer app.", eyebrow="BID YOUR COINS, IN THE APP", button="BID NOW")),
 "auction-target": spec("sage", "Auctions", [
    (4.0, [H(100, ("A Target run,", False), ("paid for with coins.", True)), P(TARGET_PHOTO, 760, 0.3)]),
    (4.2, [E("UP FOR BIDS"), B("A $50 Target gift card. Bid your coins, not cash.", 42)]),
    (4.2, [E("HOW IT WORKS"), L("Highest bid when the auction closes wins"), L("Outbid? Your coins come straight back")])],
    dict(title="$50 Target gift card", summary="Bid your coins in the FoundHer app.", eyebrow="BID YOUR COINS, IN THE APP", button="BID NOW")),
 "auction-both": spec("rose", "Auctions", [
    (4.0, [H(100, ("Two prizes.", False), ("Bid your coins.", True)), P(SWIG_PHOTO, 700, 0.55)]),
    (4.2, [E("UP FOR BIDS"), L("$50 Swig gift card"), L("$50 Target gift card"), P(TARGET_PHOTO, 600, 0.3)]),
    (4.2, [E("EARN COINS"), L("Come to events"), L("Answer the Daily Question"), L("Connect with other women")])],
    dict(title="FoundHer auctions", summary="Two gift cards are up for bids now.", eyebrow="BID YOUR COINS, IN THE APP", button="SEE THE AUCTIONS")),
}

DQ = {  # Sunday Daily Question posts: date -> published question (read from the app)
 "2026-12-20": "What's one thing you'd love to try for the first time this winter?",
 "2026-12-27": "What's the most thoughtful gift you've ever given someone?",
 "2027-01-03": "What's your go-to way to recharge after a busy week?",
 "2027-01-10": "What's a compliment you received recently that stuck with you?",
}
DQ_THEMES = ["sage", "rose", "terracotta", "sage"]

def dq_reel(q, theme):
    lines, cur = [], ""
    for w in q.split():
        if cur and len(cur) + 1 + len(w) > 18:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return spec(theme, "Daily Question", [
        (4.6, [H(76, *[(l, i == len(lines) - 1) for i, l in enumerate(lines)])]),
        (4.0, [E("TODAY'S DAILY QUESTION"), H(84, ("Answer it.", False), ("Read what other", False), ("women shared.", True))])],
        dict(title="Today's Daily Question", summary=q, eyebrow="ANSWER IT, IN THE APP", button="ANSWER NOW"))

# ---------- Captions ----------
EV = {
 "becoming-her": dict(reel="event-becoming-her", path="/e/becoming-her", name="Becoming HER",
    tags="#FoundHerTribe #FindYourPeople #BecomingHER #UtahWomen #PersonalGrowth #WomenSupportingWomen",
    body=("Becoming HER is a 7-week FoundHer Academy, taught online by Kimberly Rash. Together we'll explore stillness, self-awareness, "
          "core values, emotional resilience and the power of your thoughts, with practical tools to feel more grounded and trust yourself.\n\n"
          "Join from the comfort of your own home."),
    when="Starts Wednesday, January 13 · Wednesdays, 12 to 2 PM MT · Online", cta="Save your seat, link in bio.",
    lt="Becoming HER: starts Jan 13 (online)",
    note="Price ($500 launch price) and the BECOMINGHER50 code (first 10 women only) left out on purpose; add if you want."),
 "the-art-of-thriving": dict(reel="event-art-of-thriving", path="/e/the-art-of-thriving", name="The Art of Thriving",
    tags="#FoundHerTribe #FindYourPeople #UtahWomen #UtahEvents #PleasantGrove #UtahCounty #WomenSupportingWomen",
    body=("The Art of Thriving: Creating a Life of Health, Balance & Joy. A FoundHER Wellness Experience with featured speakers "
          "Kara Elmore and Jen Krebs, all about wellness, connection and learning how to truly thrive.\n\nCome alone. Leave with friends."),
    when="Thursday, January 7 · 6:30 PM · TribeHouse, Pleasant Grove",
    cta="Early bird tickets are $25 for a limited time (regular $49). Reserve your spot, link in bio.",
    lt="Jan 7: The Art of Thriving at TribeHouse",
    note="Early bird $25 / regular $49 from the listing; check the early bird is still on before posting."),
 "lefrandt": dict(reel="event-lefrandt", path="/e/speaker-series-lefrandt-2027-02-17", name="Creating More Connection in Our Relationships",
    tags="#FoundHerTribe #FindYourPeople #UtahWomen #UtahEvents #PleasantGrove #UtahCounty #SpeakerSeries",
    body=("Jon and Ashley Lefrandt join the FoundHer 2027 Speaker Series to talk about creating more connection in our relationships. "
          "Our monthly midday gatherings at TribeHouse: come for the conversation, and stay to meet the women around you."),
    when="Wednesday, February 17 · 12 to 2 PM · TribeHouse, Pleasant Grove", cta="Reserve your spot, link in bio.",
    lt="Feb 17: Jon & Ashley Lefrandt at TribeHouse", note="Price ($40) from the listing left off the caption; add if you want."),
 "renew": dict(reel="event-renew", path="/e/renew-retreat", name="RENEW Retreat",
    tags="#FoundHerTribe #FindYourPeople #RenewRetreat #ParkCity #WomensRetreat #UtahWomen",
    body=("Three beautiful days to nourish your mind, body, heart and soul. Guided meditations and Kundalini yoga, inspiring speakers "
          "and meaningful conversations, delicious healthy food and curated welcome bags.\n\nGather your girlfriends, or come and make new ones."),
    when="March 2 to 4, 2027 · Park City, Utah",
    cta="Shared rooms $1,200 and private rooms $1,500 per person, with a $500 deposit to hold your spot. Link in bio.",
    lt="RENEW Retreat: March 2 to 4, Park City", note="Dates, room prices and deposit from the live listing."),
 "kelli-france": dict(reel="event-kelli-france", path="/e/speaker-series-kelli-france-2027-03-17", name="Getting Rid of the Old to Make Space for the New!",
    tags="#FoundHerTribe #FindYourPeople #UtahWomen #UtahEvents #PleasantGrove #UtahCounty #SpeakerSeries",
    body=("Kelli France joins the FoundHer 2027 Speaker Series to talk about getting rid of the old to make space for the new. "
          "Our monthly midday gatherings at TribeHouse: come for the conversation, and stay to meet the women around you."),
    when="Wednesday, March 17 · 12 to 2 PM · TribeHouse, Pleasant Grove", cta="Reserve your spot, link in bio.",
    lt="Mar 17: Kelli France at TribeHouse", note="Price ($40) from the listing left off the caption; add if you want."),
}

# date -> (event key, hook line)
EVENT_SLOTS = {
 "2026-12-18": ("becoming-her", "New year, more deeply you."),
 "2026-12-21": ("the-art-of-thriving", "You're invited to an evening just for you."),
 "2026-12-25": ("lefrandt", "Something to look forward to in the new year. Merry Christmas from all of us at FoundHer."),
 "2026-12-28": ("renew", "Reconnect. Rediscover. Renew."),
 "2027-01-01": ("the-art-of-thriving", "Start the new year with an evening just for you, next Thursday."),
 "2027-01-04": ("the-art-of-thriving", "This Thursday: an evening of wellness and connection."),
 "2027-01-08": ("becoming-her", "Becoming HER starts next Wednesday."),
 "2027-01-11": ("becoming-her", "Becoming HER starts this Wednesday. There's still time to join."),
 "2027-01-15": ("lefrandt", "Our February Speaker Series is open for reservations."),
 "2027-01-18": ("renew", "Three days. Just for you."),
 "2027-01-22": ("kelli-france", "Make space for the new this spring."),
 "2027-01-25": ("lefrandt", "Bring a friend, or come and meet one."),
 "2027-01-29": ("renew", "Gather your girlfriends. RENEW is in March."),
 "2027-02-01": ("kelli-france", "March Speaker Series: reservations are open."),
 "2027-02-05": ("renew", "Picture three days in Park City, just for you."),
 "2027-02-08": ("lefrandt", "Next week at TribeHouse: more connection in our relationships."),
 "2027-02-12": ("lefrandt", "Next Wednesday at TribeHouse."),
}

AUC = {
 "swig": dict(reel="auction-swig", title="Auction: $50 Swig gift card", tags="#FoundHerTribe #FindYourPeople #FoundHerAuctions #Swig #UtahCounty #UtahWomen",
    lt="Bid your coins: $50 Swig gift card",
    body=("Bid your coins, not cash. The highest bid when the auction closes wins, and if someone outbids you, your coins come straight back. "
          "The winner picks it up at TribeHouse on Tuesdays between 10 AM and 3 PM.")),
 "target": dict(reel="auction-target", title="Auction: $50 Target gift card", tags="#FoundHerTribe #FindYourPeople #FoundHerAuctions #Target #UtahCounty #UtahWomen",
    lt="Bid your coins: $50 Target gift card",
    body="Bid your coins, not cash. The highest bid when the auction closes wins, and if someone outbids you, your coins come straight back."),
 "both": dict(reel="auction-both", title="Auctions: two gift cards up for bids (Swig and Target)", tags="#FoundHerTribe #FindYourPeople #FoundHerAuctions #UtahCounty #UtahWomen",
    lt="Two gift cards up for bids",
    body=("A $50 Swig gift card and a $50 Target gift card. Bid your coins, not cash, and if someone outbids you, your coins come straight back.\n\n"
          "Earn coins by coming to events, answering the Daily Question and connecting with other women.")),
}
AUCTION_SLOTS = {
 "2026-12-20": ("swig", "Your coins could win you a $50 Swig gift card."),
 "2026-12-23": ("target", "A $50 Target run, paid for with coins."),
 "2026-12-27": ("both", "Two prizes are up for bids in the app right now."),
 "2026-12-30": ("swig", "Treat yourself to Swig, with coins."),
 "2027-01-03": ("target", "New year, new Target run. Bid your coins."),
 "2027-01-06": ("both", "Your coins are worth more than you think."),
 "2027-01-10": ("swig", "A $50 Swig gift card is up for bids."),
 "2027-01-13": ("target", "A $50 Target gift card is up for bids."),
}
# The Swig and Target auctions close Jan 15; these slots wait for the next auction.
AUCTION_OPEN = ["2027-01-17", "2027-01-20", "2027-01-24", "2027-01-27", "2027-01-31", "2027-02-03", "2027-02-07", "2027-02-10", "2027-02-14"]

def base(pid, date, typ, order=1):
    return {"id": pid, "date": date, "type": typ, "order": order, "platform": "Instagram + Facebook"}

def build_posts():
    out = []
    for date, (key, hook) in EVENT_SLOTS.items():
        e = EV[key]
        r = base(f"{date}-event", date, "event")
        mon, day = datetime.fromisoformat(date).strftime("%b"), datetime.fromisoformat(date).day
        r.update(status="review", title=f"Event: {e['name']} ({e['when'].split(' · ')[0].replace('Starts ','starts ')})",
                 caption=f"{hook}\n\n{e['body']}\n\n{e['when']}\n{e['cta']}\n\n{SIGN}", hashtags=e["tags"],
                 links=links(e["path"], "events"), linktreeTitle=e["lt"], asset=f"assets/{e['reel']}.mp4",
                 assetName=f"FoundHer-{date}-event.mp4", assetType="video/mp4",
                 notes=f"Facts from the live event listing ({TODAY}). {e['note']} Reel is shared with this event's other posts; silent, so add music in Instagram.")
        out.append(r)
    for date, (key, hook) in AUCTION_SLOTS.items():
        a = AUC[key]
        r = base(f"{date}-auction", date, "auction")
        r.update(status="review", title=a["title"], caption=f"{hook}\n\n{a['body']}\n\nTake a look in the app, link in bio.\n\n{SIGN}",
                 hashtags=a["tags"], links=links("/auctions", "auctions"), linktreeTitle=a["lt"], asset=f"assets/{a['reel']}.mp4",
                 assetName=f"FoundHer-{date}-auction.mp4", assetType="video/mp4",
                 notes=(f"Prize facts from the live auction listing ({TODAY}). No end date, per Jess's rule. The listing names no sponsor, so there is no "
                        "credit line; add 'Shared with love from our sponsors at <name>.' if there is one. The auction closes Jan 15, so don't post this after that. "
                        "Reel is silent; add the FoundHer auction track."))
        out.append(r)
    for date in AUCTION_OPEN:
        r = base(f"{date}-auction", date, "auction")
        r.update(status="placeholder", title="Auction feature (item to confirm)",
                 assetNote="[CONFIRM] Waiting on the next auction: the Swig and Target auctions close Jan 15. The weekly task fills this once a new auction is live.")
        out.append(r)
    for i, (date, q) in enumerate(DQ.items()):
        r = base(f"{date}-daily-question", date, "app", order=2)
        r.update(status="review", title=f"Daily Question: {q}",
                 caption=(f"{q}\n\nThat's today's Daily Question in the FoundHer app. Answer it, read what other women shared and send a heart.\n\n"
                          f"Answer in the app, link in bio.\n\n{SIGN}"),
                 hashtags="#FoundHerTribe #FindYourPeople #DailyQuestion #MakingFriendsAsAnAdult #UtahWomen",
                 links=links("/daily-question", "daily_question"), linktreeTitle="Answer today's Daily Question",
                 asset=f"assets/{date}-daily-question.mp4", assetName=f"FoundHer-{date}-daily-question.mp4", assetType="video/mp4",
                 notes=f"The published Daily Question for this date, read from the app on {TODAY}. Reel is silent; add music in Instagram.")
        out.append(r)
    return out

def main():
    render = "--no-render" not in sys.argv
    reels = dict(REELS)
    for i, (date, q) in enumerate(DQ.items()):
        reels[f"{date}-daily-question"] = dq_reel(q, DQ_THEMES[i % 4])
    for name, sp in reels.items():
        path = SPECS / f"{name}.json"
        path.write_text(json.dumps(sp, indent=2, ensure_ascii=False) + "\n")
        if render:
            subprocess.run([sys.executable, str(ROOT / "tools/reels/render_reel.py"), str(path), str(ROOT / f"assets/{name}.mp4")], check=True)
    data_path = ROOT / "data/posts.json"
    data = json.loads(data_path.read_text())
    by_id = {p["id"]: p for p in data["posts"]}
    for r in build_posts():
        old = by_id.get(r["id"])
        if old and old.get("status") != "placeholder":
            raise SystemExit(f"{r['id']} already has real content; not overwriting")
        if old and r["status"] == "placeholder":
            continue
        if old: r["order"] = old.get("order", r["order"])
        by_id[r["id"]] = r
    data["posts"] = sorted(by_id.values(), key=lambda p: (p.get("date", ""), p.get("order", 0)))
    data["updatedAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    data_path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("posts.json now has", len(data["posts"]), "posts")

if __name__ == "__main__":
    main()
