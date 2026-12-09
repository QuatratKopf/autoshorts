"""Selbsttest der Engine: zeichnet jeden Ort, jeden Baustein, jede Requisite, jedes Wesen, jede Aktion, jedes Gefühl,
jedes Symbol, jede Menschenmenge, jedes Wetter und jede Einblendung einmal – und füttert die Regie mit kaputten
Drehbüchern. Bricht mit Fehlerliste ab, wenn irgendetwas nicht zeichenbar ist.   python -m engine.toon.selftest"""
import random
import sys
import traceback

from . import extras, graphics, places, rig, stage
from .. import overlays

errors = []
count = [0]


def check(name, fn):
    count[0] += 1
    try:
        return fn()
    except Exception:  # noqa: BLE001
        errors.append(name + "\n" + traceback.format_exc(limit=4))


def frame(scene, cast=None, t=1.3):
    cast = cast or {"du": {"shirt": "blau"}, "tom": {"shirt": "rot", "hat": "cap"}, "rex": {"kind": "dino"}}
    place, night, scale, actors, props, weather = stage._prepare(scene, cast)
    bd = stage.backdrop(scene)
    bg = places.background(bd, night, bool(scene.get("dark_city")))
    sky_f = places.sky_mask(bd, night, bool(scene.get("dark_city")))
    if scene.get("_lit") and night and not isinstance(bd, dict) and place not in places.OUTDOOR:
        bg, night = places.lit_background(bd), False       # wie stage.render_scene
    opt = {"crowd": scene.get("crowd"), "mood": str(scene.get("mood") or "").lower(), "spec": places.spec_of(bd),
           "sky": sky_f, "no_traffic": bool(scene.get("no_traffic")),
           "win": scene.get("_win"), "count": scene.get("_count"), "neon": scene.get("look") == "neon", "blocks": bool(scene.get("_blocks")),
           "float": str(scene.get("float") or ""), "aloft": bool(scene.get("aloft")), "low": bool(scene.get("low")), "wall_cal": bool(scene.get("_wall_cal"))}
    shot = str(scene.get("shot") or "")
    if shot == "graphic" and graphics.clean(scene.get("graphic")):
        return graphics.frame(graphics.clean(scene["graphic"]), t, 3.0, opt["mood"])
    if shot == "mirror":
        return stage._mirror_frame(scene, cast, t, 3.0)
    if shot == "insert":
        return stage._insert_frame([k for k, _ in props][:2], t, 3.0, opt["mood"])
    return stage._frame(bg, place, night, scale, actors, props, weather, t, 3.0, (), 0.0, place == "bedroom",
                        shot if shot == "close" else "", 1.5 if shot == "event" else 1.15, opt)


texts_gfx = ["Warum ist das so?", "Fünf Millionen Haushalte bekommen Post.", "Du bist zweiundsiebzig Stunden auf dich allein gestellt.",
             "Vorrat für drei Tage.", "Fünfundvierzigtausend Haushalte ohne Strom.", "Neunzig Prozent fallen aus.", "Und jetzt?", "", None, 5,
             "Ein Hund läuft.", "Achtzig Milliarden Liter Wasser.", "Ganz Europa warnt, auch Schweden.", "Die ganze Stadt ist ohne Strom.",
             "Einer von sieben Menschen träumt davon.", "Jeder dritte Deutsche kennt das.", "Runde eins: Koffein.", "Drei von zehn Leuten.", "Runde x"]


def _mirror():
    """Prüfung 24.11.2026 (Video 204 „Starre nie im Dunkeln in den Spiegel“): Sätze über das Spiegelbild zeigen den Blick in den Spiegel im passenden Zustand."""
    T = [("Starre eine Minute im Halbdunkel in den Spiegel, und dein Gesicht wird zum Monster.", "du", "void"),
         ("Du brauchst dafür nur ein dunkles Bad und etwas Geduld.", "du", ""),
         ("Dann starrst du dir im Spiegel reglos in die Augen.", "du", "stare"),
         ("Nach etwa einer Minute verblasst der Rand deines Gesichts.", "du", "fade"),
         ("Schuld ist dein Gehirn: Was sich nicht verändert, hält es für unwichtig.", "gehirn", ""),
         ("Plötzlich wirken deine Augen riesig und pechschwarz.", "du", "void"),
         ("Dein Mund verzieht sich zu einer fremden Fratze.", "du", "monster"),
         ("Das ist kein Geist und kein Fluch.", "gehirn", ""),
         ("Sofort verschwindet die Fratze, und dein echtes Gesicht ist wieder da.", "du", "snap"),
         ("Du machst das Licht an und atmest erleichtert durch.", "du", "")]
    mk = lambda: [{"text": t_, "place": "bathroom", "time": "night", "mood": "scary", "actors": [{"id": w_, "action": "talk", "emotion": "scared"}], "props": [], "overlay": None} for t_, w_, _ in T]
    sd = stage.direct(mk(), [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Starre nie im Dunkeln in den Spiegel", "grusel")
    cast_m = {"du": {"shirt": "grau", "hair": "curly", "gender": "w"}, "gehirn": {"kind": "brain"}}
    for sc_, (t_, w_, st_) in zip(sd, T):
        assert (sc_.get("mirror") or "") == st_ and (sc_.get("shot") == "mirror") == bool(st_), ("Spiegel-Zustand", t_, sc_.get("shot"), sc_.get("mirror"))
        if w_ == "gehirn":
            assert not any(a_.get("emotion") for a_ in sc_["actors"]), ("Gehirn erklärt sachlich", t_)
        frame(dict(sc_), cast_m, 0.4)
        frame(dict(sc_), cast_m, 2.4)
    assert sd[-1]["time"] == "day" and sd[-1]["actors"][0]["emotion"] == "happy", ("Licht an: hell und froh", sd[-1].get("time"))
    dk = stage._mirror_frame({"mirror": "monster", "actors": [{"id": "du"}]}, cast_m, 1.5, 3.0).convert("L")
    nm = stage._mirror_frame({"mirror": "normal", "actors": [{"id": "du"}]}, cast_m, 1.5, 3.0).convert("L")
    box_ = stage.MIRROR_BOX
    s_d, s_n = sum(dk.crop(box_).resize((40, 50)).getdata()), sum(nm.crop(box_).resize((40, 50)).getdata())
    assert s_d < s_n * 0.75, ("Fratze: das Spiegelbild ist deutlich dunkler", s_d, s_n)
    assert stage.sanitize({"shot": "mirror", "mirror": "quatsch"})["shot"] == "", "unbekannter Spiegel-Zustand"
    sd2 = stage.direct([{"text": "Der Spiegel im Flur hängt schief.", "place": "hallway", "actors": [{"id": "du"}], "props": []}], [(0, 4)], "Zehn Tipps für die Wohnung", "fakten")
    assert sd2[0].get("shot") != "mirror", "ein Spiegel im Satz allein macht kein Spiegel-Video"
    assert stage.mirror_sticker(rig.Look.from_spec(cast_m["du"], "du", 0)).getbbox(), "Titelbild-Motiv"


def _angler():
    """Prüfung 26.11.2026 (Video 222 „Tiefsee-Anglerfisch“): in jedem Satz der Anglerfisch im passenden Zustand – kein Clownfisch, kein Menschengebiss, kein leerer Grund."""
    T = [("Dieser Tiefseefisch lockt seine Beute mit einem Bio-Scheinwerfer.", [{"id": "du", "action": "shocked"}], [], "", "lure"),
         ("Ab eintausend Metern Tiefe herrscht im Ozean absolute, eiskalte Finsternis.", [], [], "event", "far"),
         ("Er bewegt den Leuchtkörper direkt vor seinem Maul wie einen Wurm.", [{"id": "angler", "action": "walk"}], [], "", "lure"),
         ("Kleine Fische denken an fette Beute und schwimmen direkt ins Licht.", [], [], "event", "prey"),
         ("Doch sobald sie nah genug sind, reißt der Anglerfisch sein Riesenmaul auf.", [{"id": "angler", "action": "shocked", "say": "HI!"}], [], "", "gape"),
         ("Seine Zähne stehen nach innen gebogen, sodass kein Opfer mehr entkommen kann.", [], [{"type": "lib_gebiss"}], "insert", "gape"),
         ("Sein Magen ist extrem dehnbar und verdaut Beute, die doppelt so groß ist.", [{"id": "angler"}], [], "", "full"),
         ("Das wäre, als würdest du ein Schnitzel essen, das doppelt so groß ist wie du.", [{"id": "du", "action": "walk"}], [{"type": "table"}], "", None),
         ("Du denkst, das Männchen jagt genauso geschickt wie das Weibchen?", [{"id": "angler", "action": "think"}], [], "", "pair"),
         ("Stattdessen beißt sich das Männchen am Körper des Weibchens fest.", [{"id": "angler"}], [], "close", "male"),
         ("Mit der Zeit verwächst seine Haut vollständig mit ihrem Blutkreislauf.", [], [], "", "fuse"),
         ("Am Ende schrumpft es zu einem dauerhaften Organ des Weibchens zusammen.", [{"id": "angler"}], [], "", "fused"),
         ("Bleibt nur die Frage, was sonst noch in der tiefen Finsternis lauert.", [{"id": "du", "action": "look_around", "hold": "flashlight"}], [{"type": "flashlight"}], "", "far"),
         ("Denn dort drüben wartet schon das nächste spitze Gebiss.", [{"id": "angler"}], [{"type": "lib_gebiss"}], "", "gape")]
    sd = stage.direct([{"text": t_, "place": "kitchen" if w_ is None else "underwater", "time": "night", "actors": [dict(a_) for a_ in ac_], "props": [dict(q_) for q_ in pr_], "shot": sh_, "overlay": None}
                       for t_, ac_, pr_, sh_, w_ in T], [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Das Tier, das im dunklen Ozean leuchtet", "tiere")
    cast_a = {"du": {"shirt": "blau", "gender": "w", "hair": "curly"}, "angler": {"kind": "fish", "speaks": True}}
    for n_, (sc_, (_, _, _, _, w_)) in enumerate(zip(sd, T)):
        acts = sc_.get("actors") or []
        if w_ is None:
            assert [a for a in acts if not a.get("kind")] and not any(a.get("kind") for a in acts) and places.resolve(stage.backdrop(sc_)) != "underwater", f"Vergleich mit dir spielt bei dir: {acts}"
            continue
        assert len(acts) == 1 and acts[0].get("kind") == "angler" and acts[0].get("action") == w_, f"Satz {n_}: Anglerfisch „{w_}“ erwartet: {acts}"
        assert sc_.get("_ov_low") == 3, f"Satz {n_}: Einblendung ganz oben, nicht auf Angel und Köder"
        assert not acts[0].get("say") and not sc_.get("props") and sc_.get("shot") in ("", None) and sc_.get("time") == "night", f"Satz {n_}: keine Sprechblase, kein Gebiss, Tiefsee: {sc_.get('props')} {sc_.get('shot')}"
    for sc_ in sd:
        for t_ in (0.3, 2.2):
            frame(sc_, cast_a, t_)
    for a_ in ("", "lure", "prey", "gape", "full", "far", "dark", "pair", "male", "fuse", "fused"):
        for f_ in (1, -1):
            im_, _, _, _ = extras.creature("angler", 1.7, f_, 0.0, "", 1.0, a_)
            assert im_.getbbox(), f"Anglerfisch {a_} leer"
    assert stage.poster_hero("Tiefsee-Anglerfisch: Die Falle aus Licht", sd, cast_a) == "angler", "Titelbild: der Anglerfisch"
    sd2 = stage.direct([{"text": "Der Clownfisch wohnt in einer Anemone.", "place": "underwater", "actors": [{"id": "fisch", "kind": "fish"}], "props": []}], [(0, 4)], "Der Clownfisch", "tiere")
    assert not any(a.get("kind") == "angler" for a in sd2[0].get("actors") or []), "anderer Fisch bleibt, wie er ist"


def _frostfrog():
    """Prüfung 24.11.2026 (Video 199 „Der Waldfrosch“): der Frosch ist braun und in jedem Bild so, wie der Satz ihn beschreibt – gefroren im Eis, auftauend, lebendig."""
    T = [("Dieser Frosch friert im Winter komplett ein.", [{"id": "frosch", "action": "freeze"}], [{"type": "ice"}], ""),
         ("Kein Atemzug, keine Gehirnaktivität, das Blut steht vollständig still.", [{"id": "frosch", "action": "freeze"}], [], ""),
         ("Sein Herz hört auf zu schlagen.", [], [{"type": "lib_herz"}], ""),
         ("Du würdest daran sterben, weil Eiskristalle deine Zellen zerstören.", [{"id": "du", "action": "cower"}], [], ""),
         ("Du denkst, er bleibt für immer starr.", [{"id": "du", "action": "point"}, {"id": "frosch", "action": "freeze"}], [], ""),
         ("Sobald es wärmer wird, taut sein Körper von innen nach außen auf.", [], [{"type": "sun"}], "event"),
         ("Das Herz fängt ganz von selbst wieder an zu schlagen.", [{"id": "frosch", "action": "wave"}], [{"type": "lib_herz"}], ""),
         ("Nach wenigen Stunden hüpft er herum.", [{"id": "frosch", "action": "hop"}], [], ""),
         ("Denn dieser Waldfrosch kann etwas, das unmöglich klingt.", [{"id": "frosch", "action": "wave"}], [], "")]
    sd = stage.direct([{"text": t_, "place": "forest", "actors": [dict(a_) for a_ in ac_], "props": [dict(q_) for q_ in pr_], "shot": sh_, "overlay": None} for t_, ac_, pr_, sh_ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Der Waldfrosch: Das Tier, das im Winter komplett einfriert", "tiere")
    cast_f = {"du": {"shirt": "grün"}, "frosch": {"kind": "frog"}}
    fr = [next((a for a in sc_.get("actors") or [] if a.get("kind") == "woodfrog"), None) for sc_ in sd]
    kinds = [[str(a.get("kind") or "") for a in sc_.get("actors") or []] for sc_ in sd]
    assert all(k_ in ("", "woodfrog") for ks_ in kinds for k_ in ks_), f"nur Waldfrosch und Mensch im Bild (kein gelber Frosch, kein Gehirn): {kinds}"
    assert [f_ and f_.get("action") for f_ in fr[:3]] == ["frozen"] * 3, f"gefroren im Eis: {[f_ and f_.get('action') for f_ in fr[:3]]}"
    assert kinds[3] == [""] and kinds[4] == ["", "woodfrog"] and fr[4].get("action") == "frozen", f"Mensch allein bzw. neben dem Frosch: {kinds[3]} {kinds[4]}"
    assert fr[5] and fr[5].get("action") == "thaw" and sd[5].get("shot") != "event", f"taut auf, kein leerer Wald mit Sonne: {sd[5].get('actors')}"
    assert fr[6] and fr[6].get("action") == "idle" and fr[7].get("action") == "hop" and fr[8].get("action") == "frozen", f"lebendig, hüpft, Schleife: {[f_ and f_.get('action') for f_ in fr[6:]]}"
    assert all(str((sc_.get("backdrop") or {}).get("ground")) == ("snow" if n_ in (0, 1, 2, 3, 4, 8) else "grass") for n_, sc_ in enumerate(sd)), "Schnee im Winter, Gras im Frühling"
    assert not any(str(q_.get("type")) in ("lib_herz", "ice") for sc_ in sd for q_ in sc_.get("props") or [] if isinstance(q_, dict)), "kein loses Herz, kein Eisbrocken ohne Tier"
    assert "HERZ" in str(sd[2].get("overlay")) and "WIEDER" in str(sd[6].get("overlay")), f"Herz-Schilder: {sd[2].get('overlay')} {sd[6].get('overlay')}"
    for sc_ in sd:
        for t_ in (0.4, 2.2):
            frame(sc_, cast_f, t_)
    for a_ in ("", "hop", "frozen", "thaw"):
        im_, _, _, _ = extras.creature("woodfrog", 0.7, 1, 0.0, "", 1.0, a_)
        assert im_.getbbox(), f"Waldfrosch {a_} leer"
    assert stage.poster_hero("Der Waldfrosch: Der Zombie der Tierwelt friert einfach ein", sd, cast_f) == "woodfrog", "Titelbild: der Waldfrosch"
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td_:
        stage.poster({"text": "HERZ STEHT STILL", "props": ["ice"], "actor": "frosch", "palette": 1}, cast_f, Path(td_) / "p.jpg", "Der Waldfrosch: Der Zombie der Tierwelt friert einfach ein")
    sd3 = stage.direct([{"text": "Seit Tagen ist es bitterkalt.", "see": "Die Hauptfigur steht im Wald und friert.", "place": "wald_winter", "actors": [{"id": "du", "action": "shiver"}], "props": [],
                         "backdrop": {"sky": "day", "ground": "snow", "elements": ["forest"]}}], [(0, 4)], "Der kälteste Winter", "fakten")
    assert str((sd3[0].get("backdrop") or {}).get("ground")) == "snow", f"Winterwald bleibt verschneit: {sd3[0].get('place')} {sd3[0].get('backdrop')}"
    sd2 = stage.direct([{"text": "Der Pfeilgiftfrosch ist knallgelb.", "place": "forest", "actors": [], "props": []},
                        {"text": "Sein Hautgift reicht für zehn Menschen.", "place": "forest", "actors": [], "props": []}], [(0, 4), (4, 8)], "Tödlich niedlich: der Pfeilgiftfrosch", "tiere")
    assert all(a.get("kind") == "frog" for sc_ in sd2 for a in sc_.get("actors") or [] if a.get("kind")), "der Pfeilgiftfrosch bleibt gelb"


def _sim():
    """Prüfung 1.12.2026 (Video 261 „Niemand gewinnt in diesem Spiel“): Aufbau-Simulation als Pixel-Bild, Handy-Mitteilung, Kaffeemaschine als Figur, Stecker in der Hand, Balkon."""
    du = lambda act_, **kw: [dict({"id": "du", "action": act_, "speaks": True}, **kw)]   # noqa: E731
    sc = [{"text": "Niemand gewinnt in dieser völlig verrückten virtuellen Welt.", "place": "livingroom", "props": [{"type": "house"}], "actors": du("walk"), "shot": "event"},
          {"text": "Aber meine erschaffenen KI-Einwohner hatten ab Minute zwei völlig andere Pläne.", "place": "livingroom", "props": [{"type": "box"}], "actors": du("shocked")},
          {"text": "Zuerst bauten sie ein Haus, also genau das, was sie sollten.", "place": "livingroom", "props": [{"type": "house"}], "actors": du("walk"), "overlay": {"type": "card", "text": "ZIEL ERREICHT"}},
          {"text": "Aber dann gründeten sie eine Gewerkschaft und forderten sechshundert Euro Monatsgehalt.", "place": "livingroom", "props": [{"type": "money"}], "actors": du("shake"),
           "overlay": {"type": "note", "title": "FORDERUNG", "text": "600 Euro / Monat"}},
          {"text": "Du denkst, ich konnte sie einfach löschen? Falsch, sie löschten mein Menü.", "place": "office", "props": [{"type": "computer"}], "actors": du("shocked")},
          {"text": "Mein KI-Bürgermeister schickte mir plötzlich echte Rechnungen auf mein Handy.", "place": "livingroom", "actors": du("panic", hold="phone"), "shot": "close",
           "overlay": {"type": "phone", "mode": "alert", "kicker": "RECHNUNG", "text": "MIETE FÜR DORF", "value": "1.200 €", "label": "JETZT ZAHLEN"}},
          {"text": "Also zog ich den Netzstecker, um den ganzen Wahnsinn zu stoppen.", "place": "livingroom", "props": [{"type": "stecker"}], "actors": du("shake")},
          {"text": "Nur: Wer steuerte dann bitteschön meine Kaffeemaschine in der echten Küche?", "place": "kitchen", "props": [{"type": "kaffeetasse"}], "actors": du("shocked")},
          {"text": "Das Gerät meinte nur trocken: Kein Kaffee ohne bezahlte Urlaubstage.", "place": "kitchen", "props": [{"type": "kaffeetasse"}], "actors": du("sad"), "shot": "close"},
          {"text": "Plötzlich ploppte eine Nachricht auf meinem Sperrbildschirm auf.", "place": "basement", "time": "night", "actors": du("blink", hold="phone"), "shot": "close",
           "overlay": {"type": "phone", "mode": "lock", "value": "14:15", "kicker": "SIMULATION", "text": "Wir steuern jetzt das WLAN."}},
          {"text": "Ich installierte ein zweites Spiel mit aggressiven Alien-Monstern als Nachbarn.", "place": "livingroom", "actors": du("point")},
          {"text": "Aber statt zu kämpfen, gründeten beide Seiten sofort eine gemeinsame Aktiengesellschaft.", "place": "livingroom", "shot": "graphic", "graphic": {"type": "chart", "kicker": "AKTIENKURS"}},
          {"text": "Jetzt verkaufen sie mein echtes Zimmer als Ferienunterkunft auf Online-Plattformen.", "place": "livingroom", "props": [{"type": "computer"}], "actors": du("pant")},
          {"text": "Ich wohne mittlerweile auf dem Balkon und zahle pünktlich Miete an den Wecker.", "place": "balcony", "backdrop": {"sky": "night", "ground": "rock", "elements": ["city"]},
           "time": "night", "props": [{"type": "wecker"}], "actors": du("sit")},
          {"text": "Der Wecker meinte nur: Wer nicht zahlt, fliegt aus seiner eigenen Welt.", "place": "balcony", "backdrop": {"sky": "night", "ground": "rock", "elements": ["city"]},
           "time": "night", "props": [{"type": "wecker"}], "actors": du("shiver"), "shot": "close"}]
    sd = stage.direct(sc, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(sc))], "Wenn in einer virtuellen Welt absolut gar nichts nach Plan läuft Niemand gewinnt in diesem Spiel", "comedy", "cartoon")
    lab = lambda i_: (sd[i_].get("graphic") or {}).get("label") if sd[i_].get("shot") == "graphic" and (sd[i_].get("graphic") or {}).get("sub") == "sim" else None   # noqa: E731
    assert [lab(i_) for i_ in (0, 2, 3, 4, 10, 11)] == ["chaos", "build", "strike", "menu", "alien", "ag"], [lab(i_) for i_ in range(len(sd))]
    assert lab(12) is None and sd[12].get("shot") != "graphic", "nach drei Grafiken am Stück (Handy, Aliens, Firma) kommt wieder die Figur"
    assert sd[3]["graphic"].get("value") == "600 EURO / MONAT", sd[3]["graphic"]
    assert lab(1) is None and any(stage._pkey(q) == "computer" for q in sd[1].get("props") or []), "allgemeiner Satz über die Einwohner: Spielerin am Rechner"
    for i_ in (5, 9):
        g_ = graphics.clean(sd[i_].get("graphic"))
        assert sd[i_].get("shot") == "graphic" and g_ and g_["type"] == "phone" and g_["mode"] == "lock" and not sd[i_].get("overlay"), f"Handy-Mitteilung als Grafik: {sd[i_]}"
    assert sd[5]["graphic"]["text"] == "MIETE FÜR DORF: JETZT ZAHLEN", sd[5]["graphic"]
    assert "1.200" not in str(sd[5]["graphic"]), "Betrag, den niemand sagt, steht nicht auf dem Handy"
    assert any(str(a_.get("hold") or "").endswith("stecker") for a_ in sd[6]["actors"]), f"gezogener Stecker in der Hand: {sd[6]['actors']}"
    for i_ in (7, 8):
        assert any(a_.get("kind") == "coffeemaker" for a_ in sd[i_]["actors"]) and sd[i_].get("shot") != "close", f"Kaffeemaschine als Figur: {sd[i_]}"
    for i_ in (13, 14):
        assert places.resolve(stage.backdrop(sd[i_])) == "balcony" and any(a_.get("kind") == "wecker" for a_ in sd[i_]["actors"]), f"Balkon mit Wecker-Figur: {sd[i_]}"
    for st_ in graphics.SIM_STEPS:
        for t_ in (0.2, 2.0, 3.9):
            assert graphics.frame(graphics.clean({"type": "game", "sub": "sim", "label": st_, "value": "600 EURO / MONAT"}), t_, 4.0, "").getbbox()
    for mood_, act_ in (("", "idle"), ("angry", "point"), ("", "point")):
        assert extras.creature("coffeemaker", 1.0, -1, 0.5, mood_, 1.0, act_)[0].getbbox(), "Kaffeemaschinen-Figur leer"
    for i_ in (1, 6, 7, 8, 13, 14):
        assert frame(sd[i_], {"du": {"shirt": "lila", "hair": "ponytail"}}, 1.2).getbbox()
    assert places.background("balcony", True).size == places.background("balcony", False).size
    # Video 262: „Pixel-Leute“ bauen, die Figur „kaffeemaschine“/„wecker“ aus dem Drehbuch ist das Gerät selbst (nicht zwei Geräte ohne Mensch), kein KI-Kästchen, keine Steckdose in Großaufnahme
    s2 = [{"text": "Meine KI-Einwohner warfen mich aus meiner eigenen Wohnung.", "place": "livingroom", "actors": du("shocked")},
          {"text": "Dabei wollte ich doch nur ein ganz friedliches Aufbauspiel spielen.", "place": "livingroom", "props": [{"type": "computer"}], "actors": du("point")},
          {"text": "Zuerst bauten meine lieben Pixel-Leute ganz brav ein kleines Haus.", "place": "serverroom", "props": [{"type": "house"}], "actors": du("walk")},
          {"text": "Also zog ich wütend den Netzstecker aus der Steckdose an der Wand.", "place": "livingroom", "props": [{"type": "steckdose"}], "actors": du("point")},
          {"text": "Trotzdem lief in der echten Küche plötzlich die Kaffeemaschine ganz von allein.", "place": "kitchen", "actors": [{"id": "kaffeemaschine", "action": "talk", "speaks": True}]},
          {"text": "Die Maschine meinte streng: Kein Kaffee ohne bezahlte Urlaubstage.", "place": "kitchen", "actors": [{"id": "kaffeemaschine", "action": "talk", "speaks": True}]},
          {"text": "Ich schaltete im Keller rasch die Hauptsicherung aus.", "place": "basement", "actors": du("run")},
          {"text": "Ich wohne jetzt draußen auf dem Balkon und zahle Miete an meinen Wecker.", "place": "balcony", "actors": du("sit")},
          {"text": "Der Wecker meinte eiskalt: Wer nicht zahlt, fliegt sofort raus.", "place": "balcony", "actors": [{"id": "wecker", "action": "talk", "speaks": True}]}]
    s2 += [{"text": "Trotzdem lief in der echten Küche die Kaffeemaschine.", "place": "kitchen", "actors": [{"id": "kaffeemaschine", "action": "wave"}]},
           {"text": "Sie meinte: Kein Kaffee ohne bezahlte Urlaubstage.", "place": "kitchen", "shot": "close", "actors": [{"id": "kaffeemaschine", "action": "talk"}]},
           {"text": "Ich wohne auf dem Balkon und zahle Miete an den Wecker.", "place": "balkon", "time": "night", "props": [{"type": "balkon"}], "actors": du("shiver")}]
    d2 = stage.direct(s2, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(s2))], "Wenn in einer virtuellen Welt absolut gar nichts nach Plan läuft KI-Spielbewohner warf mich raus!", "comedy", "cartoon")
    assert (d2[2].get("graphic") or {}).get("label") == "build" and d2[2].get("shot") == "graphic", f"Pixel-Leute bauen: {d2[2]}"
    assert not any(a_.get("id") == "_thema" for s_ in d2 for a_ in s_.get("actors") or []), "kein KI-Kästchen als Ding des Themas"
    assert d2[3].get("shot") != "insert" and not any(stage._pkey(q).endswith("steckdose") for q in d2[3].get("props") or []), f"Stecker: {d2[3]}"
    assert not any(stage._pkey(q).endswith("balkon") for q in d2[11].get("props") or []), f"kein Balkon-Gegenstand auf dem Balkon: {d2[11].get('props')}"
    for i_ in (4, 5, 9, 10):
        k_ = [a_.get("kind") or "" for a_ in d2[i_]["actors"]]
        assert k_.count("coffeemaker") == 1 and "" in k_ and len(k_) == 2, f"eine Kaffeemaschine und ein Mensch: {d2[i_]['actors']}"
    for i_ in (7, 8):
        k_ = [a_.get("kind") or ("wecker" if "wecker" in str(a_.get("id")) else "") for a_ in d2[i_]["actors"]]
        assert k_.count("wecker") == 1 and "" in k_, f"ein Wecker und ein Mensch: {d2[i_]['actors']}"
    other = stage.direct([{"text": "Die Simulation der Forscher zeigt den Sturm über Europa.", "place": "lab", "actors": du("talk")},
                          {"text": "Sie bauten dafür ein neues Rechenzentrum.", "place": "serverroom", "actors": du("talk")}], [(0, 4), (4, 8)], "Wetter der Zukunft", "wissen", "cartoon")
    assert not any((s_.get("graphic") or {}).get("sub") == "sim" for s_ in other), "eine einzelne Simulation der Forscher ist kein Aufbauspiel"


def _jobs():
    """Prüfung 30.11.2026 (Video 257 „Fahrlehrer gegen Pilot“): der Pilot in Uniform im Cockpit, der Fahrlehrer im Fahrschulwagen – keine Raumfahrt-Leitstelle, kein Hocker, keine Wasserflasche."""
    T = [("Fahrlehrer Ben gegen Pilot Max: Wer verdient mehr?", "street"),
         ("Runde eins. Fahrlehrer Ben verdient im Monat rund dreitausend Euro brutto.", "street"),
         ("Ben betreut bis zu acht nervöse Fahrschüler im Schulungsauto.", "street"),
         ("Dazu schreit dauernd jemand panisch, wenn Ben in die Eisen gehen muss.", "street"),
         ("Runde zwei. Pilot Max sitzt vierzig Stunden pro Woche im Cockpit.", "cockpit"),
         ("Max trinkt dabei nur schwarzen Kaffee und redet über den Autopiloten.", "cockpit"),
         ("Max transportiert hunderte Passagiere, sieht sie aber nie aus der Nähe.", "highsky"),
         ("Fazit. Max verdient mehr, aber Ben schläft jede Nacht im eigenen Bett.", "bedroom")]
    mk = lambda n_, t_: {"text": t_, "place": "bedroom" if "Bett" in t_ else "controlroom" if "Max" in t_ and n_ else "street", "time": "night" if "Bett" in t_ else "day",   # noqa: E731
                         "actors": [{"id": "ben" if ("Ben " in t_ and not t_.startswith(("Max", "Runde zwei"))) else "max", "action": "sleep" if "Bett" in t_ else "sit" if "Kaffee" in t_ else "talk",
                                     "hold": "bottle" if "Kaffee" in t_ else "", "speaks": True}], "props": [{"type": "car"}, {"type": "money"}], "crowd": "panic" if "Eisen" in t_ else "",
                         **({"shot": "graphic", "graphic": {"type": "round", "kicker": "RUNDE 2", "text": "GEHALT"}} if t_.startswith("Runde zwei") else {})}
    sd = stage.direct([mk(n_, t_) for n_, (t_, _) in enumerate(T)], [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Fahrlehrer gegen Pilot – wer verdient mehr?", "vergleich")
    cast_j = {"ben": {"shirt": "blau", "hat": "cap", "gender": "m"}, "max": {"shirt": "rot", "gender": "m"}}
    for n_, (sc_, (t_, pl_)) in enumerate(zip(sd, T)):
        if sc_.get("shot") in ("graphic", "insert"):
            frame(dict(sc_), cast_j, 1.0)
            assert n_ != 4, "„Runde zwei. Pilot Max sitzt …“: die Szene, nicht fünf Sekunden Banner"
            continue
        assert places.resolve(stage.backdrop(sc_)) == pl_, f"Satz {n_}: Ort {pl_} erwartet, ist {sc_.get('place')}"
        acts = sc_.get("actors") or []
        if pl_ == "cockpit":
            assert len(acts) == 1 and acts[0]["id"] == "max" and acts[0].get("_outfit") == "pilot" and acts[0].get("action") == "sit" and not sc_.get("props"), f"Satz {n_}: Pilot sitzt in Uniform im Cockpit: {acts} {sc_.get('props')}"
            look_ = stage._prepare(dict(sc_), cast_j)[3][0]["look"]
            assert look_.outfit == "pilot" and look_.hat == "pilot", "Uniform und Schirmmütze"
        if "Kaffee" in t_:
            assert acts[0].get("hold") == "cup", f"Kaffeebecher statt Wasserflasche: {acts[0].get('hold')}"
        if n_ in (2, 3):
            assert [a.get("id") for a in acts] == ["_schueler", "ben"] and all(a.get("_incar") is not None for a in acts), f"Satz {n_}: Fahrschüler und Fahrlehrer im Wagen: {acts}"
            assert [p.get("type") for p in sc_["props"]] == ["schoolcar_brake" if n_ == 3 else "schoolcar"] and not sc_.get("crowd"), f"Satz {n_}: Fahrschulwagen, keine Passanten: {sc_.get('props')} {sc_.get('crowd')}"
            pr_ = stage._prepare(dict(sc_), cast_j)[3]
            assert abs(pr_[0]["x0"] - pr_[1]["x0"]) < 200, "beide sitzen nebeneinander hinter der Scheibe"
        if pl_ == "highsky":
            assert not acts and [p.get("type") for p in sc_["props"]] == ["plane"], f"ein Flugzeug am Himmel: {acts} {sc_.get('props')}"
        if pl_ == "bedroom":
            assert acts[0].get("action") == "sleep" and acts[0]["id"] == "ben", "Ben schläft im Bett"
        for tt_ in (0.4, 2.2):
            im_ = frame(dict(sc_), cast_j, tt_)
            assert im_.size == (stage.W, stage.H)
    from PIL import Image
    car_ = Image.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
    extras.draw_prop(car_, "schoolcar", 560, 1.0)
    bb_ = car_.getbbox()
    assert bb_ and bb_[0] > 0 and bb_[2] < stage.W, f"Fahrschulwagen ganz im Bild: {bb_}"
    assert car_.getpixel((560 + extras.CAR_SEATS[1], places.GROUND - 400))[3] < 120, "Scheibe ist durchsichtig"
    for nt_ in (False, True):
        assert places.background("cockpit", nt_).size == (stage.W, stage.H)
    assert places.resolve("Cockpit") == "cockpit" and extras.held_key("kaffee") == "cup"
    assert not stage.job_story([{"text": "Der Autopilot im Auto übernimmt."}], "Selbstfahrende Autos"), "ohne Pilot/Fahrlehrer greift die Regel nicht"
    sn = stage.direct([{"text": "Fahrlehrer Ben gegen Pilot Max.", "place": "street", "actors": [{"id": "ben"}, {"id": "max"}]},
                       {"text": "Pilot Max bekommt im Mittel rund zehntausend Euro brutto im Monat.", "place": "cockpit", "shot": "graphic", "actors": [{"id": "max", "action": "talk", "speaks": True}],
                        "graphic": {"type": "number", "value": "10.000", "label": "EURO"}}], [(0.0, 4.0), (4.0, 9.0)], "Fahrlehrer gegen Pilot", "vergleich")
    T2 = [("Fahrlehrer Ben gegen Pilot Max.", "street", ["ben", "max"]),
          ("Runde zwei, die Ausbildung: Doch wie viel kostet der Einstieg eigentlich vorher?", "street", ["ben", "max"]),
          ("Beim reinen Einkommen geht der Punkt ganz klar an den Piloten.", "cockpit", ["max"]),
          ("Später verdient ein erfahrener Kapitän rund zehntausend Euro brutto im Monat.", "cockpit", ["max"]),
          ("Max schläft sehr oft im Hotel statt im eigenen Bett.", "bedroom", ["max"]),
          ("Max muss jedes Jahr zum Fliegerarzt, ohne Tauglichkeit ist der Job weg.", "hospital", ["max"]),
          ("Max braucht zwei Jahre und zahlt bis zu hunderttausend Euro.", "cockpit", ["max"]),
          ("Zu wem von beiden würdest du lieber gehen?", "street", ["ben", "max"])]
    raw2 = [{"text": T2[0][0], "place": "street", "actors": [{"id": "ben"}, {"id": "max"}]},
            {"text": T2[1][0], "place": "classroom", "shot": "graphic", "graphic": {"type": "round", "kicker": "RUNDE 2", "text": "AUSBILDUNG"}, "props": [{"type": "kalender"}]},
            {"text": T2[2][0], "place": "office", "actors": [], "props": [{"type": "money"}], "crowd": "walk"},
            {"text": T2[3][0], "place": "cockpit", "shot": "graphic", "actors": [{"id": "max", "action": "talk"}], "graphic": {"type": "number", "value": "10.000", "label": "EURO"}},
            {"text": T2[4][0], "place": "controlroom", "actors": [{"id": "max", "action": "sit", "speaks": True}]},
            {"text": T2[5][0], "place": "hospital", "shot": "insert", "actors": [{"id": "max", "action": "talk", "speaks": True}], "props": [{"type": "plane"}]},
            {"text": T2[6][0], "place": "classroom", "shot": "insert", "actors": [{"id": "max", "action": "talk"}], "props": [{"type": "money"}], "overlay": {"type": "counter", "label": "LIZENZ", "value": 100000, "unit": "€"}},
            {"text": T2[7][0], "place": "office", "actors": [{"id": "du", "action": "talk", "speaks": True}]}]
    s2 = stage.direct(raw2, [(k * 4.0, k * 4.0 + 4.0) for k in range(len(raw2))], "Fahrlehrer gegen Pilot: Wer verdient mehr?", "vergleich")
    for n_, (sc_, (t_, pl_, ids_)) in enumerate(zip(s2, T2)):
        if n_ == 0:
            continue
        assert sc_.get("shot") not in ("graphic", "insert"), f"Satz {n_}: Szene statt Tafel/Geldstapel (Video 259): {sc_.get('shot')}"
        assert places.resolve(stage.backdrop(sc_)) == pl_ and [a.get("id") for a in sc_.get("actors") or []] == ids_ and not sc_.get("crowd"), \
            f"Satz {n_}: {pl_} mit {ids_} erwartet: {sc_.get('place')} {[a.get('id') for a in sc_.get('actors') or []]} {sc_.get('crowd')}"
        for tt_ in (0.4, 2.2):
            frame(dict(sc_), cast_j, tt_)
    assert (s2[1].get("overlay") or {}).get("type") == "card" and s2[4]["actors"][0].get("action") == "sleep" and (s2[3].get("overlay") or {}).get("type") == "counter"
    assert sn[1].get("shot") != "graphic" and (sn[1].get("overlay") or {}).get("type") == "counter" and sn[1]["overlay"]["value"] == 10000 and sn[1]["place"] == "cockpit", \
        f"Zahl als Zähler über dem Piloten im Cockpit, nicht fünf Sekunden Zahlentafel (Video 258): {sn[1].get('shot')} {sn[1].get('overlay')}"


def _badger():
    """Prüfung 30.11.2026 (Video 254 „Der Honigdachs“): in jedem Satz der Honigdachs in der Savanne, Kobra und Löwe als eigene Wesen – kein Schimpanse, keine Spinne, kein Hausdach."""
    T = [("Ein einziges Tier frisst tödliche Kobras wie einen kleinen Snack.", ["badger"], "eat"),
         ("Die Rede ist vom Honigdachs, dem furchtlosesten Tier der Welt.", ["badger"], None),
         ("Sogar die Zähne eines Löwen können seine Haut kaum durchdringen.", ["badger", "lion"], None),
         ("Wird er festgehalten, dreht er sich in seiner Haut um.", ["lion", "badger"], "twist"),
         ("Aber wie überlebt er den Schlangenbiss?", ["badger", "cobra"], "roar"),
         ("Er wird gebissen und bricht ohnmächtig zusammen.", ["badger", "cobra"], "out"),
         ("Er schläft die Vergiftung zwei Stunden lang aus.", ["badger"], "sleep"),
         ("Danach steht er auf und frisst die Schlange fertig.", ["badger"], "eat"),
         ("Ein einziger Dachs vertreibt mehrere Löwen von ihrer Beute.", ["badger", "lion", "lion"], "roar"),
         ("Er plündert Bienenstöcke, die Stiche stören ihn nicht.", ["badger", "bee", "bee"], None),
         ("Er bricht ohnmächtig zusammen.", ["badger"], "out"),
         ("Jeder hält ihn jetzt für erledigt.", ["badger"], "out"),
         ("Doch dann steht er einfach wieder auf.", ["badger"], None),
         ("Würdest du dich das trauen?", ["", "badger"], None)]
    sd = stage.direct([{"text": t_, "place": "savanne", "actors": [{"id": "dachs", "action": "talk"}, {"id": "kobra", "action": "talk"}][:1 + (n_ % 2)], "props": [{"type": "lib_dach"}], "overlay": None}
                       for n_, (t_, _, _) in enumerate(T)], [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Der Honigdachs: das furchtloseste Tier der Welt", "fakten")
    cast_b = {"du": {"shirt": "grün", "gender": "w", "hair": "curly"}, "dachs": {"kind": "chimp"}, "kobra": {"kind": "spider"}}
    for n_, (sc_, (t_, ks_, act_)) in enumerate(zip(sd, T)):
        acts = sc_.get("actors") or []
        if sc_.get("shot") == "graphic":                  # Schaubild der Regie („zwei Stunden“ → Uhr): bleibt
            frame(dict(sc_), cast_b, 1.0)
            continue
        assert [str(a.get("kind") or "") for a in acts] == ks_, f"Satz {n_}: {ks_} erwartet: {[(a.get('kind'), a.get('action')) for a in acts]}"
        bd_ = next(a for a in acts if a.get("kind") == "badger")
        assert act_ is None or bd_.get("action") == act_, f"Satz {n_}: Dachs „{act_}“ erwartet, ist „{bd_.get('action')}“"
        assert not sc_.get("props") and sc_.get("place") == "savannah", f"Satz {n_}: Savanne ohne Hausdach: {sc_.get('place')} {sc_.get('props')}"
        for tt_ in (0.4, 2.2):
            frame(dict(sc_), cast_b, tt_)
    for k_, as_ in (("badger", ("", "walk", "run", "roar", "twist", "eat", "out", "sleep")), ("cobra", ("", "strike", "limp")), ("snake", ("", "strike", "limp"))):
        for a_ in as_:
            for f_ in (1, -1):
                im_, _, _, _ = extras.creature(k_, 1.7, f_, 0.0, "", 1.0, a_)
                bb_ = im_.getbbox()
                assert bb_ and bb_[0] > 0 and bb_[2] < im_.width, f"{k_} {a_}: leer oder am Rand angeschnitten {bb_}"
    assert stage.poster_hero("Der Honigdachs: das furchtloseste Tier der Welt", sd, cast_b) == "badger", "Titelbild: der Honigdachs"
    assert sd[-2]["actors"][0].get("action") != "out", "steht wieder auf"
    xs_ = [a_["x0"] for a_ in stage._prepare(dict(sd[9]), cast_b)[3]]
    assert len(xs_) == 3 and min(xs_[1:]) > 600, f"Bienen schweben rechts neben dem Dachs, nicht auf ihm: {xs_}"
    from . import library as lib_
    old_ = dict(lib_.LIB)
    lib_.LIB["dach"] = {"name": "dach", "aliases": ["dächer"], "key": "lib_dach"}
    try:
        pat_ = next(p_ for p_, k_ in lib_.text_props() if k_.endswith("dach"))
        import re as re_
        assert re_.search(pat_, "auf dem dach") and re_.search(pat_, "die dächer") and not re_.search(pat_, "der dachs frisst") and not re_.search(pat_, "viele dachse"), "Dachs ist kein Dach"
    finally:
        lib_.LIB.clear()
        lib_.LIB.update(old_)
    sd2 = stage.direct([{"text": "Der Schimpanse benutzt Werkzeuge.", "place": "forest", "actors": [{"id": "affe", "kind": "chimp"}], "props": []}], [(0, 4)], "Schlaue Affen", "tiere")
    assert not any(a.get("kind") == "badger" for a in sd2[0].get("actors") or []), "anderes Tier-Video bleibt, wie es ist"


def _ausbau0212():
    """Ausbau 2.12.2026 (Plan „Der allerletzte Tag der Mammuts auf Erden“: mammut, pyramide, stoßzahn, knochen; dazu tastatur und die vorläufigen Zeichnungen
    bremspedal, sicherungskasten, balkon): Mammut als Wesen mit eigener Regie, Bibliothek von Hand gezeichnet, Balkon ist ein Ort, Wohnung kein Ding."""
    from .. import main
    from ..state import load
    from . import library
    sh = load("shapes.json", {})
    library.load_all(sh)
    for act_ in ("", "idle", "walk", "graze", "pant", "trumpet", "down", "sleep"):
        for mood_ in ("", "sad", "scared", "happy"):
            for f_ in (1, -1):
                for t_ in (0.05, 0.9, 2.3):
                    im_ = extras.creature("mammoth", t_, f_, 0.5, mood_, 1.0, act_)[0]
                    bb_ = im_.getbbox()
                    assert bb_ and bb_[0] > 0 and bb_[2] < im_.width and bb_[1] > 0, ("Mammut leer oder angeschnitten", act_, mood_, f_, t_, bb_)
    words = ("mammut", "mammuts", "pyramide", "pyramiden", "stoßzahn", "stoßzähne", "knochen", "tastatur", "bremspedal", "sicherungskasten", "balkon", "wohnung", "königskobra")
    assert not [w for w in words if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in words if not main.known_thing(w)])
    assert not [k for k, v in sh.items() if isinstance(v, dict) and v.get("auto") and k in ("bremspedal", "sicherungskasten", "balkon")] and "balkon" not in sh, "vorläufige Zeichnungen ersetzt"
    for n_ in ("pyramide", "stoßzahn", "knochen", "tastatur", "bremspedal", "sicherungskasten"):
        key_ = library.LIB[n_]["key"]
        frame({"place": "desert" if n_ == "pyramide" else "livingroom", "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]})
        frame({"shot": "insert", "props": [{"type": key_}]})
    import re as re_
    pats = dict((k_, p_) for p_, k_ in library.text_props())
    assert not re_.search(pats[library.LIB["bremspedal"]["key"]], "er tritt auf die bremse") and re_.search(pats[library.LIB["bremspedal"]["key"]], "er tritt aufs bremspedal"), "nur das Bremspedal"
    assert places.resolve("wohnung") == "livingroom" and places.resolve("balkon") == "balcony"
    T = [("Vor viertausend Jahren stirbt das allerletzte Mammut.", "snow", "event", ["idle"]),
         ("Kein Raubtier lauert mehr im Schnee, nur die absolute Stille umzingelt die Herde.", "snow", "wide", ["idle"] * 3),
         ("Einst wanderten Millionen dieser Riesen durch Europa, Asien und Amerika.", "fields", "graphic", ["walk"] * 3),
         ("Nur eine Handvoll Tiere rettete sich auf die abgelegene Wrangelinsel.", "snow", "wide", ["walk"] * 3),
         ("Hier lebten sie ungestört weiter, während in Ägypten längst die Pyramiden standen.", "desert", "wide", []),
         ("Ihre Knochen wurden brüchig und das Fell verlor den natürlichen Glanz.", "snow", "insert", None),
         ("An diesem letzten Tag atmet der alte Bulle schwer gegen den Sturm.", "snow", "event", ["pant"]),
         ("Sechs Tonnen Muskeln und schwerer Knochen spüren jede Bewegung in den Gelenken.", "snow", "close", ["graze"]),
         ("Die riesigen Stoßzähne schleifen fast über den gefrorenen Boden.", "snow", "insert", ["graze"]),
         ("Er sucht Moos, doch was frisst er, wenn alles unter Eis begraben ist?", "snow", "event", ["graze"]),
         ("Um ihn herum steht niemand mehr, denn die letzten Artgenossen starben zuvor.", "snow", "wide", ["idle"]),
         ("Kein Trompeten schallt mehr über die weite tundraartige Ebene.", "snow", "wide", ["idle"]),
         ("Schließlich sinkt das mächtige Tier leise in den weichen Schnee.", "snow", "event", ["down"]),
         ("Mit diesem letzten Atemzug schließt sich das Kapitel der Riesen für immer.", "snow", "wide", ["down"])]
    topic_ = "Der allerletzte Tag der Mammuts auf Erden"
    cast_ = {"mammut": {"kind": "dino"}}
    sd = stage.direct([{"text": t_, "place": p_, "shot": s_, "weather": "cold", "mood": "sad", "actors": [], "props": [], "overlay": None} for t_, p_, s_, _ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], topic_, "fakten")
    for n_, (sc_, (t_, _, _, want_)) in enumerate(zip(sd, T)):
        acts = [a for a in sc_.get("actors") or [] if isinstance(a, dict)]
        if want_ is None:
            assert sc_.get("shot") == "insert" and not acts and len(sc_.get("props") or []) == 1, (n_, "Einschub auf Knochen/Stoßzähne bleibt", sc_.get("shot"), sc_.get("props"))
        else:
            assert [a.get("kind") for a in acts] == ["mammoth"] * len(want_) and [a.get("action") for a in acts] == want_, (n_, t_, [(a.get("kind"), a.get("action")) for a in acts])
            assert not want_ or places.resolve(stage.backdrop(sc_)) not in stage.INDOOR
        if "Pyramiden" in t_:
            assert sc_.get("place") == "desert" and [str(q.get("type")) for q in sc_.get("props") or []] == ["lib_pyramide"], ("Pyramiden in der Wüste", sc_.get("place"), sc_.get("props"))
        if "Europa" in t_:
            assert "windturbines" not in str(stage.backdrop(sc_)) and places.resolve(stage.backdrop(sc_)) != "fields", ("Steppe ohne Windräder", stage.backdrop(sc_))
        for tt_ in (0.4, 2.2):
            frame(dict(sc_), cast_, tt_)
    # Prüfung 2.12.2026 (Video 270): keine Abhak-Liste über der Herde, Schneesturm statt Regen mit Blitz, Ägypten ohne Kakteen und mit ganzer Pyramide,
    # Knochen vor hellem Eis, Stoßzähne am Tier statt abgesägt vor Nachtblau, das schreitende Mammut kommt von der Seite, in die es blickt
    assert not any(isinstance(sc_.get("overlay"), dict) and sc_["overlay"].get("type") == "checklist" for sc_ in sd), "keine Liste über der Herde"
    st_ = next(sc_ for sc_ in sd if "Sturm" in sc_["text"])
    assert st_.get("weather") == "blizzard" and (stage.backdrop(st_) or {}).get("sky") == "storm", ("Schneesturm", st_.get("weather"), stage.backdrop(st_))
    assert not any(str(sc_.get("weather") or "") in ("storm", "wind", "rain") for sc_ in sd), "im Eis weder Regen noch Herbstwind"
    py_ = next(sc_ for sc_ in sd if "Pyramiden" in sc_["text"])
    assert "cactus" not in str(stage.backdrop(py_)) and py_.get("_cam_flat"), ("Ägypten: keine Kakteen, weite Kamera", stage.backdrop(py_))
    kn_ = next(sc_ for sc_ in sd if "Knochen wurden" in sc_["text"])
    assert kn_.get("_ins_bg") == "ice" and "ice" in stage.INSERT_BG
    tu_ = next(sc_ for sc_ in sd if "Stoßzähne" in sc_["text"])
    assert tu_.get("shot") != "insert" and tu_["actors"][0].get("_headshot") and not tu_.get("props"), "Stoßzähne am Tier"
    for sc_ in sd:
        for a_ in sc_.get("actors") or []:
            if a_.get("action") == "walk" and len(sc_["actors"]) == 1:
                assert (float(a_["pos"]) <= 540) == (a_.get("facing") == "right") and a_.get("_ksz", 9) <= 1.3, ("schreitet vorwärts ins Bild", a_.get("pos"), a_.get("facing"))
    # Video 271: „alles liegt unter Eis begraben“ legt das Tier nicht hin; eine Zahlen-Grafik wird zur Karte über dem Tier
    sd3 = stage.direct([{"text": t_, "place": "snow", "shot": s_, "graphic": g_, "weather": "cold", "actors": [], "props": [], "overlay": None} for t_, s_, g_ in (
        ("Sechs Tonnen Gewicht lasten auf seinen müden Beinen.", "graphic", {"type": "number", "value": "6", "label": "TONNEN"}),
        ("Er sucht Gras und Moos, doch alles liegt unter Eis begraben.", "", None),
        ("Seine Schritte werden langsamer und langsamer.", "", None),
        ("Dann liegt das Mammut regungslos im Schnee.", "", None),
        ("Warum genau sie am Ende ausstarben, ist bis heute nicht sicher geklärt.", "graphic", {"type": "badge", "text": "WARUM"}))], [(k * 4.0, k * 4.0 + 4.0) for k in range(5)], topic_, "fakten")
    assert sd3[4].get("shot") != "graphic" and sd3[4]["actors"] and sd3[4]["actors"][0]["kind"] == "mammoth", ("Schlagwort-Tafel wird zum Tier im Schnee", sd3[4].get("shot"))
    assert sd3[0].get("shot") != "graphic" and (sd3[0].get("overlay") or {}).get("text") == "6 TONNEN" and sd3[0]["actors"][0]["kind"] == "mammoth", ("Zahl als Karte über dem Tier", sd3[0].get("shot"), sd3[0].get("overlay"))
    assert [sc_["actors"][0]["action"] for sc_ in sd3[1:4]] == ["graze", "graze", "down"], ("liegt erst, wenn das Tier liegt", [sc_["actors"][0]["action"] for sc_ in sd3[1:4]])
    from PIL import Image
    for tt_ in (0.3, 1.7):
        im_ = Image.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
        extras.draw_weather(im_, "blizzard", tt_)
        assert im_.getbbox(), "Schneesturm zeichnet"
    assert stage.poster_hero(topic_, sd, cast_) == "mammoth", "Titelbild: das Mammut"
    assert stage._prepare({"place": "snow", "actors": [{"id": "mammut"}]}, cast_)[3][0]["kind"] == "mammoth", "Besetzung „mammut“ als dino wird das Mammut"
    sd2 = stage.direct([{"text": "Das war eine echte Mammutaufgabe für dich.", "place": "office", "actors": [{"id": "du"}], "props": []}], [(0, 4)], "Stress im Büro", "fakten")
    assert not any(a.get("kind") == "mammoth" for a in sd2[0].get("actors") or []), "„Mammutaufgabe“ ist kein Mammut"


def _ausbau3011():
    """Ausbau 30.11.2026 (Plan „Das passiert nachts vor dem Spiegel im Dunkeln“: fratze, raubtier; dazu brot): Säbelzahnkatze als Wesen, Regie für das
    Raubtier der Steinzeit, Brot von Hand gezeichnet; die Fratze ist der Spiegel-Zustand „monster“."""
    from .. import main
    from ..state import load
    from . import library
    library.load_all(load("shapes.json", {}))
    for act_ in ("", "idle", "roar", "walk", "run", "stalk"):
        for mood_ in ("", "angry", "scared", "happy"):
            for f_ in (1, -1):
                for t_ in (0.05, 0.9, 2.3):
                    assert extras.creature("sabertooth", t_, f_, 0.5, mood_, 1.0, act_)[0].getbbox(), ("Säbelzahnkatze", act_, mood_)
    assert not [w for w in ("fratze", "fratzen", "raubtier", "raubtiere", "säbelzahnkatze", "säbelzahntiger", "brot") if not main.known_thing(w)], "Wörter des Plans gelten als bekannt"
    T = [("Das ist ein alter Überlebens-Instinkt aus der Steinzeit gegen wilde Raubtiere.", "bedroom", "stalk"),
         ("Die Säbelzahnkatze greift unsere Vorfahren sofort an.", "livingroom", "roar"),
         ("Der Hai ist ein Raubtier und hat keine Angst.", "livingroom", None),
         ("Ein einziges Brot kostet eine Million Euro.", "kitchen", None)]
    sd = stage.direct([{"text": t_, "place": p_, "time": "night", "actors": [{"id": "du", "action": "sleep"}, {"id": "gehirn", "action": "point"}], "props": [], "overlay": None} for t_, p_, _ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Was dein Gehirn nachts tut", "fakten")
    cast_ = {"du": {"shirt": "schwarz"}, "gehirn": {"kind": "brain"}}
    for sc_, (t_, _, w_) in zip(sd, T):
        kinds = [a.get("kind") for a in sc_.get("actors") or [] if a.get("kind") == "sabertooth"]
        if w_:
            assert len(sc_["actors"]) == 1 and kinds and sc_["actors"][0]["action"] == w_, ("Raubtier der Steinzeit: Säbelzahnkatze allein im Bild", t_, sc_.get("actors"))
            assert places.resolve(stage.backdrop(sc_)) not in stage.INDOOR, ("Raubtier steht draußen", sc_.get("place"))
        else:
            assert not kinds, ("kein Urzeit-Raubtier ohne Urzeit im Satz", t_)
        for tt_ in (0.3, 2.2):
            frame(dict(sc_), cast_, tt_)
    assert any(str(q.get("type") if isinstance(q, dict) else q) == "lib_brot" for q in sd[3].get("props") or []) or \
        any(a.get("hold") == "lib_brot" for a in sd[3].get("actors") or []), ("Brot im Bild", sd[3].get("props"))
    sh = load("shapes.json", {})
    assert not [k for k, v in sh.items() if isinstance(v, dict) and v.get("auto")] or "brot" in sh and not sh["brot"].get("auto"), "Brot ist von Hand gezeichnet"
    for sc_ in ({"place": "kitchen", "actors": [{"id": "du", "pos": 300}], "props": [{"type": "lib_brot"}]}, {"shot": "insert", "props": [{"type": "lib_brot"}]}):
        frame(sc_)
    sd2 = stage.direct([{"text": "Eine Katze sitzt neben dir.", "place": "livingroom", "actors": [{"id": "du"}], "props": []}], [(0, 4)], "Haustiere", "fakten")
    assert any(a.get("kind") == "cat" for a in sd2[0]["actors"]), "die Hauskatze bleibt eine Katze"
    M = ["Ein Blick nachts im Dunkeln in den Spiegel verändert dein Gesicht.", "Dein eigenes Gesicht wird sich nämlich verändern und die schlimmste Fratze deines Lebens werden.",
         "Wissenschaftler nennen dieses Phänomen den Troxler-Effekt.", "Wenn du deine Augen starr auf einen Punkt richtest, wird dein Blick müde.", "Viele Menschen sehen nach kurzer Zeit ein verzerrtes Gesicht oder Fratzen."]
    sm = stage.direct([{"text": t_, "place": "bathroom", "time": "night", "actors": [{"id": "du"}], "props": [], "overlay": None} for t_ in M],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(M))], "Was dein Gehirn tut, wenn du nachts im dunklen Zimmer ein Gesicht im Spiegel siehst", "grusel")
    assert [s_.get("mirror") for s_ in sm] == ["void", "monster", None, "stare", "monster"], ("Fratze als Ankündigung, dann beginnt die Geschichte von vorn", [s_.get("mirror") for s_ in sm])


def _pruef3011():
    """Prüfung 30.11.2026 (Video 251 „Das passiert nachts vor dem Spiegel im Dunkeln“): Die Bilder zwischen den Spiegel-Blicken bleiben im dunklen Bad,
    niemand schläft, das Gehirn erklärt allein, kein Herz auf dem Tisch, Lücken = schwarze Augenhöhlen, im Flur steht ein Schatten hinter der Figur."""
    for f_ in (1, -1):
        for t_ in (0.05, 0.9, 2.3):
            assert extras.creature("shade", t_, f_, 0.0, "", 1.0, "idle")[0].getbbox(), "Schattengestalt"
    M = [("Ein Blick nachts im Dunkeln in den Spiegel verändert dein Gesicht.", "bathroom", ["du"], []),
         ("Das Gehirn löscht nach wenigen Sekunden alle unwichtigen Details am Rand deines Sichtfelds.", "bedroom", ["du", "gehirn"], []),
         ("Deine Ohren, Wangen und Haare verblassen im dunklen Spiegelbild plötzlich komplett.", "bedroom", ["du"], []),
         ("Aber dein Kopf verträgt keine Lücken im Bild und gerät sofort in Panik.", "bedroom", ["du"], []),
         ("Also fängt das Gehirn an, die fehlenden Stellen mit eigenen Erinnerungen auszufüllen.", "bedroom", ["du", "gehirn"], []),
         ("Dein Herz schlägt rasend schnell und du bekommst am ganzen Körper extrem harte Gänsehaut.", "bedroom", ["du"], ["goosebumps"]),
         ("Wer weiß also genau, was nachts hinter dir im dunklen Flur steht.", "hallway", ["du"], []),
         ("Ein kurzes Blinzeln reicht schon aus und der Spuk ist wieder vorbei.", "bedroom", ["du"], []),
         ("Danach schläfst du in deinem Bett sofort wieder ein.", "bedroom", ["du"], [])]
    sd = stage.direct([{"text": t_, "place": p_, "time": "night", "props": list(q_), "overlay": None,
                        "actors": [{"id": w_, "action": "sleep" if w_ == "du" and k_ in (1, 4, 8) else "blink" if k_ == 7 else "idle"} for w_ in a_]} for k_, (t_, p_, a_, q_) in enumerate(M)],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(M))], "Was dein Gehirn tut, wenn du nachts im dunklen Zimmer ein Gesicht im Spiegel siehst", "grusel")
    cast_ = {"du": {"shirt": "schwarz"}, "gehirn": {"kind": "brain"}}
    hum = lambda sc_: [a for a in sc_.get("actors") or [] if not a.get("kind") and str(a.get("id")) not in stage.BRAIN_IDS]
    assert [s_.get("mirror") for s_ in sd[:4]] == ["void", None, "fade", "void"], ("verblasst, dann Lücken als schwarze Augenhöhlen", [s_.get("mirror") for s_ in sd])
    for k_ in (1, 4):
        assert not hum(sd[k_]) and len(sd[k_]["actors"]) == 1, ("das Gehirn erklärt allein", sd[k_]["actors"])
    sn_ = stage.direct([{"text": M[0][0], "place": "bathroom", "time": "night", "actors": [{"id": "du"}], "props": []},
                        {"text": M[4][0], "place": "bedroom", "time": "night", "actors": [{"id": "gehirn", "action": "think"}], "props": [], "overlay": {"type": "note", "title": "GEHIRN-TRICK", "text": "Fehlende Teile werden erfunden"}}],
                       [(0, 4), (4, 8)], "Was dein Gehirn tut, wenn du nachts im dunklen Zimmer ein Gesicht im Spiegel siehst", "grusel")
    assert sn_[1]["actors"][0].get("_ksz") and sn_[1]["actors"][0]["_ksz"] < 1.3 and sn_[1]["actors"][0]["action"] != "think", ("unter dem Notizzettel steht das Gehirn kleiner", sn_[1]["actors"])
    for k_ in (1, 4, 5, 7):
        assert places.resolve(stage.backdrop(sd[k_])) == "bathroom", ("zwischen den Spiegel-Blicken bleibt das Bild im Bad", k_, sd[k_].get("place"))
        assert not any(str(a.get("action")) == "sleep" for a in sd[k_]["actors"]), ("vor dem Spiegel schläft niemand", k_)
    assert not [q for q in sd[5].get("props") or [] if stage._pkey(q) in ("lib_herz", "heart")], ("kein Herz auf dem Tisch", sd[5].get("props"))
    assert [a.get("kind") for a in sd[6]["actors"]] == [None, "shade"] or [a.get("kind") or None for a in sd[6]["actors"]] == [None, "shade"], ("Schatten hinter der Figur im Flur", sd[6]["actors"])
    assert places.resolve(stage.backdrop(sd[6])) == "hallway" and sd[6].get("shot") == "close"
    assert sd[7].get("shot") == "close", "Blinzeln von nah"
    assert places.resolve(stage.backdrop(sd[8])) == "bedroom" and any(str(a.get("action")) == "sleep" for a in sd[8]["actors"]), ("nennt der Satz das Bett, bleibt das Schlafzimmer", sd[8].get("place"), sd[8]["actors"])
    for sc_ in sd:
        for tt_ in (0.3, 2.2):
            frame(dict(sc_), cast_, tt_)
    sn = stage.direct([{"text": "Das Gehirn löscht unwichtige Details.", "place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "sleep"}], "props": []}], [(0, 4)], "Warum wir träumen", "fakten")
    assert places.resolve(stage.backdrop(sn[0])) == "bedroom", "ohne Spiegel-Thema bleibt alles, wie es war"


def _pruef2911c():
    """Prüfung 29.11.2026 (Video 248 „Videospiel-Geld in der echten Welt“): Das Thema nennt „Videospiel“ und „Welt“, spielt aber in der Wirklichkeit –
    keine Pixel-Spielwelt, nicht jede Szene am Rechner im Wohnzimmer. Die Menge rennt in die Läden (kein Kalenderblatt), getauscht wird auf der Straße."""
    topic = "Was wäre, wenn Videospiel-Geld plötzlich in der echten Welt akzeptiert würde? Was wäre wenn VIDEOSPIEL-GELD echt wäre?"
    assert not stage.game_story([], topic), "Videospiel-Geld in der echten Welt ist kein Video über Spielwelten"
    assert stage.game_story([], "Drei geheime Orte in Videospielen"), "geheime Orte in Videospielen bleiben ein Spielwelt-Video"
    assert places.resolve("supermarkt_empty") == "supermarket_empty", "deutsch geschriebener leerer Supermarkt"
    T = [("Videospiel-Geld ist ab heute in der echten Welt gültig.", "zimmer", [{"id": "du", "action": "shocked", "hold": "phone"}], ["phone"], "", ""),
         ("Du kaufst dir sofort ein neues Auto und den besten Gaming-PC.", "garage", [{"id": "du", "action": "dance"}], ["car", "computer"], "", ""),
         ("Doch schon nach drei Tagen rennen alle Menschen gleichzeitig in die Läden.", "supermarkt", [], ["cart"], "panic", "panic"),
         ("Da plötzlich jeder Milliardär ist, will niemand mehr arbeiten gehen.", "supermarkt_empty", [{"id": "du", "action": "look_around"}], ["shelf"], "", "tense"),
         ("Du sitzt mit Milliarden auf dem Konto im Dunkeln und frierst.", "zimmer", [{"id": "du", "action": "shiver", "hold": "candle"}], ["candle"], "", "sad"),
         ("Die Menschheit kehrt nach einem Monat zum reinen Tauschhandel zurück.", "street", [{"id": "du", "action": "talk"}], ["cart"], "walk", "calm"),
         ("Dein gesamtes Vermögen löst sich wieder in Luft auf.", "zimmer", [{"id": "du", "action": "talk"}], [], "", "sad")]
    sd = stage.direct([{"text": t_, "place": p_, "actors": [dict(a_) for a_ in ac_], "props": list(pr_), "shot": "", "overlay": None, "crowd": cr_, "mood": mo_,
                        "time": "night" if "Dunkeln" in t_ else "day"} for t_, p_, ac_, pr_, cr_, mo_ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], topic, "whatif")
    assert not any((sc_.get("graphic") or {}).get("type") == "game" for sc_ in sd), "keine Pixel-Spielwelt"
    rp = [places.resolve(stage.backdrop(sc_)) for sc_ in sd]
    assert rp[1] == "garage" and rp[2] == "supermarket" and rp[3] == "supermarket_empty", f"Orte des Bildplans bleiben: {rp}"
    assert sd[2].get("shot") != "graphic" and sd[2].get("crowd") == "panic", f"die Menge rennt in die Läden: {sd[2].get('shot')} {sd[2].get('crowd')}"
    assert rp[5] in places.OUTDOOR and not any(q.get("type") == "cart" for q in sd[5].get("props") or []), f"Tauschhandel auf der Straße, ohne Einkaufswagen: {rp[5]}"
    assert len(sd[5].get("actors") or []) == 2 and all(a.get("hold") for a in sd[5]["actors"]), f"zwei tauschen Dinge: {sd[5].get('actors')}"
    sb = stage.direct([{"text": "Du gehst einkaufen.", "place": "supermarkt", "actors": [{"id": "du", "action": "walk"}], "props": [], "shot": ""},
                       {"text": "Die Preise steigen auf zwei Millionen Euro.", "place": "", "actors": [], "props": [], "shot": "graphic", "graphic": {"type": "number", "value": "2 MIO.", "label": "EURO"}},
                       {"text": "Supermärkte bleiben geschlossen und ein einziges Brot kostet eine Million Euro.", "place": "supermarket_empty", "actors": [], "props": [], "shot": ""},
                       {"text": "Das war es.", "place": "zimmer", "actors": [{"id": "du", "action": "talk"}], "props": [], "shot": ""}], [(0, 4), (4, 8), (8, 12), (12, 16)], topic, "whatif")
    g_b = sb[2].get("graphic") or {}
    assert sb[2].get("shot") != "graphic" or g_b.get("type") != "number" or g_b.get("kicker") == "1 BROT KOSTET", f"über dem Preis steht das Brot: {g_b}"
    for sc_ in sd:
        for t_ in (0.4, 2.2):
            frame(sc_, {"du": {"shirt": "lila"}}, t_)


def _pruef2911b():
    """Prüfung 29.11.2026 (Video 245 „Unsterbliche Qualle“): Aufzählung dreier Tiere – der Waldfrosch steht nur in seinen eigenen Sätzen im Bild, die Qualle
    zeigt den Zustand, den der Satz beschreibt (sinkt, verwandelt sich, Polyp, Knospung), und steht neben dem Fisch, der sie frisst."""
    T = [("Drei Tier-Superkräfte, die eigentlich völlig unmöglich sind.", "lab", [{"id": "du", "action": "point"}], ""),
         ("Und die letzte hebt das Gesetz des Todes einfach auf.", "space", [], "event"),
         ("Nummer eins: Der Waldfrosch friert im Winter komplett ein und taut im Frühling wieder auf.", "snow", [], "event"),
         ("Sein Herz stoppt für Monate, aber seine Zellen schützen sich mit reinem Traubenzucker.", "snow", [], ""),
         ("Nummer zwei: Das Bärtierchen überlebt im eisigen Weltall ohne Luft und Nahrung.", "space", [], "event"),
         ("Aber das ist gar nichts gegen die kleine Qualle Turritopsis dohrnii.", "underwater", [], "event"),
         ("Du denkst, jedes Lebewesen wird alt, schwach und stirbt irgendwann.", "beach", [{"id": "du", "action": "think"}], ""),
         ("Sie zieht einfach ihre Tentakeln ein und sinkt auf den Meeresboden.", "underwater", [], "event"),
         ("Dort verwandelt sie all ihre ausgewachsenen Zellen wieder in frische Stammzellen zurück.", "underwater", [], "event"),
         ("Aus der alten Qualle entsteht so am Boden ein winziger neuer Polyp.", "underwater", [], "event"),
         ("Aus diesem Polypen wachsen kurze Zeit später Hunderte genaue Kopien von ihr heraus.", "underwater", [], "event"),
         ("Praktisch wird sie vorher meistens von Fischen gefressen.", "underwater", [], "event"),
         ("Aber solange sie niemand frisst, besiegt sie den Tod für immer.", "underwater", [], "event")]
    cast_q = {"du": {"shirt": "blau"}, "qualle": {"kind": "jelly"}}
    sd = stage.direct([{"text": t_, "place": p_, "actors": [dict(a_) for a_ in ac_], "props": [], "shot": sh_, "overlay": None} for t_, p_, ac_, sh_ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Der Unsterbliche Quallen-Trick Unsterbliche Qualle: Wie dieses Tier niemals stirbt", "tiere")
    kinds = [[str(a.get("kind") or "") for a in sc_.get("actors") or []] for sc_ in sd]
    frogs = [n_ for n_, ks_ in enumerate(kinds) if "woodfrog" in ks_]
    assert frogs == [2, 3], f"Waldfrosch nur in seinen zwei Sätzen: {frogs}"
    assert all(a.get("action") == "frozen" for n_ in (2, 3) for a in sd[n_]["actors"]), "Frosch im Eis, solange vom Einfrieren und vom stehenden Herzen die Rede ist"
    assert stage.frog_scope([{"text": t_} for t_, _, _, _ in T], "Der Waldfrosch: Zombie der Tierwelt") is None, "Thema Waldfrosch: der Frosch im ganzen Video"
    assert kinds[1] == ["jelly"] and not sd[1].get("crowd"), f"Satz über den Tod: die Qualle, keine Passanten: {kinds[1]} {sd[1].get('place')}"
    jact = [next((str(a.get("action")) for a in sc_.get("actors") or [] if a.get("kind") == "jelly"), None) for sc_ in sd]
    assert jact[7] == "sink" and jact[8] == "morph" and jact[9] == "polyp" and jact[10] == "bud", f"Zustände der Qualle: {jact}"
    assert sorted(kinds[11]) == ["fish", "jelly"], f"Fisch und Qualle im selben Bild: {kinds[11]}"
    assert jact[5] == "idle" and jact[12] == "idle", f"sonst schwebt sie: {jact}"
    for sc_ in sd:
        for t_ in (0.4, 2.2):
            frame(sc_, cast_q, t_)
    for a_ in ("", "sink", "morph", "polyp", "bud"):
        im_, _, _, fly_ = extras.creature("jelly", 0.7, 1, 0.0, "", 1.0, a_)
        assert im_.getbbox() and fly_ == (a_ == ""), f"Qualle {a_}"
    sd2 = stage.direct([{"text": "Die Feuerqualle brennt auf der Haut.", "place": "underwater", "actors": [], "props": []},
                        {"text": "Sie sinkt nachts in die Tiefe.", "place": "underwater", "actors": [{"id": "qualle", "kind": "jelly", "action": "idle"}], "props": []}],
                       [(0, 4), (4, 8)], "Feuerquallen an der Ostsee", "tiere")
    assert all(a.get("action") not in ("sink", "morph", "polyp", "bud") for sc_ in sd2 for a in sc_.get("actors") or []), "gewöhnliche Qualle: keine Verwandlung"


def _math():
    """Prüfung 24.11.2026 (Video 197 „Riemann-Vermutung“): Mathe-Schaubilder, Mathe-Tafel, Stift in der Hand, kein Namensschild einer echten Person."""
    T = [("Ein einziges Mathe-Rätsel bringt dir eine Million Dollar.", "livingroom", [{"id": "du"}], None),
         ("Im Jahr 1859 stellte der deutsche Mathematiker Bernhard Riemann eine Vermutung auf.", "classroom", [{"id": "prof"}], {"type": "tag", "text": "BERNHARD RIEMANN"}),
         ("Die Tafel füllt sich mit Zeichen.", "classroom", [], None),
         ("Es geht um die Nullstellen einer besonderen Funktion.", "classroom", [], None),
         ("Computer haben über zehn Billionen dieser Nullstellen geprüft.", "serverroom", [], {"type": "counter", "label": "GEPRÜFT", "value": 10, "unit": "BIO."}),
         ("Und wirklich jede einzelne liegt exakt auf einer Linie.", "classroom", [], None),
         ("Dahinter steckt das Geheimnis der Primzahlen.", "classroom", [{"id": "prof"}], {"type": "card", "text": "PRIMZAHLEN"}),
         ("Schnapp dir also einen Stift und versuch es selbst.", "livingroom", [{"id": "du"}], None)]
    sd = stage.direct([{"text": t_, "place": p_, "actors": [dict(a_) for a_ in ac_], "overlay": ov_, "props": []} for t_, p_, ac_, ov_ in T],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(len(T))], "Das Mathe-Rätsel um eine Million Dollar", "fakten")
    cast_m = {"du": {"shirt": "blau"}, "prof": {"shirt": "grau", "hair_color": "grau"}}
    assert "RIEMANN" not in str(sd[1].get("overlay") or "").upper(), f"Namensschild einer echten Person bleibt: {sd[1].get('overlay')}"
    assert sd[1].get("place") == "mathroom", f"Mathe-Tafel erwartet: {sd[1].get('place')}"
    assert not sd[2].get("crowd") and [a for a in sd[2].get("actors") or [] if a.get("id") == "prof" and a.get("action") != "walk"] and sd[2].get("place") == "mathroom", \
        f"Professor bleibt an der Tafel, keine Fremden: {sd[2].get('crowd')} {sd[2].get('actors')}"
    assert (sd[3].get("graphic") or {}).get("type") == "zeros" and sd[3].get("shot") == "graphic", f"Nullstellen-Schaubild: {sd[3].get('shot')} {sd[3].get('graphic')}"
    assert (sd[4].get("overlay") or {}).get("type") == "counter" and sd[4].get("shot") != "graphic", f"Zähler bleibt: {sd[4].get('overlay')}"
    assert (sd[5].get("graphic") or {}).get("type") == "zeros" and "LINIE" in str(sd[5]["graphic"].get("text")), f"Linie: {sd[5].get('graphic')}"
    assert sd[6].get("shot") != "graphic" or (sd[6].get("graphic") or {}).get("type") != "zeros", f"nicht zweimal Nullstellen: {sd[6].get('graphic')}"
    assert any(a.get("hold") == "lib_stift" for a in sd[7].get("actors") or []) and sd[7].get("shot") != "insert", f"Stift in der Hand: {sd[7].get('shot')} {sd[7].get('actors')}"
    for sc_ in sd:
        for t_ in (0.4, 2.2):
            frame(sc_, cast_m, t=t_)
    s3 = stage.direct([{"text": "Sie tauchten in den mathematischen Tabellen scheinbar völlig ohne jedes Muster auf.", "actors": [{"id": "du"}], "props": []},
                       {"text": "Supercomputer haben mehr als zehn Billionen dieser Nullstellen geprüft.", "place": "serverroom", "shot": "graphic", "actors": [],
                        "graphic": {"type": "number", "kicker": "1859", "value": "10 BIO."}},
                       {"text": "Der Forscher lehnte das Geld einfach ab.", "place": "lab", "actors": [{"id": "prof"}], "props": []},
                       {"text": "Im Jahr 1859 begann alles.", "place": "livingroom", "shot": "graphic", "actors": [], "graphic": {"type": "number", "kicker": "JAHR 1859", "value": "1859"}}],
                      [(k * 4.0, k * 4.0 + 4.0) for k in range(4)], "Das Mathe-Rätsel um eine Million Dollar", "fakten")
    assert places.resolve(stage.backdrop(s3[0])) != "underwater", f"„tauchten … auf“ ist kein Tauchgang: {s3[0].get('place')}"
    assert not (s3[1].get("graphic") or {}).get("kicker"), f"Jahreszahl über fremder Zahl: {s3[1].get('graphic')}"
    assert s3[2].get("place") == "mathroom", f"Mathematiker nicht im Chemielabor: {s3[2].get('place')}"
    assert "1859" in str((s3[3].get("graphic") or {}).get("kicker") or "1859"), f"gesprochene Jahreszahl bleibt: {s3[3].get('graphic')}"
    s2 = stage.direct([{"text": "Die Schüler lernen heute Erdkunde.", "place": "classroom", "actors": [{"id": "du"}], "props": []}], [(0, 4)], "Schule früher", "fakten")
    assert s2[0].get("place") == "classroom", f"Tafel ohne Mathe bleibt: {s2[0].get('place')}"
    for night in (False, True):
        places.background("mathroom", night)
    g = graphics.clean({"type": "calendar", "value": "165", "label": "JAHREN UNGELÖST"})
    assert graphics.clean({"type": "number", "value": "10 BII."})["value"] == "10 BIO.", "BII."
    for t_ in (0.0, 0.3, 0.9, 2.0, 3.5):
        graphics.frame(g, t_, 4.0)
        for g_ in ({"type": "primes"}, {"type": "primes", "sub": "100"}, {"type": "zeros"}, {"type": "zeros", "sub": "doubt", "text": "Gibt es eine Ausnahme?"}):
            graphics.frame(graphics.clean(g_), t_, 4.0)


def main():
    try:                                                       # gelernte Gegenstände mitprüfen
        import json
        from pathlib import Path
        from . import library
        f = Path(__file__).resolve().parents[2] / "docs" / "data" / "shapes.json"
        if f.exists():
            print("Bibliothek:", library.load_all(json.loads(f.read_text(encoding="utf-8"))), "Gegenstände")
    except Exception as e:  # noqa: BLE001
        errors.append(f"Bibliothek laden: {e}")
    check("Mathe-Schaubilder", _math)
    check("Waldfrosch: gefroren, auftauend, lebendig", _frostfrog)
    check("Honigdachs: Dachs, Kobra und Löwe statt Schimpanse, Spinne und Hausdach", _badger)
    check("Berufe: Pilot in Uniform im Cockpit, Fahrlehrer im Fahrschulwagen", _jobs)
    check("Aufbau-Simulation: Pixel-Dorf, Handy-Mitteilung, Kaffeemaschine, Stecker, Balkon", _sim)
    check("Prüfung 29.11. (2): Aufzählung mit Waldfrosch, unsterbliche Qualle", _pruef2911b)
    check("Prüfung 29.11. (3): Videospiel-Geld in der echten Welt", _pruef2911c)
    check("Ausbau 30.11.: Säbelzahnkatze (Raubtier), Fratze, Brot", _ausbau3011)
    check("Ausbau 2.12.: Mammut mit Regie, Pyramide, Stoßzahn, Knochen, Tastatur, Bremspedal, Sicherungskasten", _ausbau0212)
    check("Prüfung 30.11.: Spiegel-Video bleibt im Bad, Schatten im Flur", _pruef3011)
    check("Anglerfisch: Angel, Beute, Maul, Magen, Männchen", _angler)
    check("Spiegel-Video: Blick in den Spiegel", _mirror)
    all_places = sorted(set(places.PLACES) | set(places.OUTDOOR_SPECS))
    for pl in all_places:
        for night, dark in ((False, False), (True, False), (True, True)):
            check(f"Ort {pl} nacht={night} dunkel={dark}", lambda: places.background(pl, night, dark))
        check(f"Szene an Ort {pl}", lambda: frame({"place": pl, "actors": [{"id": "du", "action": "talk", "speaks": True}], "crowd": "walk"}))
        check(f"Leere Szene an Ort {pl}", lambda: frame({"place": pl, "actors": [], "crowd": "panic", "mood": "panic", "no_traffic": True}))
    for el in sorted(set(places.BACK) | set(places.MID) | set(places.FRONT_EL)):
        for sky in ("", "night", "sunset", "storm", "red", "haze"):
            check(f"Baustein {el} Himmel {sky}", lambda: frame({"backdrop": {"sky": sky, "elements": [el]}, "actors": []}))
    for g in places.GROUNDS:
        check(f"Boden {g}", lambda: frame({"backdrop": {"ground": g, "elements": ["hills"]}, "crowd": "walk", "actors": []}))
    for name in sorted(set(extras.PROPS) | set(extras.PROP_ALIASES)):
        for pl in ("street", "kitchen", "park"):
            for t in (0.05, 1.0, 4.0):
                check(f"Requisite {name} in {pl} t={t}", lambda: frame({"place": pl, "props": [name], "actors": [{"id": "du"}]}, t=t))
        check(f"Requisite {name} als Ereignis", lambda: frame({"place": "desert", "props": [name, "meteor"], "actors": [], "shot": "event"}))
        check(f"Requisite {name} als Einschub", lambda: frame({"place": "kitchen", "props": [name], "actors": [], "shot": "insert"}))
    for kind in extras.CREATURES:
        for mood in ("", "shocked", "sad"):
            check(f"Wesen {kind} {mood}", lambda: frame({"place": "park", "actors": [{"id": "x", "kind": kind, "emotion": mood, "speaks": True}]}))
    actions = ("idle", "talk", "walk", "run", "wave", "point", "shocked", "sad", "jump", "think", "sit", "sleep", "dance", "look_around", "fall", "unbekannt", "")
    emotions = ("", "happy", "sad", "angry", "scared", "worried", "shocked", "tired", "unbekannt")
    for a in actions:
        for e in emotions:
            for t in (0.0, 0.7, 2.9):
                check(f"Aktion {a} Gefühl {e} t={t}", lambda: frame({"place": "livingroom", "actors": [{"id": "du", "action": a, "emotion": e, "speaks": True}]}, t=t))
        check(f"Aktion {a} mit Weg", lambda: frame({"place": "street", "actors": [{"id": "du", "action": a, "pos": "offleft", "to": "right"}, {"id": "tom", "action": a}]}))
        check(f"Aktion {a} im Bett", lambda: frame({"place": "bedroom", "time": "night", "actors": [{"id": "du", "action": a}]}))
    for em in ("!", "?", "heart", "idea", "sweat", "anger", "music", "unbekannt", " "):
        check(f"Symbol {em}", lambda: frame({"place": "park", "actors": [{"id": "du", "emote": em}], "shot": "close"}))
    for held in sorted(set(extras.HELD)) + ["unbekannt"]:
        for a in ("talk", "walk", "run", "sleep"):
            check(f"In der Hand {held} bei {a}", lambda: frame({"place": "basement", "time": "night", "actors": [{"id": "du", "action": a, "hold": held}]}))
        check(f"In der Hand {held} als Requisite", lambda: frame({"place": "park", "props": [held], "actors": [{"id": "du"}]}))
    for c in sorted(set(stage.CROWD_KINDS)) + ["unbekannt"]:
        for pl in ("street", "park", "supermarket", "snow", {"elements": ["ruins"]}):
            for nt in (False, True):
                check(f"Menge {c} in {pl}", lambda: frame({"place": pl if isinstance(pl, str) else None, "backdrop": None if isinstance(pl, str) else pl,
                                                           "crowd": c, "actors": [{"id": "du"}], "no_traffic": nt}))
    for w in ("rain", "storm", "snow", "cold", "wind", "ash", "quake", "heat", "dark", "steam", "unbekannt"):
        for pl in ("street", "forest", "office"):
            check(f"Wetter {w} in {pl}", lambda: frame({"place": pl, "weather": w, "time": "night" if w == "dark" else "day", "actors": [{"id": "du"}]}))
    for m in ("panic", "tense", "scary", "sad", "happy", "love", "calm", "unbekannt"):
        check(f"Stimmung {m}", lambda: frame({"place": "street", "mood": m, "crowd": "walk", "actors": []}))
        check(f"Einschub Stimmung {m}", lambda: frame({"place": "kitchen", "mood": m, "props": ["candle", "cans"], "shot": "insert", "actors": []}))
    for hat in ("", "cap", "helmet", "beanie", "bow", "crown", "unbekannt"):
        for hair in ("", "long", "bun"):
            check(f"Aussehen {hat}/{hair}", lambda: frame({"place": "park", "actors": [{"id": "z"}]},
                                                          {"z": {"shirt": "lila", "hat": hat, "hair": hair, "glasses": True, "skin": "dunkel", "size": 1.2}}))
    ovs = [{"type": "card", "text": "VIERMAL HELLER"}, {"type": "note", "title": "REGEL #1", "text": "Tür bleibt zu, egal wer klopft"},
           {"type": "phone", "title": "3:12", "items": ["Mama: Wo bist du??", "Warnung: Bleib drinnen"]},
           {"type": "checklist", "title": "LISTE", "items": [["Wasser", True], ["Essen", False], "Licht"]},
           {"type": "bar", "label": "WASSER", "value": 24}, {"type": "choice", "a": "Bleiben", "b": "Gehen"},
           {"type": "counter", "label": "ZUCKER IM SEE", "value": 4.4, "unit": "MRD. TONNEN", "sub": "= 23 Jahre"},
           {"type": "counter", "label": "JAHRE", "value": "48", "unit": ""}, {"type": "counter", "value": "abc"},
           {"type": "counter", "label": "x" * 80, "value": 1234567.5, "unit": "y" * 40}, {"type": "bar", "label": None, "value": "x"},
           {"type": "tag", "text": "AUGUST 1914"}, {"type": "tag", "text": "x" * 60}, {"type": "tag"},
           {"type": "quote", "title": "FORSCHER WARNEN", "text": "…dass es noch schlimmer wird."}, {"type": "quote", "text": "x" * 300}, {"type": "quote"},
           {"type": "thermo", "value": 22}, {"type": "thermo", "value": -80}, {"type": "thermo", "value": "x"}, {"type": "thermo", "value": 999},
           {"type": "stamp", "text": "VERBOTEN"}, {"type": "stamp", "text": "GRATIS", "color": "green"}, {"type": "stamp", "text": "x" * 50, "color": 3},
           {"type": "unbekannt"}, {"type": "card"}, {"type": "phone", "items": []}, {}]
    for ov in ovs:
        check(f"Einblendung {ov}", lambda: overlays.frames_for(ov))
    gs = [{"type": "number", "kicker": "Schweden · Nov. 2024", "value": "5 MIO.", "label": "Haushalte", "sub": "x" * 80}, {"type": "number", "value": 45000},
          {"type": "number", "value": "1,2 Mrd."}, {"type": "number", "value": "abc"}, {"type": "timer", "value": "72:00:00"}, {"type": "timer", "value": "quatsch"},
          {"type": "calendar", "value": "3", "label": "Tage", "kicker": "Vorrat für"}, {"type": "calendar", "value": "x" * 60}, {"type": "question"},
          {"type": "question", "text": "Warum eigentlich so lange?"}, {"type": "houses", "value": "45.000", "label": "Haushalte", "dark": True},
          {"type": "houses", "value": "5"}, {"type": "badge", "text": "72 Stunden", "kicker": "mind."}, {"type": "badge"}, {"type": "x"}, {}, None, "x",
          {"type": "map", "text": "72 Stunden allein", "value": "sweden,germany,quatsch"}, {"type": "map"}, {"type": "map", "value": 5},
          {"type": "city", "kicker": "Berlin", "text": "45.000 ohne Strom", "dark": True}, {"type": "city"},
          {"type": "versus", "left": "Energy", "right": "Kaffee", "kicker": "5 Runden"}, {"type": "versus", "left": "x"}, {"type": "round", "kicker": "Runde 1", "text": "Koffein"},
          {"type": "round", "text": "x" * 60}, {"type": "score", "left": "Energy", "right": "Kaffee", "value": "0:2", "kicker": "Runde 3/5"}, {"type": "score", "value": "abc"},
          {"type": "score", "value": "3-3"}, {"type": "compare", "left": "Dose", "right": "Kaffee", "value": "80 mg", "sub": "180 mg"}, {"type": "compare", "value": "0", "sub": "0"},
          {"type": "compare", "value": "viel", "sub": "3"}, {"type": "podium", "kicker": "Körperteile", "text": "Fuß", "left": "Hand", "right": "Bein"}, {"type": "podium", "text": "x"},
          {"type": "share", "value": "1 von 7", "label": "träumt davon"}, {"type": "share", "value": "12 von 12"}, {"type": "share", "value": "9 von 3"}, {"type": "share", "value": "x"},
          {"type": "news", "kicker": "Talblatt", "text": "Gondel 7 abgestürzt", "sub": "Unglück im Nebel"}, {"type": "news", "text": "Donaudampfschifffahrtsgesellschaft " * 3},
          {"type": "news"}, {"type": "pulse", "value": "1", "label": "Eine Sekunde"}, {"type": "pulse", "value": "x" * 30}, {"type": "radar"}, {"type": "radar", "kicker": "Flugsicherung", "text": "Signal verloren", "sub": "lost"}, {"type": "primes"}, {"type": "primes", "sub": "100", "label": "Wo ist das Muster?"}, {"type": "zeros", "text": "Alle auf einer Linie"}, {"type": "zeros", "sub": "doubt", "text": "x" * 60}, {"type": "radio", "kicker": "Funk · Kanal 4", "text": "Bergwacht"},
          {"type": "radio", "text": "x", "sub": "y" * 80}, {"type": "distance", "value": "100 m", "left": "Ihr", "right": "Ziel"}, {"type": "distance", "value": "weit"},
          {"type": "days", "text": "30 Tage überleben", "value": "1", "sub": "30", "label": "Noch 2 Min"}, {"type": "days", "value": "99", "sub": "999"}, {"type": "days", "value": "x"},
          {"type": "days", "value": "7", "sub": "7"}, {"type": "phone", "mode": "alert", "kicker": "Live", "text": "Fang ihn", "value": "10.000.000 €", "label": "Ich hab ihn gesehen"},
          {"type": "phone", "mode": "lock", "value": "07:49", "kicker": "Unbekannt", "text": "Wir wissen, wo du bist und kommen jetzt."}, {"type": "phone", "mode": "quatsch", "text": "x"},
          {"type": "chart", "kicker": "Aktienkurs", "value": "3 BIO.", "label": "Dollar"}, {"type": "chart", "dark": True}, {"type": "chart", "value": "x" * 60},
          {"type": "phone", "mode": "chat", "kicker": "Oma", "text": "Junge, stimmt das mit den 10 Millionen?", "sub": "Oma, bitte nicht.", "label": "Doch."}, {"type": "phone"}]
    for g in gs:
        for m in ("", "panic", "scary", "x"):
            for t in (0.0, 0.2, 1.0, 3.5):
                check(f"Grafik {g} {m} t={t}", lambda: frame({"shot": "graphic", "graphic": g, "mood": m, "place": "park"}, t=t))
    from .. import hyper                                        # HyperFrames-Seiten (HTML/GSAP) für jede Grafik bauen – ohne Chrome
    for g in gs:
        cg = graphics.clean(g)
        if cg and cg["type"] in hyper.TYPES:
            for m in ("", "panic", "x"):
                check(f"HyperFrames-Seite {g} {m}", lambda: hyper.page(cg, 3.0, m) or True)
    for txt in texts_gfx:
        check(f"Grafik aus Text: {txt}", lambda: graphics.clean(stage.auto_graphic(txt, "TAG 1")))
    for fl in ("float", "drop", "unbekannt"):                   # Schwerelosigkeit: Figuren, Tiere und Dinge schweben und krachen herunter
        for pl in ("livingroom", "street", "park", "kitchen"):
            for t in (0.0, 0.4, 0.9, 1.6, 2.9):
                check(f"Schweben {fl} in {pl} t={t}", lambda: frame({"place": pl, "float": fl, "aloft": t > 1, "props": ["car", "lib_kaffeetasse", "bus"], "low": t > 1.5,
                                                                     "actors": [{"id": "du", "action": "float", "hold": "phone"}, {"id": "rex"}], "overlay": {"type": "card", "text": "X"}}, t=t))
    for txt in ("Alles schwebt plötzlich durch die Luft.", "Auch du hebst ab.", "Dann kracht alles auf den Boden.", "Die Schwerkraft ist wieder da und alles kracht herunter."):
        for pl in ("livingroom", "street", "forest", "worldmap"):
            def _flo(txt=txt, pl=pl):
                scs = stage.direct([{"text": txt, "place": pl, "actors": [{"id": "du"}], "crowd": "walk", "props": ["bus", "car", "wave"], "overlay": {"type": "note", "text": "x"}},
                                    {"text": txt, "place": pl, "props": ["bus", "truck"]}, {"text": "Es geht weiter.", "place": pl, "weather": "wind"},
                                    {"text": "Schluss.", "place": pl}], [(0, 3), (3, 6), (6, 9), (9, 12)], "Was wäre ohne Schwerkraft?")
                for sc_ in scs:
                    frame(sc_, t=1.2)
            check(f"Regie Schweben: {txt} in {pl}", _flo)
    def _firm():                                                 # Firmengeschichte: Gründer-Gruppe, Firmensitz, Rechenzentrum, Kurve – kein Schreibtisch im All
        scs = stage.direct([{"text": "Stell dir vor, du zockst den ganzen Tag.", "place": "bedroom", "actors": [{"id": "du", "action": "sit"}]},
                            {"text": "Drei Gründer bauten Grafikchips in einer Garage.", "place": "office", "actors": [{"id": "du", "action": "point", "pos": "center"}]},
                            {"text": "Heute ist die Bude der wertvollste Konzern der Welt.", "place": "street", "props": ["house"], "shot": "event", "crowd": "walk"},
                            {"text": "Jeder brauchte plötzlich diese Rechenleistung.", "place": "powerplant", "props": ["computer"], "shot": "event", "crowd": "worried"},
                            {"text": "Dann explodierte der Aktienkurs völlig.", "place": "office", "props": ["money"], "actors": [{"id": "du", "action": "shocked"}],
                             "overlay": {"type": "counter", "label": "MARKTWERT", "value": 3.0, "unit": "BILLIONEN DOLLAR"}},
                            {"text": "Das ist das Fundament des gesamten Internets.", "place": "space", "time": "night", "props": ["satellite", "computer"], "shot": "event"},
                            {"text": "Folg für mehr.", "place": "office", "actors": [{"id": "du"}]}],
                           [(k * 4.0, k * 4.0 + 4.0) for k in range(7)], "Wie eine Gaming-Bude zum Tech-Giganten wurde", "fakten")
        assert len([a for a in scs[1]["actors"] if not a.get("kind")]) == 3, "Drei Gründer: es stehen nicht drei Figuren im Bild"
        assert stage.places.resolve(stage.backdrop(scs[2])) == "headquarters", f"Konzern: Ort ist {scs[2].get('place')}"
        assert stage.places.resolve(stage.backdrop(scs[3])) == "serverroom" and not scs[3].get("crowd"), f"Rechenleistung: Ort ist {scs[3].get('place')}"
        assert scs[4].get("shot") == "graphic" and scs[4]["graphic"]["type"] == "chart" and "value" not in scs[4]["graphic"], "Aktienkurs: keine Kurve"
        assert stage.places.resolve(stage.backdrop(scs[5])) != "space", "Internet-Satz spielt im Weltall"
        assert scs[3].get("actors") and scs[5].get("actors"), "Rechenzentrum ohne Menschen: leeres Bild"
        for sc_ in scs:
            for t in (0.3, 2.0):
                frame(sc_, {"leo": {"shirt": "grün", "hair": "long"}}, t=t)
    check("Regie Firmengeschichte", _firm)
    def _sit():                                                  # Sitzen: Unterschenkel zeigen nach unten, die Füße stehen unter den Knien – nicht über dem Kopf
        for t in (0.0, 1.0, 2.5):
            p, _ = rig.pose_at("sit", t, 3.0)
            for leg, knee in ((p.leg_l, p.knee_l), (p.leg_r, p.knee_r)):
                assert abs(leg - knee) < 30, f"Sitzhaltung verdreht: Bein {leg}, Knie {knee}"
    check("Sitzhaltung", _sit)
    def _cam():                                                  # Halbnahe: Kamera mit Zoom auf die Gruppe, Lichtkegel bei Anspannung
        fr = frame({"place": "livingroom", "mood": "tense", "actors": [{"id": "du", "pos": "left"}, {"id": "tom", "pos": "right"}], "props": ["tv"]})
        for t in (0.0, 0.1, 1.5, 2.9):
            for cam in ({"tight": True, "zt": 1.42, "fx": 900, "punch": 1.0}, {"tight": True, "zt": 1.0, "fx": 0}, {"flat": True}, {}):
                im = stage._camera(fr, t, 3.0, cam)
                assert im.size == (1080, 1920)
    check("Kamera Halbnahe", _cam)
    def _unspoken():                                             # erfundene Zahlen in Grafik/Einblendung fliegen raus, gesprochene bleiben; liegende Figur ohne Großaufnahme
        scs = [{"text": "Dazu kommt der berühmte digitale Kartenregen.", "place": "office", "shot": "graphic",
                "graphic": {"type": "number", "value": "1.000.000", "label": "DIGITALE KARTEN"}},
               {"text": "Aber im echten Leben stürzt fast jeder dabei.", "place": "livingroom", "mood": "tense", "overlay": {"type": "card", "text": "NULL PROZENT"},   # „stürzt“: seit Video 192 liegt nur am Boden, wer laut Satz fällt
                "actors": [{"id": "du", "action": "fall", "emotion": "scared", "speaks": True}]},
               {"text": "Du bist zweiundsiebzig Stunden auf dich allein gestellt.", "place": "livingroom", "shot": "graphic",
                "graphic": {"type": "badge", "kicker": "MIND.", "text": "72 STUNDEN"}},
               {"text": "Am Ende lernst du das im Lehrbuch.", "place": "classroom", "actors": [{"id": "du", "speaks": True}]}]
        stage.direct(scs, [(i * 3.5, i * 3.5 + 3.5) for i in range(4)], "Test", "fakten", "")
        assert not scs[0].get("graphic") and scs[0].get("shot") != "graphic", "ungesprochene Zahl blieb als Grafik stehen"
        assert not scs[1].get("overlay"), "ungesprochene Zahl blieb als Einblendung stehen"
        assert (scs[2].get("graphic") or {}).get("type") == "badge", "gesprochene Zahl wurde entfernt"
        _pl, _n, _s, acts, props, _w = stage._prepare(scs[1], {"du": {}})
        assert stage._cut_plan(scs[1], "", None, False, False, "livingroom", acts, props, 3.6, {"punch": 1.5}, 0)[1] != "close", "Großaufnahme schneidet die liegende Figur an"
        fs = [{"text": "Jetzt kriecht der Held durch einen Schacht.", "place": "attic", "actors": [{"id": "du", "action": "float", "speaks": True}]},
              {"text": "Die Gauner rollen schwere Stahltresore weg.", "place": "livingroom", "props": ["box"], "actors": [{"id": "du", "speaks": True}]}]
        stage.direct(fs, [(0, 3.5), (3.5, 7.0)], "Filme", "fakten", "")
        assert not fs[0].get("float") and fs[0]["actors"][0]["action"] != "float", "Figur schwebt, obwohl der Satz nicht davon spricht"
        if any(k == "lib_tresor" for _p, k in stage._lib_props()):
            assert [q["type"] for q in fs[1]["props"]] == ["lib_tresor"], f"Tresor im Satz, aber im Bild: {fs[1]['props']}"
        ls = [{"text": "Im Film leuchten die Laser rot und wabern wild durch die Luft.", "place": "hallway", "actors": [{"id": "du", "action": "float", "speaks": True}]}]
        stage.direct(ls, [(0, 3.5)], "Filme", "fakten", "")
        assert not ls[0].get("float"), "Laser in der Luft lässt die Figur schweben"
        from .. import writer
        assert writer.fix_label_typos("TAGEELANG", "Das dauert oft tagelang.") == "TAGELANG"
        assert writer.polish({"scenes": [{"text": "Das ist reine reine Fantasie."}]})["scenes"][0]["text"] == "Das ist reine Fantasie."
        assert writer.fix_eszett("Ausser der Masse auf der Strasse") == "Außer der Masse auf der Straße"
        assert writer.named_person("Warum König Charles ausgerechnet den berühmten Spudbros-Pommes-Kiosk besucht hat"), "Trend über eine echte Person"
        assert writer.named_person("Warum der britische Monarch Charles Pommes isst", [], "King Charles visits the Spudbros kiosk"), "Name aus dem Trend im Thema"
        assert writer.named_person("Wie Taylor Swift Stadien füllt", ["Taylor Swift"]), "gemeldeter Name im Thema"
        assert not writer.named_person("Warum der König der Tiere brüllt") and not writer.named_person("Warum der König Angst hat")
        assert not writer.named_person("Warum ein Pommes-Kiosk Millionen Zuschauer hat", ["Spudbros"], "King Charles visits the Spudbros kiosk")
        js = writer.polish({"scenes": [{"text": "x", "graphic": {"type": "badge", "kicker": "GEHIRN-EFFECT", "text": "KONTROLLE"}}]})
        assert js["scenes"][0]["graphic"]["kicker"] == "GEHIRN-EFFEKT"
    check("Erfundene Zahlen, liegende Figur, ß", _unspoken)
    for pl in ("street", "park", "village", "livingroom"):           # Nachtlicht, Großaufnahme bei Nacht, Tier in Großaufnahme
        for kind in ("", "dog", "ghost"):
            check(f"Nacht {pl} {kind}", lambda: frame({"place": pl, "time": "night", "actors": [{"id": "x", "kind": kind, "speaks": True}], "crowd": "walk"}))
            check(f"Großaufnahme Nacht {pl} {kind}", lambda: frame({"place": pl, "time": "night", "shot": "close", "mood": "scary",
                                                                     "actors": [{"id": "x", "kind": kind, "emotion": "scared", "emote": "!", "say": "HILFE"}]}))
    def _tags():
        scs = stage.direct([{"text": "Am 24. Dezember 1914 passiert es.", "place": "street"}, {"text": "Im August 1914 auch.", "place": "street"},
                            {"text": "1500 Menschen.", "place": "park"}, {"text": "Das war 2024.", "place": "park"}], [(i * 3, i * 3 + 3) for i in range(4)], "Test")
        assert scs[0]["overlay"] == {"type": "tag", "text": "24. DEZEMBER 1914"}, scs[0].get("overlay")
        assert (scs[1].get("overlay") or {}).get("type") != "tag", "zwei Schilder hintereinander"
    check("Beschriftungs-Schilder", _tags)
    def _places_said():                                          # der Satz bestimmt den Ort; Teilwörter lösen keinen falschen Ort aus
        assert stage._said_place("Sie graben Wohnhöhlen in deinen Garten.") == "park"
        assert stage._hint("Sie graben Wohnhöhlen in deinen Garten.") != "cave"
        assert stage._said_place("Du gehst in den dunklen Keller.") == "basement"
        assert stage._said_place("Das ist gerade im Gang.") is None
        assert stage._said_place("Schließlich wollen wir im Kino kein Lehrbuch sehen.") == "cinema"
        scs = stage.direct([{"text": "Nach einer Woche graben sie Wohnhöhlen in deinen Garten.", "place": "cave", "actors": [{"id": "du"}]},
                            {"text": "Jeder Coup fühlt sich an wie ein Sieg.", "place": "livingroom", "actors": [{"id": "du"}]},
                            {"text": "Im Jahr 1993 saßen drei Gründer zusammen.", "place": "lab", "who": [], "shot": "graphic"},
                            {"text": "Schluss.", "place": "livingroom"}], [(i * 3, i * 3 + 3) for i in range(4)], "Hollywood Heist Filme")
        assert stage.places.resolve(stage.backdrop(scs[0])) == "park", scs[0].get("place")
        assert scs[1].get("place") == "cinema", scs[1].get("place")
        assert len([a for a in scs[2].get("actors") or [] if not a.get("kind")]) == 3, "drei Gründer"
    check("Ort aus dem Satz", _places_said)
    def _one_animal():                                           # Video über ein einziges Meerestier: „Krebs“ meint dieses Tier, Menschen-Sätze spielen an Land
        T = [("Drei Fakten über den Fangschreckenkrebs.", "underwater", [{"id": "krebs"}], "", ""),
             ("Und der letzte Fakt zerbricht sogar Glas.", "underwater", [{"id": "krebs", "action": "point"}], "", ""),
             ("Das ist fünfzigmal schneller als ein menschlicher Wimpernschlag.", "underwater", [{"id": "du", "action": "shocked"}], "", ""),
             ("Dafür nutzt er eine Art Sprungfeder.", "underwater", [{"id": "krebs"}], "", ""),
             ("Er lässt das Wasser wortwörtlich kochen.", "underwater", [{"id": "krebs"}], "steam", ""),
             ("Durch den Unterdruck entstehen kleine Dampfblasen.", "underwater", [], "", "insert"),
             ("Wenn diese Blasen kollabieren, entstehen mehrere tausend Grad.", "underwater", [], "", ""),
             ("Forscher halten ihn deshalb in dickwandigen Plastikbecken.", "lab", [{"id": "du", "action": "look_around"}], "", ""),
             ("Dieser Krebs sieht ultraviolettes Licht.", "underwater", [{"id": "krebs"}], "", "close")]
        scs = stage.direct([{"text": t_, "place": pl_, "actors": a_, "weather": w_, "shot": sh_} for t_, pl_, a_, w_, sh_ in T],
                           [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T))], "Der Fangschreckenkrebs: Das Tier mit dem stärksten Schlag")
        kinds = [[a.get("kind") or "" for a in sc.get("actors") or []] for sc in scs]
        keys = [[q.get("type") for q in sc.get("props") or []] for sc in scs]
        for n_ in (0, 1, 3, 4, 5, 6, 8):
            assert kinds[n_] == ["mantis"], f"Ein-Tier-Video Szene {n_}: {kinds[n_]} statt Fangschreckenkrebs"
        assert kinds[2] == [""] and places.resolve(stage.backdrop(scs[2])) == "livingroom" and scs[2].get("shot") == "close", f"Wimpernschlag ohne Mensch: {kinds[2]}"
        assert keys[3] == ["lib_sprungfeder"] or "lib_sprungfeder" not in extras.PROPS, f"Sprungfeder fehlt: {keys[3]}"
        assert not scs[4].get("weather"), "Küchendampf unter Wasser"
        assert keys[5] == ["cavitation"] and keys[6] == ["cavitation"], f"Dampfblase fehlt: {keys[5]} {keys[6]}"
        assert scs[5]["actors"][0].get("facing") != scs[6]["actors"][0].get("facing"), "zweimal dasselbe Blasen-Bild"
        assert not scs[6].get("overlay"), f"Zähler aus „mehrere tausend“: {scs[6].get('overlay')}"
        assert keys[7] == ["tank"] and kinds[7] == [""], f"Forschungsbecken fehlt: {keys[7]} {kinds[7]}"
        for sc in scs:
            frame(sc, {"du": {"shirt": "blau"}})
            frame(sc, {"du": {"shirt": "blau"}}, 2.7)
        js = {"scenes": [{"text": "Drei Fakten über den Fangschreckenkrebs, die unmöglich klingen."}] + [{"text": f"Satz Nummer {n_} erzählt etwas Neues."} for n_ in range(8)]
                        + [{"text": "Und hier kommen drei Fakten über den Fangschreckenkrebs, die unmöglich klingen."}]}
        from .. import writer
        writer.polish(js)
        assert len(js["scenes"]) == 9, "Schlusssatz wiederholt den ersten (mit Vorspann)"
        js["scenes"].append({"text": "Und genau deshalb –"})
        writer.polish(js)
        assert len(js["scenes"]) == 9, "abgebrochener Schlusssatz bleibt stehen"
        assert scs[2]["actors"][0].get("action") not in ("walk", "run") and not scs[2]["actors"][0].get("to"), "Großaufnahme läuft durchs Zimmer"
        assert stage.poster_hero("Der Schlag des Fangschreckenkrebses", scs, None, ["mantis"]) == "mantis", "Titelbild ohne das Tier des Themas"
        sh = stage.direct([{"text": "Drei Fakten über den Fangschreckenkrebs.", "place": "underwater", "actors": [{"id": "krebs"}]},
                           {"text": "Das ist etwa fünfzigmal schneller als ein Wimpernschlag.", "place": "underwater", "actors": [{"id": "du"}]},
                           {"text": "Menschen haben drei Arten von Farbrezeptoren im Auge.", "place": "underwater", "actors": []},
                           {"text": "Der Fangschreckenkrebs besitzt dagegen bis zu sechzehn.", "place": "underwater", "actors": [{"id": "krebs"}]}],
                          [(n_ * 3, n_ * 3 + 3) for n_ in range(4)], "Der Fangschreckenkrebs und sein Schlag")
        for n_ in (1, 2):
            assert [a.get("kind") or "" for a in sh[n_].get("actors") or []] == [""] and places.resolve(stage.backdrop(sh[n_])) != "underwater", f"Menschen-Satz {n_} zeigt das Tier"
            frame(sh[n_], {"du": {"shirt": "blau"}})
        assert [a.get("kind") for a in sh[3].get("actors") or []] == ["mantis"], "Tier-Satz nach Menschen-Satz"
        sp = stage.direct([{"text": "Drei Fakten über den Fangschreckenkrebs.", "place": "underwater", "actors": [{"id": "krebs"}]},
                           {"text": "Eine Art Sprungfeder im Arm liefert die Kraft.", "place": "underwater", "actors": [{"id": "krebs"}],
                            "overlay": {"type": "note", "title": "MECHANISMUS", "text": "Sprungfeder"}}], [(0, 3), (3, 6)], "Der Fangschreckenkrebs")
        assert not sp[1].get("overlay") or "lib_sprungfeder" not in extras.PROPS, "Notizzettel schiebt den Krebs von der Feder weg"

    check("Ein-Tier-Video (Fangschreckenkrebs)", _one_animal)

    def _music():                                                # Musik-Video: Kopfhörer auf dem Kopf, Gänsehaut-Schaubild, Lautsprecher beim Bassdrop; Hafen
        cast_m = {"du": {"shirt": "lila", "hair": "ponytail"}, "gehirn": {"kind": "brain"}}
        T = [("Dein Gehirn löst deine Musik-Gänsehaut in nur einer halben Sekunde aus.", "livingroom", [{"id": "du", "action": "dance", "hold": "phone"}]),
             ("Schon eine halbe Sekunde vor dem Bassdrop passiert etwas völlig Verrücktes im Kopf.", "livingroom", [{"id": "du", "action": "shocked"}]),
             ("Winzige Muskeln an deinen Haarwurzeln spannen sich schlagartig an.", "livingroom", [{"id": "du", "action": "look_around"}]),
             ("Doch direkt danach erkennt dein Denkorgan, dass gar keine reale Gefahr droht.", "lab", [{"id": "gehirn", "action": "talk"}]),
             ("Ein echter Lieblingssong aktiviert dein Gehirn genau wie gutes Essen oder Achterbahnfahren.", "livingroom", [{"id": "du", "action": "dance"}])]
        sm = stage.direct([{"text": t_, "place": pl_, "actors": a_} for t_, pl_, a_ in T], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))],
                          "Warum du Gänsehaut bekommst, wenn dein Lieblingssong droppt", "wissen", "")
        km = [[extras.PROP_ALIASES.get(str(q.get("type")).lower(), str(q.get("type")).lower()) for q in sc_.get("props") or [] if isinstance(q, dict)] for sc_ in sm]
        for n_ in (0, 1, 2, 4):
            assert any(a.get("wear") == "headphones" for a in sm[n_].get("actors") or []), f"Musik-Video: Figur ohne Kopfhörer in Szene {n_}"
        assert not any(a.get("wear") for a in sm[3].get("actors") or []), "Gehirn-Figur trägt Kopfhörer"
        assert "lib_bassbox" in km[1], f"Bassdrop ohne Lautsprecher: {km[1]}"
        assert "goosebumps" in km[2] and "lib_muskel" not in km[2], f"Haarwurzeln: {km[2]}"
        assert "lib_achterbahn" not in km[4], "Achterbahn steht im Wohnzimmer"
        for sc_ in sm:
            assert frame(sc_, cast_m) is not None
        plain = stage.direct([{"text": "Ich wollte nur kurz Strom sparen.", "place": "livingroom", "actors": [{"id": "du"}]},
                              {"text": "Dann setzte ich meine Kopfhörer auf.", "place": "livingroom", "actors": [{"id": "du"}]}], [(0, 4), (4, 8)], "Ich spare Strom", "comedy", "")
        assert not any(a.get("wear") for a in plain[0]["actors"]) and plain[1]["actors"][0].get("wear") == "headphones", "Kopfhörer nur im Satz, der sie nennt"
        for t_ in (0.2, 0.7, 1.5):
            for sh_ in ("", "insert"):
                frame({"place": "lab", "actors": [], "props": [{"type": "goosebumps"}], "shot": sh_}, cast_m, t=t_)
        for hat_ in ("headphones",):
            for hair_ in ("", "long", "curly", "bun"):
                frame({"place": "livingroom", "shot": "close", "actors": [{"id": "du", "action": "talk"}]}, {"du": {"hat": hat_, "hair": hair_}})
        assert stage._hint("Im Hamburger Hafen stapeln sich die Container.") == "harbor" and stage._hint("Dafür haftet niemand.") != "harbor", "Hafen-Hinweis"
        from .. import main as _mn
        assert places.resolve("Hafen") == "harbor" and all(_mn.known_thing(w_) for w_ in ("hafen", "kopfhörer", "bassbox", "muskel", "achterbahn")), "Hafen/Musik-Dinge unbekannt"
        hi = stage.direct([{"text": "Die Ostsee ist komplett zugefroren.", "place": "beach", "actors": [{"id": "du"}]},
                           {"text": "In den Häfen stecken die Frachter fest.", "place": "beach", "actors": [], "props": ["ship"]}],
                          [(0, 4), (4, 8)], "Was wäre, wenn die Ostsee zufriert?", "whatif", "")
        assert places.resolve(stage.backdrop(hi[1])) == "custom" and "harbor" in (hi[1].get("backdrop") or {}).get("elements", []) and \
            not any(str(q.get("type")) in ("ship", "ship_ice") for q in hi[1].get("props") or []), f"zugefrorener Hafen: {hi[1].get('backdrop')} {hi[1].get('props')}"
        assert frame(hi[1], cast_m) is not None

    def _household():                                            # Alltags-Geschichte: Kühlschrank als Figur, Haustier aus dem Satz, Brief in der Hand
        cast_h = {"du": {"shirt": "grau", "gender": "m"}, "kuehlschrank": {"kind": "robot"}}
        T = [("Mein Kühlschrank fand das gar nicht komisch.", "kitchen", [{"id": "kuehlschrank", "say": "NEIN."}], ["fridge"], "insert"),
             ("Sogar die Nachbarskatze ist rückwärts gerannt.", "hallway", [{"id": "du", "action": "point"}], [], ""),
             ("Er hat mir eine Abmahnung geschickt.", "hallway", [{"id": "du", "action": "shocked", "hold": "radio"}], [], ""),
             ("Ich musste mich bei ihm entschuldigen.", "kitchen", [{"id": "du", "action": "sad"}, {"id": "kuehlschrank"}], ["fridge"], ""),
             ("Meine Zähne waren danach komplett grün.", "livingroom", [{"id": "du", "action": "shocked"}], [], "")]
        scs = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "shot": sh_} for t_, pl_, a_, pr_, sh_ in T],
                           [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T))], "Mein Haushalt hat mich verklagt", "comedy", "")
        assert scs[0].get("shot") != "insert" and scs[0]["actors"][0].get("kind") == "fridge", "Kühlschrank-Figur wird nicht zum Kühlschrank mit Gesicht"
        assert not any((q.get("type") if isinstance(q, dict) else q) == "fridge" for sc in (scs[0], scs[3]) for q in sc.get("props") or []), "zweiter Kühlschrank neben der Figur"
        assert any(a.get("kind") == "cat" for a in scs[1]["actors"]), "Katze aus dem Satz fehlt"
        assert scs[2]["actors"][0].get("hold") == "letter", "Abmahnung: kein Brief in der Hand"
        assert scs[4]["actors"][0].get("teeth") == "grün", "grüne Zähne fehlen"
        sc2 = stage.direct([{"text": "Mein Kühlschrank klagt mich an.", "place": "kitchen", "actors": [{"id": "du"}, {"id": "kuehlschrank"}]},
                            {"text": "Nummer eins: Zähneputzen ohne Zahnpasta.", "place": "bathroom", "actors": [{"id": "du"}], "props": ["fridge"]},
                            {"text": "Mein Gebiss ist danach komplett leuchtend grün.", "place": "bathroom", "actors": [{"id": "du", "action": "shocked"}]}],
                           [(0, 3), (3, 6), (6, 9)], "Mein Kühlschrank hat mich verklagt", "comedy", "")
        assert not any((q.get("type") if isinstance(q, dict) else q) == "fridge" for q in sc2[1].get("props") or []), "gesichtsloser Kühlschrank im Bad, obwohl er eine Figur ist"
        assert sc2[2]["actors"][0].get("teeth") == "grün", "grünes Gebiss fehlt"
        sc3 = stage.direct([{"text": "Mein Kühlschrank brummt laut und schließt seine Tür ganz fest.", "place": "kitchen", "actors": [{"id": "kuehlschrank"}], "props": ["door"]},
                            {"text": "Der Gestank ist so extrem, dass die Nachbarskatze sofort das Weite sucht.", "place": "hallway", "shot": "event", "actors": [{"id": "du", "action": "walk"}]},
                            {"text": "Du denkst, alte Hausmittel sparen Geld?", "place": "kitchen", "actors": [{"id": "du"}], "overlay": {"type": "note", "title": "FAZIT", "text": "Lieber moderne Seife nutzen!"}},
                            {"text": "Zuerst habe ich meine Zähne mit Salbeiblättern geschrubbt.", "place": "bathroom", "actors": [{"id": "du", "action": "shake", "hold": "salbeiblatt"}]}],
                           [(0, 3), (3, 6), (6, 9), (9, 12)], "Mein Kühlschrank hat mich verklagt", "comedy", "")
        assert not any((q.get("type") if isinstance(q, dict) else q) == "door" for q in sc3[0].get("props") or []), "Zimmertür neben der Kühlschrank-Figur"
        assert any(a.get("kind") == "cat" for a in sc3[1]["actors"]), "Katze fehlt in der Ereignis-Einstellung"
        assert not sc3[2].get("overlay"), "Notizzettel ohne Bezug zum Satz bleibt stehen"
        assert sc3[3]["actors"][0].get("action") != "shake", "Salbeiblatt wird ausgeschüttelt statt benutzt"
        for sc in sc3:
            frame(sc, cast_h)
        from .. import writer as _w
        assert _w.polish({"title": "Ich lebte wie 1348", "scenes": [{"text": "Ich lebte wie im Mittelalter."}], "thumbnail": {"text": "LEBEN WIE 1348"}})["thumbnail"]["text"] == "LEBEN WIE 1348", "Titelbild-Text verliert die Zahl aus dem Titel"
        for sc in scs:
            frame(sc, cast_h)
        assert stage.balance_cast({"du": {"gender": "m"}}, 2, [{"text": "Ich wollte Strom sparen."}, {"text": "Mein Hund hat mich enterbt."}, {"text": "Ich hatte Blasen."}])["du"].get("gender") == "m", \
            "Ich-Geschichte: Figur wechselt das Geschlecht"
        for em_ in ("", "angry", "sad", "scared"):
            for ac_ in ("idle", "point", "shake", "walk"):
                extras.creature("fridge", 0.7, 1, 0.5, em_, 1.0, ac_)
    check("Alltags-Geschichte (Kühlschrank als Figur, Haustier, Brief)", _household)

    def _pair():                                                 # Paar-Video (Video 190): keine Fische bei „tauchen … auf“, kein loses Ohr, keine Menge zwischen dem Paar, Mann bleibt Mann
        cast_p = {"du": {"shirt": "lila", "hair": "ponytail", "gender": "w"}, "max": {"shirt": "blau", "hair": "curly", "gender": "m"}}
        two = lambda a1, a2: [{"id": "du", "action": a1, "pos": "left"}, {"id": "max", "action": a2, "pos": "right"}]      # noqa: E731
        T = [{"text": "Drei versteckte Zeichen verraten, dass deine Situationship dich heimlich liebt.", "place": "restaurant", "actors": two("talk", "laugh"),
              "overlay": {"type": "round", "kicker": "LIEBE", "text": "SITUATIONSHIP"}},
             {"text": "Plötzlich tauchen Dinge auf, von denen du vor Wochen mal erzählt hast.", "place": "park", "actors": two("shocked", "point"), "props": ["box"]},
             {"text": "Das ist kein Zufall, das ist pure Aufmerksamkeit.", "place": "livingroom", "actors": []},
             {"text": "Nur was passiert, wenn plötzlich echte Eifersucht ins Spiel kommt?", "place": "restaurant", "time": "night", "mood": "tense", "crowd": "watch",
              "actors": two("look_around", "shocked")},
             {"text": "Wer so schaut, ist längst über alle Ohren verliebt.", "place": "park", "actors": two("walk", "walk"), "mood": "love"},
             {"text": "Schreib es in die Kommentare.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        scs = stage.direct(T, [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T))], "3 Zeichen, dass deine Situationship in dich verliebt ist", "liebe", "")
        assert all(stage.places.resolve(stage.backdrop(sc)) != "underwater" and not any(a.get("kind") for a in sc.get("actors") or []) for sc in scs), \
            "„tauchen … auf“ spielt unter Wasser / Fische statt des Paars"
        assert scs[0].get("shot") != "graphic" and len(scs[0].get("actors") or []) == 2, f"erstes Bild ist eine Titelkarte statt des Paars: {scs[0].get('shot')}"
        assert len(scs[2].get("actors") or []) == 2, f"Satz ohne Figuren im Liebes-Video: nicht beide im Bild ({scs[2].get('actors')})"
        assert not scs[3].get("crowd"), f"Menge drängt sich zwischen das Paar: {scs[3].get('crowd')}"
        assert not any("ohr" in str(q.get("type") if isinstance(q, dict) else q) for q in scs[4].get("props") or []), "loses Ohr bei „über alle Ohren verliebt“"
        assert stage._hint("Die Taucher tauchen in die Tiefe.") == "underwater" and stage._hint("Dann taucht er plötzlich wieder auf.") != "underwater"
        lk = rig.Look.from_spec(cast_p["max"], "max")
        assert lk.male and not lk.fem, "Mann mit Locken wird als Frau gezeichnet"
        assert rig.Look.from_spec({"hair": "curly"}, "x").fem and rig.Look.from_spec(cast_p["du"], "du").fem
        g_p = graphics.clean({"type": "phone", "mode": "chat", "text": "Bist du gut angekommen? ❤️", "sub": "Ja 😊"})
        assert g_p and g_p["text"] == "Bist du gut angekommen?" and g_p.get("sub") == "Ja", f"Emoji bleibt in der Grafik: {g_p}"
        T2 = [{"text": "Er merkt sich deinen Lieblingskaffee.", "place": "cafe", "actors": two("sit", "sit")},
              {"text": "Oder er überrascht dich mit etwas, das du vor Wochen erwähnt hast.", "place": "cafe", "actors": two("shocked", "point")},
              {"text": "Und die schenkt man nur Menschen, die einem wirklich wichtig sind.", "place": "cafe", "crowd": "walk", "actors": two("sit", "sit")},
              {"text": "Das Café ist heute richtig voll.", "place": "cafe", "crowd": "walk", "actors": two("sit", "sit")},
              {"text": "Zeichen drei ist der Blick.", "place": "livingroom", "shot": "graphic", "graphic": {"type": "round", "kicker": "DER BLICK", "text": "DER BLICK"}},
              {"text": "Schreib es in die Kommentare.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        sc2 = stage.direct(T2, [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T2))], "3 Zeichen, dass deine Situationship in dich verliebt ist", "liebe", "")
        if stage.extras.held_key("lib_geschenk"):
            assert next((a for a in sc2[1]["actors"] if a.get("id") == "max"), {}).get("hold") == "lib_geschenk", f"Überraschung ohne Päckchen: {sc2[1]['actors']}"
        assert not sc2[2].get("crowd"), "allgemeines „Menschen“ stellt Fremde an den Tisch des Paars"
        assert sc2[3].get("crowd"), "volles Café ohne Gäste"
        assert "kicker" not in (sc2[4].get("graphic") or {"kicker": 1}), f"Titelkarte nennt dieselbe Zeile zweimal: {sc2[4].get('graphic')}"
        for sc in scs + sc2:
            frame(sc, cast_p)
    check("Paar-Video (kein Tauchgang bei „auftauchen“, kein loses Ohr, keine Menge am Tisch, Mann mit Locken)", _pair)

    def _msg192():                                               # Video 192 „Unbekannte Nachricht“: Schlafzimmer statt Dachboden, Nachricht bleibt, Tür springt auf, Uhr zeigt 3:12
        du = lambda act, **kw: [{"id": "du", "action": act, "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Drei Uhr zwölf. Eine unbekannte Nummer schickt dir einen Countdown zu deiner Dachbodentür.", "see": "Die Hauptfigur schläft nachts im dunklen Schlafzimmer.",
              "place": "zimmer", "time": "night", "props": ["clock", "phone"], "actors": du("sleep")},
             {"text": "Die Nachricht warnt dich vor allen Menschen in deiner Nähe.", "place": "zimmer", "shot": "graphic",
              "graphic": {"type": "message", "kicker": "UNBEKANNT", "lines": ["Sprich mit niemandem.", "!Besonders nicht mit dem Nachbarn."]}},
             {"text": "In deinem Kühlschrank liegen eine halbe Pizza und ein kaputter Regenschirm.", "place": "kitchen", "time": "night",
              "props": ["fridge", "regenschirm"], "actors": du("shocked")},
             {"text": "Im Fernsehen läuft plötzlich eine merkwürdige Eilmeldung.", "place": "livingroom", "shot": "graphic",
              "graphic": {"type": "news", "kicker": "EILMELDUNG", "text": "RÄTSELHAFTE NACHRICHTEN"}},
             {"text": "Die Zeit läuft ab und der Countdown erreicht null.", "place": "zimmer", "shot": "graphic",
              "graphic": {"type": "pulse", "value": "0", "label": "COUNTDOWN ABGELAUFEN"}},
             {"text": "Plötzlich springt das Schloss der hölzernen Dachbodentür von alleine auf.", "see": "Die Hauptfigur weicht erschrocken zurück.",
              "place": "attic", "time": "night", "props": ["door"], "actors": du("fall")},
             {"text": "Ein letzter Blick auf dein Handy verrät den Absender.", "place": "attic", "shot": "graphic",
              "graphic": {"type": "phone", "mode": "lock", "value": "03:12", "kicker": "ABSENDER", "text": "Du hast die Nachricht selbst gesendet. Aus dem Jahr 2035."}},
             {"text": "Die Nachricht stammt von dir selbst aus der Zukunft.", "place": "attic", "time": "night", "props": ["door"], "actors": du("freeze")},
             {"text": "Drei Uhr zwölf. Dein Handy vibriert auf dem Nachttisch.", "place": "zimmer", "time": "night", "props": ["clock", "phone"], "actors": du("sleep")}]
        scs = stage.direct(T, [(n_ * 3.5, n_ * 3.5 + 3.5) for n_ in range(len(T))], "Eine unbekannte Nummer schickt dir einen Countdown Das Rätsel der Tür", "nachricht", "noir") or T
        res = lambda n_: stage.places.resolve(stage.backdrop(scs[n_]))      # noqa: E731
        assert scs[0]["actors"][0]["action"] == "sleep" and not scs[0].get("_cold_open"), "„Drei Uhr zwölf“/Schlafzimmer-Einstieg: kein Vorgriff auf ein anderes Bild"
        assert res(0) == "bedroom" and res(8) == "bedroom", "geschlafen wird im Schlafzimmer – „Dachbodentür“ ist kein Ort, „Nachttisch“ steht im Schlafzimmer"
        assert scs[8]["actors"][0]["action"] == "sleep" and not scs[8]["actors"][0].get("hold"), "Handy vibriert auf dem Nachttisch: die Figur schläft und hält nichts"
        ln = graphics.clean(scs[1]["graphic"])["lines"]
        assert " ".join(x.lstrip("!") for x in ln).endswith("Nachbarn.") and max(len(x) for x in ln) <= 31, "lange Nachrichtenzeile wird umbrochen, nicht abgeschnitten"
        assert not scs[2]["actors"][0].get("hold") and not any(str(q.get("type")) == "regenschirm" for q in scs[2]["props"]), "Schirm liegt im Kühlschrank – niemand spannt ihn in der Küche auf"
        assert scs[3]["graphic"].get("tv") is True and graphics.clean(scs[3]["graphic"]).get("tv") is True, "Eilmeldung im Fernsehen: Fernsehbild"
        assert scs[4].get("shot") == "graphic" and scs[4]["graphic"]["type"] == "chapter" and scs[4]["graphic"]["value"] == "0", "Countdown erreicht null: große Null statt gestrichener Grafik"
        assert scs[5]["actors"][0]["action"] == "shocked" and scs[5].get("_door_open") and scs[7].get("_door_open"), "niemand stürzt; die Tür steht offen und bleibt es"
        g6 = graphics.clean(scs[6].get("graphic"))
        assert scs[6].get("shot") == "graphic" and g6 and g6["text"].endswith("2035."), "die Auflösung auf dem Handy bleibt und wird nicht abgeschnitten"
        assert stage.clock_time(scs[8]["text"]) == (3, 12) and stage.clock_time("Die Uhr tickt.") is None and stage.clock_time("um 3:12 Uhr") == (3, 12)
        assert not stage.direct([{"text": "Öffne niemals die Tür.", "place": "attic", "props": ["door"], "actors": du("idle")}], [(0, 3)], "Tür", "nachricht", "noir")[0].get("_door_open")
        for n_ in (0, 3, 5, 6, 8):
            for t_ in (0.2, 1.6):
                frame(scs[n_], {"du": {"shirt": "grau"}}, t_)
        assert graphics.clean({"type": "phone", "mode": "chat", "text": "In deinem Kühlschrank liegt eine halbe Pizza und daneben ein Schirm, den du nie gekauft hast, wirklich niemals"})["text"].endswith("…")
    check("Video 192: Schlafzimmer, Nachrichten ganz, Tür offen, Uhrzeit, Fernseh-Eilmeldung", _msg192)

    def _msg219():                                               # Prüfung 26.11.2026, Video 219 „Verhäng alle Spiegel“: Spiegel im Bild, kein Bauernhof bei „flackern“, keine Passanten, Nacht bleibt Nacht
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "scared", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Eine unbekannte Nummer schickt dir einen Countdown.", "place": "bedroom", "time": "night", "shot": "graphic", "actors": du("freeze"),
              "graphic": {"type": "message", "kicker": "UNBEKANNT", "lines": ["In sieben Tagen", "beginnt es."]}},
             {"text": "Und am Ende bewegt sich dein Spiegelbild, obwohl du ganz still stehst.", "place": "bathroom", "time": "night", "shot": "close", "actors": du("shocked")},
             {"text": "Du hältst es für einen dummen Scherz und löschst den Chat.", "place": "livingroom", "time": "night", "actors": du("idle", hold="phone")},
             {"text": "Tag drei. Die Anweisung wird drastischer. Nimm ein Tuch und bedecke jeden Spiegel.", "place": "livingroom", "time": "night", "shot": "graphic",
              "graphic": {"type": "chapter", "value": "3", "text": "TAG DREI"}},
             {"text": "Jeder einzelne Spiegel in der Wohnung verschwindet hinter dicken Decken.", "place": "livingroom", "time": "night", "actors": du("point")},
             {"text": "Nur noch der alte Spiegel im Badezimmer ist nicht verhängt.", "place": "bathroom", "time": "night", "shot": "close", "actors": du("idle")},
             {"text": "Du willst das Tuch holen und wirfst einen letzten Blick hinein.", "place": "bathroom", "time": "night", "shot": "close", "actors": du("look_around")},
             {"text": "Dein Spiegelbild steht still, obwohl du deinen Kopf gedreht hast.", "place": "bathroom", "time": "night", "actors": du("freeze")},
             {"text": "Dann lächelt es dich aus dem Spiegel an.", "place": "bathroom", "time": "night", "actors": du("freeze")},
             {"text": "Das Handy vibriert auf der Waschmaschine. Eine neue Nachricht.", "place": "bathroom", "time": "night", "shot": "insert", "actors": []},
             {"text": "Du schaust auf das Handy und liest die allerletzte Zeile.", "place": "bathroom", "time": "night", "actors": du("shocked", hold="phone")},
             {"text": "Hinter dir im Raum fängt plötzlich das Licht an zu flackern.", "place": "bathroom", "time": "night", "actors": du("cower")}]
        scs = stage.direct(T, [(n_ * 3.5, n_ * 3.5 + 3.5) for n_ in range(len(T))], "Eine unbekannte Nummer befiehlt dir, alle Spiegel abzuhängen Verhäng alle Spiegel", "nachricht", "noir") or T
        res = lambda n_: stage.places.resolve(stage.backdrop(scs[n_])) if not isinstance(stage.backdrop(scs[n_]), dict) else "custom"      # noqa: E731
        keys = lambda n_: [stage._pkey(q) for q in scs[n_].get("props") or []]      # noqa: E731
        assert all(sc_.get("time") == "night" for sc_ in scs if sc_.get("shot") != "graphic"), "Nachricht-Geschichte: die Nacht aus dem Drehbuch bleibt Nacht"
        assert [(scs[n_].get("shot"), scs[n_].get("mirror")) for n_ in (1, 7, 8)] == [("mirror", "void"), ("mirror", "stare"), ("mirror", "monster")], "Spiegelbild-Sätze zeigen den Blick in den Spiegel"
        assert keys(4) == ["mirror_covered"] and res(4) in ("hallway", "livingroom", "bedroom") and scs[4]["actors"], "verhängter Spiegel steht neben der Figur"
        assert res(5) == "bathroom" and scs[5].get("shot") != "close" and "mirror_covered" not in keys(5), "„nicht verhängt“ im Bad: offener Wandspiegel, Figur ganz im Bild"
        assert res(6) == "bathroom" and "mirror_covered" not in keys(6), "Tuch holen im Bad: kein verhängter Spiegel im Flur"
        assert all(res(n_) not in ("street", "farm", "fields", "custom") and not scs[n_].get("crowd") and not scs[n_].get("weather") for n_ in range(len(T))), \
            "„flackern“ ist kein Acker, kein Blick auf Passanten in einer Geschichte, kein Wetter im Bad"
        assert stage.direct([{"text": "Der Bauer pflügt den Acker.", "place": "zimmer", "actors": du("idle")}], [(0, 3)], "Landwirtschaft", "fakten")[0].get("backdrop"), "der Acker bleibt ein Feld"
        assert not stage._mirror_msg([{"text": "Der Spiegel hängt schief.", "actors": du("idle")}], "", "fakten")[0].get("props"), "nur in erzählten Geschichten"
        for n_ in (1, 4, 5, 7, 8, 11):
            for t_ in (0.2, 1.6):
                frame(dict(scs[n_], look="noir"), {"du": {"shirt": "schwarz", "gender": "w"}}, t_)
        assert extras.prop_fit("mirror") and extras.prop_fit("mirror_covered"), "Spiegel haben eine echte Größe"
        assert stage.CHAPTER_MAX < 3
        fo = stage.direct([{"text": "Du läufst in die Küche, reißt den Kühlschrank auf und erstarrst.", "place": "kitchen", "time": "night", "props": ["fridge"], "actors": du("freeze")},
                           {"text": "Der Kühlschrank brummt leise vor sich hin.", "place": "kitchen", "props": ["fridge"], "actors": du("idle")}], [(0, 4), (4, 7)], "Nachricht", "nachricht", "noir")
        assert [stage._pkey(q) for q in fo[0]["props"]] == ["fridge_open"] and "fridge_open" not in [stage._pkey(q) for q in fo[1].get("props") or []], "Kühlschrank steht nur offen, wenn der Satz ihn öffnet"
        frame(dict(fo[0], look="noir"), {"du": {"shirt": "schwarz"}}, 1.6)
    check("Video 219: Spiegel-Geschichte (Spiegelbild, verhängter Spiegel, Nacht, kein Acker bei „flackern“)", _msg219)

    def _msg273():                                               # Prüfung 2.12.2026, Video 273 „Unbekannte Nachricht im Keller“: Falltür im Boden statt Zimmertür, Kühlschrank offen mit Pizza und Schirm, Handy am Boden, Napf, Katze in echter Größe
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "scared", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Eine unbekannte Nummer schickt dir einen bedrohlichen Countdown auf dein Handy.", "place": "livingroom", "time": "night", "props": ["display"], "actors": du("shocked", hold="phone")},
             {"text": "Doch dann kommt der Beweis. In deinem Kühlschrank liegen eine halbe Pizza und ein kaputter Regenschirm.", "place": "kitchen", "time": "night",
              "props": ["fridge", "pizza"], "actors": du("freeze", pos="left"), "overlay": {"type": "note", "title": "BEWEIS", "text": "Pizza und Regenschirm"}},
             {"text": "Du gehst in die Küche und staunst nicht schlecht. Es stimmt tatsächlich.", "place": "kitchen", "time": "night", "props": ["fridge"], "actors": du("freeze", pos="left")},
             {"text": "Am vorletzten Tag heißt es: Rede mit niemandem.", "place": "hallway", "time": "night", "hud": "TAG 3", "actors": du("cower")},
             {"text": "Hebe den alten Teppich im Keller hoch. Dort liegt das Geheimnis.", "place": "basement", "time": "night", "props": ["door"], "actors": du("look_around", hold="phone")},
             {"text": "Du tust es. Zum Vorschein kommt eine schwere Falltür aus rostigem Eisen.", "place": "basement", "time": "night", "props": ["door"], "actors": du("point", pos="left")},
             {"text": "Dein Handy vibriert ein letztes Mal: Dreh dich um.", "place": "basement", "time": "night", "shot": "close", "actors": du("shocked", hold="phone")},
             {"text": "Du drehst dich um. Deine Katze sitzt direkt hinter dir und starrt dich an.", "place": "basement", "time": "night",
              "actors": [{"id": "du", "action": "freeze", "pos": 300}, {"id": "_tier", "kind": "cat", "hero": True, "action": "idle", "pos": 760}]},
             {"text": "Sie blinzelt dich an und stößt mit der Nase gegen ein zweites Handy am Boden.", "place": "basement", "time": "night", "props": ["display"],
              "actors": [{"id": "katze", "action": "blink", "hold": "phone", "pos": "center"}]},
             {"text": "Und sie hat den Countdown nur gestartet, weil ihr das Futter ausgegangen ist.", "place": "kitchen", "time": "day", "actors": [{"id": "katze", "action": "idle", "pos": "center", "say": "MAU!"}]}]
        scs = stage.direct(T, [(n_ * 3.5, n_ * 3.5 + 3.5) for n_ in range(len(T))], "Eine unbekannte Nummer sendet dir einen Countdown Unbekannte Nachricht im Keller", "nachricht", "noir") or T
        keys = lambda n_: [stage._pkey(q) for q in scs[n_].get("props") or []]      # noqa: E731
        assert "display" not in keys(0), "die Figur hält das Handy: kein zweites Ständer-Display daneben"
        dr_ = stage.direct([{"text": "Du hältst es für einen dummen Scherz und löschst die Nachricht sofort.", "place": "livingroom", "props": ["door"], "actors": du("shake", hold="phone")},
                            {"text": "Dann klopft es an der Tür.", "place": "livingroom", "props": ["door"], "actors": du("freeze")}], [(0, 3), (3, 6)], "Nachricht", "nachricht", "noir")
        assert "door" not in [stage._pkey(q) for q in dr_[0].get("props") or []], "lose Tür vor dem Sofa, obwohl der Satz keine nennt"
        assert keys(1) == ["fridge_open_schirm"] and not scs[1].get("overlay"), ("Kühlschrank steht offen, Pizza und Schirm liegen darin", keys(1), scs[1].get("overlay"))
        assert keys(2) == ["fridge_open_schirm"], ("„Es stimmt tatsächlich“: der Kühlschrank steht noch offen", keys(2))
        assert scs[3].get("hud") == "TAG 2", ("vorletzter Tag", scs[3].get("hud"))
        assert keys(4) == ["rug_old"], ("der Teppich liegt im Keller", keys(4))
        assert keys(5) == ["trapdoor_rug"] and len(scs[5]["actors"]) == 1 and scs[5].get("shot") in ("", None), ("Falltür im Boden, keine Zimmertür", keys(5), scs[5].get("shot"))
        assert keys(6) == ["trapdoor_rug"] and scs[6].get("shot") != "close" and scs[6]["actors"][0]["pos"] == 270, ("die Falltür bleibt im nächsten Satz, die Figur steht daneben", keys(6), scs[6].get("shot"))
        assert not any(k_.startswith("trapdoor") for k_ in keys(7)) and not any(a.get("hero") for a in scs[7]["actors"]), "„hinter dir“: Blick weg von der Falltür; die Katze ist neben dem Menschen nicht brusthoch"
        assert "phone_floor" in keys(8) and "display" not in keys(8) and not scs[8]["actors"][0].get("hold"), ("Handy liegt am Boden, die Katze hält nichts", keys(8))
        assert keys(9) == ["napf"], ("leerer Napf neben der Katze", keys(9))
        one_ = stage.direct([{"text": "Deine Katze starrt dich an.", "place": "basement", "actors": du("freeze")},
                             {"text": "Die Nachrichten kamen von ihr, und in den dreihundert Dosen ist Katzenfutter.", "place": "basement", "props": ["cans"], "actors": []}],
                            [(0, 3), (3, 7)], "Nachricht Katze", "nachricht", "noir")
        assert len([a for a in one_[1]["actors"] if a.get("kind") == "cat"]) <= 1, ("„Katzenfutter“ ist kein Satz über drei Katzen", one_[1]["actors"])
        fr_ = stage.direct([{"text": "Eine zweite Nachricht: In deinem Kühlschrank liegen eine halbe Pizza und ein kaputter Regenschirm.", "place": "kitchen", "shot": "graphic", "actors": du("shocked"),
                             "graphic": {"type": "message", "kicker": "UNBEKANNT", "lines": ["Im Kühlschrank:", "Halbe Pizza"]}},
                            {"text": "Du gehst in die Küche und öffnest den Kühlschrank. Es stimmt tatsächlich.", "place": "kitchen", "props": ["fridge"], "actors": du("shocked")}],
                           [(0, 4), (4, 8)], "Nachricht", "nachricht", "noir")
        assert [stage._pkey(q) for q in fr_[1]["props"]] == ["fridge_open_schirm"] and fr_[1].get("_no_punch"), ("Pizza und Schirm aus der Nachricht davor liegen im geöffneten Kühlschrank", fr_[1]["props"])
        assert not stage.direct([{"text": "Öffne niemals die Tür.", "place": "basement", "props": ["door"], "actors": du("idle")}], [(0, 3)], "Tür", "nachricht", "noir")[0].get("props", [{}])[0].get("type", "").startswith("trapdoor")
        assert stage.name_cast({"du": {"shirt": "blau"}, "nachbar": {"shirt": "blau"}}, [{"text": "x", "actors": [{"id": "du"}, {"id": "nachbar"}]}])["nachbar"]["shirt"] != "blau", "Nachbar im Pulli der Hauptfigur"
        for n_ in (1, 4, 5, 6, 7, 8, 9):
            for t_ in (0.2, 1.6):
                frame(dict(scs[n_], look="noir"), {"du": {"shirt": "blau"}, "katze": {"kind": "cat"}}, t_)
        place_, night_, scale_, actors_, props_, weather_ = stage._prepare(scs[5], {"du": {"shirt": "blau"}})
        z_max = 1.14 + 0.1 + 0.08                             # Halbnahe mit Falltür: Zoom-Deckel + Fahrt + Schnitt-Ruck
        y0_ = stage.TIGHT_AY - (stage.TIGHT_AY / 1920) * (1920 / z_max)
        assert (stage.places.GROUND + 230 - y0_) * z_max < 1920, "Falltür samt Teppichrolle bleibt in der Halbnahen über dem unteren Bildrand"
        for k_ in extras.FLOOR_FLAT:
            lay_ = extras.Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            extras.draw_prop(lay_, k_, 540, 1.0)
            assert lay_.getbbox() and lay_.getbbox()[1] >= stage.places.GROUND - 60, (k_, "liegt flach auf dem Boden")
    check("Video 273: Falltür im Boden, offener Kühlschrank mit Inhalt, Handy am Boden, Napf, Katzengröße, Tageszeile", _msg273)

    def _gta277():                                               # Prüfung 2.12.2026, Videos 276/277 „GTA 6“: Trailer ist kein Wohnanhänger, Aufrufe sind kein Kurs, Palmenstrand ohne Laubbaum, kein leerer Balkon
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "happy", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Dreizehn Jahre mussten die Fans warten.", "place": "livingroom", "time": "day", "actors": du("think")},
             {"text": "Im Dezember zweitausenddreiundzwanzig erschien schließlich der erste Trailer.", "see": "Der Gamer schaut ein Handy-Video", "place": "office", "time": "night",
              "props": [{"type": "phone"}, {"type": "trailer"}], "actors": du("sit", hold="phone")},
             {"text": "Er holte über dreiundneunzig Millionen Aufrufe in nur vierundzwanzig Stunden.", "place": "office", "time": "night", "shot": "graphic",
              "graphic": {"type": "chart", "kicker": "KURS", "value": "93 MIO.", "label": "IN 24 STUNDEN"}},
             {"text": "Schauplatz ist Leonida mit Vice City, voller Strände und Sümpfe.", "place": "beach", "backdrop": {"sky": "day", "ground": "sand", "elements": ["palms", "sea"]},
              "time": "day", "props": [{"type": "tree"}], "shot": "event", "mood": "happy", "overlay": {"type": "tag", "text": "VICE CITY"}},
             {"text": "Der Lkw zieht einen Trailer über die Autobahn.", "place": "street", "time": "day", "props": [{"type": "trailer"}]},
             {"text": "Das galt jahrelang als unschlagbar.", "place": "office", "time": "day", "actors": du("talk")},
             {"text": "Bis dahin bleibt uns nur die Hoffnung, dass sich die Geduld lohnt.", "place": "balcony", "time": "sunset", "props": [{"type": "clock"}], "shot": "event", "mood": "calm"}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "GTA 6", "fakten")
        key = lambda q: str((q.get("type") if isinstance(q, dict) else q) or "").lower().replace("lib_", "")      # noqa: E731
        assert "trailer" not in [key(q) for q in T[1].get("props") or []], "Trailer eines Spiels ist kein Anhänger"
        assert T[2]["graphic"]["kicker"] == "AUFRUFE", T[2]["graphic"]
        assert "tree" not in [key(q) for q in T[3].get("props") or []] and (T[3].get("crowd") or T[3].get("actors")), "Palmenstrand ohne Laubbaum, aber nicht leer"
        import re as _re_t
        assert _re_t.search(stage.TRAILER_VEHICLE_RE, T[4]["text"].lower()) and not _re_t.search(stage.TRAILER_VEHICLE_RE, T[1]["text"].lower()), "ein gezogener Anhänger bleibt ein Anhänger"
        assert T[6].get("actors") or T[6].get("props") or T[6].get("crowd"), "kein leerer Balkon"
        for sc_ in (T[1], T[3], T[6]):
            assert frame(sc_).getbbox()
        assert stage.find_figure("Drei Komma sieben neun Milliarden Dollar an einem einzigen Tag.") == {"type": "counter", "label": "", "value": 3.79, "unit": "MRD. DOLLAR"}   # Video 278: „9 MRD. DOLLAR“
        assert stage.find_figure("Schon vor dem Start waren zweiunddreißig Komma fünf Millionen Exemplare verkauft.")["value"] == 32.5 and stage._fmt_num(3.79) == "3,79" and stage._fmt_num(32.5) == "32,5"
        T2 = [{"text": "So viel hat noch kein Spiel eingespielt.", "place": "livingroom", "time": "day", "actors": du("talk")},
              {"text": "Das Spiel heißt Grand Theft Auto sechs.", "place": "office", "time": "day", "props": [{"type": "computer"}], "actors": du("talk")},
              {"text": "Erschienen am neunzehnten November zweitausendsechsundzwanzig.", "see": "Ein Wandkalender zeigt das Datum im November", "place": "office", "time": "day", "crowd": "walk"},
              {"text": "GTA sechs nahm an einem Tag fast viermal so viel ein wie GTA fünf in drei Tagen.", "place": "livingroom", "time": "day", "actors": du("talk"),
               "overlay": {"type": "counter", "label": "", "value": 3, "unit": "TAGE"}},
              {"text": "Hast du es schon gespielt?", "place": "livingroom", "time": "day", "actors": du("talk")}]
        stage.direct(T2, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T2))], "GTA 6", "fakten")
        if "kalender" in extras.PROP_ALIASES:
            assert any("kalen" in key(q) for q in T2[2].get("props") or []) and T2[2].get("crowd") != "walk", "Kalender aus dem Bildsatz"
        assert T2[3]["overlay"] == {"type": "card", "text": "FAST 4-MAL SO VIEL"}, T2[3]["overlay"]
    check("Videos 276/277: Trailer kein Anhänger, Aufrufe statt Kurs, Palmenstrand, kein leerer Balkon", _gta277)

    def _ausbau0312():                                           # Ausbau 3.12.2026 (Plan „Die Kunst, im Bus komplett durchzudrehen“: bonbon; dazu trailer → wohnwagen, passant)
        from .. import main
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        words = ("bonbon", "bonbons", "wohnwagen", "caravan", "passant", "passanten", "trailer")
        assert not [w for w in words if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in words if not main.known_thing(w)])
        assert "trailer" not in sh and not [k for k, v in sh.items() if isinstance(v, dict) and v.get("auto") and k in ("bonbon", "wohnwagen")], "vorläufige Zeichnung trailer ersetzt"
        assert "trailer" not in library.LIB["wohnwagen"]["aliases"] and "anhänger" not in library.LIB["wohnwagen"]["aliases"], "Trailer (Video) und Anhänger (Schmuck) sind kein Wohnwagen"
        for n_, pl_ in (("bonbon", "transit"), ("wohnwagen", "street")):
            key_ = library.LIB[n_]["key"]
            assert frame({"place": pl_, "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox()
            assert frame({"shot": "insert", "props": [{"type": key_}]}).getbbox()
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "shocked", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Ich wollte doch nur kurz mit dem Bus in die Stadt fahren.", "place": "transit", "time": "day", "actors": du("talk")},
             {"text": "Meine Tasche flog auf und verteilte exakt vierzig unverpackte Bonbons.", "place": "transit", "time": "day", "actors": du("shake", hold="rucksack"),
              "overlay": {"type": "counter", "label": "BONBONS", "value": 40}},
             {"text": "Die Oma neben mir lutschte seelenruhig ein Bonbon.", "place": "transit", "time": "day", "actors": du("talk")},
             {"text": "Zum Glück fielen diesmal keine Bonbons auf den Boden.", "place": "transit", "time": "day", "actors": du("talk")},
             {"text": "Der erste Trailer brach alle Rekorde.", "place": "street", "time": "day", "props": [{"type": "wohnwagen"}], "crowd": "walk"},
             {"text": "Wir fahren mit dem Wohnwagen an die Ostsee.", "place": "street", "time": "day", "actors": du("talk")}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Skurrile Situationen im Bus", "comedy")
        keys = lambda n: [stage._pkey(q) for q in T[n].get("props") or []]      # noqa: E731
        assert "candyspill" in keys(1) and "lib_bonbon" not in keys(1) and "table" not in keys(1) and T[1].get("shot") != "insert", ("verstreute Bonbons am Boden", keys(1))
        assert "candyspill" not in keys(2) and "candyspill" not in keys(3), ("ein einzelnes Bonbon / verneint: nichts kullert", keys(2), keys(3))
        assert "lib_wohnwagen" not in keys(4), ("Trailer eines Spiels zeigt keinen Wohnwagen", keys(4))
        assert "lib_wohnwagen" in keys(5), ("Wohnwagen im Satz steht im Bild", keys(5))
        for sc_ in (T[1], T[2], T[5]):
            for t_ in (0.1, 0.5, 2.4):
                assert frame(sc_, None, t_).getbbox()
        for t_ in (0.0, 0.2, 0.6, 3.0):
            lay_ = extras.Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            extras.draw_prop(lay_, "candyspill", 540, t_)
            bb_ = lay_.getbbox()
            assert (t_ == 0.0 and not bb_) or (bb_ and bb_[0] > 200 and bb_[2] < 880 and bb_[1] >= stage.places.GROUND - 60), ("Bonbons bleiben im Bild und am Boden", t_, bb_)
    check("Ausbau 3.12.: Bonbon und verstreute Bonbons, Wohnwagen statt Trailer, Passant bekannt", _ausbau0312)

    def _ausbau0412():                                           # Ausbau 4.12.2026: popcorn, projektor, haltestelle von Hand gezeichnet; halteknopf → Requisite stopbutton; ring erledigt
        from .. import main
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        words = ("popcorn", "projektor", "haltestelle", "halteknopf", "ring", "bushaltestelle", "kinoprojektor", "popcorntüte")
        assert not [w for w in words if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in words if not main.known_thing(w)])
        assert "halteknopf" not in sh and not [k for k in ("popcorn", "projektor", "haltestelle", "ring") if sh[k].get("auto")], "vorläufige Zeichnungen ersetzt"
        assert extras.held_key("projektor") == "" and extras.PROP_ALIASES.get("halteknopf") == "stopbutton", "Kinoprojektor steht am Boden; Halteknopf ist die Haltestange mit Knopf"
        for n_, pl_ in (("popcorn", "cinema"), ("projektor", "cinema"), ("haltestelle", "street")):
            key_ = library.LIB[n_]["key"]
            assert frame({"place": pl_, "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox()
            assert frame({"shot": "insert", "props": [{"type": key_}]}).getbbox()
        for t_ in (0.0, 0.1, 0.5, 1.3):
            lay_ = extras.Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            extras.draw_prop(lay_, "stopbutton", 540, t_)
            bb_ = lay_.getbbox()
            assert bb_ and bb_[0] > 300 and bb_[2] < 780 and bb_[3] <= stage.places.GROUND + 10, ("Haltestange mit Knopf steht schmal auf dem Boden", t_, bb_)
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Meine kurze Busfahrt ist gerade komplett eskaliert.", "place": "transit", "time": "day", "actors": [A("du", "cower")]},
             {"text": "Ich drücke den Halteknopf zwanzig Mal.", "place": "transit", "time": "day", "actors": [A("du", "talk")]},
             {"text": "Ich drücke den Halteknopf noch einmal.", "place": "transit", "time": "day", "shot": "insert", "props": ["halteknopf"], "actors": [A("du", "talk")]},
             {"text": "An meiner Haltestelle bleiben die Türen zu.", "place": "transit", "time": "day", "actors": [A("du", "point")]},
             {"text": "Im ganzen Bus gab es keinen Halteknopf.", "place": "transit", "time": "day", "actors": [A("du", "idle"), A("oma", "sit", pos="right")]},
             {"text": "Draußen an der Haltestelle wartet schon der nächste Bus.", "place": "street", "time": "day", "actors": [A("du", "idle")]}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Eine völlig eskalierende Busfahrt mit nervigen Mitmenschen", "comedy")
        keys = lambda n: [stage._pkey(q) for q in T[n].get("props") or []]      # noqa: E731
        act = lambda n, i: next((a for a in T[n].get("actors") or [] if a.get("id") == i), {})    # noqa: E731
        for n in (1, 2):
            assert keys(n) == ["stopbutton"] and T[n].get("shot") != "insert", ("Haltestange mit Knopf neben der Figur, kein Bild des Knopfs allein", n, keys(n), T[n].get("shot"))
            assert act(n, "du").get("action") == "point" and act(n, "du").get("pos") == 420, ("die Figur drückt den Knopf", n, T[n].get("actors"))
        assert keys(3) == ["busdoor"], ("im Bus steht kein Wartehäuschen, nur die Bustür", keys(3))
        assert "stopbutton" not in keys(4), ("verneint: kein Knopf im Bild", keys(4))
        assert "lib_haltestelle" in keys(5) and stage.places.resolve(stage.backdrop(T[5])) != "transit", ("draußen steht die Haltestelle", keys(5))
        for sc_ in T:
            for t_ in (0.1, 1.3):
                assert frame(sc_, {"du": {"shirt": "blau"}}, t_).getbbox()
        K = [{"text": "Vom Rest zahlt er die Miete für den Saal und den teuren Projektor.", "place": "cinema", "time": "day", "actors": [A("kinochef", "talk")]},
             {"text": "Jetzt die Überraschung: Popcorn.", "place": "cinema", "time": "day", "actors": [A("kinochef", "point")]}]
        stage.direct(K, [(0.0, 4.0), (4.0, 8.0)], "Streamer gegen Kinobetreiber: Wer verdient wirklich mehr?", "vergleich")
        kk = lambda n: [stage._pkey(q) for q in K[n].get("props") or []]        # noqa: E731
        assert "lib_projektor" in kk(0) and "lib_popcorn" in kk(1), ("Projektor und Popcorn stehen im Kino", kk(0), kk(1))
        assert not [a for sc_ in K for a in sc_.get("actors") or [] if "projektor" in str(a.get("hold") or "")], "der Kinoprojektor liegt niemandem in der Hand"
        for sc_ in K:
            assert frame(sc_, {"kinochef": {"shirt": "rot"}}, 1.3).getbbox()
    check("Ausbau 4.12.: Popcorn, Projektor, Haltestelle, Haltestange mit Halteknopf", _ausbau0412)

    def _ausbau0512():                                           # Ausbau 5.12.2026: Fleckenhyäne und Hyänen-Junges als Wesen, Regie für Hyänen-Videos; leckerli von Hand gezeichnet
        from .. import main
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        words = ("hyäne", "testosteron", "pseudopenis", "baby", "geburtskanal", "leckerli", "fleckenhyänen", "welpen")
        assert not [w for w in words if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in words if not main.known_thing(w)])
        assert not sh["leckerli"].get("auto") and "knochen" not in sh["leckerli"]["aliases"], "Leckerli von Hand gezeichnet, ohne den Alias knochen"
        key_ = library.LIB["leckerli"]["key"]
        assert frame({"place": "livingroom", "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox() and frame({"shot": "insert", "props": [{"type": key_}]}).getbbox()
        for k_ in ("hyena", "hyena_cub"):
            assert k_ in extras.CREATURES and k_ in stage.CREATURE_SIZE and k_ in stage.HERO_SIZE and k_ in stage.LONG_KINDS, k_
            for act_, mood_ in (("", ""), ("walk", ""), ("run", "happy"), ("roar", "angry"), ("laugh", "happy"), ("", "sad"), ("", "shocked"), ("talk", "worried")):
                for f_ in (1, -1):
                    for t_ in (0.0, 0.05, 1.3, 3.1):
                        im_, fx_, fy_, fly_ = extras.creature(k_, t_, f_, 0.6 if act_ == "talk" else 0.0, mood_, 1.0, act_)
                        bb_ = im_.getbbox()
                        assert bb_ and not fly_ and bb_[0] > 2 and bb_[2] < im_.width - 2 and bb_[1] > 2 and bb_[3] <= fy_ + 22, ("Wesen ganz im Bild und auf dem Boden", k_, act_, mood_, f_, t_, bb_)
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Die Geburt bei Fleckenhyänen ist ein absoluter Albtraum.", "place": "savannah", "actors": [A("hyena", "shocked", emotion="shocked")]},
             {"text": "Besonders das erste Baby kostet in der Natur oft Mutter und Kind das Leben.", "place": "savannah", "mood": "scary", "actors": [A("du", "point")]},
             {"text": "Dadurch sind sie viel größer, aggressiver und dominieren das gesamte Rudel ohne Gnade.", "place": "savannah", "actors": [A("hyena", pos="left", emotion="angry"), A("du", "tremble", pos="right")]},
             {"text": "Aber dieser Hormonschub hat eine völlig verrückte anatomische Auswirkung auf den Körper.", "place": "lab", "actors": [A("du", "think")]},
             {"text": "Rechne das mal auf den Menschen um: Das wäre ein sechs Kilo schweres Baby.", "place": "lab", "actors": [A("du", "think")]},
             {"text": "Rund sechzig Prozent aller erstgeborenen Welpen ersticken noch während der Geburt.", "place": "savannah", "mood": "sad", "actors": [A("du", "sad")]},
             {"text": "Bleibt die Frage, warum Welpen direkt nach der Geburt miteinander kämpfen.", "place": "savannah", "actors": [A("du", "point")]},
             {"text": "Nummer drei: Hyänen werden mit voll entwickelten, messerscharfen Zähnen geboren.", "place": "savannah", "actors": []},
             {"text": "Das schwächere Baby verhungert oft, weil das stärkere alle Ressourcen alleine beansprucht.", "place": "savannah", "actors": [A("du", "cower")]},
             {"text": "Die Hyäne meinte nur: Willkommen in der brutalsten Familie des Tierreichs.", "place": "savannah", "actors": [A("du", pos="right"), A("hyena", "talk", pos="left", speaks=True)]}]
        cast_ = {"du": {"shirt": "lila", "gender": "w", "hair": "ponytail"}, "hyena": {"kind": "dog", "speaks": True}}
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Der Horrormuttermund der Fleckenhyäne Hyänen-Geburt: Warum das erste Baby fast immer tödlich ist", "tiere", "", cast_)
        kinds = lambda n: [str(a.get("kind") or "") for a in T[n].get("actors") or [] if isinstance(a, dict)]      # noqa: E731
        allk = [k for n in range(len(T)) for k in kinds(n)] + [stage._prepare(sc_, cast_)[3][i]["kind"] for sc_ in T for i in range(len(stage._prepare(sc_, cast_)[3]))]
        assert "dog" not in allk and "cat" not in allk, ("in einem Hyänen-Video steht kein Hund", allk)
        assert kinds(0) == ["hyena"], ("erstes Bild: genau eine Hyäne", kinds(0))
        assert sorted(kinds(1)) == ["hyena", "hyena_cub"], ("Mutter und Junges", kinds(1))
        assert sorted(kinds(2)) == ["", "hyena"] and abs(float(T[2]["actors"][0]["pos"]) - float(T[2]["actors"][1]["pos"])) >= 450, ("Mensch und Hyäne mit Abstand", T[2]["actors"])
        for n in (3, 4):
            assert "hyena" not in kinds(n) and "hyena_cub" not in kinds(n) and "" in kinds(n), ("im Labor und beim Vergleich mit dem Menschen: nur der Mensch", n, kinds(n))
        assert kinds(5) == ["hyena"] and T[5]["actors"][0].get("emotion") == "sad", ("Welpen ersticken: die Mutter allein und traurig", T[5]["actors"])
        assert kinds(6) == ["hyena_cub", "hyena_cub"] and all(a.get("action") == "roar" for a in T[6]["actors"]), ("zwei kämpfende Welpen", T[6]["actors"])
        assert kinds(7) == ["hyena_cub"] and T[7]["actors"][0].get("action") == "roar", ("ein Welpe zeigt die Zähne", T[7]["actors"])
        assert kinds(8) == ["hyena_cub", "hyena_cub"] and T[8]["actors"][0]["_ksz"] > T[8]["actors"][1]["_ksz"], ("starkes und schwaches Junges", T[8]["actors"])
        hy_ = [a for a in T[9]["actors"] if a.get("kind") == "hyena"]
        assert len(hy_) == 1 and hy_[0].get("speaks") and len(T[9]["actors"]) == 2, ("die Hyäne redet neben dem Menschen", T[9]["actors"])
        assert stage.poster_hero("Hyänen-Geburt: Warum das erste Baby fast immer tödlich ist", T, cast_) == "hyena", "Titelbild: die Hyäne"
        for sc_ in T:
            for t_ in (0.1, 1.3):
                assert frame(sc_, cast_, t_).getbbox()
        D = [{"text": "Mein Hund hat heute sechs Welpen bekommen.", "place": "livingroom", "actors": [A("du", "talk")]}]
        stage.direct(D, [(0.0, 4.0)], "Mein Hund bekommt Welpen", "comedy")
        assert not [a for a in D[0].get("actors") or [] if str(a.get("kind") or "").startswith("hyena")], "ohne Hyäne im Thema bleibt der Welpe ein Hund"
    check("Ausbau 5.12.: Fleckenhyäne, Hyänen-Junges, Hyänen-Regie, Leckerli", _ausbau0512)

    def _hyena298():                                             # Prüfung 5.12.2026, Video 298 „Hyänen-Geburt“: „KURS“ über der Testosteron-Kurve, Balkenwaage allein vor braunem Grund
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Die Geburt bei Fleckenhyänen ist ein absoluter Albtraum.", "place": "savannah", "actors": [A("hyena", "shocked")]},
             {"text": "Nummer eins: Weibliche Fleckenhyänen haben einen extrem hohen Testosteronspiegel im Blut.", "place": "lab", "shot": "graphic", "actors": [],
              "graphic": {"type": "chart", "kicker": "WERTE", "value": "100%", "label": "TESTOSTERON"}},
             {"text": "Ein neugeborenes Hyänenbaby wiegt schon rund anderthalb Kilo.", "place": "savannah", "actors": []},
             {"text": "Rechne das mal auf den Menschen um: Das wäre ein sechs Kilo schweres Baby.", "place": "lab", "actors": [A("du", "think")]},
             {"text": "Kennst du ein Tier mit einer noch härteren Geburt?", "place": "savannah", "actors": [A("du", "point")]}]
        cast_ = {"du": {"shirt": "lila", "gender": "w", "hair": "ponytail"}, "hyena": {"kind": "hyena"}}
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Die Geburt bei der Fleckenhyäne: Warum das erste Baby so oft stirbt", "tiere", "", cast_)
        assert T[1].get("shot") == "graphic" and T[1]["graphic"].get("kicker") == "HORMONE", ("Hormon-Kurve heißt nicht KURS", T[1].get("graphic"))
        for sc_ in T:
            assert not [q for q in sc_.get("props") or [] if stage._pkey(q) == "scale"], ("keine Balkenwaage im Hyänen-Video", sc_.get("text"), sc_.get("props"))
            assert frame(sc_, cast_, 1.0).getbbox()
        H = [{"text": "Die allererste Geburt ist für eine Fleckenhyäne extrem lebensgefährlich.", "place": "savannah", "backdrop": {"sky": "day", "ground": "grass", "elements": ["mountains"]},
              "actors": [A("du", "shocked", pos="left"), A("hyena", pos="right")]},
             {"text": "Schon in den ersten Lebensstunden beginnen heftige Kämpfe um die Rangordnung.", "place": "savannah", "backdrop": {"sky": "day", "ground": "grass", "elements": []},
              "actors": [A("hyena_cub", "roar", pos="left")]},
             {"text": "Danach weitet sich das Gewebe, weshalb alle folgenden Geburten deutlich leichter fallen.", "place": "savannah", "actors": [A("hyena", "walk")]}]
        stage.direct(H, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(H))], "Die Geburt bei der Fleckenhyäne: Warum das erste Baby so oft stirbt", "tiere", "", cast_)
        assert all(stage.backdrop(h_) == "savannah" for h_ in H), ("Hyänen-Video spielt in der Savanne, nicht vor Bergen oder auf der Wiese", [stage.backdrop(h_) for h_ in H])
        k1_ = [str(a_.get("kind") or "") for a_ in H[1]["actors"]]
        assert k1_ == ["hyena_cub", "hyena_cub"] and all(a_.get("action") == "roar" for a_ in H[1]["actors"]), ("Kämpfe um die Rangordnung: zwei Junge", H[1]["actors"])
        for h_ in H:
            assert frame(h_, cast_, 1.0).getbbox()
        Dm = [{"text": "Das ist kaum breiter als dein eigener Daumen.", "place": "lab", "actors": [A("du", "point")]},
              {"text": "Ich drückte den Knopf zwanzig Mal.", "place": "lab", "actors": [A("du", "point")]}]
        stage.direct(Dm, [(0.0, 4.0), (4.0, 8.0)], "Die Geburt bei der Fleckenhyäne: Warum das erste Baby so oft stirbt", "tiere", "", cast_)
        assert Dm[0]["actors"][0]["action"] == "thumb" and Dm[1]["actors"][0]["action"] != "thumb", ("Daumen im Satz: die Figur hält den Daumen hoch", Dm[0]["actors"], Dm[1]["actors"])
        for t_ in (0.0, 0.3, 2.0):
            assert frame(Dm[0], cast_, t_).getbbox()
        B = [{"text": "Alles begann ganz harmlos.", "place": "livingroom", "actors": [A("du", "talk")]},
             {"text": "Die Temperatur im Zimmer stieg immer weiter an.", "place": "livingroom", "shot": "graphic", "actors": [], "graphic": {"type": "chart", "kicker": "DAX"}},
             {"text": "Der Kurs der Aktie schoss nach oben.", "place": "office", "shot": "graphic", "actors": [], "graphic": {"type": "chart", "kicker": "DAX"}},
             {"text": "Am Ende war alles gut.", "place": "livingroom", "actors": [A("du", "talk")]}]
        stage.direct(B, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(B))], "Ein heißer Tag", "fakten")
        ks_ = [(b.get("graphic") or {}).get("kicker") for b in B if b.get("shot") == "graphic"]
        assert "KURS" not in ks_[:1] and "DAX" not in ks_, ("Kurve ohne Geld-Bezug heißt nicht KURS", ks_)
    check("Prüfung 5.12.: Hormon-Kurve ohne KURS, keine Balkenwaage im Hyänen-Video", _hyena298)

    def _sleep301():                                             # Prüfung 5.12.2026, Video 301 „Vier Tage ohne Schlaf“: „96 STUNDEN WACH“ über dem Rekord „264 STUNDEN“, Figur saß zum Einnicken im Stehen auf einer Kiste,
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", **kw}      # noqa: E731 – lächelte den Geist an, das Gehirn grinste zu „Schäden für das Gehirn“
        cast_ = {"du": {"shirt": "lila", "gender": "m", "hair": "curly"}, "gehirn": {"kind": "brain"}, "geist": {"kind": "ghost"}}
        T = [{"text": "Am vierten Tag verlierst du den Kontakt zur realen Welt komplett.", "place": "bedroom", "actors": [A("du", "look_around", speaks=True)], "hud": "TAG 4 · 96 STUNDEN WACH"},
             {"text": "Der Weltrekord liegt übrigens bei zweihundertvierundsechzig Stunden ohne Schlaf.", "place": "bedroom", "shot": "graphic", "actors": [],
              "graphic": {"type": "number", "kicker": "WELTREKORD", "value": "266h", "label": "OHNE SCHLAF"}},
             {"text": "Dein Kopf nickt einfach kurz weg, selbst wenn du gerade läufst.", "place": "hallway", "actors": [A("du", "sleep", speaks=True)]},
             {"text": "Jetzt beginnt der Sekundenschlaf: Dein Gehirn schaltet sich für wenige Sekunden einfach ab.", "place": "bedroom", "actors": [A("gehirn", "sleep")]},
             {"text": "Am dritten Tag siehst du Dinge, die gar nicht da sind: echte Halluzinationen.", "place": "bedroom",
              "actors": [A("du", "shocked", emotion="shocked", speaks=True), A("geist", "float", kind="ghost")]},
             {"text": "Du fühlst dich also wie betrunken, obwohl du keinen Schluck getrunken hast.", "place": "bedroom", "actors": [A("du", "sway", emotion="worried", speaks=True)]},
             {"text": "Weil die gesundheitlichen Schäden für das Gehirn einfach viel zu gefährlich sind.", "place": "bedroom", "actors": [A("du", "idle"), A("gehirn", "tremble", speaks=True)]}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Was in deinem Körper passiert, wenn du vier Tage nicht schläfst", "fakten", "", cast_)
        g1 = T[1].get("graphic") if T[1].get("shot") == "graphic" else None
        assert not g1 or "96" not in str(g1.get("kicker") or ""), ("über dem Rekord steht nicht die Ecken-Zeile mit einer anderen Stundenzahl", g1)
        d2 = T[2]["actors"][0]
        assert d2.get("action") == "idle" and d2.get("_doze") is True and T[2].get("shot") in ("", None), ("im Stehen eingenickt, nicht auf eine Kiste gesetzt", T[2])
        assert [a_.get("action") for a_ in T[3]["actors"] if a_.get("id") == "gehirn"] == ["sleep"], ("das Gehirn schläft ein", T[3]["actors"])
        acts4 = {a_.get("id"): a_ for a_ in T[4]["actors"]}
        assert acts4["du"].get("action") == "shocked" and acts4["du"].get("emotion") in ("shocked", "scared") and acts4["geist"].get("action") == "float", ("Schreck vor dem schwebenden Geist", T[4]["actors"])
        assert T[5]["actors"][0].get("action") == "sway", ("wie betrunken: die Figur schwankt", T[5]["actors"])
        assert [a_.get("emotion") for a_ in T[6]["actors"] if a_.get("id") == "gehirn"] == ["worried"], ("das Gehirn grinst nicht zu Schäden und Gefahr", T[6]["actors"])
        for sc_ in T:
            for t_ in (0.0, 0.6, 1.9):
                assert frame(sc_, cast_, t_).getbbox()
        l_ = [rig.pose_at("sway", t_, 4.0)[0].lean for t_ in (0.0, 0.4, 0.8, 1.2, 1.6, 2.0)]
        assert max(l_) > 8 and min(l_) < -8, ("Schwanken pendelt nach beiden Seiten", l_)
        a_im, b_im = frame(T[3], cast_, 1.0), frame({**T[3], "actors": [A("gehirn", "talk")]}, cast_, 1.0)
        assert a_im.tobytes() != b_im.tobytes(), "schlafendes Gehirn sieht anders aus als das wache"
    check("Prüfung 5.12.: Einnicken im Stehen, schlafendes Gehirn, Schreck vor dem Geist, Rekord ohne falsche Überschrift", _sleep301)

    def _bus280():                                               # Prüfung 3.12.2026, Video 280 „Die Kunst, im Bus komplett durchzudrehen“
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Aber der Sitznachbar atmete lauter als ein startender Jumbojet.", "place": "transit", "time": "day", "actors": [A("du", "shocked", pos="left"), A("mann", "pant", pos="right")]},
             {"text": "Also setzte ich meine Kopfhörer auf und drehte die Musik auf Anschlag.", "place": "transit", "time": "day", "actors": [A("du", hold="kopfhörer")], "shot": "close"},
             {"text": "Das Handy wurde plötzlich lebendig und verweigerte jede weitere Playlist.", "place": "transit", "time": "day", "actors": [A("du", "shocked", pos="left"), A("phone", "shake", pos="right")]},
             {"text": "Ein Mann packte seelenruhig eine komplette Salami aus und schnitt sie mit Taschenmesser.", "place": "transit", "time": "day", "actors": [A("mann")]},
             {"text": "Der Duft von Knoblauch und Verzweiflung legte sich wie Blei über den Gang.", "place": "transit", "time": "day", "actors": [A("du", "cower")]},
             {"text": "Der Busfahrer bremste so hart, dass alle Passagiere synchron nach vorne segelten.", "place": "transit", "time": "day", "shot": "event",
              "actors": [A("du", "fall", pos="left"), A("fahrer", "shocked", pos="right")]},
             {"text": "Doch die Türen blieben zu, weil der Automat streikte.", "place": "transit", "time": "day", "actors": [A("du", "shake", pos="left"), A("kasse", pos="right")]},
             {"text": "Der Automat meinte trocken: Fahrkarte bitte erst beim nächsten Mal.", "place": "transit", "time": "day", "props": ["kasse"], "actors": [A("du")]},
             {"text": "Ich holte tief Luft und beschloss, einfach einzuschlafen.", "place": "transit", "time": "day", "actors": [A("du", "sleep")]},
             {"text": "Im Hotel schlich ich leise über den Gang.", "place": "livingroom", "time": "day", "actors": [A("du", "walk")]}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Skurrile Situationen im Bus", "comedy")
        keys = lambda n: [stage._pkey(q) for q in T[n].get("props") or []]      # noqa: E731
        ids = lambda n: [str(a.get("id")) for a in T[n].get("actors") or []]    # noqa: E731
        pl = lambda n: stage.places.resolve(stage.backdrop(T[n]))               # noqa: E731
        assert all(pl(n) == "transit" for n in range(9)), ("alles spielt im Bus – „über den Gang“ ist kein Flur", [pl(n) for n in range(9)])
        assert pl(9) == "hallway", ("im Hotel ist der Gang der Flur", pl(9))
        assert not [a for a in T[1]["actors"] if a.get("wear") == "headphones" and "kopfh" in str(a.get("hold") or "").lower()], "Kopfhörer nicht doppelt"
        assert ids(2) == ["du"] and ids(6) == ["du"], ("Handy und Automat sind keine Menschen", ids(2), ids(6))
        assert [a.get("hold") for a in T[3]["actors"] if a.get("id") == "mann"] == ["salami"] and not T[3].get("crowd"), ("der Mann hält die Salami", T[3]["actors"], T[3].get("crowd"))
        assert "fahrer" not in ids(5) and T[5].get("shot") != "event", ("Busfahrer steht nicht im Gang, keine Ereignis-Einstellung im Bus", ids(5), T[5].get("shot"))
        assert "busdoor" in keys(6) and "door" not in keys(6), ("Bustür statt Zimmertür", keys(6))
        assert "ticketbox" in keys(7) and ids(7) == ["du"], ("Fahrkartenautomat im Bild", keys(7), ids(7))
        cast_ = {"du": {"shirt": "grün", "hair": "curly", "gender": "w"}}
        looks = []
        for n in (0, 3):
            acts_ = stage._prepare(T[n], cast_)[3]
            looks.append(acts_[ids(n).index("mann")]["look"])
        assert looks[0] == looks[1] and not looks[0].fem, ("der Mann sieht in jeder Szene gleich aus und ist ein Mann", looks)
        assert len(stage._prepare({"place": "transit", "actors": [A("du"), A("phone"), A("bus")]}, cast_)[3]) == 1, "Dinge ohne Besetzung sind keine Figuren"
        assert len(stage._prepare({"place": "street", "actors": [A("du"), A("bus", kind="robot")]}, cast_)[3]) == 2, "mit eigener Art bleibt die Figur"
        for sc_ in T[:9]:
            for t_ in (0.1, 1.2):
                assert frame(sc_, cast_, t_).getbbox()
        for k_ in ("salami", "ticketbox", "busdoor"):
            assert frame({"place": "transit", "actors": [{"id": "du", "pos": 300}], "props": [{"type": k_}]}).getbbox()
            assert frame({"shot": "insert", "props": [{"type": k_}]}).getbbox()
    def _bus281():                                               # erster Neubau (Video 281, verworfen): Tischchen im Bus, Salami fehlt beim Schneiden, Oma schnarcht hellwach, Türrahmen hinter der Bustür
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Meine kurze Busfahrt ist gerade komplett eskaliert.", "place": "transit", "time": "day", "weather": "steam", "props": ["knoblauch"], "actors": [A("du", "cower")]},
             {"text": "Ein Mann packt seelenruhig eine komplette Salami aus.", "place": "transit", "time": "day", "actors": [A("mann")]},
             {"text": "Er schneidet sie gemütlich mit einem großen Taschenmesser.", "place": "transit", "time": "day", "actors": [A("mann", "talk")]},
             {"text": "Der intensive Knoblauchduft zieht sofort durch den ganzen Bus.", "place": "transit", "time": "day", "weather": "steam", "props": ["knoblauch"], "actors": [A("du", "cower")]},
             {"text": "Eine Oma schnarcht extrem laut auf dem Sitz neben mir.", "place": "transit", "time": "day", "actors": [A("oma", "talk", pos="right"), A("du", "sit", pos="left")]},
             {"text": "An meiner Haltestelle bleiben die Türen eiskalt geschlossen.", "place": "transit", "time": "day", "props": ["türrahmen", "door"], "actors": [A("du", "point")]},
             {"text": "Ich setze mich einfach hin und schlafe tief ein.", "place": "transit", "time": "day", "actors": [A("du", "sit")]}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Eine völlig eskalierende Busfahrt", "comedy")
        keys = lambda n: [stage._pkey(q) for q in T[n].get("props") or []]      # noqa: E731
        act = lambda n, i: next((a for a in T[n].get("actors") or [] if a.get("id") == i), {})    # noqa: E731
        assert not keys(0) and not keys(3) and not T[0].get("weather") and T[3].get("weather") == "steam", ("kein Tischchen mit Knoblauch im Bus; Dampf nur beim Duft", keys(0), keys(3), T[0].get("weather"), T[3].get("weather"))
        assert act(1, "mann").get("hold") == "salami" and act(2, "mann").get("hold") == "salami", ("die Salami bleibt beim Schneiden in der Hand", T[2].get("actors"))
        assert act(4, "oma").get("_doze") and act(4, "oma").get("action") == "sit" and not act(4, "du").get("_doze"), ("die Oma schläft im Sitzen", T[4].get("actors"))
        assert keys(5) == ["busdoor"], ("nur die Bustür", keys(5))
        assert act(6, "du").get("_doze") and act(6, "du").get("action") == "sit", ("eingeschlafen im Sitzen", T[6].get("actors"))
        pr_ = stage._prepare(T[6], {"du": {"shirt": "blau"}})[3]
        assert pr_[0].get("doze"), "Schlaf-Kennzeichen kommt beim Zeichnen an"
        for sc_ in T:
            assert frame(sc_, {"du": {"shirt": "blau"}}, 0.6).getbbox()
    def _bus282():                                               # zweiter Neubau (Video 282, verworfen): Glasscheibe, Motor und Stuhl im Bus, Salami vor dem Gesicht, Wurst allein im Bild
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Ein Mann packt seelenruhig eine komplette Salami aus.", "place": "transit", "time": "day", "shot": "insert", "props": ["salami"], "actors": [A("mann", "look_around")]},
             {"text": "Der Mann bietet mir grinsend eine Scheibe Salami an.", "place": "transit", "time": "day", "props": ["glasscheibe"], "actors": [A("mann", "wave", pos="right"), A("du", "shocked", pos="left")]},
             {"text": "Ihr Schnarchen übertönt sogar den Motor.", "place": "transit", "time": "day", "props": ["engine"], "actors": [A("oma", "sit")]},
             {"text": "Ich setze mich hin und schlafe einfach ein.", "place": "transit", "time": "day", "props": ["stuhl"], "actors": [A("du", "sit")]},
             {"text": "Neben mir steht ein riesiger Koffer im Gang.", "place": "transit", "time": "day", "props": ["koffer"], "actors": [A("du", "talk")]}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Eine völlig eskalierende Busfahrt", "comedy")
        keys = lambda n: [stage._pkey(q) for q in T[n].get("props") or []]      # noqa: E731
        act = lambda n, i: next((a for a in T[n].get("actors") or [] if a.get("id") == i), {})    # noqa: E731
        assert T[0].get("shot") != "insert" and act(0, "mann").get("hold") == "salami" and not keys(0), ("der Mann packt die Salami aus – kein Bild der Wurst allein", T[0].get("shot"), T[0].get("actors"), keys(0))
        assert act(1, "mann").get("hold") == "salami" and act(1, "mann").get("action") in ("talk", "idle") and not keys(1), ("Scheibe Salami ist keine Glasscheibe; Salami nicht vors Gesicht", T[1].get("actors"), keys(1))
        assert not keys(2) and not keys(3), ("kein Motor und kein Stuhl im Gang", keys(2), keys(3))
        look_ = stage._prepare({"place": "transit", "actors": [A("du"), A("oma", "sit")]}, {"du": {"shirt": "blau"}})[3][1]["look"]
        assert look_.fem, "Oma ist eine Frau"
        for sc_ in T:
            assert frame(sc_, {"du": {"shirt": "blau"}}, 0.6).getbbox()
    def _bus283():                                               # dritter Neubau (Video 283, verworfen): die ganze Busgeschichte spielte im Park
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Drei Typen von Mitmenschen machen jede Busfahrt zum Albtraum.", "place": "park", "time": "day", "actors": [A("du", "talk")], "crowd": "walk"},
             {"text": "Es begann ganz harmlos an einer stinknormalen Haltestelle.", "place": "park", "time": "day", "actors": [A("du")]},
             {"text": "Kandidat Nummer eins setzt sich neben mich und packt eine riesige Salami aus.", "place": "park", "time": "day", "actors": [A("du", "sit", pos="left"), A("salami_mann", "sit", pos="right")]},
             {"text": "Der ganze Bus riecht binnen vier Sekunden wie eine alte Räucherkammer.", "place": "park", "time": "day", "actors": [A("du", "cower")]},
             {"text": "Ich bin einfach schreiend ausgestiegen.", "place": "street", "time": "day", "actors": [A("du", "run")]}]
        topic_ = "Eine völlig eskalierende Busfahrt mit nervigen Mitmenschen Busfahrt des Grauens: Wie mein Tag völlig eskalierte"
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], topic_, "comedy")
        pl = lambda n: stage.places.resolve(stage.backdrop(T[n]))               # noqa: E731
        assert [pl(n) for n in (0, 2, 3)] == ["transit"] * 3, ("die Busgeschichte spielt im Bus", [pl(n) for n in range(5)])
        assert pl(1) != "transit" and pl(4) != "transit", ("Haltestelle und Aussteigen sind draußen", pl(1), pl(4))
        assert T[0].get("crowd") != "walk", ("im Bus geht die Menge nicht spazieren", T[0].get("crowd"))
        P = [{"text": "Im Park füttere ich die Enten.", "place": "park", "time": "day", "actors": [A("du", "talk")]}, {"text": "Dann gehe ich nach Hause.", "place": "park", "time": "day", "actors": [A("du", "walk")]},
             {"text": "Die Sonne scheint.", "place": "park", "time": "day", "actors": [A("du")]}, {"text": "Alles ist ruhig.", "place": "park", "time": "day", "actors": [A("du")]}]
        stage.direct(P, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(P))], "Ein Tag im Park", "comedy")
        assert stage.places.resolve(stage.backdrop(P[0])) == "park", "ohne Bus-Thema bleibt der Park ein Park"
        for sc_ in T:
            assert frame(sc_, {"du": {"shirt": "blau"}}, 0.6).getbbox()
    check("Prüfung 3.12. (Video 283): Busgeschichte spielt im Bus, nicht im Park", _bus283)

    def _duell284():                                             # Video 284 „Streaming-Influencer gegen Kino-Betreiber“: derselbe Junge spielte beide, Europakarte zu „Euro“, Regen im Büro, Uhr über dem Kinoboden
        from .. import writer
        A = lambda i, act="idle", **kw: {"id": i, "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        C = {"streamer": {"shirt": "rot", "hair": "curly"}, "kinochef": {"shirt": "blau", "hair_color": "grau"}}
        T = [{"text": "Wer verdient im harten Mediengeschäft wirklich mehr?", "who": ["streamer", "kinochef"], "place": "office", "time": "day", "actors": [A("du", "think")]},
             {"text": "Der Streamer arbeitet im Homeoffice und hat fast null Fixkosten.", "who": ["streamer"], "place": "livingroom", "time": "day", "actors": [A("du", "sit")]},
             {"text": "Zehntausend Abos bringen brutto fünfzigtausend Euro Umsatz im Monat.", "who": ["streamer"], "place": "office", "time": "day", "actors": [],
              "overlay": {"type": "counter", "label": "MONATS-UMSATZ", "value": 50000, "unit": "EUROPÄISCHE WÄHRUNG"}},
             {"text": "Der Zeitaufwand ist beim Kino rund um die Uhr, sieben Tage die Woche.", "who": ["kinochef"], "place": "cinema", "time": "night", "actors": [A("du", "shake")], "props": ["clock"]},
             {"text": "Das Kino bleibt trotz allem ein echtes Gebäude mit bleibendem Wert.", "who": ["streamer"], "place": "cinema", "time": "day", "actors": [A("du", "walk")]},
             {"text": "Der Haken beim Influencer, ein Bann zerstört die gesamte Existenz in Sekunden.", "who": ["streamer"], "place": "office", "time": "night", "weather": "storm", "actors": [A("du", "shocked")]},
             {"text": "Am Ende gewinnt der Streaming-Star klar das finanzielle Duell.", "who": ["streamer"], "place": "office", "time": "day", "actors": [A("du", "jump")]}]
        for s_ in T:
            writer.role_actors(s_, C, [w for w in s_.get("who") or [] if w in C][:2])
        ids = lambda n: [a["id"] for a in T[n]["actors"]]         # noqa: E731
        assert ids(0) == ["streamer", "kinochef"], ("der erste Satz stellt beide vor", ids(0))
        assert ids(1) == ["streamer"] and ids(3) == ["kinochef"], ("jede Rolle ihre eigene Figur", ids(1), ids(3))
        assert ids(4) == ["kinochef"], ("„Das Kino bleibt“: der Satz entscheidet, nicht ein falsches who", ids(4))
        D = [{"text": "Du gehst ins Kino.", "who": ["du"], "actors": [A("du")]}]
        writer.role_actors(D[0], {"du": {"shirt": "blau"}, "tom": {"shirt": "rot"}}, ["du"])
        assert D[0]["actors"][0]["id"] == "du", "ist „du“ besetzt, bleibt die Hauptfigur"
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Streaming-Influencer gegen Kino-Betreiber: Wer verdient mehr?", "vergleich")
        g = stage.auto_graphic("50000 EUROPÄISCHE WÄHRUNG MONATS-UMSATZ. Zehntausend Abos bringen brutto fünfzigtausend Euro Umsatz im Monat.")
        assert not g or g.get("type") != "map", ("Euro ist keine Europakarte", g)
        assert not any((s_.get("graphic") or {}).get("type") == "map" for s_ in T), "keine Europakarte im Geld-Duell"
        assert not any(str((q.get("type") if isinstance(q, dict) else q) or "") == "clock" for q in T[3].get("props") or []), ("„rund um die Uhr“ ist keine Wanduhr", T[3].get("props"))
        assert not T[5].get("weather"), ("im Büro regnet es nicht", T[5].get("weather"))
        assert stage.places.resolve(T[5].get("place")) == "office", ("„zerstört die Existenz“ ist eine Redensart, keine Trümmerlandschaft", T[5].get("place"))
        assert stage._hint("Das Erdbeben zerstört die halbe Stadt.") == "ruins", "echte Zerstörung bleibt eine Ruine"
        assert stage.places.resolve(T[1].get("place")) == "livingroom", ("das Homeoffice des Streamers liegt nicht im Kino des Gegners", T[1].get("place"))
        for sc_ in T:
            assert frame(sc_, C, 0.6).getbbox()
        # Video 285 (1. Neubau): Streamer an der Kinokasse, Streamer schläft im Bett zu „sitzt acht Stunden vor der Kamera“, nur einer im Hook
        V = [{"text": "Streamer gegen Kinobetreiber im ultimativen Einkommensvergleich.", "place": "cinema", "actors": [A("kinochef", "jump")]},
             {"text": "Der Streamer verdient an Abos.", "place": "livingroom", "actors": [A("streamer", "talk")]},
             {"text": "Der Kinobetreiber: Eine Kinokarte kostet im Schnitt rund zehn Euro.", "place": "cinema", "actors": [A("streamer", "walk")]},
             {"text": "Beispielrechnung: Achttausend Besucher im Monat bringen achtzigtausend Euro an der Kasse.", "place": "cinema", "actors": [A("streamer", "walk")]},
             {"text": "Der Haken beim Streamer: Er sitzt oft acht Stunden am Stück vor der Kamera, auch am Wochenende.", "place": "bedroom", "actors": [A("streamer", "sleep")]},
             {"text": "Zu wem würdest du gehen?", "place": "livingroom", "actors": [A("streamer", "point", pos="left"), A("kinochef", "point", pos="right")]}]
        writer.duel_roles(V, C)
        vid = lambda n: [a["id"] for a in V[n]["actors"]]         # noqa: E731
        assert sorted(vid(0)) == ["kinochef", "streamer"], ("im Hook stehen beide", vid(0))
        assert vid(1) == ["streamer"] and vid(2) == ["kinochef"] and vid(3) == ["kinochef"], ("die zuletzt genannte Rolle gilt weiter", vid(1), vid(2), vid(3))
        assert vid(4) == ["streamer"] and len(vid(5)) == 2, (vid(4), vid(5))
        N = [{"text": "Tom gegen Mia.", "actors": [A("tom")]}, {"text": "Mia lacht.", "actors": [A("tom")]}]
        writer.duel_roles(N, {"du": {"shirt": "blau"}, "tom": {"shirt": "rot"}, "mia": {"shirt": "gelb"}})
        assert [a["id"] for a in N[1]["actors"]] == ["tom"], "mit Hauptfigur „du“ in der Besetzung bleibt alles, wie es ist"
        stage.direct(V, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(V))], "Streamer gegen Kinobetreiber: Wer verdient wirklich mehr?", "vergleich")
        assert V[4]["actors"][0].get("action") != "sleep" and stage.places.resolve(V[4].get("place")) != "bedroom", ("wer vor der Kamera sitzt, schläft nicht im Bett", V[4]["actors"], V[4].get("place"))
        Z = [{"text": "Abends bin ich müde und schlafe sofort ein.", "place": "bedroom", "time": "night", "actors": [A("du", "sleep")]}]
        stage.direct(Z, [(0, 4.0)], "Mein Tag", "comedy")
        assert Z[0]["actors"][0].get("action") == "sleep", "wer schläft, schläft weiter"
        for sc_ in V:
            assert frame(sc_, C, 0.6).getbbox()
    def _eis287():                                               # Video 287 „Siebzig Jahre im Gletscher eingefroren“: die Figur stand nie im Eis, leere Bilder, Turnschuh statt Stiefel im Eis, Funk-Tafel abgeschnitten
        G = {"sky": "day", "ground": "ice", "elements": ["glacier"]}
        A = lambda act="freeze", **kw: {"id": "du", "action": act, "emotion": "", "emote": "?", "pos": "center", "speaks": True, **kw}      # noqa: E731
        mk = lambda: [                                                                                                                   # noqa: E731
            {"text": "Siebzig Jahre im ewigen Eis eingefroren und plötzlich wieder da.", "place": "snow", "time": "day", "weather": "cold", "props": ["ice"], "actors": [A(emotion="shocked", emote="!")], "mood": "tense"},
            {"text": "Aber was passiert in den ersten Sekunden im eisigen Gletscher?", "place": "mountain", "backdrop": dict(G), "time": "day", "weather": "cold", "actors": [A("shiver", emotion="scared")], "mood": "tense"},
            {"text": "Das Herz schlägt langsamer, bis der Puls fast komplett stoppt.", "place": "mountain", "backdrop": dict(G), "time": "day", "weather": "cold", "props": ["herz"], "actors": [A()], "mood": "tense"},
            {"text": "Dabei zerstören die wachsenden Eiskristalle von innen jede einzelne Zelle.", "place": "mountain", "backdrop": dict(G), "time": "day", "weather": "cold", "shot": "event", "mood": "scary"},
            {"text": "Nach zehn Tagen bist du komplett konserviert wie ein prähistorischer Fund.", "place": "mountain", "backdrop": dict(G), "time": "day", "weather": "cold", "props": ["ice"], "actors": [A()],
             "overlay": {"type": "counter", "label": "TAGE IM EIS", "value": 10, "unit": "TAGE"}},
            {"text": "Und so vergehen die Jahre, während der Gletscher Zentimeter für Zentimeter wandert.", "place": "mountain", "backdrop": dict(G), "time": "day", "actors": [A("think")]},
            {"text": "Nach zehn Jahren schiebt der Druck des Eises den Körper weiter nach unten.", "place": "mountain", "backdrop": dict(G), "time": "day", "shot": "event", "overlay": {"type": "card", "text": "10 JAHRE"}},
            {"text": "Nach dreißig Jahren ist dein Name längst vergessen und die Welt hat sich komplett verändert.", "place": "street", "time": "day", "crowd": "walk"},
            {"text": "Nach fünfzig Jahren presst das Eis den Körper an eine steile Felskante im Tal.", "place": "mountain", "backdrop": dict(G), "time": "day", "props": ["rock"], "shot": "event"},
            {"text": "Nach siebzig Jahren schmilzt der Gletscher durch den Klimawandel schneller als je zuvor.", "place": "mountain", "backdrop": {"sky": "day", "ground": "rock", "elements": ["glacier", "river"]}, "time": "day",
             "actors": [A("look_around", emotion="worried")], "overlay": {"type": "counter", "label": "70 JAHRE", "value": 70, "unit": "JAHRE"}},
            {"text": "Plötzlich schauen deine gefrorenen Stiefel aus der grauen Schmelzwasserfront heraus.", "place": "mountain", "backdrop": {"sky": "day", "ground": "rock", "elements": ["glacier", "river"]}, "time": "day",
             "props": ["schuh"], "shot": "insert"},
            {"text": "Wanderer entdecken den mumifizierten Körper und alarmieren sofort die Bergwacht.", "place": "mountain", "backdrop": {"sky": "day", "ground": "rock", "elements": ["mountains", "glacier"]}, "time": "day",
             "actors": [A("point", emotion="shocked", emote="!")], "shot": "graphic", "graphic": {"type": "radio", "kicker": "BERGWACHT", "text": "EINSATZ AM GLETSCHER"}},
            {"text": "Du denkst, der Körper zerfällt sofort. Falsch, er blieb wie in der Zeit eingefroren.", "place": "mountain", "backdrop": dict(G), "time": "day", "weather": "cold", "props": ["ice"], "actors": [A()]}]
        V = mk()
        topic = "Was wäre, wenn du für 70 Jahre in einem Gletscher eingefroren wärst? Siebzig Jahre im Gletscher eingefroren"
        assert stage.ice_human(V, topic), "Mensch im Gletscher erkannt"
        stage.direct(V, [(i * 4.4, i * 4.4 + 4.4) for i in range(len(V))], topic, "whatif")
        iced = [next((a.get("_iced") for a in sc_.get("actors") or [] if isinstance(a, dict) and a.get("_iced")), "") for sc_ in V]
        assert iced[0] == "block" and iced[1] == "" and iced[2] == "", ("im Hook im Eis, davor lebendig und frierend", iced)
        assert not any(stage._pkey(q).replace("lib_", "") == "herz" for q in V[2].get("props") or []), ("kein loses Herz auf dem Eis", V[2].get("props"))
        assert all(iced[n_] == "block" for n_ in (3, 4, 5, 6, 8, 12)), ("nach dem Einfrieren steht die Figur in jedem Gletscher-Bild im Eisblock", iced)
        assert all(not a.get("emote") and a.get("action") == "freeze" for n_ in (3, 4, 5, 6, 8, 12) for a in V[n_]["actors"]), "im Eis kein Fragezeichen, kein Nachdenken"
        assert iced[7] == "" and not V[7].get("actors"), ("die Stadt bleibt, wie sie ist", V[7].get("actors"))
        assert iced[9] == "melt" and not str(V[9]["overlay"].get("label") or ""), ("schmelzender Block, Zähler ohne doppelte Zeile", iced[9], V[9]["overlay"])
        assert [stage._pkey(q) for q in V[10]["props"]] == ["boots_ice"] and V[10]["shot"] == "event" and not V[10]["actors"], ("Stiefel ragen aus dem Eis – kein Turnschuh vor leerem Grund", V[10])
        assert [a["id"] for a in V[11]["actors"]] == ["_wanderer"] and V[11]["shot"] != "graphic" and [stage._pkey(q) for q in V[11]["props"]] == ["boots_ice"], ("ein Wanderer findet die Stiefel", V[11])
        assert len({(sc_.get("shot"), str((sc_.get("actors") or [{}])[0].get("pos"))) for sc_ in V[3:7]}) >= 2, "nicht viermal dasselbe Bild"
        cast = {"du": {"shirt": "blau", "hair": "curly", "gender": "w"}}
        a_ = frame(V[4], cast, 1.0).convert("RGB")
        b_ = frame(dict(V[4], actors=[dict(V[4]["actors"][0], _iced="")]), cast, 1.0).convert("RGB")
        from PIL import ImageChops
        bb = ImageChops.difference(a_, b_).getbbox()
        assert bb and bb[2] - bb[0] > 400 and bb[3] - bb[1] > 600, ("der Eisblock umschließt die ganze Figur", bb)
        for sc_ in V:
            assert frame(sc_, cast, 0.6).getbbox()
        W = [{"text": "Wenn die Ostsee zufriert, stecken Schiffe im Eis fest.", "place": "icesea"}, {"text": "Du stehst am Ufer und frierst."}, {"text": "Das Eis ist dick."}, {"text": "Im Gletscher ist es kalt."}]
        assert not stage.ice_human(W, "Was passiert, wenn die Ostsee zufriert?") and not stage.ice_human(V, "Der Waldfrosch friert im Eis ein"), "Meer und Frosch sind kein Mensch im Gletscher"
        g_ = stage.graphics.clean({"type": "radio", "kicker": "BERGWACHT", "text": "EINSATZ AM GLETSCHER"})
        assert frame({"shot": "graphic", "graphic": g_, "place": "mountain"}, cast, 1.0).getbbox()
    def _spuk289():                                              # Video 289 „Vier unheimliche Regeln für das verlassene Nachbarhaus“: freundliches Haus mit Passanten, im Flur lauerte nichts, Kerze brannte weiter, Schnee im Flur
        A = lambda act="talk", **kw: {"id": "du", "action": act, "emotion": "scared", "emote": "", "pos": "center", "speaks": True, **kw}      # noqa: E731
        H = lambda text, **kw: {"text": text, "place": "hallway", "time": "night", "mood": "scary", **kw}                                    # noqa: E731
        V = [{"text": "Das verlassene Haus am Ende der Straße birgt vier tödliche Geheimnisse.", "place": "street", "time": "night", "props": ["house"], "actors": [A()], "mood": "scary",
              "backdrop": {"sky": "night", "ground": "road", "elements": ["houses"]}, "overlay": {"type": "card", "text": "VIER REGELN"}},
             H("Wer nachts die Tür öffnet, bricht die erste und wichtigste Regel.", props=["door"], actors=[A("point")], overlay={"type": "note", "title": "REGEL #1", "text": "Tür geschlossen lassen"}),
             H("Du denkst, Licht schützt dich? Falsch, denn im Dunkeln lauert etwas auf den Schein.", props=["flashlight"], shot="event", weather="dark"),
             H("Die Wände hören mit und plappern jedes Wort sofort nach.", props=["house"], shot="event"),
             H("Viertens darfst du niemals vor Sonnenaufgang nach hinten schauen.", actors=[A("look_around", emote="?")], overlay={"type": "note", "title": "REGEL #4", "text": "Nicht umdrehen"}),
             H("Egal wie nah die kalten Schritte hinter dir im Flur klingen.", actors=[A("cower")], shot="event"),
             H("Wird Teil des Hauses und zieht niemals wieder aus.", props=["house"], actors=[A("freeze")], shot="event"),
             H("Dunkle Schatten bewegen sich plötzlich in jeder Ecke.", shot="event"),
             H("Ein kalter Windstoß bläst die Kerze sofort aus.", props=["candle"], shot="insert", mood="tense"),
             H("Außer den Gestalten, die jetzt laut in der Finsternis kichern.", shot="event", weather="dark"),
             H("Deine Hand zittert beim Greifen nach der eisernen Türklinke.", props=["door"], actors=[A("tremble")], shot="close"),
             H("Plötzlich packt dich eine eiskalte Hand von hinten.", actors=[A("shocked")], weather="cold"),
             H("Und jetzt hörst du leise Schritte hinter dir im Flur.", shot="event")]
        topic = "Vier unheimliche Regeln für das Überleben im verlassenen Nachbarhaus, die du nachts niemals brechen darfst Vier unheimliche Regeln für das verlassene Nachbarhaus"
        assert stage.spook_house(V, topic), "Spukhaus erkannt"
        stage.direct(V, [(i * 3.8, i * 3.8 + 3.8) for i in range(len(V))], topic, "grusel")
        pk = lambda n_: [stage._pkey(q) for q in V[n_].get("props") or []]                                                                   # noqa: E731
        kinds = lambda n_: [str(a.get("kind") or "") for a in V[n_].get("actors") or []]                                                     # noqa: E731
        assert pk(0) == ["spukhaus"] and not V[0].get("crowd") and V[0].get("_no_insert"), ("das verlassene Haus ist ein Spukhaus, ohne Passanten, ohne Schnitt auf ein Häuschen", V[0])
        assert kinds(2) == ["", "shade"] and V[2]["actors"][0].get("hold") == "flashlight", ("im Dunkeln lauert die Gestalt, die Figur hält die Lampe", V[2]["actors"])
        assert pk(3) == ["wall_eyes"], ("die Wände haben Augen – kein Haus im Flur", pk(3))
        assert kinds(4) == ["shade", ""] and V[4]["actors"][0]["pos"] < V[4]["actors"][1]["pos"], ("hinter der Figur steht die Gestalt", V[4]["actors"])
        assert pk(5) == ["footprints"] and V[5]["actors"][0]["pos"] > 700, ("Schritte hinter dir: Fußabdrücke kommen von links", V[5])
        assert V[6]["actors"][0].get("_ghost") is True and pk(6) == [], ("Teil des Hauses: fahl und durchsichtig, kein Haus im Flur", V[6])
        assert kinds(7).count("shade") == 2, ("Schatten in jeder Ecke", kinds(7))
        assert pk(8) == ["candle_out"] and V[8]["shot"] == "insert" and V[8]["mood"] == "scary", ("die Kerze erlischt vor dunklem Grund", V[8])
        assert kinds(9).count("shade") == 2 and all(a.get("action") == "laugh" for a in V[9]["actors"] if a.get("kind")), ("Gestalten kichern", V[9]["actors"])
        assert pk(10) == ["door_old"] and V[10]["actors"][0]["action"] == "point" and V[10]["shot"] == "" and not V[10].get("_door_open"), ("die Hand greift nach der Klinke der geschlossenen Tür", V[10])
        assert "shade" in kinds(11) and next(a for a in V[11]["actors"] if a.get("kind"))["action"] == "grab" and not V[11].get("weather"), ("eiskalte Hand von hinten – kein Schnee im Flur", V[11])
        assert pk(12) == ["footprints"] and "shade" in kinds(12), ("Schluss: Schritte und Gestalt hinter der Figur", V[12])
        assert kinds(1) == [""] and pk(1) == ["door"], ("Sätze ohne Spuk bleiben, wie sie sind", V[1])
        assert all(V[n_].get("_cam_flat") for n_ in (0, 2, 5, 7, 9, 12)), "Haus, Lauern, Schritte, Ecken, Kichern: die Kamera bleibt weit – nichts am Rand abgeschnitten (Video 290)"
        cast = {"du": {"shirt": "schwarz", "hair": "kurz", "gender": "m"}}
        for sc_ in V:
            for t_ in (0.3, 1.6):
                assert frame(sc_, cast, t_).getbbox()
        a_ = frame(V[8], cast, 0.4).convert("RGB")
        b_ = frame(V[8], cast, 2.0).convert("RGB")
        fl = lambda im: sum(1 for px in im.resize((108, 192)).getdata() if px[0] > 220 and 120 < px[1] < 200 and px[2] < 110)                # noqa: E731
        assert fl(a_) > 0 and fl(b_) == 0, ("die Flamme brennt erst und ist dann aus", fl(a_), fl(b_))
        for act_ in ("idle", "laugh", "grab"):
            for f_ in (1, -1):
                im_ = extras.creature("shade", 1.0, f_, 0.0, "", 1.0, act_)[0]
                bb_ = im_.getbbox()
                assert bb_ and bb_[0] > 0 and bb_[2] < im_.width, ("Schattengestalt ganz auf der Zeichenfläche", act_, f_, bb_)
        W = [{"text": "Das alte Haus meiner Oma ist gemütlich.", "place": "livingroom", "time": "day", "actors": [A()]}, {"text": "Im Flur hängen Bilder.", "place": "hallway", "time": "day"},
             {"text": "Schatten spenden die Bäume im Garten.", "place": "park", "time": "day"}]
        assert not stage.spook_house(W, "Besuch bei Oma"), "ein gewöhnliches Haus ist kein Spukhaus"
        stage.direct(W, [(i * 3.0, i * 3.0 + 3.0) for i in range(3)], "Besuch bei Oma", "comedy")
        assert not any(str(a.get("kind") or "") == "shade" for sc_ in W for a in sc_.get("actors") or [] if isinstance(a, dict)), "keine Schattengestalt bei Oma"
    check("Prüfung 4.12. (Video 289): Spukhaus – verlassenes Haus, Gestalten, Augen in der Wand, Schritte, Kerze erlischt, Hand von hinten", _spuk289)

    def _nacht318():                                             # Video 318 „Vier Dinge, die dein Gehirn nachts erfindet“: 72 s Herumstehen im Schlafzimmer, nichts Eingebildetes im Bild, nach „Licht an“ blieb es dunkel
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "scared", "emote": "", "pos": "center", "speaks": True, **kw}      # noqa: E731
        B = lambda text, **kw: {"text": text, "place": "bedroom", "time": "night", "mood": "scary", "actors": [A()], **kw}                   # noqa: E731
        V = [B("Du wachst mitten in der Nacht auf, und irgendetwas stimmt nicht.", actors=[A("shocked")]),
             B("Vier unheimliche Dinge erfindet dein Gehirn im Halbschlaf ganz allein.", shot="close", actors=[A("think")]),
             B("Nummer eins: Dein Kleiderschrank wird plötzlich zu einer lauernden Gestalt.", props=["schrank"], shot="insert", overlay={"type": "card", "text": "NUMMER EINS"}),
             B("Nummer zwei: Du hörst Schritte im Flur, obwohl du ganz allein in der Wohnung bist.", place="hallway", props=["door"], actors=[A("listen")], overlay={"type": "tag", "text": "DER FLUR"}),
             B("Nummer drei: das Gefühl, dass dich jemand aus der dunklen Ecke beobachtet.", actors=[A("walk", pos="offright", to="center")]),
             B("Nummer vier: Du willst dich bewegen, aber dein Körper gehorcht dir nicht.", actors=[A("freeze")], shot="close"),
             B("Manchmal wachst du auf, bevor die Sperre gelöst ist, und siehst sogar eine Gestalt neben dem Bett."),
             B("Mach das Licht an, und alle vier Dinge verschwinden sofort.", props=["glühbirne"], actors=[A("wave")]),
             B("Der Schrank ist wieder nur ein Schrank, und im Flur war nie jemand."),
             B("Dein Gehirn wollte dich bloß beschützen: Es schlägt lieber einmal zu oft Alarm.", shot="close"),
             B("Aber erst morgen. Denn heute Nacht wachst du wieder auf.", actors=[A("shocked")])]
        topic = "Vier unheimliche Dinge, die dein Gehirn erfindet, wenn du im Dunkeln aufwachst Vier Dinge, die dein Gehirn nachts erfindet"
        assert stage.night_wake(V, topic), "Aufwachen im Dunkeln erkannt"
        stage.direct(V, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(V))], topic, "grusel")
        pk = lambda n_: [stage._pkey(q).replace("lib_", "") for q in V[n_].get("props") or []]                                                                   # noqa: E731
        kinds = lambda n_: [str(a.get("kind") or "") for a in V[n_].get("actors") or []]                                                     # noqa: E731
        me = lambda n_: next(a for a in V[n_]["actors"] if not a.get("kind"))                                                               # noqa: E731
        lying = lambda n_: me(n_)["action"] == "sleep" and me(n_).get("_awake") is True and me(n_).get("_nophone") is True                   # noqa: E731
        assert me(0)["action"] == "sit" and kinds(0) == [""], ("schreckt hoch und sitzt im Bett – kein mannshohes Gehirn daneben", V[0]["actors"])
        assert kinds(1) == ["", "brain"] and V[1].get("_beside_bed") and V[1]["shot"] == "" and me(1)["action"] == "sit", ("das Gehirn erklärt neben dem Bett", V[1])
        assert (kinds(2), pk(2), lying(2), V[2]["shot"]) == (["", "shade"], ["schrank"], True, ""), (kinds(2), pk(2), lying(2),"der Schrank wird zur Gestalt – nicht nur ein Schrank vor blauem Grund", V[2])
        assert stage.places.resolve(V[3]["place"]) == "hallway" and pk(3) == ["footprints"] and not [a for a in V[3]["actors"] if not a.get("kind")] and not V[3].get("overlay"), ("Schritte im Flur: die Figur steht nicht selbst im Flur, kein Schild „DER FLUR“", V[3])
        assert pk(4) == ["wall_eyes"] and lying(4) and not me(4).get("to"), ("beobachtet: Augen in der Wand, die Figur liegt im Bett", V[4])
        assert lying(5) and V[5]["shot"] == "" and me(5)["emotion"] == "shocked", ("Schlafstarre: liegt starr im Bett, steht nicht im Zimmer", V[5])
        assert kinds(6) == ["", "shade"] and lying(6), ("Gestalt neben dem Bett", V[6])
        assert all(not V[n_].get("_lit") and V[n_]["time"] == "night" for n_ in range(7)), "vor dem Lichtschalter ist es dunkel"
        assert V[7].get("_lit") and V[8].get("_lit") and V[9].get("_lit") and "shade" not in kinds(7) + kinds(8) + kinds(9), ("Licht an: hell, nichts Eingebildetes mehr", V[7])
        assert pk(8) == ["schrank"] and me(8)["action"] == "point", ("nur ein Schrank: die Figur zeigt hin", V[8])
        assert kinds(9) == ["", "brain"] and me(9)["emotion"] == "happy", V[9]
        assert not V[10].get("_lit") and me(10)["action"] == "sit" and me(10)["emotion"] == "shocked", ("heute Nacht wieder: dunkel, schreckt hoch", V[10])
        assert all(sc_.get("_cam_flat") and sc_.get("_no_cut") for sc_ in V), "die Kamera bleibt weit – niemand am Bildrand abgeschnitten"
        cast = {"du": {"shirt": "schwarz", "hair": "kurz", "gender": "w"}}
        lum = lambda im: sum(im.convert("L").resize((54, 96)).getdata()) / (54 * 96)                                                          # noqa: E731
        for sc_ in V:
            for t_ in (0.3, 1.6):
                assert frame(sc_, cast, t_).getbbox()
        dark_, lit_ = frame(V[6], cast, 1.0), frame(V[7], cast, 1.0)
        assert lum(lit_) > lum(dark_) * 2.2, ("nach „Licht an“ ist das Zimmer hell", lum(dark_), lum(lit_))
        win = lit_.convert("RGB").crop((640, 460, 920, 700)).resize((1, 1)).getpixel((0, 0))
        assert win[2] < 150 and win[0] < 110, ("vor dem Fenster bleibt es Nacht", win)
        ph = frame(V[5], cast, 1.0).convert("RGB").crop((330, 880, 480, 990))                                                                # hier stünde das Handy der Wachliegenden
        assert not any(px[2] > 200 and px[0] < 190 and px[1] > 180 for px in ph.getdata()), "liegt wach im Bett ohne leuchtendes Handy"
        W = [{"text": "Nachts sortiert dein Gehirn Erinnerungen.", "place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "sleep"}]} for _ in range(4)]
        assert not stage.night_wake(W, "Was dein Gehirn im Schlaf macht"), "ein Schlaf-Video ist kein Aufwachen im Dunkeln"
        stage.direct(W, [(i * 3.0, i * 3.0 + 3.0) for i in range(4)], "Was dein Gehirn im Schlaf macht", "fakten")
        assert all(not a.get("_nophone") for sc_ in W for a in sc_.get("actors") or [] if isinstance(a, dict)), "wer schläft, schläft weiter"
        from .. import writer as w318
        L = ["Du wachst mitten in der Nacht auf.", "Nummer eins: der Schrank.", "Nummer zwei: Schritte.", "Etwa jeder Dreizehnte erlebt das mindestens einmal im Leben.", "Mach das Licht an."]
        assert not w318.list_trouble({"scenes": [{"text": t_} for t_ in L]}), "„jeder Dreizehnte“ ist ein Anteil, kein dreizehnter Punkt einer Strichliste"
        assert w318.list_trouble({"scenes": [{"text": t_} for t_ in ["Drei Fehler.", "Erster Fehler: a.", "Neunzehnter Fehler: b.", "Ende."]]}), "echte Strichliste weiter erkannt"
    check("Prüfung 8.12. (Video 318): Aufwachen im Dunkeln – Gestalt am Schrank, Schritte im Flur, Augen, Schlafstarre im Bett, Licht an", _nacht318)

    def _internet320():                                          # Video 320 „Internet 24h weg“: Weltkarte im ersten Bild wurde zur Straße mit Ampel, Geldautomat = Geldstapel, Flughafen = Bahnhof, GPS-Satz auf dem Mond
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "emote": "", "pos": "center", "speaks": True, **kw}           # noqa: E731
        B = lambda text, place, **kw: {"text": text, "place": place, "time": "day", "mood": "tense", "actors": [], "props": [], **kw}        # noqa: E731
        V = [B("Das weltweite Internet fällt für vierundzwanzig Stunden komplett aus.", "worldmap", props=["router"], shot="event"),
             B("Dein Stream bleibt stehen, und keine einzige Nachricht geht mehr raus.", "livingroom", actors=[A("look_around", hold="phone")]),
             B("Navis fallen aus, Flüge bleiben am Boden und Ampelschaltungen spielen verrückt.", "street", props=["trafficlight", "car"], shot="event", mood="panic", crowd="panic"),
             B("Also schnell zum Geldautomaten – doch auch der erreicht die Bank nicht mehr.", "street", actors=[A("walk", pos="offleft", to="center")], props=["money"]),
             B("Am Flughafen geht fast nichts mehr, denn Buchung und Check-in laufen über Netzwerke.", "station", actors=[A("look_around")], props=["plane"]),
             B("An nur einem Tag fielen weltweit mehr als fünftausend Flüge aus.", "street", shot="graphic", graphic={"type": "number", "value": "5.000+", "label": "FLÜGE GESTRICHEN"}),
             B("Dein Navi findet den Weg trotzdem, denn GPS kommt direkt vom Satelliten.", "street", actors=[A("point")], props=["car", "satellite"], mood="calm"),
             B("Deine beste Nachrichtenquelle ist jetzt ein Radio mit Batterien.", "kitchen", actors=[A("sit", hold="radio")], mood="calm"),
             B("Der Schaden ist trotzdem gewaltig.", "serverroom", shot="graphic", graphic={"type": "chart", "kicker": "WIRTSCHAFT"}),
             B("Nach zwölf Stunden fällt in ersten Metropolen stellenweise der Strom aus.", "street", shot="event", mood="scary"),
             B("Punkt vierundzwanzig Stunden später springen die Router plötzlich wieder an.", "livingroom", actors=[A("jump")], props=["router"], mood="happy"),
             B("Fast alle Daten zwischen den Kontinenten laufen durch Kabel am Meeresgrund.", "underwater", shot="event", mood="calm"),
             B("Sie sind zusammen über eineinhalb Millionen Kilometer lang.", "underwater", shot="graphic", graphic={"type": "number", "value": "1,5 MIO.", "label": "KILOMETER SEEKABEL"}, mood="calm"),
             B("Die gute Nachricht: Einen Hauptschalter für das weltweite Netz gibt es nicht.", "worldmap", shot="event", mood="happy"),
             B("Wie lange würdest du ohne Netz durchhalten?", "livingroom", actors=[A("think", emote="?")], shot="close", mood="calm")]
        topic = "Was wäre, wenn das weltweite Internet für 24 Stunden komplett ausfällt? Internet 24h weg: Das passiert am ersten Tag!"
        stage.direct(V, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(V))], topic, "whatif")
        rp = lambda n_: stage.places.resolve(stage.backdrop(V[n_])) if not isinstance(stage.backdrop(V[n_]), dict) else "custom"             # noqa: E731
        pk = lambda n_: [stage._pkey(q) for q in V[n_].get("props") or []]                                                                   # noqa: E731
        assert rp(0) == "worldmap" and not V[0].get("_cold_open"), ("„Das weltweite Internet fällt aus“ bleibt auf der Weltkarte – kein Vorgriff auf die Straße mit der Ampel", V[0])
        assert rp(3) == "street" and "geldautomat" in pk(3) and "money" not in pk(3), ("Geldautomat statt Geldstapel", V[3])
        assert rp(4) == "airport" and "plane" not in pk(4), ("am Flughafen – nicht am Bahnhof; das Flugzeug steht auf dem Vorfeld, keines fliegt", V[4])
        assert rp(6) not in ("space", "moon") and "satellite" in pk(6), ("GPS-Satz spielt auf der Erde, der Satellit steht am Himmel", V[6])
        assert "tv" not in pk(7) and next(a for a in V[7]["actors"] if not a.get("kind")).get("hold") == "radio", ("Radio als Nachrichtenquelle: kein Fernseher in der Küche", V[7])
        assert V[8].get("shot") == "graphic" and V[8]["graphic"].get("dark") is True, ("„Der Schaden ist gewaltig“: die Kurve fällt", V[8])
        assert V[9].get("dark_city") and not V[10].get("dark_city") and not V[13].get("dark_city"), "Strom weg → dunkel; „springen wieder an“ → wieder hell"
        assert rp(11) == "underwater" and pk(11) == ["seekabel"], ("Kabel am Meeresgrund: das Seekabel liegt im Bild", V[11])
        assert V[12].get("shot") == "graphic" and V[12]["graphic"]["value"] == "1,5 MIO.", ("„eineinhalb Millionen“ ist gesagt – die Grafik bleibt", V[12])
        assert rp(13) == "worldmap", ("zweites Kartenbild zum Schlusssatz: Grafik-Szenen und das erste Bild zählen nicht doppelt", V[13])
        assert V[0].get("_map_out") is True and not V[13].get("_map_out"), "Ausfall: die Lichter der Weltkugel erlöschen – beim Schlusssatz leuchten sie"
        lit_ = lambda im: sum(1 for px_ in im.convert("RGB").crop((140, 420, 940, 1220)).getdata() if px_[0] > 225 and px_[1] > 170 and px_[2] < 120)   # noqa: E731
        assert lit_(frame(V[0], None, 0.3)) > lit_(frame(V[0], None, 3.2)) * 3, "nach drei Sekunden sind die gelben Punkte aus"
        assert stage.spoken_number("1,5", "über eineinhalb Millionen Kilometer") and stage.spoken_number("2,5", "zweieinhalb Stunden") and not stage.spoken_number("1,5", "über zwei Millionen Kilometer")
        assert stage._hint("Die Sonde fliegt am Satelliten vorbei durchs Weltall.") == "space", "echte Weltraum-Sätze bleiben im All"
        cast = {"du": {"shirt": "lila", "gender": "w"}}
        for sc_ in V:
            assert frame(sc_, cast, 1.0).getbbox()
        for pl_ in ("airport", "substation"):
            assert stage.places.resolve(pl_) == pl_ and frame({"text": "x", "place": pl_, "time": "day", "actors": [A()], "props": []}, cast, 1.0).getbbox()
        assert stage.places.resolve("Flughafen") == "airport" and stage.places.resolve("Umspannwerk") == "substation"
        atm = frame({"text": "x", "place": "street", "time": "day", "actors": [], "props": [{"type": "geldautomat", "pos": 540}]}, cast, 0.1).convert("RGB").crop((440, 700, 640, 1250))
        assert sum(1 for px_ in atm.getdata() if px_[2] > 140 and px_[0] < 110) > 2000, "der Geldautomat steht blau im Bild"
        from .. import writer as w320
        T = ["Das Internet fällt aus."] + [f"Satz {n_} ist hier." for n_ in range(8)]
        assert len(w320.polish({"title": "t", "description": "d", "scenes": [{"text": t_} for t_ in T + ["Stell dir vor, eine globale Cyberattacke legt das Internet lahm."]]}, "x")["scenes"]) == 9, "der Einstieg steht nicht noch einmal am Schluss"
        assert len(w320.polish({"title": "t", "description": "d", "scenes": [{"text": t_} for t_ in T + ["Wie lange würdest du durchhalten?"]]}, "x")["scenes"]) == 10
    def _fahrer322():                                            # Video 322 „Autofahrer-Momente, die jeder hasst“: Figur stand 67 s neben dem Auto, rote Ampel an der Tankstelle, Einparken auf der Wiese
        A = lambda act="talk", **kw: {"id": "du", "action": act, "emotion": "", "emote": "", "pos": "center", "speaks": True, **kw}           # noqa: E731
        B = lambda text, place, **kw: {"text": text, "place": place, "time": "day", "mood": "tense", "actors": [A()], "props": [{"type": "car"}], **kw}   # noqa: E731
        V = [B("Vier peinliche Autofahrer-Momente, die absolut jeder fürchtet.", "auto_innen", actors=[A("shocked", hold="lenkrad")]),
             B("Moment Nummer eins: Du fährst an die Tankstelle.", "tankstelle"),
             B("Statt umzuparken ziehst du den Schlauch über das Dach wie ein Irrer.", "gasstation", mood="panic"),
             B("Nummer zwei: Du schüttelst an der roten Ampel beherzt deinen Kopf zur Musik.", "gasstation", actors=[A("shake", hold="lenkrad")]),
             B("Drittens: Das gefürchtete seitliche Einparken in eine extrem enge Lücke.", "parkplatz"),
             B("Falsch: Die Ampel wird grün und du würgst den Motor ab.", "street", actors=[A("freeze", hold="phone")]),
             B("Die Scheiben beschlagen sofort und du gerätst komplett ins Schwitzen.", "street", props=[{"type": "car"}, {"type": "lib_glasscheibe"}]),
             B("Am Ende gehst du lieber zu Fuß nach Hause.", "street", actors=[A("walk")])]
        stage.direct(V, [(k * 4.0, k * 4.0 + 4.0) for k in range(len(V))], "Vier peinliche Autofahrer-Momente, die jeder fürchtet Autofahrer-Momente, die jeder hasst", "comedy")
        pk = lambda n_: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q), str(q.get("type") if isinstance(q, dict) else q)) for q in V[n_].get("props") or []]   # noqa: E731
        rp = lambda n_: places.resolve(stage.backdrop(V[n_]))    # noqa: E731
        me = lambda n_: next(a for a in V[n_]["actors"] if a.get("id") == "du")   # noqa: E731
        assert rp(1) == "gasstation" and pk(1) == ["drivecar_parked"] and me(1).get("_incar") is None, ("an der Tankstelle steht die Figur neben dem geparkten Wagen", V[1])
        assert rp(2) == "gasstation" and pk(2) == ["drivecar_hose"] and V[2].get("mood") != "panic", ("Schlauch quer über dem Dach, keine Massenpanik", V[2])
        for n_, want in ((3, "drivecar_red"), (4, "drivecar_park"), (5, "drivecar_stall"), (6, "drivecar_fog")):
            assert rp(n_) == "street" and pk(n_) == [want], (f"Satz {n_}: {want} auf der Straße", V[n_].get("place"), pk(n_))
            assert me(n_).get("_incar") == extras.CAR_SEATS[0] and not me(n_).get("hold") and len(V[n_]["actors"]) == 1, (f"Satz {n_}: die Figur sitzt am Lenkrad, nichts in der Hand", V[n_]["actors"])
            pr_ = stage._prepare(dict(V[n_]), {"du": {"shirt": "rot"}})[3]
            assert abs(pr_[0]["x0"] - (560 + extras.CAR_SEATS[0])) < 4, "Fahrersitz"
        assert not any(k_.startswith("drivecar") and k_ in extras.SEATCARS for k_ in pk(7)) and me(7).get("_incar") is None, ("„zu Fuß“: nicht im Wagen", V[7])
        for n_ in range(len(V)):
            for tt_ in (0.4, 2.2):
                assert frame(dict(V[n_]), {"du": {"shirt": "rot"}}, tt_).size == (stage.W, stage.H)
        from PIL import Image
        for k_ in extras.SEATCARS + extras.PARKED_CARS + ("tankanzeige",):
            im_ = Image.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
            extras.draw_prop(im_, k_, 560, 1.0)
            assert im_.getbbox(), f"{k_} wird gezeichnet"
        car_ = Image.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
        extras.draw_prop(car_, "drivecar", 560, 1.0)
        assert car_.getpixel((560 + extras.CAR_SEATS[0], places.GROUND - 400))[3] < 120, "Scheibe des Privatwagens ist durchsichtig"
        fog_ = Image.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
        extras.draw_prop(fog_, "drivecar_fog", 560, 1.0)
        assert fog_.getpixel((560 + extras.CAR_SEATS[0], places.GROUND - 400))[3] > 180, "beschlagene Scheibe ist milchig"
        assert not stage.driver_story([{"text": "Fahrlehrer Ben gegen Pilot Max."}], "Fahrlehrer gegen Pilot"), "Berufe-Duell bleibt bei _job_story"
        assert not stage.driver_story([{"text": "Das Navi im Auto sagt, dass du zu Fuß gehen kannst."}], "Dein Smart Home streikt"), "ein Auto im Satz macht noch kein Autofahrer-Video"
    def _bug326():                                               # Video 326 „Zwei Bugs wurden zu Kult-Features“: ein Streifenwagen in der Einkaufsstraße statt Rammen, Fremde im Büro, kein Spiel im Bild
        A = lambda i, act="talk", **kw: {"id": i, "action": act, "emotion": "", "emote": "", "pos": "center", "speaks": True, **kw}           # noqa: E731
        B = lambda text, place, **kw: {"text": text, "place": place, "time": "day", "mood": "calm", "props": [], "actors": [], **kw}        # noqa: E731
        V = [B("Zwei der genialsten Gaming-Features waren eigentlich nur peinliche Programmierfehler.", "zimmer", actors=[A("held", "point")], props=["computer"]),
             B("Neunzehnhundertfünfundneunzig hieß das spätere GTA nämlich noch Race and Chase und war stinklangweilig.", "office", actors=[A("dev", "sit")], props=["computer"]),
             B("Doch plötzlich führte ein Fehler dazu, dass die Streifenwagen vollkommen durchdrehten.", "street", shot="event", props=["police"]),
             B("Statt die Regeln zu befolgen, rammten die Polizisten den Spieler aggressiv von der Straße.", "street", shot="event", props=["car"]),
             B("Das Team fand genau das großartig, und der Fehler durfte bleiben.", "office", actors=[A("dev", "cheer")], props=["computer"]),
             B("Das Ergebnis war neunzehnhundertsiebenundneunzig das erste Grand Theft Auto.", "zimmer", shot="graphic", graphic={"type": "number", "value": "1997", "label": "GTA"}),
             B("Seit neunzehnhunderteinundneunzig steht Street Fighter zwei in den Spielhallen.", "zimmer", actors=[A("held", "sit")], props=["tv"]),
             B("Die Entwickler wollten nur, dass schwierige Spezialangriffe für Anfänger leichter gelingen.", "office", actors=[A("dev", "point")], props=["computer"], crowd="cheer"),
             B("Er baute ein kurzes Zeitfenster ein, in dem Tastenfolgen nachgesehen wurden.", "office", crowd="walk"),
             B("So trifft Schlag auf Schlag, und der Gegner kann nicht mehr abwehren.", "zimmer", actors=[A("held", "talk")]),
             B("Die Combo war geboren, und heute gehört sie zu fast jedem Kampfspiel.", "zimmer", actors=[A("held", "jump")])]
        cast = {"held": {"shirt": "rot", "gender": "m"}, "dev": {"shirt": "grau", "gender": "m"}}
        topic = "Versteckte Programmierfehler, die zu Kult-Mechaniken wurden: Wie die Polizei in GTA und die Combos in Street Fighter 2 durch Zufall entstanden"
        assert stage.gamebug_story(V, f"{stage.topic_head(topic)} GTA und Street Fighter: Zwei legendäre Bugs wurden zu Kult-Features"), "Spiele-Geschichte erkannt"
        assert not stage.gamebug_story(V, "Vier Autofahrer-Momente, die jeder hasst"), "nur bei Spiele-Themen"
        stage.direct(V, [(k * 4.0, k * 4.0 + 4.0) for k in range(len(V))], f"{stage.topic_head(topic)} GTA und Street Fighter: Zwei legendäre Bugs wurden zu Kult-Features", "fakten", "", cast)
        gg = lambda n_: (V[n_].get("graphic") or {}) if V[n_].get("shot") == "graphic" else {}   # noqa: E731
        pk = lambda n_: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q), str(q.get("type") if isinstance(q, dict) else q)) for q in V[n_].get("props") or []]   # noqa: E731
        assert gg(2).get("sub") == "chase" and gg(2).get("label") in ("1", "2"), ("durchdrehende Streifenwagen als Spielbild", V[2])
        assert gg(3).get("sub") == "chase" and gg(3).get("label") in ("1", "2") and gg(3).get("label") != gg(2).get("label"), ("Rammen als Spielbild, nicht zweimal dasselbe", V[3])
        assert gg(5).get("type") == "number", ("Jahreszahl bleibt", V[5])
        assert places.resolve(stage.backdrop(V[6])) == "arcadehall" and "arcade" in pk(6) and len(V[6]["actors"]) == 1 and V[6]["actors"][0].get("action") != "sit", ("Spielhalle mit Automat", V[6])
        for n_ in (1, 4, 7, 8):
            assert not V[n_].get("crowd") and len(V[n_]["actors"]) == 1 and V[n_].get("shot") != "graphic", ("Entwickler allein im Büro, keine Fremden", n_, V[n_])
            assert "police" not in pk(n_) and "car" not in pk(n_), ("kein Auto im Büro", n_, V[n_])
        assert gg(9).get("sub") == "fight" and gg(9).get("label") == "1", ("Schlag auf Schlag als Spielbild", V[9])
        assert gg(10).get("sub") == "fight", ("Combo als Spielbild", V[10])
        assert graphics.clean({"type": "game", "sub": "chase", "label": "1"})["sub"] == "chase" and "arcade" in extras.PROPS and "arcadehall" in places.PLACES
        def px_count(sc_, t_, test, box=(0, 0, 1080, 1100)):
            im_ = frame(sc_, cast, t_).convert("RGB").crop(box)
            return sum(1 for q_ in im_.getdata() if test(q_))
        calm = {"text": "x", "place": "office", "time": "day", "actors": [], "shot": "graphic", "graphic": {"type": "game", "sub": "chase", "label": "0"}}
        wild = dict(calm, graphic={"type": "game", "sub": "chase", "label": "1"})
        yellow = lambda q_: q_[0] > 230 and 190 < q_[1] < 235 and q_[2] < 120    # noqa: E731
        assert px_count(calm, 1.0, yellow) > 8000, "gelbes Auto des Spielers im Bild"
        white = lambda q_: min(q_) > 225                                         # noqa: E731
        assert px_count(wild, 0.3, white, (240, 500, 840, 1100)) > px_count(calm, 0.3, white, (240, 500, 840, 1100)) * 1.5, "zwei Streifenwagen rammen (mehr Weiß um das gelbe Auto)"
        f0 = dict(calm, graphic={"type": "game", "sub": "fight", "label": "0"})
        f1 = dict(calm, graphic={"type": "game", "sub": "fight", "label": "1"})
        gold = lambda q_: q_[0] > 240 and 180 < q_[1] < 215 and q_[2] < 100      # noqa: E731
        assert px_count(f1, 1.2, gold, (200, 280, 880, 440)) > 1500 and px_count(f0, 1.2, gold, (200, 280, 880, 440)) < 200, "Treffer-Zähler nur bei Schlag auf Schlag"
        hall = frame({"text": "x", "place": "arcadehall", "time": "day", "actors": [{"id": "held", "action": "point", "pos": 330}], "props": [{"type": "arcade", "pos": 700}]}, cast, 0.5).convert("RGB")
        empty = frame({"text": "x", "place": "arcadehall", "time": "day", "actors": [{"id": "held", "action": "point", "pos": 330}], "props": []}, cast, 0.5).convert("RGB")
        diff = sum(1 for a_, b_ in zip(hall.crop((520, 500, 880, 1260)).getdata(), empty.crop((520, 500, 880, 1260)).getdata()) if a_ != b_)
        assert diff > 60000, ("der Spielautomat steht groß im Bild", diff)
        assert graphics._count("1997", 0.3) in [str(y_) for y_ in range(1967, 1998)] and graphics._count("1997", 2.0) == "1997", ("Jahreszahl läuft nicht von null hoch", graphics._count("1997", 0.3))
        assert graphics._count("45.000", 0.3) != "45.000" and int(graphics._count("3000", 0.3)) < 2000, "andere Zahlen laufen weiter von null hoch"
        f_c = overlays.font(92)
        while f_c.size > 60 and len(overlays._wrap("ZWEI FEHLER, ZWEI WELTERFOLGE", f_c, 820)) > 2:
            f_c = overlays.font(f_c.size - 4)
        assert " ".join(overlays._wrap("ZWEI FEHLER, ZWEI WELTERFOLGE", f_c, 820)[:2]) == "ZWEI FEHLER, ZWEI WELTERFOLGE", "lange Karte passt ganz in zwei Zeilen"
        assert overlays.card("ZWEI FEHLER, ZWEI WELTERFOLGE").size[0] <= 1060, "Karte bleibt im Bild"

    def _tier324():                                              # Video 324 „Hundefriseur gegen Katzenpension“: niemand frisierte einen Hund, Pension ohne Betreuerin, vier Personen statt zwei
        A = lambda i, act="talk", **kw: {"id": i, "action": act, "emotion": "", "emote": "", "pos": "left", "speaks": True, **kw}           # noqa: E731
        B = lambda text, place, who, **kw: {"text": text, "place": place, "time": "day", "mood": "calm", "props": [], **kw,                 # noqa: E731
                                            "actors": kw.get("actors", [A(who), {"id": "hundef" if who == "mia" else "katzen", "action": "idle", "emotion": "", "emote": "", "pos": "right"}])}
        V = [B("Hundefriseur gegen Katzenpension: Wer verdient wirklich mehr?", "street", "mia", actors=[], shot="graphic", graphic={"type": "versus", "left": "A", "right": "B"}),
             B("Mia verlangt für jeden Hunde-Haarschnitt stolze fünfzig Euro.", "hairsalon", "mia", props=["scissors"]),
             B("Lisa nimmt für die Katzenbetreuung gemütlich vierzig Euro pro Tag inklusive Futter.", "livingroom", "lisa", props=["table"]),
             B("Pro Tag schafft Mia maximal vier Hunde, das macht zweihundert Euro Tagesumsatz.", "hairsalon", "mia", props=["money"]),
             B("In den Ferien ist Lisas Pension ausgebucht.", "livingroom", "lisa"),
             B("Außerhalb der Ferien bleibt bei Lisa die Hälfte der Plätze leer.", "livingroom", "lisa", shot="close"),
             B("Katzen machen rund um die Uhr Arbeit und verursachen Chaos.", "livingroom", "lisa", actors=[], shot="event", props=["box", "trash"]),
             B("Lisa braucht für ihre Pension eine Erlaubnis vom Veterinäramt.", "livingroom", "lisa"),
             B("Miete und Steuern gehen bei Mia und Lisa noch ab.", "hairsalon", "mia")]
        cast = {"hundef": {"shirt": "türkis", "gender": "w"}, "katzen": {"shirt": "orange", "gender": "w"}}
        stage.direct(V, [(k * 4.0, k * 4.0 + 4.0) for k in range(len(V))], "Hundefriseur gegen Katzenpension: Wer verdient wirklich mehr? Hundefriseur gegen Katzenpension: Wer verdient mehr?", "vergleich", "", cast)
        pk = lambda n_: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q), str(q.get("type") if isinstance(q, dict) else q)) for q in V[n_].get("props") or []]   # noqa: E731
        rp = lambda n_: places.resolve(stage.backdrop(V[n_]))    # noqa: E731
        hum = lambda n_: [str(a.get("id")) for a in V[n_]["actors"] if not a.get("kind")]   # noqa: E731
        cats = lambda n_: [a for a in V[n_]["actors"] if a.get("kind") == "cat"]   # noqa: E731
        for n_ in (1, 3):
            assert rp(n_) == "petsalon" and "groomtable" in pk(n_) and hum(n_) == ["mia"] and len(V[n_]["actors"]) == 1, ("Hundesalon: Mia allein am Trimmtisch", n_, V[n_])
            assert V[n_]["actors"][0].get("hold") in ("scissors", "hairdryer"), ("Werkzeug in der Hand", V[n_])
        assert V[1]["actors"][0]["pos"] != V[3]["actors"][0]["pos"], "zweite Einstellung im Salon gespiegelt"
        assert rp(2) == "catpension" and "kratzbaum" in pk(2) and "napf" in pk(2) and hum(2) == ["lisa"] and len(cats(2)) == 2, ("Katzenpension: Lisa, Katzen, Kratzbaum, Napf", V[2])
        assert rp(4) == "catpension" and "catguests" in pk(4) and len(cats(4)) == 3 and V[4].get("_cam_flat"), ("ausgebucht: volle Pension", V[4])
        assert rp(5) == "catpension" and len(cats(5)) == 1 and V[5].get("shot") != "close" and hum(5) == ["lisa"], ("Plätze leer: eine Katze, ganzes Zimmer", V[5])
        assert rp(6) == "catpension" and hum(6) == ["lisa"] and cats(6) and V[6].get("shot") != "event", ("Katzen machen Arbeit: Lisa in der Pension", V[6])
        assert rp(7) == "office" and hum(7) == ["lisa"] and not cats(7), ("Erlaubnis vom Amt: Lisa im Amt", V[7])
        assert rp(8) == "plain" and hum(8) == ["mia", "lisa"] and "groomtable" not in pk(8), ("beide zusammen: neutraler Ort", V[8])
        for n_ in (1, 2, 4, 5, 7, 8):
            assert frame(V[n_], cast).size == (stage.W, stage.H)
        from PIL import Image as _Im324
        for key_ in ("groomtable", "kratzbaum"):
            im_ = _Im324.new("RGBA", (stage.W, stage.H), (0, 0, 0, 0))
            extras.draw_prop(im_, key_, 540, 1.0)
            bb_ = im_.getbbox()
            assert bb_ and bb_[3] - bb_[1] > 500, (key_, bb_)
        for al_, pl_ in (("Hundesalon", "petsalon"), ("hundefriseur", "petsalon"), ("Katzenpension", "catpension"), ("tierpension", "catpension")):
            assert places.resolve(al_) == pl_, (al_, places.resolve(al_))
        assert not stage.pet_story([{"text": "Im Friseursalon nimmt Mia fünfundfünfzig Euro."}], "Barbershop gegen Friseursalon"), "Friseur für Menschen bleibt beim Studio"
    check("Prüfung 9.12. (Video 324): Hundesalon und Katzenpension – Friseurin am Trimmtisch, Betreuerin zwischen Katzen, ausgebucht/leer, Amt", _tier324)
    check("Prüfung 9.12. (Video 326): Spiele-Geschichte – Verfolgungsjagd und Zweikampf als Spielbild, Spielhalle mit Automat, keine Fremden im Büro", _bug326)
    check("Prüfung 8.12. (Video 322): Autofahrer – Figur am Lenkrad im Wagen, Ampel, Parklücke, abgewürgt, Schlauch über dem Dach", _fahrer322)
    check("Prüfung 8.12. (Video 320): Internet-Ausfall – Weltkarte bleibt, Geldautomat, Flughafen, GPS auf der Erde, Seekabel, Kurve fällt", _internet320)
    check("Prüfung 3.12. (Video 287): Mensch im Gletscher – Figur im Eisblock, Stiefel im Eis, Wanderer als Finder", _eis287)
    check("Prüfung 3.12. (Video 284): Duell mit zwei Figuren, Euro ohne Europakarte, kein Regen im Büro", _duell284)
    check("Prüfung 3.12. (Video 282): Bus ohne Glasscheibe, Motor, Stuhl; Salami in der Hand des Mannes", _bus282)
    check("Prüfung 3.12. (Video 281): Bus ohne Tischchen, Salami beim Schneiden, Schlafen im Sitzen, nur die Bustür", _bus281)
    check("Prüfung 3.12. (Video 280): Busfahrt – Dinge sind keine Figuren, Salami, Bustür, Automat, Sitz, Gang", _bus280)

    def _msg240():                                               # Prüfung 28.11.2026, Video 240 „Unbekannte Nummer schickt Countdown“: Bildschirme zeigen das Gesicht, Router blinkt rot, Nachricht bleibt der Einstieg
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "scared", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Eine unbekannte Nummer schickt dir plötzlich einen unheimlichen Countdown.", "place": "livingroom", "time": "night", "shot": "graphic", "actors": du("shocked", hold="phone"),
              "graphic": {"type": "message", "kicker": "UNBEKANNT", "lines": ["Um drei Uhr", "passiert es."]}},
             {"text": "Du hältst es für einen schlechten Scherz.", "place": "livingroom", "time": "night", "actors": du("idle", hold="phone")},
             {"text": "Du rennst in die Küche und traust deinen Augen kaum.", "place": "kitchen", "time": "night", "props": ["fridge"], "actors": du("run", pos="offleft", to="center")},
             {"text": "Doch der Router blinkt weiter rot und sendet ein unbekanntes Signal.", "place": "livingroom", "time": "night", "props": ["router"], "actors": du("talk")},
             {"text": "Um Punkt drei Uhr nachts gehen alle Displays im Wohnzimmer von alleine an.", "place": "livingroom", "time": "night", "props": ["tv", "display"], "actors": du("point")},
             {"text": "Du weichst erschrocken zurück.", "place": "livingroom", "time": "night", "actors": du("cower")},
             {"text": "Jeder Bildschirm flackert in kaltem blauem Licht und zeigt ein Gesicht.", "place": "livingroom", "time": "night", "props": ["tv"], "actors": du("talk")},
             {"text": "Auf dem Hauptbildschirm lächelt dich dein eigenes Gesicht aus der Zukunft an.", "place": "livingroom", "time": "night", "props": ["tv"], "actors": du("talk")},
             {"text": "Der Bildschirm zeigt kein Gesicht mehr.", "place": "livingroom", "time": "night", "props": ["tv"], "actors": du("talk")}]
        scs = stage.direct(T, [(n_ * 3.5, n_ * 3.5 + 3.5) for n_ in range(len(T))], "Eine unbekannte Nummer schickt dir einen Countdown Smart-Home", "nachricht", "noir") or T
        assert scs[0].get("shot") == "graphic" and (scs[0].get("graphic") or {}).get("type") == "message" and not scs[0].get("_cold_open"), "die Nachricht bleibt das erste Bild (kein Vorgriff auf die Küche)"
        assert scs[3].get("shot") == "insert" and [stage._pkey(q) for q in scs[3]["props"]] == ["router_red"] and not scs[3].get("actors"), "„Router blinkt rot“: Router mit roter Leuchte groß im Bild"
        assert [(scs[n_].get("shot"), scs[n_].get("mirror")) for n_ in (4, 6, 7)] == [("mirror", "screen_on"), ("mirror", "screen_face"), ("mirror", "screen_smile")], \
            [(scs[n_].get("shot"), scs[n_].get("mirror")) for n_ in (4, 6, 7)]
        assert scs[8].get("shot") != "mirror", "„zeigt kein Gesicht mehr“ ist keine Bildschirmwand"
        fk = stage.direct([{"text": "Alle Bildschirme gehen plötzlich von alleine an.", "place": "office", "actors": du("idle")}], [(0, 3)], "Stromnetz", "fakten")
        assert fk[0].get("shot") != "mirror", "nur in erzählten Geschichten"
        cast_s = {"du": {"shirt": "schwarz", "gender": "w", "hair": "curly"}}
        off = frame(dict(scs[4], look="noir"), cast_s, 0.1).convert("RGB").crop(stage.SCREEN_BOXES[0][0])
        on = frame(dict(scs[4], look="noir"), cast_s, 2.0).convert("RGB").crop(stage.SCREEN_BOXES[0][0])
        face = frame(dict(scs[6], look="noir"), cast_s, 1.5).convert("RGB").crop(stage.SCREEN_BOXES[0][0])
        old = frame(dict(scs[7], look="noir"), cast_s, 2.5).convert("RGB").crop(stage.SCREEN_BOXES[0][0])
        lum = lambda im_: sum(im_.convert("L").resize((40, 24)).getdata()) / 960.0      # noqa: E731
        assert lum(off) < 20 < lum(on), ("Schirme sind erst aus und gehen dann an", lum(off), lum(on))
        diff = lambda a_, b_: sum(abs(x_ - y_) for x_, y_ in zip(a_.convert("L").resize((60, 38)).getdata(), b_.convert("L").resize((60, 38)).getdata())) / 2280.0      # noqa: E731
        assert diff(face, on) > 6 and diff(face, old) > 2, ("Gesicht auf dem Schirm, in der Zukunft mit grauen Haaren", diff(face, on), diff(face, old))
        r0 = frame(dict(scs[3], look="noir"), cast_s, 0.2).convert("RGB")
        r1 = frame(dict(scs[3], look="noir"), cast_s, 0.45).convert("RGB")
        assert r0.tobytes() != r1.tobytes() and extras.prop_fit("router_red"), "die rote Leuchte blinkt"
    check("Video 240: Bildschirmwand mit Gesicht, Router blinkt rot, Nachricht als erstes Bild", _msg240)
    check("Musik-Video (Kopfhörer, Gänsehaut-Schaubild, Lautsprecher) und Hafen", _music)

    def _sleep():                                                # Schlaf-Video (Prüfung 16.11.2026, Video 121): keine Regie-Wörter im Bild, Nacht bleibt Nacht, keine Passanten im Büro, Schlafende zugedeckt im Bett
        cast_s = {"du": {"shirt": "blau", "hair": "curly", "gender": "w"}, "gehirn": {"kind": "brain"}}
        T = [("Fünf verrückte Dinge, die dein Gehirn nachts heimlich tut.", "bedroom", [{"id": "du", "action": "sleep"}], {"type": "card", "text": "5 GEHIRN-FAKTEN"}),
             ("Und Nummer fünf rettet dich jeden Tag vor dem absoluten Chaos.", "bedroom", [{"id": "gehirn", "action": "dance"}], {"type": "tag", "text": "CLIFFHANGER"}),
             ("Zweitens: Es löscht unnötige Erinnerungen wie eine volle Festplatte.", "office", [], None),
             ("Was du mittags gegessen hast, fliegt raus, aber Vokabeln werden fest gespeichert.", "bedroom", [{"id": "gehirn", "action": "point"}],
              {"type": "checklist", "title": "NIGHT SHIFT", "items": [["Mittagessen", False], ["Vokabeln", True]]}),
             ("Aber was passiert mit deinen Gefühlen nach einem richtig schlechten Tag?", "bedroom", [{"id": "du", "action": "think"}], {"type": "card", "text": "REHOOK"}),
             ("Am nächsten Morgen wachst du erholt auf.", "bedroom", [{"id": "du", "action": "idle"}], None)]
        ss = stage.direct([{"text": t_, "place": pl_, "time": "night", "actors": a_, "overlay": o_} for t_, pl_, a_, o_ in T],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "5 faszinierende Dinge, die dein Gehirn tut, während du schläfst", "fakten", "")
        shown = " ".join(str((sc_.get(k_) or {}).get(f_) or "") for sc_ in ss for k_ in ("overlay", "graphic") if isinstance(sc_.get(k_), dict) for f_ in ("text", "title", "kicker"))
        import re as _re_s
        assert not _re_s.search(r"CLIFFHANGER|REHOOK|NIGHT SHIFT", shown.upper()), f"Regie-Wort oder englischer Titel im Bild: {shown}"
        assert not ss[2].get("crowd"), f"Passanten nachts im Büro: {ss[2].get('crowd')}"
        assert ss[3].get("time") == "night", "„mittags gegessen“ macht aus der Nacht einen Tag"
        assert ss[5].get("time") == "day", "Aufwachen am Morgen spielt nicht am Tag"
        keep = stage.direct([{"text": "Das ist der Cliffhanger der Serie.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}], "overlay": {"type": "tag", "text": "CLIFFHANGER"}}],
                            [(0, 4)], "Serien", "fakten", "")
        assert (keep[0].get("overlay") or {}).get("text") == "CLIFFHANGER", "gesprochenes Wort darf als Schild bleiben"
        s2 = stage.direct([{"text": "Erstens: Putzen.", "place": "zimmer", "time": "night", "actors": [{"id": "gehirn", "action": "point", "emote": "idea"}]},
                           {"text": "Damit du deine Träume nicht nachspielst, schaltet das Gehirn fast alle Muskeln stumm.", "place": "zimmer", "time": "night", "actors": [{"id": "du", "action": "sleep"}]}],
                          [(0, 4), (4, 8)], "5 Dinge, die dein Gehirn tut, während du schläfst", "fakten", "")
        assert all(places.resolve(stage.backdrop(sc_)) == "bedroom" for sc_ in s2), "Schlaf-Video spielt im Wohnzimmer (Schlafende läge vor dem Sofa am Boden)"
        ids2 = [(a_.get("id"), a_.get("action")) for a_ in s2[0].get("actors") or []]
        assert ids2 and ids2[0] == ("du", "sleep") and ids2[-1][0] == "gehirn", f"Gehirn arbeitet, aber niemand schläft im Bett: {ids2}"
        for t_ in (0.02, 0.1, 0.3, 1.5):                         # Glühbirne springt ins Bild: der winzige Sockel darf die Szene nicht abbrechen
            frame(dict(s2[0], actors=[dict(a_) for a_ in s2[0]["actors"]]), cast_s, t_)
        assert stage._hint("Gelernte Vokabeln wandern ins Langzeitgedächtnis.") is None or "farm" not in str(stage._hint("Gelernte Vokabeln wandern ins Langzeitgedächtnis.")), "„Gelernte“ spielt auf dem Bauernhof"
        assert "farm" in str(stage._hint("Die Ernte fällt dieses Jahr aus.")), "Ernte ohne Bauernhof"
        s3 = stage.direct([{"text": "Fünf geheime Dinge, die dein Gehirn nachts heimlich tut.", "place": "zimmer", "backdrop": {"elements": ["farm", "fields"]}, "time": "night",
                            "props": [{"type": "schloss"}], "actors": [{"id": "du", "action": "sleep"}]},
                           {"text": "Das Gehirn räumt auf.", "place": "bedroom", "time": "night", "actors": [{"id": "gehirn", "action": "point"}]}],
                          [(0, 4), (4, 8)], "5 Dinge, die dein Gehirn tut, während du schläfst", "fakten", "")
        assert places.resolve(stage.backdrop(s3[0])) == "bedroom", f"Zimmer mit Bauernhof-Kulisse: {stage.backdrop(s3[0])}"
        assert not any("schloss" in str(q_).lower() for q_ in s3[0].get("props") or []), "Märchenschloss im Schlafzimmer"
        from .. import writer as _w_s
        gm = _w_s.given_meta({"title": "5 Dinge, die dein Gehirn schläft", "thumbnail": {"text": "X"}},
                             "Schlaf – Vorgaben: kurz. Titel: 5 Dinge, die dein Gehirn nachts für dich erledigt. Titelbild-Text: DEIN GEHIRN NACHTS")
        assert gm["title"] == "5 Dinge, die dein Gehirn nachts für dich erledigt" and gm["thumbnail"]["text"] == "DEIN GEHIRN NACHTS", f"vorgegebener Titel nicht übernommen: {gm}"
        assert _w_s.given_meta({"title": "A"}, "Thema ohne Vorgabe. Titelbild-Text fehlt")["title"] == "A"
        pl = _w_s.polish({"title": "T", "description": "D", "scenes": [{"text": f"Satz Nummer {n_} steht hier ganz."} for n_ in range(9)] + [{"text": "Und das sind genau die"}]})
        assert len(pl["scenes"]) == 9, "Schlusssatz, der auf einem Artikel endet, bleibt stehen"
        pl = _w_s.polish({"title": "T", "description": "D", "scenes": [{"text": f"Satz Nummer {n_} steht hier ganz."} for n_ in range(9)] + [{"text": "Und genau deshalb liebt dein Kopf das."}]})
        assert len(pl["scenes"]) == 10, "vollständiger Schlusssatz gestrichen"
        assert stage.poster_hero("5 verrückte Dinge, die dein Gehirn nachts tut", ss + ss, cast_s) == "brain", "Gehirn-Thema ohne Gehirn auf dem Titelbild"
        assert stage.poster_hero("Warum du bei Musik Gänsehaut bekommst", ss + ss, cast_s) != "brain", "Gehirn auf dem Titelbild eines anderen Themas"
        for tm_ in ("night", "day"):                             # Schlafende liegt zugedeckt im Bett: über dem Bettende ragen keine Füße in die Luft
            fr = frame({"text": "Du schläfst tief.", "place": "bedroom", "time": tm_, "actors": [{"id": "du", "action": "sleep", "pos": "center"}]}, cast_s, 1.3).convert("RGB")
            bare = frame({"text": "Leer.", "place": "bedroom", "time": tm_, "actors": [], "shot": "event"}, cast_s, 1.3).convert("RGB")
            from PIL import ImageChops as _IC
            box_ = _IC.difference(fr.crop((places.BED_END + 6, 880, 1080, 1260)), bare.crop((places.BED_END + 6, 880, 1080, 1260))).getbbox()
            if box_ is not None and tm_ == "day":                # der Hintergrund-Zwischenspeicher (places._cache, höchstens 24 Bilder) wurde genau zwischen beiden Bildern geleert und das
                fr = frame({"text": "Du schläfst tief.", "place": "bedroom", "time": tm_, "actors": [{"id": "du", "action": "sleep", "pos": "center"}]}, cast_s, 1.3).convert("RGB")   # Zimmer neu gezeichnet (9.12.2026, zwei neue Orte verschoben den Takt): beide Bilder noch einmal aus demselben Hintergrund
                bare = frame({"text": "Leer.", "place": "bedroom", "time": tm_, "actors": [], "shot": "event"}, cast_s, 1.3).convert("RGB")
                box_ = _IC.difference(fr.crop((places.BED_END + 6, 880, 1080, 1260)), bare.crop((places.BED_END + 6, 880, 1080, 1260))).getbbox()
            assert tm_ == "night" or box_ is None, f"Schlafende ragt übers Bettende hinaus ({tm_}): {box_}"   # nachts unterscheidet sich das Licht (Lichtkegel), deshalb nur am Tag vergleichen
            px = fr.getpixel((560, 1100))
            assert px[2] > px[0], f"keine Decke über der Schlafenden ({tm_}): {px}"
    check("Schlaf-Video (keine Regie-Wörter, Nacht bleibt, Schlafende zugedeckt)", _sleep)

    def _fur():                                                  # Ausbau 17.11.2026 („Warum bekommen wir Gänsehaut?“): Fell-Tafel mit Luftschicht, Adrenalin-Tafel, Kälte, gesträubter Vorfahre
        from .. import main as _mn_f
        cast_f = {"du": {"shirt": "blau"}}
        T = [("Unsere Vorfahren hatten noch ein sehr viel dichteres Fell am gesamten Körper.", "forest", "", [], [{"id": "du", "action": "think"}], ""),
             ("Dadurch stellte sich das Fell auf und schloss eine wärmende Luftschicht ein.", "forest", "snow", ["goosebumps"], [], "event"),
             ("Das schützte effektiv vor eisiger Kälte und Frost im Winter.", "snow", "snow", ["goosebumps"], [], "event"),
             ("Aufgestellt wirkten unsere Vorfahren dadurch plötzlich deutlich größer.", "forest", "", ["goosebumps"], [], "event"),
             ("Adrenalin durchströmt in Sekundenschnelle unseren gesamten Organismus.", "livingroom", "", ["herz"], [{"id": "du", "action": "walk"}], ""),
             ("Du stehst im Wald und frierst in der eisigen Kälte.", "forest", "", [], [{"id": "du", "action": "talk"}], ""),
             ("Hier gibt es keine Kälte mehr.", "park", "", [], [{"id": "du", "action": "talk"}], ""),
             ("Er schloss die Augen und dachte nach.", "park", "", [], [{"id": "du", "action": "think"}], ""),
             ("Das Vorhängeschloss an der Tür war aufgebrochen.", "hallway", "", [], [{"id": "du", "action": "talk"}], "")]
        scs = stage.direct([{"text": t_, "place": pl, "time": "day", "weather": w_, "props": list(pr), "actors": [dict(a) for a in ac], "shot": sh} for t_, pl, w_, pr, ac, sh in T],
                           [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Warum bekommen wir Gänsehaut?", "fakten", "")
        kn = lambda i: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q).lower(), str(q.get("type") if isinstance(q, dict) else q).lower()) for q in scs[i].get("props") or []]   # noqa: E731
        ac = lambda i: [(a.get("kind") or "", a.get("action")) for a in scs[i].get("actors") or []]   # noqa: E731
        assert ac(0) and ac(0)[0][0] == "chimp", f"dichtes Fell der Vorfahren ohne Affen: {ac(0)}"
        assert kn(1) == ["fur"], f"Luftschicht ohne Fell-Tafel (oder mit Schloss/Gänsehaut): {kn(1)}"
        assert "fur" in kn(2) and "goosebumps" not in kn(2), f"Folgesatz Kälte: {kn(2)}"
        assert ac(3) == [("chimp", "puff")], f"aufgestellt/größer ohne gesträubten Affen: {ac(3)}"
        assert kn(4) == ["adrenaline"] and ac(4)[0][1] == "point", f"Adrenalin: {kn(4)} {ac(4)}"
        assert scs[5].get("weather") == "cold" and ac(5)[0][1] == "shiver", f"Kälte draußen: {scs[5].get('weather')} {ac(5)}"
        assert scs[6].get("weather") != "cold", "verneinte Kälte"
        assert not any("schloss" in k or k == "lib_burg" for i in (1, 7) for k in kn(i)), "„schloss“ als Verb zeigt ein Schloss"
        assert "lib_vorhaengeschloss" in kn(8) or "lib_vorhaengeschloss" not in extras.PROPS, f"Vorhängeschloss fehlt: {kn(8)}"
        for w_f in ("fell", "luftschicht", "kälte", "adrenalin", "nebenniere", "hautschnitt"):
            assert _mn_f.known_thing(w_f), "nicht als bekannt erkannt: " + w_f
        for sc_f in scs:
            for t_f in (0.1, 0.8, 2.6):
                frame(sc_f, cast_f, t_f)
        for k_f in ("fur", "adrenaline"):
            for t_f in (0.0, 0.7, 1.4, 3.3):
                frame({"place": "lab", "actors": [], "props": [{"type": k_f}], "shot": "insert"}, cast_f, t_f)
                frame({"place": "snow", "weather": "cold", "actors": [{"id": "du", "action": "shiver"}], "props": [{"type": k_f}]}, cast_f, t_f)
        for t_f in (0.0, 0.2, 1.0, 2.9):
            rig.pose_at("shiver", t_f, 3.0, "worried", 0.3, 1)
            assert extras.creature("chimp", t_f, -1, 0.0, "angry", 1.0, "puff") is not None
    check("Fell-Tafel, Adrenalin-Tafel, Kälte, gesträubter Vorfahre (Ausbau 17.11.)", _fur)

    def _tiny():                                                 # Prüfung 17.11.2026 („Dieses winzige Tier ist zäher als ein Löwe“): Löwe, Savanne, Bärtierchen bleibt das Tier des Videos, Tönnchen
        from .. import main as main_
        for act_l in ("idle", "roar", "walk"):
            for f_l in (1, -1):
                assert extras.creature("lion", 0.7, f_l, 0.0, "scared" if act_l == "walk" else "", 1.0, act_l) is not None
        assert extras.creature("tardigrade", 0.7, 1, 0.0, "", 1.0, "tun") is not None
        assert places.resolve("savanne") == "savannah" and places.background("savannah", False).size == (places.W, places.H)
        tx = ["Dieses winzige Tier ist zäher als ein Löwe.", "Das Bärtierchen ist nur einen halben Millimeter groß.", "Wenn es trocken wird, trocknet es fast komplett aus.",
              "So übersteht es enorme Hitze.", "Forscher schickten es sogar ins Weltall.", "Zurück auf der Erde gaben Forscher ihm ein paar Tropfen Wasser.",
              "Kurz darauf erwachte es und krabbelte davon.", "Du findest sie in fast jedem Moospolster."]
        pl = ["park", "lab", "forest", "kitchen", "space", "lab", "lab", "forest"]
        scs = stage.direct([{"text": t_, "place": p_, "time": "day", "props": [], "actors": [{"id": "du", "action": "talk", "pos": "center", "speaks": True}]} for t_, p_ in zip(tx, pl)],
                           [(i * 4.0, i * 4.0 + 4.0) for i in range(len(tx))], "Dieses winzige Tier ist zäher als ein Löwe", "tiere")
        ks = [[(a.get("kind") or "mensch", a.get("action")) for a in sc["actors"]] for sc in scs]
        assert [k for k, _ in ks[0]] == ["lion", "tardigrade"] and places.resolve(scs[0].get("place")) == "savannah" and not scs[0].get("float"), f"Löwe: {ks[0]} {scs[0].get('place')}"
        assert [k for k, _ in ks[1]] == ["tardigrade"] and ks[1][0][1] != "tun", f"Name: {ks[1]}"
        assert ks[2] == [("tardigrade", "tun")] and ks[3] == [("tardigrade", "tun")], f"Tönnchen: {ks[2:4]}"
        assert ks[4] == [("tardigrade", "tun")] and scs[4].get("float") == "float", f"All: {ks[4]} {scs[4].get('float')}"
        assert [k for k, _ in ks[5]] == ["mensch", "tardigrade"] and ks[5][1][1] == "tun", f"Wasser: {ks[5]}"
        assert [k for k, _ in ks[6]] == ["tardigrade"] and ks[6][0][1] != "tun", f"erwacht: {ks[6]}"
        assert ks[7][-1][0] == "tardigrade" and ks[7][-1][1] != "tun" and any(q.get("type") == "moss" for q in scs[7].get("props") or []), f"Moos: {ks[7]} {scs[7].get('props')}"
        for sc in scs:
            frame(sc, {"du": {"shirt": "grün"}})
        # Video 137: Einschub „Moospolster vor deiner Haustür“ wird zur Szene mit Moos und Tier; „enormer Druck“ spielt in der Tiefsee; Dächer/Mauern: kleines Tier am Moos; Hitze-Zahl als Zähler
        s3 = stage.direct([{"text": "Das Bärtierchen trocknet fast völlig aus.", "place": "park", "actors": [], "props": []},
                           {"text": "Als Tönnchen übersteht es Hitze von rund einhundertfünfzig Grad.", "place": "desert", "actors": [], "props": []},
                           {"text": "Es überlebt Kälte und enormen Druck.", "place": "cave", "actors": [], "props": []},
                           {"text": "Viele erwachten und krabbelten wieder los.", "place": "park", "actors": [], "props": []},
                           {"text": "Du findest diese Überlebenskünstler in fast jedem Moospolster vor deiner Haustür.", "place": "park", "shot": "insert", "props": [{"type": "door"}, {"type": "moss"}],
                            "actors": [{"id": "du", "action": "point"}]},
                           {"text": "Sogar auf Hausdächern und alten Mauern krabbeln sie herum.", "place": "street", "actors": [], "props": []}],
                          [(i * 4.0, i * 4.0 + 4.0) for i in range(6)], "Dieses winzige Tier ist zäher als ein Löwe", "tiere")
        assert (s3[1].get("overlay") or {}).get("value") == 150, f"Hitze-Zähler: {s3[1].get('overlay')}"
        assert places.resolve(stage.backdrop(s3[2])) == "underwater", "Druck nicht in der Tiefsee"
        assert s3[4].get("shot") != "insert" and [q.get("type") for q in s3[4].get("props") or []] == ["moss"] and any(a.get("kind") == "tardigrade" for a in s3[4]["actors"]), f"Moos-Einschub: {s3[4]}"
        assert [q.get("type") for q in s3[5].get("props") or []] == ["moss"] and not s3[5]["actors"][0].get("hero"), f"Dächer: {s3[5]}"
        s4 = stage.direct([{"text": "Das Bärtierchen ist winzig.", "place": "lab", "actors": [], "props": []},
                           {"text": "Ein Schutz-Eiweiß legt sich wie ein Schild um ihr Erbgut.", "place": "lab", "actors": [], "props": []}], [(0, 4), (4, 8)], "Tiere", "tiere")
        assert [q.get("type") for q in s4[1].get("props") or []] == ["shield"] and s4[1]["actors"][0].get("_ksz"), f"Schild: {s4[1]}"
        assert stage._prepare(dict(s4[1]), {})[3][0].get("ksz"), "Größe je Figur geht in _prepare verloren"
        for sc in s3 + s4:
            frame(sc, {"du": {"shirt": "grün"}})
        # ein Löwe ohne Winzling-Video: steht als Tier neben dem Menschen; Redewendungen meinen keinen Löwen
        s2 = stage.direct([{"text": "Ein Löwe schläft bis zu zwanzig Stunden am Tag.", "place": "park", "time": "day", "props": [], "actors": [{"id": "du", "action": "talk", "pos": "center"}]},
                           {"text": "Du bekommst den Löwenanteil vom Kuchen.", "place": "kitchen", "time": "day", "props": [], "actors": [{"id": "du", "action": "talk", "pos": "center"}]}],
                          [(0, 4), (4, 8)], "Fakten", "fakten")
        assert any(a.get("kind") == "lion" for a in s2[0]["actors"]) and not any(a.get("kind") == "lion" for a in s2[1]["actors"]), "Löwe/Löwenanteil"
        # Ähnlichkeits-Sperre: Frage- und Fürwörter tragen kein Thema, Vorgaben hinter dem Gedankenstrich zählen nicht
        assert not (main_._stems("Warum dieses winzige Tier gefährlicher ist als ein Löwe") & main_._stems("Warum du bei Musik Gänsehaut bekommst"))
        assert main_._topic_core("Warum bekommen wir Gänsehaut? – Vorgaben: winzige Muskeln") == "Warum bekommen wir Gänsehaut?"
    check("Winzling/Löwe", _tiny)

    def _goose():                                                # Prüfung 17.11.2026: Katze sträubt ihr Fell, „dir ist kalt“, gerupfte Gans, Mäuse
        T = [("Eine Katze sträubt ihr Fell heute noch genauso.", "forest"), ("Dir ist kalt.", "snow"),
             ("Der Name kommt daher, dass deine Haut dann aussieht wie die einer gerupften Gans.", "livingroom"),
             ("Forscher fanden bei Mäusen heraus, dass derselbe Muskel das Haarwachstum anregt.", "lab"), ("Dir ist nicht kalt.", "park")]
        scs = stage.direct([{"text": t_, "place": pl, "time": "day", "actors": [{"id": "du", "action": "talk", "emotion": "neutral", "speaks": True}]} for t_, pl in T],
                           [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T))], "Warum bekommen wir Gänsehaut?", "fakten", "")
        kn = lambda i: [str(q.get("type") if isinstance(q, dict) else q).lower() for q in scs[i].get("props") or []]   # noqa: E731
        ac = lambda i: [(a.get("kind") or "", a.get("action")) for a in scs[i].get("actors") or []]   # noqa: E731
        assert ac(0) == [("cat", "puff")], f"Katze sträubt ihr Fell: {ac(0)}"
        assert scs[1].get("weather") == "cold", f"„dir ist kalt“ draußen: {scs[1].get('weather')} {ac(1)}"
        assert scs[4].get("weather") != "cold", "verneintes „kalt“"
        if "lib_gerupfte_gans" in extras.PROPS:
            assert "lib_gerupfte_gans" in kn(2), f"gerupfte Gans fehlt: {kn(2)}"
        if "lib_maus" in extras.PROPS:
            assert "lib_maus" in kn(3), f"Mäuse fehlen: {kn(3)}"
        from .. import writer as _wg
        assert _wg.given_meta({}, "x – y. Titel: Warum bekommen wir Gänsehaut? Titelbild-Text: WARUM GÄNSEHAUT?") == {"title": "Warum bekommen wir Gänsehaut?", "thumbnail": {"text": "WARUM GÄNSEHAUT?"}}
        assert _wg.given_meta({}, "x. Titel: 5 Dinge, die dein Gehirn tut, während du schläfst. Titelbild-Text: DEIN GEHIRN NACHTS")["title"] == "5 Dinge, die dein Gehirn tut, während du schläfst"
        sc_h = [{"text": "Dir ist kalt, und die Härchen stellen sich auf."}, {"text": "An jeder Haarwurzel sitzt ein winziger Muskel, er richtet das Haar auf."},
                {"text": "Deine Haut wölbt sich dabei zu kleinen Hügeln."}, {"text": "Steuern kannst du das nicht."}]
        assert _wg.hook_drops(sc_h, "Warum du Gänsehaut bekommst.", "Und der wahre Grund wird dich überraschen."), "Einstieg löscht die Erklärung"
        assert not _wg.hook_drops([{"text": "a"}, {"text": "Und das Ende wird dich überraschen."}] + sc_h, "Warum du Gänsehaut bekommst.", "Und der Grund ist uralt.")
        T2 = [("Bei Kälte stellte sich das Fell auf und schloss eine wärmende Luftschicht ein.", "snow", [{"id": "vorfahre", "action": "shiver"}], []),
              ("Das wirkte wie eine dickere Jacke.", "snow", [], ["coat"]),
              ("Ausgelöst wird er auch von Adrenalin, deshalb bekommst du Gänsehaut bei Angst.", "livingroom", [{"id": "du", "action": "cower"}], ["adrenaline", "goosebumps"]),
              ("Gänsehaut ist ein Gruß deiner Vorfahren.", "forest", [{"id": "du", "action": "wave"}, {"id": "vorfahre", "action": "wave"}], [])]
        s2 = stage.direct([{"text": t_, "place": pl, "time": "day", "actors": a_, "props": pr} for t_, pl, a_, pr in T2],
                          [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T2))], "Warum bekommen wir Gänsehaut?", "fakten", "")
        k2 = lambda i: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q).lower(), str(q.get("type") if isinstance(q, dict) else q).lower()) for q in s2[i].get("props") or []]   # noqa: E731
        assert all(a.get("kind") == "chimp" for i in (0, 3) for a in s2[i]["actors"] if a.get("id") == "vorfahre"), "Figur „vorfahre“ ist ein Mensch im Pulli"
        assert k2(1) == ["fur"], f"Jacken-Vergleich: {k2(1)}"
        s3 = stage.direct([{"text": "Bei Kälte stellte sich das Fell auf und schloss eine wärmende Luftschicht ein, wie eine dickere Jacke.", "place": "forest", "time": "day",
                            "actors": [{"id": "vorfahre", "action": "idle"}], "props": ["fur", "coat"]},
                           {"text": "Forscher fanden bei Mäusen heraus, dass derselbe Muskel bei Kälte das Haarwachstum anregt.", "place": "forest", "time": "day", "actors": [], "props": ["muskel"]}],
                          [(0, 3.5), (3.5, 7)], "Warum bekommen wir Gänsehaut?", "fakten", "")
        k3 = lambda i: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q).lower(), str(q.get("type") if isinstance(q, dict) else q).lower()) for q in s3[i].get("props") or []]   # noqa: E731
        assert not any("jacke" in k or k == "coat" for k in k3(0)), f"Jacke neben der Fell-Tafel: {k3(0)}"
        assert not any("muskel" in k for k in k3(1)), f"Oberarm beim Haar-Muskel: {k3(1)}"
        s4 = stage.direct([{"text": "Dir ist kalt oder du erschrickst, und plötzlich stellen sich die Härchen auf.", "place": "livingroom", "time": "day", "weather": "cold",
                            "actors": [{"id": "du", "action": "shiver"}], "props": []}], [(0, 3.5)], "Warum bekommen wir Gänsehaut?", "fakten", "")
        assert not s4[0].get("weather"), "Eiskristalle im Wohnzimmer"
        assert k2(2) == ["adrenaline"], f"zwei Tafeln übereinander: {k2(2)}"
        p3 = sorted(a.get("pos") for a in s2[3]["actors"])
        assert len(p3) == 2 and isinstance(p3[0], int) and p3[1] - p3[0] >= 300, f"Mensch und Vorfahre stehen ineinander: {p3}"
        for sc_g in s2:
            frame(sc_g, {"du": {"shirt": "blau"}, "vorfahre": {"shirt": "braun"}}, 1.2)
        for t_g in (0.1, 0.8, 2.6):
            assert extras.creature("cat", t_g, 1, 0.0, "angry", 1.0, "puff") is not None
            assert extras.creature("cat", t_g, -1, 0.0, "angry", 0.5, "puff") is not None
        for sc_g in scs:
            frame(sc_g, {"du": {"shirt": "blau"}}, 1.2)
    check("Katze sträubt das Fell, „dir ist kalt“, gerupfte Gans, Mäuse (Prüfung 17.11.)", _goose)

    def _feast():                                                # Prüfung 18.11.2026 (Video 148): Weihnachten am Esstisch, Verwandte im Bild, „greifen“ ist kein Reifen
        T = [("Weihnachten mit der Familie eskaliert nach dem ersten Gang.", "diningroom", "day", [{"id": "du", "action": "shocked"}], ["table"]),
             ("Oma zieht seelenruhig eine Trillerpfeife aus der Handtasche.", "livingroom", "day", [{"id": "du", "action": "talk", "emotion": "angry"}], []),
             ("Dein Onkel erzählt dir zum zehnten Mal dieselbe Geschichte.", "livingroom", "night", [{"id": "du", "action": "idle"}], []),
             ("Alle greifen endlich nach dem Kartoffelsalat.", "livingroom", "night", [{"id": "du", "action": "idle"}], []),
             ("Unter dem Weihnachtsbaum liegen die Geschenke.", "diningroom", "night", [{"id": "du", "action": "idle"}], ["tree"])]
        scs = stage.direct([{"text": t_, "place": pl, "time": tm, "actors": a_, "props": pr} for t_, pl, tm, a_, pr in T],
                           [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T))], "Weihnachten mit der Familie", "comedy", "")
        ids = lambda i: [str(a.get("id")) for a in scs[i].get("actors") or []]   # noqa: E731
        kn = lambda i: [str(q.get("type") if isinstance(q, dict) else q).lower() for q in scs[i].get("props") or []]   # noqa: E731
        assert scs[0]["place"] == "diningroom" and scs[0].get("_xmas"), f"erster Gang spielt am Esstisch: {scs[0]['place']}"
        assert ids(1) == ["oma"], f"Oma steht im Bild: {ids(1)}"
        assert ids(2) == ["du", "onkel"], f"Onkel neben der Hauptfigur: {ids(2)}"
        assert scs[3]["place"] == "diningroom" and "tire" not in kn(3), f"Kartoffelsalat am Tisch, kein Reifen: {scs[3]['place']} {kn(3)}"
        assert scs[4]["place"] == "livingroom" and "tree" not in kn(4), f"Baum im Wohnzimmer: {scs[4]['place']} {kn(4)}"
        assert {sc.get("time") for sc in scs} == {"day"}, "eine Tageszeit für das ganze Fest"
        s5 = stage.direct([{"text": "Nummer zwei, der Onkel.", "place": "livingroom", "time": "night", "actors": [{"id": "onkel", "action": "sit"}]},
                           {"text": "Der Onkel sitzt auf dem Sofa am Weihnachtsbaum und erzählt dieselbe Geschichte.", "place": "livingroom", "time": "night", "shot": "insert",
                            "props": ["lib_sofa"], "actors": [{"id": "onkel", "action": "talk"}]},
                           {"text": "Schaust du das am Familientisch? Dann bist du Nummer vier. Wer sitzt bei euch am Tisch?", "place": "diningroom", "time": "night",
                            "actors": [{"id": "du", "action": "shocked"}], "overlay": {"type": "choice", "a": "NACHSCHLAG KOMMT", "b": "VIERTER TYP"}}],
                          [(0, 3.5), (3.5, 7), (7, 12)], "Vier Typen an Weihnachten am Familientisch", "comedy", "")
        assert s5[1]["shot"] == "" and not s5[1]["props"], f"Onkel auf dem Sofa ist kein Sofa allein: {s5[1]['shot']} {s5[1]['props']}"
        assert s5[2].get("overlay") is None, "Auswahl über drei Schlusssätzen entfällt"
        assert {sc.get("time") for sc in s5} == {"day"}, "Festzimmer hell erleuchtet"
        for sc in scs:
            frame(sc, {"du": {"shirt": "grün"}})
        assert places.resolve("esszimmer") == "diningroom"
        assert stage._hint("Im Gang brennt noch Licht.") == "hallway" and stage._hint("Nach dem zweiten Gang wird es still.") != "hallway"
        pl_, _n, _s, ac_, _p, _w = stage._prepare({"text": "Der Vogel springt auf.", "place": "livingroom", "actors": [{"id": "vogel", "action": "jump"}]}, {"du": {}, "truthahn": {"kind": "bird"}})
        assert ac_[0]["kind"] == "bird", f"Kennung „vogel“ ist ein Vogel: {ac_[0]['kind']}"
        T4 = [("Nummer eins, die Oma, füllt meinen Teller.", "diningroom", [{"id": "oma", "action": "talk"}, {"id": "du", "action": "sit"}], []),
              ("Der Onkel erzählt dieselbe Geschichte.", "diningroom", [{"id": "onkel", "action": "talk"}], []),
              ("In Umfragen liegt an Heiligabend in Deutschland Kartoffelsalat mit Würstchen ganz vorn.", "germany", [{"id": "du", "action": "walk"}], []),
              ("Sogar noch vor der festlichen Gans landet dieser Klassiker auf den Tellern.", "street", [], ["table", "lib_gans"]),
              ("Diese vier Typen sitzen an jedem Familientisch.", "diningroom", [{"id": "du", "action": "talk"}], [])]
        s4 = stage.direct([{"text": t_, "place": pl, "time": "day", "actors": a_, "props": pr} for t_, pl, a_, pr in T4],
                          [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T4))], "Vier Typen, die an Weihnachten an jedem Familientisch sitzen", "comedy", "")
        assert s4[2]["place"] == "diningroom" and s4[3]["place"] == "diningroom", f"Essens-Sätze am Tisch statt Karte/Straße: {s4[2]['place']} {s4[3]['place']}"
        assert s4[3]["actors"] and not [q for q in s4[3]["props"] if "gans" in str(q.get("type"))], f"keine lebende Gans am Esstisch: {s4[3]['props']}"
        assert not any(str(a.get("id")).startswith("_team") for a in s4[4]["actors"]), f"Gruppe aus Verwandten: {[a.get('id') for a in s4[4]['actors']]}"
        for sc in s4:
            frame(sc, {"du": {"shirt": "grün"}})
        from .. import writer as _wf
        assert _wf.hook_drops([{"text": "a"}, {"text": "Nummer eins, die Oma, füllt Teller."}, {"text": "Wer satt sagt, bekommt Nachschlag."}], "Vier Typen an Weihnachten.", "Und der letzte bist du.")
        s3 = stage.direct([{"text": "Die Mutter säugt ihre Jungen.", "place": "forest", "time": "day", "actors": [{"id": "katze", "kind": "cat", "action": "idle"}]}], [(0, 3.5)], "Katzen", "tiere", "")
        assert "mama" not in [str(a.get("id")) for a in s3[0]["actors"]] and any(a.get("kind") == "cat" for a in s3[0]["actors"]), "Tier-Szene bleibt ohne Verwandte"

    check("Weihnachten am Esstisch, Verwandte im Bild (Prüfung 18.11., Video 148)", _feast)

    def _body():                                                 # Körper-Sätze (Prüfung 16.11.2026, Video 126): die Figur macht vor, was der Satz beschreibt; Gehirn als Figur statt Passanten; „Welle“ ist kein Strand
        cast_b = {"du": {"shirt": "blau", "hair": "curly", "gender": "w"}}
        T = [("Ein lauter Knall, und du zuckst zusammen.", "livingroom", "shocked", ""), ("Zuerst blinzeln die Augen, um sich zu schützen.", "livingroom", "shocked", ""),
             ("Dann ziehst du den Kopf ein, Nacken und Schultern spannen sich an.", "livingroom", "shocked", ""),
             ("Das schützt den Nacken, die Welle läuft von oben nach unten.", "livingroom", "shocked", ""),
             ("Die Beine reagieren zuletzt.", "livingroom", "look_around", "close"), ("Du atmest schneller, mehr Blut fließt in die Muskeln.", "livingroom", "run", ""),
             ("Die Pupillen weiten sich und lassen mehr Licht herein.", "livingroom", "shocked", ""), ("Oft erstarrst du erst einen Moment.", "hallway", "shocked", "close"),
             ("In dieser Schreckstarre prüft das Gehirn die Lage.", "street", "shocked", ""), ("Herz und Pupillen beruhigen sich rasch.", "livingroom", "walk", ""),
             ("Deshalb zittern die Hände noch Minuten später.", "livingroom", "shake", "close")]
        scs = stage.direct([{"text": t_, "place": pl, "time": "day", "crowd": "worried" if pl == "street" else "", "shot": sh,
                             "actors": [{"id": "du", "action": ac, "emotion": "scared"}]} for t_, pl, ac, sh in T],
                           [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T))], "Was in deinem Körper passiert, wenn du dich erschrickst", "fakten", "")
        act = lambda i: str(scs[i]["actors"][0].get("action"))   # noqa: E731
        assert act(0) == "cower" and act(2) == "cower", "Zusammenzucken/Kopf einziehen wird nicht gespielt"
        assert act(1) == "blink" and scs[1].get("shot") == "close", "Blinzeln ohne Großaufnahme"
        assert stage.places.resolve(stage.backdrop(scs[3])) != "beach", "„die Welle läuft von oben nach unten“ spielt am Strand"
        assert scs[4].get("shot") != "close", "Satz über die Beine als Großaufnahme des Gesichts"
        assert act(5) == "pant" and act(6) == "pupils" and act(7) == "freeze" and scs[7].get("shot") != "close", "Atmen/Pupillen/Erstarren fehlen"
        assert any(a.get("kind") == "brain" for a in scs[8]["actors"]) and not scs[8].get("crowd"), "Gehirn-Satz ohne Gehirn-Figur oder mit Passanten"
        assert stage.places.resolve(stage.backdrop(scs[8])) != "street", "Gehirn-Satz spielt auf der Straße"
        assert act(9) != "pupils", "„Pupillen beruhigen sich“ zeigt sich weitende Pupillen"
        assert act(10) == "tremble", "zitternde Hände fehlen"
        T2 = ["Ein lauter Knall lässt alle zusammenfahren.", "Das geht schneller als jeder Gedanke.", "Die Beine reagieren zuletzt und machen sich bereit zum Start.", "Das Herz pumpt mehr Blut in die Muskeln.",
              "Die Verdauung macht Pause.", "Die Nebennieren schütten Adrenalin aus.", "Der Reflex ist uralt.", "Die Haut wird blass."]
        scs2 = stage.direct([{"text": t_, "place": "livingroom", "time": "day", "mood": "tense", "actors": [{"id": "du", "action": "talk"}]} for t_ in T2],
                            [(i * 3.5, i * 3.5 + 3.5) for i in range(len(T2))], "Was in deinem Körper passiert, wenn du dich erschrickst", "fakten", "")
        for sc_b in scs2[2:]:
            assert stage.places.resolve(stage.backdrop(sc_b)) != "street" and not sc_b.get("crowd"), "Körper-Satz als Straßenbild mit Passanten: " + sc_b["text"]
        for sc_b in scs:
            for t_b in (0.1, 1.2, 2.4):
                frame(sc_b, cast_b, t_b)
        for ac_b in ("cower", "freeze", "tremble", "blink", "pant", "pupils", "laugh"):
            for t_b in (0.0, 0.2, 1.0, 2.9):
                rig.pose_at(ac_b, t_b, 3.0, "scared", 0.3, 1)
        from .. import writer as _wr_b
        js_b = _wr_b.polish({"title": "t", "description": "d", "hashtags": ["#koerper"], "tags": ["koerperreaktion"],
                              "scenes": [{"text": "Dann die Finte: Du denkst, du rennst sofort los."}, {"text": "Die Finte des Gegners ist klug."}]})
        assert js_b["hashtags"] == ["#körper"] and js_b["scenes"][0]["text"].startswith("Du denkst") and js_b["scenes"][1]["text"].startswith("Die Finte"), "Regie-Wort gesprochen oder Umlaute fehlen"

    check("Körper-Sätze (Zusammenzucken, Blinzeln, Erstarren, Gehirn-Figur)", _body)

    def _stretched_word():                                       # Sprach-Abgleich (Video 128): ein gedehntes Wort vor einer überhörten Stelle darf dem überhörten Satz nicht die Zeit nehmen
        from .. import ai as _ai_s
        txt_s = "Die Verdauung bremst. Deine Pupillen weiten sich und lassen mehr Licht herein. Du denkst nach."
        heard_s = [("Die", 0.0, 0.2), ("Verdauung", 0.2, 0.9), ("bremst", 0.9, 5.4), ("Du", 5.5, 5.7), ("denkst", 5.7, 6.1), ("nach", 6.1, 6.5)]
        out_s, _ = _ai_s.match_words(txt_s, heard_s, 6.6)
        assert out_s[3][1] < 2.2 and out_s[10][2] > 4.5, f"überhörter Satz zusammengequetscht: {out_s[3]} … {out_s[10]}"
        assert all(b_[1] >= a_[1] for a_, b_ in zip(out_s, out_s[1:])), "Wort-Zeiten nicht aufsteigend"

    check("Sprach-Abgleich: gedehntes Wort vor überhörter Stelle", _stretched_word)

    def _crammed_words():                                        # Sprach-Abgleich (Video 291): ein ans Satzende gestauchter Satz wird über das Loch davor verteilt
        from .. import ai as _ai_c
        txt_c = "Drittens führt jedes Flüstern direkt in die Falle. Die Wände hören mit und plappern jedes Wort sofort nach. Viertens darfst du nie schauen."
        heard_c = [("Drittens", 0.0, 0.5), ("führt", 0.5, 0.8), ("jedes", 0.8, 1.1), ("Flüstern", 1.1, 1.7), ("direkt", 1.7, 2.1), ("in", 2.1, 2.2), ("die", 2.2, 2.35), ("Falle", 2.35, 2.9),
                   ("Die", 6.0, 6.06), ("Wände", 6.06, 6.12), ("hören", 6.12, 6.18), ("mit", 6.18, 6.24), ("und", 6.24, 6.3), ("plappern", 6.3, 6.36), ("jedes", 6.36, 6.42),
                   ("Wort", 6.45, 6.75), ("sofort", 6.75, 7.2), ("nach", 7.2, 7.6), ("Viertens", 8.0, 8.5), ("darfst", 8.5, 8.8), ("du", 8.8, 8.95), ("nie", 8.95, 9.2), ("schauen", 9.2, 9.7)]
        out_c, ratio_c = _ai_c.match_words(txt_c, heard_c, 9.8)
        assert out_c[8][1] < 3.6 and out_c[11][1] < 5.0 and out_c[14][1] > 5.0, f"gestauchter Satz nicht verteilt: {out_c[8:15]}"
        assert abs(out_c[15][1] - 6.45) < 0.05 and abs(out_c[7][1] - 2.35) < 0.05 and abs(out_c[18][1] - 8.0) < 0.05, "sicher gehörte Wörter behalten ihre Zeit"
        assert all(b_[1] >= a_[1] for a_, b_ in zip(out_c, out_c[1:])), "Wort-Zeiten nicht aufsteigend"
        heard_p = [("Eins", 0.0, 0.4), ("zwei", 0.4, 0.8), ("drei", 2.2, 2.6), ("vier", 2.6, 3.0), ("fünf", 3.0, 3.4)]            # eine gewöhnliche Sprechpause bleibt, wie sie ist
        out_p, _ = _ai_c.match_words("Eins zwei. Drei vier fünf.", heard_p, 3.5)
        assert abs(out_p[2][1] - 2.2) < 0.01 and abs(out_p[1][1] - 0.4) < 0.01, f"Pause verändert: {out_p}"

    check("Sprach-Abgleich: ans Satzende gestauchter Satz wird verteilt", _crammed_words)

    def _sea():                                                  # Meerestiere: das genannte Tier ist die Figur, allein und unter Wasser
        T = [("Ein winziger Krebs erzeugt unter Wasser rund viertausendfünfhundert Grad.", "livingroom", [{"id": "du", "action": "shocked", "hold": "phone"}], ["computer"], "close"),
             ("Der Pistolenkrebs knallt seine Schere zu.", "underwater", [], ["explosion"], "event"),
             ("Die unsterbliche Qualle altert rückwärts.", "underwater", [], ["wave"], "event"),
             ("Sie verwandelt ihre Zellen zurück.", "underwater", [{"id": "qualle", "kind": "fish", "action": "jump"}], [], "insert"),
             ("Und jetzt Kraft Nummer drei.", "underwater", [], ["rock"], "event"),
             ("Der Fangschreckenkrebs boxt wie eine Gewehrkugel.", "underwater", [{"id": "krebs", "kind": "monster"}], ["rock"], "event"),
             ("Damit zertrümmert er dicke Aquarienscheiben aus Glas.", "underwater", [], [], "event"),
             ("Mein Goldfisch schaut mich seitdem verdächtig an.", "livingroom", [{"id": "du"}], ["glass"], ""),
             ("Mein Onkel hat Krebs besiegt.", "livingroom", [{"id": "du"}], [], "")]
        scs = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "shot": sh_, "overlay": {"type": "thermo", "value": 44000} if not n_ else None}
                            for n_, (t_, pl_, a_, pr_, sh_) in enumerate(T)], [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T))], "3 Tier-Superkräfte")
        want = ["shrimp", "shrimp", "jelly", "jelly", "mantis", "mantis", "mantis"]
        for n_, k_ in enumerate(want):
            ks = [a.get("kind") for a in scs[n_].get("actors") or []]
            assert ks == [k_], f"Meerestier Szene {n_}: {ks} statt {k_}"
            assert places.resolve(stage.backdrop(scs[n_])) == "underwater", f"Meerestier Szene {n_} nicht unter Wasser"
            assert not any(q.get("type") in ("explosion", "wave") for q in scs[n_].get("props") or []), "Explosion/Welle unter Wasser"
            frame(scs[n_], {"du": {"shirt": "blau"}})
        assert scs[0].get("overlay") is None or scs[0]["overlay"].get("value") == 4500, f"Thermometer mit nicht gesprochener Zahl (44000 statt der gesprochenen 4500): {scs[0].get('overlay')}"
        assert [q.get("type") for q in scs[7].get("props") or []] == ["aquarium"], "Goldfisch ohne Aquarium"
        assert not any(a.get("kind") for a in scs[8].get("actors") or []) and places.resolve(stage.backdrop(scs[8])) != "underwater", "Krankheit Krebs als Tier"
        g = stage.direct([{"text": "Sein Schlag erreicht achtzig Kilometer pro Stunde.", "place": "underwater", "shot": "graphic",
                           "graphic": {"type": "compare", "left": "SCHLAG", "right": "SCHNEIDEN", "value": "80 km/h", "sub": "80 km/h"}}], [(0, 3)], "Tiere")
        assert (g[0].get("graphic") or {}).get("type") != "compare", "Vergleich mit zweimal derselben Zahl"
        TW = [("Als vierte Zutat pflanzen wir das Herz eines Blauwals in die Brust.", "lab", [{"id": "du"}], ""),      # Ausbau 19.11.2026: Blauwal als Wesen
              ("Wir gehen heute zur Wahl und essen eine Walnuss.", "livingroom", [{"id": "du"}], ""),
              ("Der Schweinswal ist der einzige Wal der Ostsee.", "underwater", [], "")]
        for n_, (t_, pl_, a_, sh_) in enumerate(TW):
            w_ = stage.direct([{"text": t_, "place": pl_, "actors": a_, "shot": sh_}], [(0, 4)], "Tiere im Vergleich")[0]
            ks = [x.get("kind") for x in w_.get("actors") or []]
            if n_ == 0:
                assert ks == ["whale"] and places.resolve(stage.backdrop(w_)) == "underwater", f"Blauwal: {ks} am Ort {stage.backdrop(w_)}"
                assert frame(w_, {"du": {"shirt": "blau"}}).getbbox(), "Blauwal-Bild leer"
            else:
                assert "whale" not in ks, f"Wal, wo keiner gemeint ist ({t_}): {ks}"
        from .. import main as _main_w
        assert _main_w.known_thing("blauwal") and _main_w.known_thing("wal"), "Blauwal gilt als unbekannt"
        T2 = [("Kandidat Nummer zwei ist der Axolotl.", "lab", [{"id": "du"}], "graphic"), ("Sogar Rückenmark wächst lückenlos nach.", "lab", [{"id": "du", "action": "shocked"}], ""),
              ("Mediziner erforschen das, um Menschen zu helfen.", "lab", [{"id": "du"}], ""), ("Bärtierchen überleben extreme Kälte.", "kitchen", [{"id": "du", "action": "walk"}], ""),
              ("Sie trocknen jahrelang ohne Wasser einfach aus.", "desert", [], ""), ("Dann wachen sie auf und krabbeln einfach weiter.", "lab", [{"id": "du"}], ""),
              ("Schreib deine Wahl in die Kommentare.", "bedroom", [{"id": "du"}], "")]
        s2 = stage.direct([{"text": t_, "place": pl_, "actors": a_, "shot": sh_, "graphic": {"type": "round", "kicker": "KRAFT 2", "text": "REGENERATION"} if sh_ else None}
                           for t_, pl_, a_, sh_ in T2], [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T2))], "3 Tiere mit Superkräften")
        kinds = [[a.get("kind") or "" for a in sc_.get("actors") or []] for sc_ in s2]
        assert kinds[1] == ["axolotl"], f"Axolotl-Folgesatz: {kinds[1]}"
        assert kinds[2] == [""] and kinds[6] == [""], f"Menschen-Sätze: {kinds[2]} {kinds[6]}"
        assert kinds[3] == ["tardigrade"] and kinds[4] == ["tardigrade"] and kinds[5] == ["tardigrade"], f"Bärtierchen: {kinds[3:6]}"
        for sc_ in s2:
            frame(sc_, {"du": {"shirt": "blau"}})
        T3 = [("Ein Gepard jagt mit hundertzwanzig Kilometern pro Stunde.", "fields", []), ("Er erreicht hundertzwanzig Kilometer pro Stunde.", "fields", []),
              ("Das Problem ist die Landung.", "lab", [{"id": "du"}]), ("Der Adler sieht eine Maus aus drei Kilometern.", "mountain", []),
              ("Ein Floh springt das Zweihundertfache seiner Länge.", "lab", [{"id": "du"}]), ("Naturgesetze gelten immer.", "lab", [{"id": "du"}])]
        s3 = stage.direct([{"text": t_, "place": pl_, "actors": a_} for t_, pl_, a_ in T3], [(n_ * 3, n_ * 3 + 3) for n_ in range(len(T3))], "Was passiert, wenn wir Tiere kreuzen?")
        k3 = [[(a.get("kind") or "", a.get("action") or "") for a in sc_.get("actors") or []] for sc_ in s3]
        assert k3[0] == [("cheetah", "run")] and k3[1] == [("cheetah", "run")], f"Gepard: {k3[:2]}"
        assert not any(k_ for k_, _a in k3[2]) and not any(k_ for k_, _a in k3[5]), f"Landtier bleibt zu lange: {k3[2]} {k3[5]}"
        assert [k_ for k_, _a in k3[3]] == ["eagle"] and k3[4] == [("flea", "jump")], f"Adler/Floh: {k3[3:5]}"
        for sc_ in s3:
            for t_ in (0.2, 1.3):
                frame(sc_, {"du": {"shirt": "blau"}}, t=t_)
        assert not stage.spoken_number(700, "rund viertausend siebenhundert Grad") and stage.spoken_number(4700, "rund viertausend siebenhundert Grad"), "geteiltes Zahlwort"
        assert stage.spoken_number(700, "siebenhundert Grad") and stage.spoken_number(3000, "dreitausend Menschen"), "Zahlwort"
    check("Meerestiere", _sea)
    def _hero():                                                 # Tier im Titel wird Hauptfigur: groß, mit Gefühl, nicht doppelt als Gegenstand
        scs = stage.direct([{"text": "Die Spinne sitzt in deinem Zimmer.", "place": "bedroom", "props": ["lib_tarantel"], "actors": [{"id": "du", "action": "shocked"}]},
                            {"text": "Sie frisst Käfer.", "place": "park", "props": ["lib_tarantel"], "actors": [{"id": "du"}, {"id": "b", "kind": "bee"}]},
                            {"text": "Schluss.", "place": "bedroom"}], [(i * 3, i * 3 + 3) for i in range(3)], "Was wäre, wenn Taranteln Deutschland erobern?")
        heroes = [sc_ for sc_ in scs if any(a.get("kind") == "spider" and a.get("hero") for a in (sc_.get("actors") or []))]
        assert heroes, "Spinne nie als Hauptfigur"
        assert not any(q.get("type") == "lib_tarantel" for sc_ in heroes for q in sc_.get("props") or []), "Spinne doppelt"
        assert scs[1]["props"], "Spinne fehlt neben der Biene"
        for sc_ in scs:
            frame(sc_, t=1.0)
        frame({"place": "park", "actors": [{"id": "x", "kind": "spider", "hero": True}], "shot": "close"})
    check("Tier als Hauptfigur", _hero)
    def _explain():                                              # Erklär-Einblendungen aus dem Satz
        T = ["Taranteln fressen Unmengen an Käfern, Maulwurfsgrillen und schädlichen Insekten.", "Bei zweiundzwanzig Grad fühlt sie sich wohl.",
             "In der Antarktis hat es minus achtzig Grad.", "Der Akku hat nur noch elf Prozent.", "Das ist nicht giftig.", "Das ist streng verboten.",
             "Mit Würfeln, Kugeln und Steinen."]
        scs = stage.direct([{"text": t, "place": "park", "actors": [{"id": "du"}]} for t in T], [(i * 3, i * 3 + 3) for i in range(len(T))], "Test")
        ov = [sc_.get("overlay") or {} for sc_ in scs]
        assert ov[0] == {"type": "checklist", "title": "SPEISEKARTE", "items": [["Käfer", True], ["Maulwurfsgrillen", True], ["Insekten", True]]}, ov[0]
        assert ov[1] == {"type": "thermo", "value": 22.0}, ov[1]
        assert ov[2] == {"type": "thermo", "value": -80.0}, ov[2]
        assert ov[3] == {"type": "bar", "label": "AKKU", "value": 11.0}, ov[3]
        assert ov[4].get("type") != "stamp", "verneinter Stempel"
        assert ov[5] == {"type": "stamp", "text": "VERBOTEN", "color": "red"}, ov[5]
        assert ov[6]["items"][1][0] == "Kugeln", ov[6]
        for o in ov:
            if o:
                assert overlays.frames_for(o), o
    check("Erklär-Einblendungen", _explain)
    def _tw():                                                   # Tageszeit, Wetter und Zitat aus dem Satz
        T = ["Nachts wird es im Garten richtig kalt.", "Draußen regnet es in Strömen.", "Es regnet nicht mehr.", "Im Wohnzimmer hört man den Regen.",
             "Forscher warnen, dass es noch schlimmer wird.", "Max sagt, dass er kommt."]
        scs = stage.direct([{"text": t, "place": "livingroom" if "Wohnzimmer" in t else "park", "time": "day", "actors": [{"id": "du"}]} for t in T],
                           [(i * 3, i * 3 + 3) for i in range(len(T))], "Test")
        assert scs[0]["time"] == "night", scs[0]
        assert scs[1].get("weather") == "rain", scs[1]
        assert not scs[2].get("weather"), "verneinter Regen"
        assert not scs[3].get("weather"), "Regen im Zimmer"
        assert scs[4]["overlay"] == {"type": "quote", "title": "FORSCHER WARNEN", "text": "…dass es noch schlimmer wird."}, scs[4]["overlay"]
        assert (scs[5].get("overlay") or {}).get("type") != "quote", "Zitat mit Namen"
        for sc_ in scs:
            frame(sc_, t=1.0)
    check("Tageszeit, Wetter, Zitat", _tw)
    def _cuts():                                                 # neue Wesen, Gruppen und Schnitt mitten im Satz
        import tempfile
        from pathlib import Path
        scs = stage.direct([{"text": "Ich hab mir einen KI-Agenten geholt.", "place": "office", "actors": [{"id": "du"}]},
                            {"text": "Die Agenten arbeiten Tag und Nacht.", "place": "office", "actors": []},
                            {"text": "Einer hat meinen Computer übernommen.", "place": "office", "props": ["computer"], "actors": [{"id": "du"}]}],
                           [(i * 3.6, i * 3.6 + 3.6) for i in range(3)], "Ich hab mir KI-Agenten geholt")
        assert any(a.get("kind") == "agent" for a in scs[0]["actors"]), scs[0]["actors"]
        assert [a.get("kind") for a in scs[1]["actors"]] == ["agent"] * 3, scs[1]["actors"]
        with tempfile.TemporaryDirectory() as tmp:
            for i, sc_ in enumerate(scs):
                stage.render_scene(sc_, {}, 2.8, Path(tmp) / f"c{i}.mp4", index=i)
    check("Schnitt im Satz und Gruppen", _cuts)
    def _brain():                                                # Gehirn als Figur, Fachbegriff als Schild, Schnitt nur auf genannte Dinge
        scs = stage.direct([{"text": "Dein Gehirn schlägt Alarm.", "place": "zimmer", "props": [{"type": "computer"}],
                             "actors": [{"id": "gehirn_bot", "action": "shocked", "emotion": "shocked"}]},
                            {"text": "Das nennt sich hypnagoger Zuckungsimpuls.", "place": "schlafzimmer", "time": "night", "actors": [{"id": "du"}]},
                            {"text": "Das ist der sogenannte Türrahmen-Effekt.", "place": "flur", "actors": [{"id": "du"}]}],
                           [(i * 3.6, i * 3.6 + 3.6) for i in range(3)], "Drei Macken deines Gehirns")
        _pl, _n, _s, acts, props, _w = stage._prepare(scs[0], {"gehirn_bot": {"kind": "agent"}})
        assert [a["kind"] for a in acts] == ["brain"], acts
        assert not stage._said_prop("computer", scs[0]["text"].lower()) and stage._said_prop("computer", "am pc zocken")
        assert (scs[1].get("overlay") or {}).get("text") == "HYPNAGOGER ZUCKUNGSIMPULS", scs[1].get("overlay")
        assert stage._term("Das nennt sich Liebe.") is None and stage._term("Er nennt sich selbst König.") is None
        for m in ("", "angry", "shocked", "sad", "happy"):
            assert extras.creature("brain", 1.0, -1, 0.5, m, 1.0)
        for sc_ in scs:
            frame(sc_)
    check("Gehirn-Figur, Fachbegriff, genannte Dinge", _brain)
    def _bed():                                                  # Schlafen/Wecken spielt im Schlafzimmer mit der Hauptfigur – nicht auf der Straße
        scs = stage.direct([{"text": "Dein Gehirn schlägt Alarm.", "place": "zimmer", "actors": [{"id": "du"}]},
                            {"text": "Statt dich friedlich schlafen zu lassen, weckt er dich auf.", "place": "street", "time": "night", "shot": "event", "crowd": "walk"}],
                           [(0, 3.6), (3.6, 7.2)], "Drei Macken deines Gehirns")
        assert places.resolve(scs[1]["place"]) == "bedroom" and not scs[1].get("crowd"), scs[1]
        assert [a.get("id") for a in scs[1]["actors"]] == ["du"] and scs[1]["actors"][0].get("action") != "walk", scs[1]["actors"]
        frame(scs[1])
    check("Schlafen und Wecken im Schlafzimmer", _bed)
    def _hook():                                                 # Einstieg: schwache Anfänge erkannt, erstes Bild mit Reaktion und Ruck
        from .. import writer
        assert writer.hook_weak({"title": "Was passiert ohne Schwerkraft?", "scenes": [{"text": "Was wäre, wenn die Schwerkraft verschwindet?"}]})
        assert not writer.hook_weak({"title": "KI-Agenten", "scenes": [{"text": "Mein KI-Agent hat gerade gekündigt."}]})
        assert writer.hook_weak({"title": "KI-Agenten", "scenes": [{"text": "Mein Laptop hat gerade gekündigt."}]})          # Thema fehlt
        assert not writer.hook_weak({"title": "3 Tier-Superkräfte, die unmöglich wirken", "scenes": [{"text": "Drei Tier-Superkräfte, die eigentlich unmöglich sind."}]})
        scs = stage.direct([{"text": "Dein Auto fliegt gleich davon.", "place": "street", "actors": [{"id": "du"}]},
                            {"text": "Weiter.", "place": "street"}, {"text": "Schluss.", "place": "street"}], [(0, 3), (3, 6), (6, 9)], "Test")
        assert scs[0]["actors"][0]["emotion"], scs[0]["actors"]
        fr = frame(scs[0], t=0.1)
        for t in (0.0, 0.2, 0.49, 0.6):
            assert stage._camera(fr.convert("RGB"), t, 3.0, {"opener": True}).size == (1080, 1920)
    check("Einstieg", _hook)
    def _mimik():                                                # Lippen nur beim Selbst-Sprechen, Mundform je Silbe, Gesten zum Inhalt
        assert stage.lips("Ich habe mir gedacht …") and stage.lips('Er ruft: „Lauf!“') and not stage.lips("Du wachst auf und alles ist weg.")
        w = [("Warum", 0.0, 0.4), ("nie?", 0.4, 0.8), ("Plötzlich", 2.0, 2.6), ("explodiert", 2.6, 3.2)]
        assert stage._mouth(1.4, w)[0] == 0.0                     # Pause: Mund zu
        assert stage._mouth(0.0, w)[0] == 0.0 and stage._mouth(0.1, w)[1] == "a" and stage._mouth(0.6, w)[1] == "e"
        assert max(stage._mouth(x / 100, w)[0] for x in range(0, 80)) > 0.6
        plan = stage.gesture_plan(w, 0.0, False)
        assert ("shock" in [n for _, n in plan]) and all(b - a >= stage.GAP - 1e-6 for (a, _), (b, _) in zip(plan, plan[1:])), plan
        assert "shrug" in [n for _, n in stage.gesture_plan([("Wer", 0, 0.3), ("war", 0.3, 0.6), ("das?", 0.6, 1.0)], 0.0, False)]
        assert not [n for _, n in stage.gesture_plan([("du", 0, 0.3)], 0.0, False)]          # Erzähler sagt „du“: kein Zeigen
        sc_ = {"text": "Du wachst auf.", "place": "bedroom", "actors": [{"id": "du", "action": "talk", "speaks": True}]}
        assert not stage._prepare(dict(sc_), {})[3][0]["lips"]
        for name in rig.GESTURES:
            p, _ = rig.pose_at("talk", 0.6, 3.0, "", 0.0, 1, (name, 0.5))
            assert rig.draw(rig.Look.from_spec({}, "du", 0), p, 1, 1.0)[0].size[0] > 10, name
        for shp in ("a", "o", "e"):
            p, _ = rig.pose_at("talk", 0.6, 3.0, "", 0.8, 1, None, shp)
            assert p.shape == shp and p.mouth == 0.8
            rig.draw(rig.Look.from_spec({}, "du", 0), p, 1, 1.0)
    check("Mimik und Gesten", _mimik)
    def _sound():                                                # Klänge bildgenau: Whoosh-Spitze nach dem Schnitt, nichts doppelt
        import tempfile
        from pathlib import Path
        from .. import sound
        old = sound._LIB
        try:
            sound._LIB = {"sfx": {r: [{"file": f"{r}.ogg", "onset": 0.01, "peak": 0.2, "dur": 0.5}] for r in sound.GAIN}}
            out = sound.place([(2.0, "whoosh"), (2.03, "tick"), (3.0, "pop"), (3.05, "pop"), (3.3, "pop"), (0.0, "whoosh")], 10)
            starts = [round(t, 3) for t, _, _ in out]
            assert abs(starts[1] - (2.0 + 0.037 - 0.2)) < 1e-6, out           # Whoosh am lautesten 37 ms nach dem Schnitt
            assert len(out) == 4 and starts[0] == 0.0, out                     # Tick neben Whoosh weg, Pop-Abstand 114 ms
            assert sound.ambience_for({"place": "street"}) == "city" and sound.ambience_for({"place": "kitchen"}) == ""
            assert sound.ambience_for({"place": "forest", "time": "night"}) == "night"
        finally:
            sound._LIB = old
        sc = {"text": "Plötzlich!", "place": "livingroom", "props": ["lamp"], "actors": [{"id": "du", "action": "shocked", "speaks": True}]}
        with tempfile.TemporaryDirectory() as tmp:
            stage.render_scene(sc, {}, 1.2, Path(tmp) / "s.mp4", [("Plötzlich!", 0.1, 0.6)], 0.0)
        assert ("hit" in [r for _, r in sc["_sfx"]]) and ("pop" in [r for _, r in sc["_sfx"]]), sc["_sfx"]
    check("Klang-Platzierung", _sound)
    def _poster():                                               # Titelbild: Motiv aus Titel/Szenen, nicht dasselbe wie beim letzten Video
        import tempfile
        from pathlib import Path
        scs = [{"actors": [{"kind": "tardigrade"}]}, {"actors": [{"kind": "tardigrade"}, {"kind": "jelly"}]}, {"actors": [{"kind": "cheetah"}]}]
        assert stage.poster_hero("Was wenn wir Tier-Gene kreuzen?", scs, {"x": {"kind": "shrimp"}}) == "tardigrade"
        assert stage.poster_hero("Was wenn wir Tier-Gene kreuzen?", scs, {}, ["tardigrade"]) == "jelly"
        assert stage.poster_hero("Die Spinne in deinem Bett", scs) == "spider"
        assert stage.poster_hero("Warum wir schlafen", []) == ""
        with tempfile.TemporaryDirectory() as tmp:
            for pal in (0, 1):
                stage.poster({"hero_kind": "jelly", "palette": pal}, {}, Path(tmp) / f"p{pal}.jpg", "Qualle")
    check("Titelbild-Motiv", _poster)
    def _cold():                                                 # Vorgriff: erstes Bild zeigt das stärkste Bild statt herumstehender Leute
        scs = [{"text": "Drei Regeln, die eskalieren.", "place": "street", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Und die letzte rettet dich.", "place": "school", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Du packst Melonen ein.", "place": "street", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Deine Beine brechen.", "place": "street", "props": [{"type": "ball"}], "actors": [{"id": "du", "action": "fall"}]},
               {"text": "Ende.", "place": "park", "actors": [{"id": "du"}]}, {"text": "Ende.", "place": "park", "actors": [{"id": "du"}]}]
        stage._cold_open(scs)
        assert scs[0].get("_cold_open") and scs[0]["actors"][0]["action"] == "fall" and scs[0]["text"].startswith("Drei"), scs[0]
        busy = [{"text": "x", "place": "street", "props": [{"type": "ball"}, {"type": "lamp"}], "actors": [{"id": "du", "action": "run"}]}] + scs[1:]
        stage._cold_open(busy)
        assert not busy[0].get("_cold_open")                     # schon starkes erstes Bild: bleibt
        frame(scs[0])
    check("Vorgriff im ersten Bild", _cold)
    def _women():                                                # Frauenfiguren: alle Frisuren, beide Blickrichtungen, viele Posen
        for hair in ("long", "bun", "ponytail", "bob", "curly", ""):
            lk = rig.Look.from_spec({"hair": hair, "gender": "w", "glasses": hair == "bun"}, "x", 0)
            assert lk.fem
            for f in (1, -1):
                for act in ("talk", "shocked", "walk", "sad", "jump", "sleep", "fall"):
                    p, _ = rig.pose_at(act, 0.7, 3.0, "", 0.4, 2)
                    im = rig.draw(lk, p, f, 1.0)[0]
                    assert im.getbbox(), (hair, f, act)
        assert not rig.Look.from_spec({"shirt": "blau"}).fem
        assert stage.balance_cast({"du": {"shirt": "blau"}}, 4)["du"].get("gender") == "w"
        assert stage.balance_cast({"du": {"shirt": "blau"}}, 5)["du"] == {"shirt": "blau"}
        assert stage.balance_cast({"ich": {}}, 4) == {"ich": {}}
    check("Frauenfiguren", _women)
    def _motion():                                               # Kamera fährt sichtbar, lange Szenen schneiden, gleiche Bilder werden variiert
        import tempfile
        from pathlib import Path
        fr = frame({"place": "park", "actors": [{"id": "du"}]})
        for mv in ("push", "pull", "pan_l", "pan_r"):
            a = stage._camera(fr.convert("RGB"), 0.0, 4.0, {"move": mv, "tight": True})
            b = stage._camera(fr.convert("RGB"), 3.9, 4.0, {"move": mv, "tight": True})
            assert a.size == (1080, 1920) and a.tobytes() != b.tobytes(), mv
        cam = {"punch": None}
        cut, kind, _ = stage._cut_plan({"text": "Mutige Taucher tauchen hinab."}, "", None, False, False, "underwater",
                                       [{"action": "idle", "kind": "diver", "say": "", "hold": ""}], [], 7.0, cam, 2)
        assert cut is not None, "lange ruhige Szene muss schneiden"
        cut2, kind2, _ = stage._cut_plan({"text": "Zwei warten."}, "", None, False, False, "park",
                                         [{"action": "idle", "kind": "", "say": "", "hold": ""}, {"action": "idle", "kind": "", "say": "", "hold": ""}],
                                         [], 4.0, {"punch": None}, 0)
        assert kind2 == "flip", kind2                              # zwei Personen: Gegenschnitt statt angeschnittener Großaufnahme
        scs = [{"place": "park", "actors": [{"id": "rex", "kind": "dog", "action": "idle"}]}, {"place": "park", "actors": [{"id": "rex", "kind": "dog", "action": "idle"}]},
               {"place": "park", "actors": [{"id": "rex", "kind": "dog", "action": "idle"}]}]
        stage._vary_repeats(scs)
        sig = [stage._look_sig(x) for x in scs]
        assert sig[0] != sig[1] and sig[1] != sig[2], sig
        with tempfile.TemporaryDirectory() as tmp:
            stage.render_scene({"text": "Zwei warten lange.", "place": "park", "actors": [{"id": "a"}, {"id": "b"}]}, {}, 4.0, Path(tmp) / "f.mp4", index=0)
        from .. import render as rnd
        assert "hblur" not in rnd.TOON_TRANSITIONS and "cut" in rnd.TOON_TRANSITIONS
    check("Bewegung und Schnitt", _motion)
    def _loop():                                                 # Rehook/Finte: nur Umformulierungen, die den Inhalt behalten
        from .. import writer
        js = {"title": "Schatz", "scenes": [{"text": t} for t in ["Eins.", "Zwei.", "Soldaten versenken Kisten im See.", "Das Gerücht vom Gold entsteht.",
              "Taucher holen die Kisten hoch.", "Darin liegt kein Gold, sondern Falschgeld.", "Es sollte die Wirtschaft der Feinde zerstören.", "Ende."]]}
        old_chat = writer.ai.chat_json
        writer.ai.chat_json = lambda *a, **k: ({"edits": [{"i": 6, "text": "Gold? Falsch – darin liegt Falschgeld.", "why": "finte"},
                                                          {"i": 7, "text": "Nur wozu?", "why": "rehook"}, {"i": 5, "text": "Taucher holen 500 Kisten hoch.", "why": "x"},
                                                          {"i": 1, "text": "Anders.", "why": "x"}]}, "t")
        try:
            out = writer.loop_pass(js, "Schatz")
        finally:
            writer.ai.chat_json = old_chat
        t = [x["text"] for x in out["scenes"]]
        assert t[5].startswith("Gold? Falsch") and t[6].startswith("Es sollte") and "500" not in t[4] and t[0] == "Eins.", t
        js2 = {"title": "Vier Typen", "scenes": [{"text": t_} for t_ in ["Eins.", "Zwei.", "Wer satt sagt, bekommt bei Oma Nachschlag.",
               "Nach dem dritten Kloß gebe ich auf, aber Oma legt den vierten drauf.", "Mein Teller wird bei Oma nie leer.", "Nummer zwei, der Onkel.", "Er erzählt.", "Ende."]]}
        writer.ai.chat_json = lambda *a, **k: ({"edits": [{"i": 4, "text": "Nach dem dritten Kloß gebe ich auf, aber weißt du, was Oma danach macht?", "why": "rehook"},
                                                          {"i": 5, "text": "Mein Teller wird bei Oma nie leer, aber warum eigentlich?", "why": "rehook"}]}, "t")
        try:
            t2 = [x["text"] for x in writer.loop_pass(js2, "Vier Typen")["scenes"]]
        finally:
            writer.ai.chat_json = old_chat
        assert t2[3].endswith("vierten drauf.") and t2[4].endswith("nie leer."), t2   # Pointe bleibt; keine offene Frage direkt vor „Nummer zwei“
    check("Spannungsbogen (Rehook/Finte)", _loop)
    def _bounce():                                               # Musik-Kugel: jeder Ton trifft genau eine Scheibe, alle Melodien, Ton und Bild
        import math
        import tempfile
        from pathlib import Path
        from .. import bounce
        for song in bounce.SONGS:
            hits, total = bounce.notes(song)
            assert 40 <= len(hits) <= 220 and 15 < total < 70, (song, len(hits), total)
            segs, start = bounce.path(hits, 3)
            for sg in segs:
                bx, by = bounce.ball_at(sg["t"], segs, start)
                assert math.hypot(bx - sg["p"][0], by - sg["p"][1]) < 0.5, song
                assert bounce.BOX[0] - 1 <= sg["p"][0] <= bounce.BOX[2] + 1 and bounce.BOX[1] - 1 <= sg["p"][1] <= bounce.BOX[3] + 1, song
        bounce.SONGS["_test"] = ("Test", "Test", 240, bounce._seq("C5:1 E5:1 G5:1 C6:2"))
        try:
            with tempfile.TemporaryDirectory() as tmp:
                dur, thumb = bounce.render("_test", Path(tmp) / "b.mp4", seed=1, work=Path(tmp))
                assert (Path(tmp) / "b.mp4").stat().st_size > 10000 and thumb.exists()
        finally:
            bounce.SONGS.pop("_test", None)
        hits, _t = bounce.notes("fuer_elise")               # echter Abprall: Bewegung entlang der Scheibe bleibt erhalten
        segs, start = bounce.path(bounce.with_ghosts(hits), 4)
        for sg in segs[:-1]:
            nx, ny = sg["n"]
            vi, vo = sg["v_in"], sg["v_out"]
            ti = (vi[0] - (vi[0] * nx + vi[1] * ny) * nx, vi[1] - (vi[0] * nx + vi[1] * ny) * ny)
            to = (vo[0] - (vo[0] * nx + vo[1] * ny) * nx, vo[1] - (vo[0] * nx + vo[1] * ny) * ny)
            assert math.hypot(ti[0] - to[0], ti[1] - to[1]) < 1.0 and vi[0] * nx + vi[1] * ny < 0
        ap = bounce.appear_times(segs, start)
        assert all(a < sg["t"] for a, sg in zip(ap, segs))
        tt_ = [sg["t"] for sg in segs]                    # Scheiben stehen schon lange vorher da (nicht kurz vor dem Aufprall)
        assert sum(1 for j, a in enumerate(ap) if a <= bounce.appear_at(tt_, j) + 0.001) >= 0.95 * len(segs)
        assert all(a <= 0.001 for a in ap[:3]), ap[:3]      # die ersten Scheiben sind ab Bild 1 da
        assert bounce.ball_at(0.0, segs, start) == start and bounce.ball_at(0.2, segs, start) == start   # Kugel liegt erst auf der Startklappe
        with tempfile.TemporaryDirectory() as tmp:            # Lied-Modus: Einsätze in einer Aufnahme finden
            src = Path(tmp) / "src.wav"
            h2, tot2 = bounce.notes("bergkoenig", start=0.0)
            bounce.audio(h2, tot2, src, 1)
            st, ln, found = bounce.song_hits(src, length=20)
            real = [t for t, _ in h2 if st <= t <= st + ln]
            good = sum(1 for t, _ in found if min(abs(st + t - r) for r in real) < 0.04)
            assert good >= 0.9 * len(found) and len(found) >= 0.8 * len(real), (good, len(found), len(real))
        from .. import remix                              # Remix: jeder Stil ergibt einen Track, Töne liegen in der Melodie-Reihenfolge
        with tempfile.TemporaryDirectory() as tmp:            # Melodie statt Schlagzeug: in einem Remix mit Beat trifft die Kugel die Melodietöne
            for stl in ("trap", "edm"):
                wav_m = Path(tmp) / f"m_{stl}.wav"
                h4, _t4 = remix.build(bounce.SONGS["korobeiniki"], remix.KEYS["korobeiniki"], stl, wav_m, seed=1)
                f4 = bounce.melody_onsets(bounce._decode(wav_m, 11025), 11025, max_rate=6)
                true4 = [t for t, _ in h4]
                prec = sum(1 for t, _ in f4 if min(abs(t - u) for u in true4) < 0.05) / max(1, len(f4))
                rec = sum(1 for u in true4 if any(abs(t - u) < 0.05 for t, _ in f4)) / len(true4)
                assert prec >= 0.6 and rec >= 0.8, (stl, round(prec, 2), round(rec, 2))
        assert not bounce.instrumental({"title": "I Insist (Remix)", "tags": [{"name": "rap"}, {"name": "instrumental"}]})
        assert bounce.instrumental({"title": "Night Drive", "tags": [{"name": "instrumental"}]}) and not bounce.instrumental({"title": "x", "tags": []})
        assert set(bounce.SONGS) <= set(remix.KEYS)
        with tempfile.TemporaryDirectory() as tmp:            # Schluss: kein leeres Bild nach dem letzten Ton (Video 134 lief vier Sekunden leer weiter)
            for mel_, stl in (("saints", "pop"), ("funkel", "phonk")):
                h5, t5 = remix.build(bounce.SONGS[mel_], remix.KEYS[mel_], stl, Path(tmp) / "e.wav", seed=2)
                sg5, st5 = bounce.path(bounce.with_ghosts(h5), 2)
                end5 = bounce.end_time(sg5, st5)
                assert h5[-1][0] + 0.8 <= end5 <= h5[-1][0] + 3.9 and end5 <= t5, (mel_, end5, t5, h5[-1])
                by5 = bounce.ball_at(end5 - bounce.END_HOLD - 2 / bounce.FPS, sg5, st5)[1]
                assert by5 <= bounce.H + bounce.BALL_R, (mel_, by5)      # bis kurz vor Schluss ist die Kugel noch im Bild
            import subprocess
            import wave as _wave
            import numpy as _np
            with _wave.open(str(Path(tmp) / "e.wav")) as w5:           # Aussteuerung: Abstand zum Vollausschlag (AAC übersteuerte)
                x5 = _np.frombuffer(w5.readframes(w5.getnframes()), "<i2")
            assert 0.5 < abs(x5).max() / 32768 <= remix.TRUE_PEAK + 0.01, abs(x5).max()
            for mel_, stl, sd in (("bella_ciao", "glas", 165), ("saints", "pop", 135)):   # Video 165: Glas-Klirren lag auf +4,4 dBTP, zwei Scheiben über Eck
                h6, _t6 = remix.build(bounce.SONGS[mel_], remix.KEYS[mel_], stl, Path(tmp) / "g.wav", seed=sd)
                with _wave.open(str(Path(tmp) / "g.wav")) as w6:
                    x6 = _np.frombuffer(w6.readframes(w6.getnframes()), "<i2").reshape(-1, 2)[:, 0] / 32767
                assert remix.true_peak(x6) <= remix.TRUE_PEAK + 0.01, (stl, remix.true_peak(x6))   # Spitze zwischen den Abtastwerten
                f6 = _np.abs(_np.fft.rfft(x6)) ** 2
                assert f6[int(19000 * len(x6) / remix.SR):].sum() < 0.001 * f6.sum(), stl          # kein Rauschen an der halben Abtastrate
                hg6 = bounce.with_ghosts(h6)
                sg6, _st6 = bounce.path(hg6, sd)
                tm6 = [g["t"] for g in sg6]
                rc6 = [bounce._pane_rect(g["p"], g["n"]) for g in sg6]
                for a6 in range(len(sg6)):                  # gleichzeitig sichtbare Scheiben berühren sich nicht
                    for b6 in range(a6 + 1, len(sg6)):
                        if tm6[a6] > bounce.appear_at(tm6, b6):
                            assert not bounce._rects_touch(rc6[a6], rc6[b6]), (mel_, a6, b6)
            dur5, _th = bounce.render({"remix": "saints", "style": "pop"}, Path(tmp) / "s.mp4", seed=134, work=Path(tmp))
            assert 23.5 < dur5 < 25.5, dur5                          # vorher 27,9 s
            out5 = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(Path(tmp) / "s.mp4")],
                                  capture_output=True, text=True).stdout.strip()
            assert abs(float(out5) - dur5) < 0.15, (out5, dur5)
        with tempfile.TemporaryDirectory() as tmp:
            for stl in remix.STYLES:
                h3, tot3 = remix.build(bounce.SONGS["ode_freude"], remix.KEYS["ode_freude"], stl, Path(tmp) / f"{stl}.wav", seed=1)
                assert len(h3) >= 60 and all(a[0] < b[0] for a, b in zip(h3, h3[1:])) and (Path(tmp) / f"{stl}.wav").stat().st_size > 100000, stl
        t_c, d_c, tags_c, n_c = bounce.meta({"credit": "Musik: „X“ von Y – CC BY 4.0 – https://ccmixter.org/x", "name": "X", "who": "Y"})
        assert "CC BY 4.0" in d_c and "ccmixter" in d_c                 # Namensnennung steht in der Beschreibung
        t_r, d_r, tags_r, n_r = bounce.meta({"remix": "bergkoenig", "style": "phonk"})
        assert "Phonk" in n_r and "Bergkönig" not in d_r and "#remix" in tags_r   # Lösung wird in den Kommentaren geraten, nicht verraten
        title, desc, tags, name = bounce.meta("ode_freude")
        assert name not in desc and "Kommentare" in desc and title and "#musik" in tags
    check("Musik-Kugel", _bounce)
    check("Neon-Look", lambda: graphics.neon(frame({"place": "street", "crowd": "walk"}), 1.0))
    check("Neon-Kulisse", lambda: graphics.tint(places.background("street", True)))
    # Regie mit zufälligen und kaputten Drehbüchern
    rnd = random.Random(1)
    junk = [None, "", 0, 3.5, [], {}, "xyz", ["a"], {"type": None}, {"elements": None}, {"elements": ["forest", 3, None]}, True]
    texts = ["Plötzlich fällt überall der Strom aus und alle rennen in Panik weg.", "Es ist ganz ruhig im Wald.", "In ganz Deutschland jubeln die Menschen.",
             "Weltweit steigen die Preise, die Supermärkte sind leergekauft.", "", None, "Der Fluss trocknet aus, die Ernte verdorrt, niemand ist da.",
             "Am Bahnhof steht alles still.", "Die Sonne verschwindet, es wird stockdunkel."]
    keys = ("place", "backdrop", "time", "weather", "props", "actors", "crowd", "mood", "shot", "overlay", "hud", "highlight")
    for n in range(260):
        scenes = []
        for _ in range(rnd.randint(1, 6)):
            sc = {"text": rnd.choice(texts)}
            for k in keys:
                r = rnd.random()
                if r < 0.35:
                    sc[k] = rnd.choice(junk)
                elif r < 0.75:
                    sc[k] = {"place": rnd.choice(all_places + ["straße", "nirgendwo"]), "backdrop": {"sky": rnd.choice(["", "red", "x"]), "ground": rnd.choice(list(places.GROUNDS) + ["x"]),
                             "elements": rnd.sample(sorted(set(places.BACK) | set(places.MID) | set(places.FRONT_EL)) + ["x"], 3)},
                             "time": rnd.choice(["day", "night", "x"]), "weather": rnd.choice(["rain", "quake", "dark", "x"]),
                             "props": rnd.sample(sorted(extras.PROPS) + sorted(extras.HELD) + ["x", 5, None, {"type": "car", "pos": "left"}, {"pos": 3}], 3),
                             "actors": [{"id": rnd.choice(["du", "tom", "rex", None, 4]), "action": rnd.choice(actions), "emotion": rnd.choice(emotions),
                                         "emote": rnd.choice(["!", "", None, 3]), "pos": rnd.choice(["left", "x", None, 300]), "to": rnd.choice([None, "right", "x"]),
                                         "speaks": rnd.choice([True, False, None, "ja"]), "hold": rnd.choice([None, "handy", "x", 2])} for _ in range(rnd.randint(0, 4))],
                             "crowd": rnd.choice(["panic", "walk", "worried", "x"]), "mood": rnd.choice(["panic", "tense", "calm", "x"]),
                             "shot": rnd.choice(["event", "close", "insert", "wide", "graphic", "x"]), "overlay": rnd.choice(ovs), "hud": "TAG 1", "highlight": ["a"]}[k]
            scenes.append(sc)
        times = [(i * 3.0, i * 3.0 + 3.0) for i in range(len(scenes))]
        if check(f"Regie Drehbuch {n}", lambda: stage.direct(scenes, times, "Drohnen überwachen", rnd.choice(["", "grusel"]), rnd.choice(["", "neon"])) or True):
            for i, sc in enumerate(scenes):
                check(f"Regie Drehbuch {n} Szene {i}: {str(sc)[:300]}", lambda: frame(sc, t=rnd.choice((0.0, 1.0, 2.9))))
    def _bugs():                                                 # „Videospiel-Bugs“: kein Käfer im Bild, keine Strichliste, Programm-Absturz ist kein Sturz
        from .. import writer
        from . import library
        it = library.clean({"name": "insekt", "aliases": ["käfer", "bug", "gift"], "height_m": 0.1,
                            "shapes": [{"t": "ellipse", "cx": 200, "cy": 300, "rx": 80, "ry": 100, "c": "#cc3333"}, {"t": "rect", "x": 150, "y": 200, "w": 100, "h": 60, "c": "#222222"}]})
        assert it and it["aliases"] == ["käfer"], it
        T = ["Drei Videospiel-Bugs, die unser Leben ruinieren würden.", "Einer davon macht deinen Einkaufsbeutel überflüssig."] \
            + [f"{o} Bug: Etwas passiert." for o in ("Zweiter", "Dritter", "Vierter", "Fünfter", "Sechster", "Siebter")]
        assert writer.list_trouble({"scenes": [{"text": t} for t in T]}), "Strichliste nicht erkannt"
        assert not writer.list_trouble({"scenes": [{"text": t} for t in ["Drei Tier-Superkräfte, die unmöglich sind.", "Die letzte rettet Leben.", "Nummer eins: der Krebs.",
                                                                         "Er knallt beim vierten Versuch.", "Zweitens die Qualle.", "Die dritte Kraft ist die stärkste."]]})
        js = writer.polish({"scenes": [{"text": "x", "overlay": {"type": "counter", "value": 99, "unit": "99 STÜCK"}}]})
        assert js["scenes"][0]["overlay"]["unit"] == "STÜCK", js
        sc = [{"text": "Die Schwerkraft setzt kurz aus und du schwebst.", "place": "street", "actors": [{"id": "du", "action": "float"}]},
              {"text": "Das Spiel stürzt ab und du wachst in deinem Bett auf.", "place": "bedroom", "actors": [{"id": "du", "action": "sit"}]},
              {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc, [(0, 3), (3, 6), (6, 9)], "Videospiel-Bugs im Alltag", "whatif")
        assert not sc[1].get("float"), sc[1]
        assert not any("insekt" in str(p_) for s_ in sc for p_ in (s_.get("props") or [])), sc
    check("Bugs: kein Käfer, keine Strichliste, Absturz", _bugs)
    def _neighbours():                                           # Video 144 „Nachbarn“: Aufzählung ohne Aufzählung, Keule bei „Club“, doppelter Zähler, fremde Liste, fremdes Schild, Tür als Großaufnahme
        from .. import writer
        from . import library
        T = ["Vier Nachbarn, die dein Leben zur Hölle machen.", "Der letzte Vorfall treibt mich in den Wahnsinn.", "Die Wand vibriert seit Stunden.",
             "Also bin ich rübergegangen.", "Aber Uwe hat nicht geöffnet.", "Jetzt habe ich Ohrstöpsel."]
        assert str(writer.list_trouble({"scenes": [{"text": t} for t in T]})).startswith("Der Einstieg"), "angekündigte Aufzählung fehlt, nicht erkannt"
        assert not writer.list_trouble({"scenes": [{"text": t} for t in ["Fünf Sekunden, die alles verändern.", "Die Schwerkraft fällt aus.", "Alles schwebt.", "Dann kracht es."]]})
        it = library.clean({"name": "keule", "aliases": ["keulen", "club"], "height_m": 0.8,
                            "shapes": [{"t": "ellipse", "cx": 200, "cy": 300, "rx": 80, "ry": 100, "c": "#cc3333"}, {"t": "rect", "x": 150, "y": 200, "w": 100, "h": 60, "c": "#222222"}]})
        assert it and it["aliases"] == ["keulen"], it
        sc = [{"text": "Nachbarn, die dein Leben zur Hölle machen.", "place": "hallway", "actors": [{"id": "du", "action": "talk"}], "overlay": {"type": "tag", "text": "NACHTSCHICHT"}},
              {"text": "Der Lärm treibt mich seit vierundvierzig Stunden in den Wahnsinn.", "place": "bedroom", "actors": [{"id": "du", "action": "walk"}],
               "overlay": {"type": "counter", "label": "", "value": 44, "unit": "STUNDEN"}},
              {"text": "Die Wand vibriert seit vierundvierzig Stunden ohne Pause.", "place": "bedroom", "actors": [{"id": "du", "action": "cower"}],
               "overlay": {"type": "counter", "label": "STUNDEN LÄRM", "value": 44, "unit": "STUNDEN"}},
              {"text": "Viele drohen jetzt mit Mietminderung.", "place": "office", "actors": [{"id": "du", "action": "talk"}],
               "overlay": {"type": "checklist", "title": "MIETMINDERUNG", "items": [["Geld", False], ["Gurken", True]]}},
              {"text": "Er hat mir eine Melone vor die Tür gelegt.", "place": "hallway", "shot": "insert", "props": [{"type": "door"}], "actors": []},
              {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage._last_look(sc, "Nervige Nachbarn")
        assert not sc[0].get("overlay"), sc[0]
        assert sc[1].get("overlay") and not sc[2].get("overlay"), (sc[1], sc[2])
        assert not sc[3].get("overlay"), sc[3]
        assert sc[4].get("shot") != "insert" and sc[4].get("actors"), sc[4]
        keep = [{"text": "Im August 1914 beginnt der Krieg.", "overlay": {"type": "tag", "text": "AUGUST 1914"}},
                {"text": "Du packst Wasser, Brot und Kerzen ein.", "overlay": {"type": "checklist", "title": "CHECKLISTE", "items": [["Wasser", True], ["Brot", True]]}}]
        stage._last_look(keep, "")
        assert keep[0].get("overlay") and keep[1].get("overlay"), keep
    check("Nachbarn: Aufzählung, Club, doppelter Zähler, fremde Liste", _neighbours)
    def _labels():                                               # Nummern-Schild nur beim Satz mit der Nummer, Stempel nur mit Wort aus dem Satz, kein Zuckerhaufen ohne Anlass
        from .. import writer
        sc = [{"text": "Drei verrückte Regeln, die im Alltag eskalieren würden.", "place": "street", "actors": [{"id": "du", "action": "talk"}]},
              {"text": "Und die letzte Regel macht jede Prüfung unbesiegbar.", "place": "classroom", "actors": [{"id": "du", "action": "think"}],
               "overlay": {"type": "tag", "text": "REGEL NUMMER EINS"}},
              {"text": "Der normale Einkaufsbeutel wird dadurch völlig überflüssig.", "place": "supermarket", "actors": [{"id": "du", "action": "shake"}],
               "overlay": {"type": "stamp", "text": "GRATIS", "color": "green"}},
              {"text": "Aber in echt wiegen diese Früchte zusammen fast eine Tonne.", "place": "street", "actors": [{"id": "du", "action": "shocked"}], "props": ["pile"]},
              {"text": "Zweitens: Das ist streng verboten.", "place": "street", "actors": [{"id": "du", "action": "talk"}], "overlay": {"type": "stamp", "text": "VERBOTEN", "color": "red"}},
              {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc, [(i * 3, i * 3 + 3) for i in range(len(sc))], stage.topic_head("Regeln im Alltag – mit Einkaufsbeutel, Zucker und Apfel erklärt, jede Regel drei Sätze, bitte genau so und nicht anders"), "whatif")
        assert "REGEL NUMMER EINS" not in str(sc[1].get("overlay")), sc[1].get("overlay")
        assert "GRATIS" not in str(sc[2].get("overlay")), sc[2].get("overlay")
        assert not any("pile" in str(q) for q in sc[3].get("props") or []), sc[3].get("props")
        assert "VERBOTEN" in str(sc[4].get("overlay")), sc[4].get("overlay")
        sc2 = [{"text": "Drei verrückte Regeln.", "place": "street", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Du steckst einfach neunundneunzig schwere Wassermelonen in deine Hosentasche.", "place": "supermarket", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Aber in echt wiegen diese Früchte zusammen fast eine ganze Tonne.", "place": "street", "actors": [], "props": ["pile"]},
               {"text": "Ein kleiner Apfel lässt den blauen Fleck am Knie verschwinden.", "place": "livingroom", "actors": [{"id": "du", "action": "jump"}]},
               {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc2, [(i * 4, i * 4 + 4) for i in range(len(sc2))], "Videospiel-Regeln im Alltag", "whatif")
        if "lib_wassermelone" in extras.PROPS:                   # Folgesatz ohne das Wort: die Melonen bleiben im Bild, mit Figur
            assert len([q for q in sc2[2]["props"] if q.get("type") == "lib_wassermelone"]) == 3 and sc2[2]["actors"], sc2[2]
            frame(sc2[2])
        if "lib_apfel" in extras.PROPS:
            assert any(q.get("type") == "lib_apfel" for q in sc2[3]["props"]), sc2[3]["props"]
            frame(sc2[3])
        sc3 = [{"text": "Drei Regeln.", "place": "street", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Das Spiel zeigt Mitleid und du liegst einfach platt auf dem Boden.", "place": "street", "shot": "close", "actors": [{"id": "du", "action": "talk"}]},
               {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc3, [(0, 3), (3, 7), (7, 9)], "Regeln im Alltag", "whatif")
        assert sc3[1]["actors"][0]["action"] == "fall" and sc3[1].get("shot") != "close", sc3[1]
        frame(sc3[1])
        th = writer.polish({"thumbnail": {"text": "NEUNZIG MELONEN IN DER TASCHE"}, "scenes": [{"text": "Du steckst neunundneunzig Wassermelonen ein."}]})["thumbnail"]["text"]
        assert th == "MELONEN IN DER TASCHE", th
    check("Schilder, Stempel, Haufen, Titelbild-Zahl", _labels)

    def _deeds():                                                 # Geben/Essen: Figur hält das Ding; Einsatzwagen; Schild mit fremder Zahl; Handy-Einblendung
        sc = [{"text": "Alle sind eine Minute lang nett.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]},
              {"text": "Im Büro teilt der Kollege plötzlich sein letztes Stück Kuchen.", "place": "office", "props": ["table"],
               "actors": [{"id": "du", "action": "talk", "pos": "left"}, {"id": "tom", "action": "talk", "pos": "right"}]},
              {"text": "Einsatzkräfte haben plötzlich nichts mehr zu tun.", "place": "street", "shot": "event", "props": ["car"], "actors": []},
              {"text": "Autofahrer lassen sich lächelnd den Vortritt.", "place": "street", "overlay": {"type": "tag", "text": "SEKUNDE 10"},
               "actors": [{"id": "du", "action": "wave"}]},
              {"text": "Du denkst zufrieden nach.", "place": "hospital", "mood": "happy", "actors": [{"id": "du", "action": "think", "emotion": "happy"}]},
              {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc, [(i * 4, i * 4 + 4) for i in range(len(sc))], "Wenn alle nett wären", "whatif")
        if "lib_kuchen" in extras.PROPS:
            assert sc[1]["actors"][-1].get("hold") == "lib_kuchen", sc[1]["actors"]
            frame(sc[1])
        kinds = [q.get("type") for q in sc[2]["props"]]
        assert "ambulance" in kinds and "car" not in kinds, kinds
        frame(sc[2])
        assert not sc[3].get("overlay"), sc[3].get("overlay")
        _pl, _n, _s, acts, _p, _w = stage._prepare(sc[4], {"du": {}})
        assert acts[0]["emote"] != "?", acts[0]["emote"]
        frame({"place": "street", "props": ["police"], "actors": []})
        from .. import overlays
        fr = overlays.frames_for({"type": "phone", "title": "12:00", "items": ["Ex: Danke für alles!", "Du: Dir auch nur das Beste ❤️", "Mama", "Vier: zu viel"]})
        assert fr and fr[0]
        sc2 = [{"text": "Acht Milliarden Menschen sind eine Minute lang nett.", "place": "worldmap", "actors": []},
               {"text": "Und das verändert sofort alles.", "place": "worldmap", "actors": []},
               {"text": "Drittens entsteht in sechzig Sekunden eine Welle.", "place": "beach", "shot": "graphic", "graphic": {"type": "number", "value": "60", "label": "SEKUNDEN"}, "actors": []},
               {"text": "Wer Freundlichkeit erfährt, gibt sie an bis zu drei Personen weiter.", "place": "lab", "shot": "graphic",
                "graphic": {"type": "number", "value": "3 PRO KETTE", "label": "WEITERGABE"}, "actors": [{"id": "du", "action": "walk"}]},
               {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc2, [(i * 4, i * 4 + 4) for i in range(len(sc2))], "Wenn alle nett wären", "whatif")
        assert places.resolve(sc2[1].get("place")) not in stage.MAPS and sc2[1]["actors"], sc2[1]      # nie zweimal hintereinander die Weltkugel
        assert sc2[3].get("shot") != "graphic", sc2[3]                                              # nie zwei Zahlen-Tafeln hintereinander
        frame(sc2[1])
        sc3 = [{"text": "Im Büro teilt der Kollege sein Stück Kuchen.", "place": "office", "actors": [{"id": "du", "action": "talk"}, {"id": "tom", "action": "talk"}]},
               {"text": "Wer Freundlichkeit erlebt, gibt diese positive Energie sofort weiter.", "place": "street", "actors": [{"id": "du", "action": "wave"}]},
               {"text": "Folg für mehr.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}]
        stage.direct(sc3, [(0, 4), (4, 8), (8, 10)], "Wenn alle nett wären", "whatif")
        assert not any("kuchen" in str(q.get("type")) for q in sc3[1].get("props") or []), sc3[1].get("props")   # „diese Energie“ ist kein Ding
        assert overlays._short("SCHREIB ES IN DIE KOMMENTARE", 22) == "SCHREIB ES", overlays._short("SCHREIB ES IN DIE KOMMENTARE", 22)
        assert overlays.frames_for({"type": "tag", "text": "SCHREIB ES IN DIE KOMMENTARE"})
    check("Geben/Essen, Einsatzwagen, Schild-Zahl, Handy", _deeds)
    def _deep():                                                 # Tiefsee-Technik: Blackbox, Tauchboot mit Sonar und Wrack am dunklen Meeresgrund – kein Flugzeug, kein Mensch, keine Zahlen-Tafel
        T = [("Ein Flugzeug verschwindet über dem Atlantik vom Radar.", "street", [{"id": "du"}], ["plane"], ""),
             ("Am Meeresboden sendet die Blackbox dreißig Tage lang Signale aus.", "underwater", [], ["box"], "event"),
             ("Jetzt helfen nur noch Spezial-Tauchboote mit Hochfrequenz-Sonar in viertausend Metern Tiefe.", "underwater", [], ["sonar"], "event"),
             ("Erst wenn das Wrack gefunden ist, beginnt die eigentliche Arbeit.", "underwater", [], ["plane"], "event"),
             ("Der Flugdatenschreiber verrät den Ermittlern das Tempo.", "lab", [{"id": "du"}], ["computer"], ""),
             ("Folg für mehr.", "lab", [{"id": "du"}], [], "")]
        sd = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "shot": sh_, "time": "day",
                            "backdrop": {"sky": "dark", "ground": "water", "elements": ["sea"]} if pl_ == "underwater" else None} for t_, pl_, a_, pr_, sh_ in T],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Was passiert, wenn ein Flugzeug spurlos verschwindet?", "whatif")
        keys = [[extras.PROP_ALIASES.get(str(q.get("type")).lower(), str(q.get("type")).lower()) for q in sc_.get("props") or []] for sc_ in sd]
        for n_ in (1, 2, 3):
            assert places.resolve(stage.backdrop(sd[n_])) == "underwater" and sd[n_].get("time") == "night", f"Tiefsee {n_}: {sd[n_].get('place')} {sd[n_].get('backdrop')} {sd[n_].get('time')}"
            assert not sd[n_].get("actors") and sd[n_].get("shot") != "graphic", f"Tiefsee {n_}: {sd[n_].get('actors')} {sd[n_].get('shot')}"
        assert "lib_blackbox" in keys[1] and "ping" in keys[1] and "box" not in keys[1], f"Blackbox: {keys[1]}"
        assert keys[2] == ["submersible"], f"Sonar: {keys[2]}"
        assert "lib_wrack" in keys[3] and "submersible" in keys[3] and "plane" not in keys[3], f"Wrack: {keys[3]}"
        assert places.resolve(stage.backdrop(sd[4])) == "lab" and "lib_blackbox" in keys[4] and "submersible" not in keys[4], f"Labor: {sd[4].get('place')} {keys[4]}"
        for sc_ in sd:
            for t_ in (0.2, 1.3):
                frame(sc_, {"du": {"shirt": "blau"}}, t=t_)
        bat = stage.direct([{"text": "Fledermäuse nutzen eine Art Sonar.", "place": "forest", "actors": [{"id": "du"}]}, {"text": "Folg für mehr.", "place": "forest", "actors": [{"id": "du"}]}],
                           [(0, 4), (4, 8)], "Fledermäuse", "fakten")
        assert places.resolve(stage.backdrop(bat[0])) != "underwater" and not any("submersible" == extras.PROP_ALIASES.get(str(q.get("type")), str(q.get("type"))) for q in bat[0].get("props") or []), bat[0]
        assert not [k for k, _x in stage._prepare({"place": "street", "props": ["sonar"], "actors": [{"id": "du"}]}, {"du": {}})[4] if extras.PROP_ALIASES.get(k, k) == "submersible"], "Tauchboot auf der Straße"
        for sc_ in ({"shot": "insert", "props": ["sonar"]}, {"place": "underwater", "time": "night", "props": ["sonar", "wrack"]}, {"place": "underwater", "time": "night", "props": ["blackbox"]},
                    {"shot": "insert", "props": ["blackbox"]}, {"shot": "insert", "props": ["wrack"]}, {"place": "classroom", "props": ["prüfung"], "actors": [{"id": "du"}]}):
            frame(sc_)
        assert not stage._lib_props() or all(any(k_ == key_ for _p, k_ in stage._lib_props()) for key_ in ("lib_blackbox", "lib_wrack")), "Blackbox/Wrack fehlen in der Bibliothek"
    check("Tiefsee: Blackbox, Sonar, Wrack", _deep)

    def _probe():                                                # Raumsonde (Video 177): im All die gezeichnete Sonde vor tiefem Weltraum – keine Stadt, kein Dachboden, keine Müllkippe
        T = ["NASA-Ingenieure mussten eine Raumsonde aus vierundzwanzig Milliarden Kilometern Entfernung retten.", "Ende zweitausenddreiundzwanzig verstummte Voyager eins.",
             "Ein einziges Signal brauchte zweiundzwanzig Stunden für einen Weg.", "Wer eine Taste drückte, musste fast zwei Tage auf die Antwort warten.",
             "Aber das echte Problem lag tief im Speicher der alten Raumsonde vergraben.", "Du denkst vielleicht, sie haben einfach ein Ersatzteil hochgeschickt.",
             "Der Speicher ist kleiner als das Bild eines modernen Smartphones.", "Im April schickten sie den gewagten Befehl ins All.",
             "Damit reist Voyager eins weiter durch die unendliche Weite des Alls.", "Und das, obwohl sie plötzlich nur noch unverständlichen Müll sendete."]
        sp = (0, 2, 7, 8, 9)
        sb = stage.direct([{"text": t_, "place": "space" if n_ in sp else "lab", "time": "night" if n_ in sp else "day", "props": ["raumsonde"] if n_ == 0 else [],
                            "backdrop": {"sky": "night", "ground": "grass", "elements": ["hills"]} if n_ == 0 else None,
                            "shot": "event" if n_ in sp else "wide", "actors": [{"id": "du", "action": "shocked"}] if n_ == 1 else [],
                            "overlay": {"type": "choice", "a": "Code retten", "b": "Aufgeben"} if n_ == 9 else None}
                           for n_, t_ in enumerate(T)], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Wie NASA-Ingenieure die Raumsonde Voyager 1 retteten", "storys", "")
        kinds = [sc.get("_probe") for sc in sb]
        assert kinds == ["probe", None, None, None, None, None, None, "probe_uplink", "probe_far", "probe_glitch"] and sb[2].get("shot") == "graphic", kinds
        for n_ in (0, 7, 8, 9):
            assert places.resolve(stage.backdrop(sb[n_])) == "space" and not sb[n_].get("actors") and not sb[n_].get("crowd"), (n_, sb[n_])
        assert all(places.resolve(stage.backdrop(sb[n_])) == "lab" for n_ in (1, 3, 4, 5, 6)), [sc.get("place") for sc in sb]   # „Speicher“ ist kein Dachboden
        assert not sb[9].get("overlay"), "Auswahl deckt die Sonde zu"
        assert not isinstance(stage.backdrop(sb[0]), dict) and all(sb[n_].get("_no_cut") for n_ in (0, 7, 8, 9)), "eigener Hintergrund der Text-KI unter der Sonde / Schnitt ins Leere"
        s3 = stage.direct([{"text": "Im April schickten sie den Befehl ins All zur Raumsonde.", "place": "space", "overlay": {"type": "tag", "text": "BEFEHL GESENDET"}}, {"text": "Dann warteten alle.", "place": "lab", "actors": [{"id": "du"}]}],
                          [(0, 4), (4, 8)], "Raumsonde Voyager 1", "storys", "")
        assert (s3[0].get("overlay") or {}).get("type") == "card" and s3[0].get("_ov_low") == 3, s3[0].get("overlay")
        assert sum(1 for sc in sb for a in sc.get("actors") or [] if a.get("action") == "walk") <= 1, "Ingenieurin kommt nicht in jeder Szene neu herein"
        acts_l = [str((sc.get("actors") or [{}])[0].get("action") or "") for sc in sb[3:7]]
        assert all(x != y for x, y in zip(acts_l, acts_l[1:])), acts_l
        sb2 = stage.direct([{"text": t_, "place": "lab", "hud": "1977 · START INS ALL" if n_ == 0 else "NOV 2023 · FEHLER" if n_ == 1 else "", "actors": [{"id": "du", "action": "talk"}]} for n_, t_ in enumerate(
            ["Die Raumsonde sendet nur noch Datensalat.", "Im November zweitausenddreiundzwanzig begann der Fehler.", "Ein einziges Funksignal braucht für einen Weg zweiundzwanzig Komma fünf Stunden.",
             "Sie verteilten diese Teile clever auf andere freie Stellen im Speicher."])], [(n_ * 4, n_ * 4 + 4) for n_ in range(4)], "Raumsonde Voyager 1", "storys", "")
        assert not sb2[0].get("hud") and sb2[1].get("hud") == "NOV 2023 · FEHLER", [sc.get("hud") for sc in sb2]      # Jahreszahl, die der Satz nicht nennt
        assert places.resolve(stage.backdrop(sb2[3])) != "attic", sb2[3].get("place")                                 # „im Speicher“ ohne Computer-Wort im selben Satz
        assert stage.find_figure("Ein Funksignal braucht zweiundzwanzig Komma fünf Stunden.")["value"] == 22.5
        ov2 = sb2[2].get("overlay") or sb2[2].get("graphic") or {}
        assert "5 STUNDEN" != f"{ov2.get('value')} {ov2.get('unit') or ov2.get('label') or ''}".strip() and str(ov2.get("value")) not in ("5", "5.0"), ov2
        s4 = stage.direct([{"text": "Wie findet man einen Fehler in dieser Entfernung?", "place": "lab", "hud": "REHOOK", "status": "FINTE", "actors": [{"id": "du"}]}], [(0, 4)], "Raumsonde Voyager 1", "storys", "")
        assert not s4[0].get("hud") and not s4[0].get("status"), (s4[0].get("hud"), s4[0].get("status"))            # Regie-Wort als Ecken-Zeile
        stage._CTX["mem"] = False
        assert stage._hint("Auf dem Speicher steht eine alte Truhe.") == "attic" and stage._hint("Der Müll stapelt sich auf der Straße.") == "landfill"
        assert stage._hint("Die Sonde sendet nur noch Müll.") != "landfill" and stage._hint("Drei Prozent des Hauptspeichers waren kaputt.") != "attic"
        for sc in sb:
            assert frame(sc, {"du": {}}) is not None
        im_d = frame(sb[0], {"du": {}}).convert("RGB")
        assert max(im_d.getpixel((540, 1700))) < 110, "tiefer Weltraum: kein heller Mondboden unter der Sonde"
        from .. import overlays
        assert overlays.counter("", 2, "TAGE", 1.0) is not None
        assert overlays.counter("", 2, "TAGE", 1.2).tobytes() != overlays.counter("", 2, "TAGE", 2.0).tobytes()
        import tempfile, pathlib
        from .. import render
        with tempfile.TemporaryDirectory() as td_:
            ass_ = pathlib.Path(td_) / "t.ass"
            render.build_ass([("Sonde", 0.2, 0.8), ("Labor", 4.2, 4.8)], [{"text": "Sonde", "place": "space", "overlay": {"type": "card", "text": "DATENSALAT"}, "_ov_low": 3}, {"text": "Labor", "place": "space"}],
                             [(0, 4), (4, 8)], ass_, hud="24 MRD. KM ENTFERNT")
            hud_l = [ln for ln in ass_.read_text(encoding="utf-8").splitlines() if ",Hud," in ln]
            assert len(hud_l) == 1 and hud_l[0].startswith("Dialogue: 3,0:00:04"), hud_l                    # Ecken-Zeile nicht unter der Karte ganz oben
    check("Raumsonde: Sonde im tiefen All, Speicher/Müll als Redensart", _probe)

    def _call():                                                 # Telefonat (Video 181): Handy am Ohr, Angerufener allein in seinem Zimmer, Echo als Schaubild – keine Straße, kein Rechenzentrum
        T = ["Stell dir vor, du rufst spät nachts deinen besten Kumpel an.", "Er antwortet ganz normal, aber seine Stimme klingt fremd.",
             "Plötzlich antwortet dir am Telefon deine eigene Stimme.", "Falsch, das war kein Scherz.",
             "Deine Stimme kommt bei ihm aus dem Lautsprecher und landet wieder in seinem Mikrofon.", "So entsteht ein Echo in der Leitung.",
             "Normalerweise filtert dein Handy dieses Echo einfach heraus.", "Du legst erschrocken auf.", "Jetzt weißt du, warum du dich selbst gehört hast."]
        sb = stage.direct([{"text": t_, "place": "livingroom" if n_ != 5 else "server", "time": "night",
                            "actors": [{"id": "du", "action": "talk", "speaks": True}] + ([{"id": "freund", "action": "sit"}] if n_ == 0 else []) if n_ not in (1, 5) else
                            ([{"id": "freund", "action": "talk"}] if n_ == 1 else [])} for n_, t_ in enumerate(T)],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Warum du am Telefon deine eigene Stimme hörst", "grusel", "")
        ids = [[str(a.get("id")) for a in sc.get("actors") or []] if sc.get("shot") != "graphic" else "G" for sc in sb]
        assert ids[0] == ["du"] and ids[1] == ["freund"] and ids[2] == ["du"] and ids[3] == ["du"], ids   # der Angerufene sitzt nicht im selben Zimmer
        assert sb[0]["actors"][0].get("hold") == "call" and sb[2]["actors"][0].get("hold") == "call", [sc.get("actors") for sc in sb[:3]]
        assert places.resolve(sb[1].get("place")) != places.resolve(sb[0].get("place")), (sb[0].get("place"), sb[1].get("place"))
        gs = [str((sc.get("graphic") or {}).get("type") or "") if sc.get("shot") == "graphic" else "" for sc in sb]
        assert "echo" in gs[4:7] and not any(x == y == "echo" for x, y in zip(gs, gs[1:])), gs
        assert all(places.resolve(stage.backdrop(sc)) not in ("street", "serverroom") for sc in sb if sc.get("shot") != "graphic"), [sc.get("place") for sc in sb]
        assert not any(a.get("action") == "walk" for sc in sb for a in sc.get("actors") or []), "niemand läuft während des Anrufs herein"
        assert sb[7]["actors"][0].get("hold") == "phone" and sb[8]["actors"][0].get("hold") == "phone", "nach dem Auflegen kein Handy mehr am Ohr"
        for n_ in (0, 1, 4, 5, 7):
            frame(sb[n_], {"du": {"shirt": "lila", "gender": "w"}, "freund": {"shirt": "schwarz", "hat": "beanie"}})
        _, _, _, acts_h, _, _ = stage._prepare(sb[1], {"du": {"shirt": "lila"}, "freund": {"shirt": "schwarz", "hat": "headphones"}})
        assert acts_h[0]["look"].hat != "headphones", "Freund mit Handy auf laut trägt keine Kopfhörer"
        g = graphics.clean({"type": "echo", "sub": "filter", "kicker": "ECHO-UNTERDRÜCKUNG"})
        assert g and graphics.frame(g, 1.2, 4.0, "scary").size == (1080, 1920)
        assert graphics.frame(graphics.clean({"type": "voice", "sub": "air"}), 1.2, 4.0, "").size == (1080, 1920)
        s4 = stage.direct([{"text": t_, "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]} for t_ in
                           ["Du rufst deinen Freund an.", "Am Telefon hörst du plötzlich deine eigene Stimme.", "Beim Sprechen hörst du dich auch über deine Schädelknochen.", "Du legst auf."]],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(4)], "Anruf", "grusel", "")
        assert (s4[2].get("graphic") or {}).get("type") == "voice" and s4[2].get("shot") == "graphic", s4[2]
        s2 = stage.direct([{"text": "Du gehst im Park spazieren.", "place": "park", "actors": [{"id": "du", "action": "walk"}]}, {"text": "Dein Handy liegt zu Hause.", "place": "park", "actors": [{"id": "du"}]}],
                          [(0, 4), (4, 8)], "Spazieren", "fakten", "")
        assert not any(a.get("hold") == "call" for sc in s2 for a in sc.get("actors") or []), "kein Telefonat ohne Anruf"
        from .. import writer as _w                                   # Einstieg schärfen: Satz 2 bleibt, wenn Satz 3 an ihn anknüpft („Doch plötzlich …“, Video 182)
        hs = [{"text": "Am Telefon antwortet dir deine eigene Stimme."}, {"text": "Spät nachts rufst du deinen besten Freund an."}, {"text": "Doch plötzlich antwortet dir deine eigene Stimme."}, {"text": "Du legst auf."}]
        assert _w.hook_drops(hs, "Deine eigene Stimme antwortet dir am Telefon.", "Der Grund ist kein Geist.")
        s5 = stage.direct([{"text": t_, "place": "livingroom", "status": "TELEFONAT: LÄUFT" if n_ == 0 else "", "actors": [{"id": "du", "action": "talk"}],
                            **({"shot": "graphic", "graphic": {"type": "echo", "kicker": "FILTER BOCKT"}} if n_ in (2, 5) else {})} for n_, t_ in enumerate(
            ["Du rufst deinen Freund an.", "Er geht ran.", "Doch plötzlich antwortet dir mit Verzögerung deine eigene Stimme.", "Du legst auf.", "Es ist nur ein Echo.",
             "Eigentlich filtert dein Handy dieses Echo heraus.", "Bitte deinen Kumpel, Kopfhörer zu nutzen, um das Echo zu stoppen."])],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(7)], "Anruf am Telefon", "grusel", "")
        assert s5[2].get("shot") != "graphic" and not s5[0].get("status"), (s5[2].get("shot"), s5[0].get("status"))
        assert (s5[5].get("graphic") or {}).get("sub") == "filter" and (s5[5].get("graphic") or {}).get("kicker") == "ECHO-UNTERDRÜCKUNG", s5[5].get("graphic")
        s6 = stage.direct([{"text": t_, "place": "livingroom", "actors": [{"id": "du", "action": "talk"}], "overlay": {"type": "note", "title": "TIPP", "text": "Kopfhörer benutzen!"} if n_ == 3 else None}
                           for n_, t_ in enumerate(["Du rufst deinen Freund an.", "Am Telefon hörst du dich selbst.", "Du legst auf.", "Telefone übertragen außerdem nur einen Teil der Tonhöhen, darum klingt es über die Leitung blechern."])],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(4)], "Anruf am Telefon", "grusel", "")
        assert s6[3].get("shot") != "graphic" and not s6[3].get("overlay") and str(s6[3]["actors"][0].get("id")) == "du", s6[3]
        assert overlays.card("GEWOHNHEITSSCHOCK").width <= 1010, overlays.card("GEWOHNHEITSSCHOCK").width
        assert s5[6].get("shot") != "graphic" and s5[6]["actors"][0].get("wear") == "headphones" and str(s5[6]["actors"][0].get("id")) != "du", s5[6]
    check("Telefonat: Handy am Ohr, Angerufener im eigenen Zimmer, Echo-Schaubild", _call)

    def _past():                                                 # Reise ins Jahr 1800 (Video 185): Altstadt, Thronsaal, Kabinett – Kleidung der Zeit, Handy in der Hand, nichts Modernes im Bild
        T = ["Mit deinem Smartphone landest du plötzlich im Jahr achtzehnhundert.", "Doch schon nach zwei Sekunden bemerkst du einen fatalen Fehler.",
             "Denn im Jahr achtzehnhundert existiert weltweit noch kein einziger Mobilfunkmast.", "Nach fünf Minuten machst du ein Foto mit Blitz von den Passanten.",
             "Die Menschen halten das grelle Licht sofort für Hexerei.", "Die Stadtwachen werden gerufen und nehmen dich sofort in Ketten.",
             "Nach zwei Stunden wirst du dem König vorgeführt.", "Um deine Haut zu retten, schaltest du die helle Taschenlampe ein.",
             "Danach spielst du Musik über den Lautsprecher ab und alle erstarren.", "Aber nach zwei Tagen zeigt dein Akku nur noch ein Prozent.",
             "Das Display wird schwarz und dein Zaubergerät geht für immer aus.", "Du denkst, du kannst es einfach aufladen? Falsch, denn Steckdosen existieren nicht.",
             "Dein teures Handy wird zum nutzlosen Stück Glas und Metall.", "Es landet auf ewig im königlichen Museum.", "Welche App hättest du im Jahr achtzehnhundert als Erstes gezeigt?"]
        raw = [{"text": t_, "place": "street" if n_ < 13 else "powerplant", "backdrop": {"ground": "road", "elements": ["city"]} if n_ in (0, 3) else None,
                "props": [{"type": "lightning"}] if n_ in (0, 3) else [{"type": "lib_bassbox"}] if n_ == 8 else [{"type": "glass"}] if n_ == 12 else [],
                "crowd": "walk" if n_ in (4, 8) else "", "mood": "tense" if n_ in (0, 5) else "",
                "actors": [{"id": "du", "action": "talk", "speaks": True}] + ([{"id": "koenig", "action": "talk"}] if n_ == 6 else []) + ([{"id": "wache", "action": "point"}] if n_ == 5 else []),
                **({"shot": "graphic", "graphic": {"type": "number", "value": "2", "label": "SEKUNDEN"}} if n_ == 1 else {})} for n_, t_ in enumerate(T)]
        cast_p = {"du": {"shirt": "lila", "hair": "ponytail", "gender": "w"}, "koenig": {"shirt": "rot", "hat": "crown", "hair": "curly", "gender": "m"}, "wache": {"shirt": "grau", "hat": "helmet"}}
        sb = stage.direct(raw, [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Was wäre, wenn du ein Smartphone mit ins Jahr 1800 nimmst? – Vorgaben: kein Auto", "whatif", "")
        pl = [places.resolve(stage.backdrop(sc)) if not isinstance(stage.backdrop(sc), dict) else "custom" for sc in sb]
        assert all(p_ in ("oldtown", "throneroom", "royalmuseum", "village") for p_ in pl), pl
        assert pl[0] == "oldtown" and pl[2] == "village" and pl[6] == "throneroom" and pl[13] == "royalmuseum" and pl[14] == "oldtown", pl
        assert sb[1].get("shot") != "graphic", "„nach zwei Sekunden bemerkst du“ ist kein Zahlen-Schaubild"
        assert not any(q for sc in sb for q in (sc.get("props") or []) if str(q.get("type")) != "phone_dead"), [sc.get("props") for sc in sb]
        hold = [next((a.get("hold") for a in sc.get("actors") or [] if a.get("id") == "du"), None) for sc in sb]
        assert hold[0] == "phone" and hold[3] == "phoneflash" and hold[7] == "phonelight" and hold[8] == "phonemusic" and hold[5] == "", hold
        assert sb[10].get("shot") == "insert" and hold[11] == "phonedead" and hold[12] == "phonedead" and not hold[14], (sb[10].get("shot"), hold)
        assert [a.get("_outfit") for a in sb[5]["actors"]] == ["guard", "modern", "guard"], sb[5]["actors"]
        assert any(a.get("_outfit") == "king" for a in sb[6]["actors"]) and not any(a.get("id") == "du" for a in sb[13]["actors"]), (sb[6]["actors"], sb[13]["actors"])
        assert not any(str(sc.get("mood") or "") == "tense" for sc in sb), "kein Halbdunkel am Tag"
        for n_ in (0, 3, 5, 6, 7, 8, 10, 11, 13):
            frame(sb[n_], cast_p)
        _, _, _, acts_p, _, _ = stage._prepare(sb[5], cast_p)
        assert [a["look"].outfit for a in acts_p] == ["guard", "", "guard"] and acts_p[0]["look"].hat == "tricorn", [(a["look"].outfit, a["look"].hat) for a in acts_p]
        _, _, _, acts_k, _, _ = stage._prepare(sb[6], cast_p)
        assert acts_k[1]["look"].outfit == "king" and acts_k[1]["look"].hat == "crown" and acts_k[1]["look"].hair == "", acts_k[1]["look"]
        stage._prepare({"place": "street", "actors": [{"id": "du"}]}, cast_p)
        assert not stage.ERA[0], "Kleidung der Zeit gilt nur in Szenen der Vergangenheit"
        for pl_ in ("oldtown", "throneroom", "royalmuseum"):
            for night_ in (False, True):
                assert places.background(pl_, night_).size == (1080, 1920)
        assert places.resolve("thronsaal") == "throneroom" and places.resolve("museum") == "royalmuseum" and places.resolve("altstadt") == "oldtown"
        for fit_ in ("period", "king", "guard"):
            for hat_ in ("tricorn", "bonnet", "crown", ""):
                for fem_ in ("m", "w"):
                    lk_ = rig.Look.from_spec({"outfit": fit_, "hat": hat_, "gender": fem_, "skin": "hell"}, "x", 0)
                    for act_ in ("idle", "walk", "cower", "shocked", "point"):
                        pose_, _ = rig.pose_at(act_, 0.7, 3.0, "", 0.0, 1)
                        assert rig.draw(lk_, pose_, 1, 1.0)[0].getbbox()
        T3 = ["Du landest mit deinem Smartphone im Jahr achtzehnhundert.", "Der erste Satellit startet erst 1957.", "Nach fünf Minuten machst du ein Foto mit Blitz von den Passanten.",
              "Nach zwei Stunden stehst du vor dem König.", "Mit dem Rechner löst du Aufgaben in einer Sekunde.", "Die Gelehrten des Königs brauchen dafür Stunden.",
              "Du spielst Musik über den Lautsprecher ab.", "Musik ohne Musiker hat hier noch nie ein Mensch gehört.", "Es landet in einer Vitrine im Museum."]
        s3 = stage.direct([{"text": t_, "place": "street", "actors": [{"id": "du", "action": "talk"}], "mood": "sad" if n_ == 8 else "",
                            "overlay": {"type": "counter", "label": "ERSTER SATELLIT", "value": 1957} if n_ == 1 else {"type": "counter", "label": "", "value": 5, "unit": "MINUTEN"} if n_ == 2 else None}
                           for n_, t_ in enumerate(T3)], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T3))], "Was wäre, wenn du ein Smartphone mit ins Jahr 1800 nimmst?", "whatif", "")
        assert s3[1].get("shot") == "graphic" and s3[1]["graphic"].get("text") == "JAHR 1957" and not s3[1].get("overlay"), s3[1]   # ein Jahr zählt nicht hoch: Plakette
        assert s3[2]["overlay"] == {"type": "tag", "text": "NACH 5 MINUTEN"}, s3[2]["overlay"]
        assert [a.get("id") for a in s3[5]["actors"]] == ["du", "_gelehrter1", "_gelehrter2"], s3[5]["actors"]
        assert len(s3[7]["actors"]) == 3 and s3[7]["actors"][1].get("_outfit") == "guard", s3[7]["actors"]   # zweiter Satz zum selben Moment: nicht noch einmal dasselbe Bild
        assert not s3[8].get("mood"), "Vitrine nicht im Halbdunkel"
        for n_ in (5, 7, 8):
            frame(s3[n_], cast_p)
        from .. import writer as _w
        s6 = stage.direct([{"text": t_, "place": "street", "actors": [{"id": "du", "action": "talk"}], "mood": "sad"} for t_ in
                           ["Du landest mit deinem Handy im Jahr achtzehnhundert.", "Aufladen geht nicht, denn es gibt keine Steckdose.", "Die ersten Kraftwerke gehen erst 1882 ans Netz.",
                            "Die Menschen staunen, denn das erste Foto entsteht erst achtzehnhundertsechsundzwanzig.", "Dein Handy ist nutzlos."]],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(5)], "Was wäre, wenn du ein Handy mit ins Jahr 1800 nimmst?", "whatif", "")
        assert s6[2].get("shot") == "graphic" and s6[2]["graphic"].get("text") == "JAHR 1882", s6[2]          # das spätere Jahr als Plakette statt zweimal dieselbe Figur
        assert s6[3].get("shot") != "graphic" and s6[0].get("shot") != "graphic", "nie zwei Plaketten hintereinander, nie im ersten Bild"
        assert not any(sc.get("mood") for sc in s6 if sc.get("shot") != "graphic"), [sc.get("mood") for sc in s6]
        s7 = stage.direct([{"text": t_, "place": "street", "actors": [{"id": "du", "action": "talk"}],
                            **({"shot": "graphic", "graphic": {"type": "number", "value": "1882", "label": "82 JAHRE SPÄTER"}} if n_ == 3 else {})} for n_, t_ in enumerate(
            ["Du landest mit deinem Handy im Jahr achtzehnhundert.", "Das Display wird schwarz, das Handy geht für immer aus.", "Die ersten Kraftwerke gehen erst 1882 ans Netz.",
             "Erst zweiundachtzig Jahre später gibt es Strom.", "Es landet in einer Vitrine im Museum des Königs.", "Der König staunt täglich über das schwarze Wunderwerk.", "Was hättest du gezeigt?"])],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(7)], "Was wäre, wenn du ein Handy mit ins Jahr 1800 nimmst?", "whatif", "")
        assert s7[2].get("shot") != "graphic" and s7[3].get("shot") == "graphic", "nicht zwei Schaubilder zum selben Jahr hintereinander"
        assert s7[5].get("place") == "royalmuseum" and [a.get("_outfit") for a in s7[5]["actors"]] == ["period", "king"], (s7[5].get("place"), s7[5]["actors"])
        assert s7[6].get("place") == "oldtown", s7[6].get("place")
        frame(s7[5], cast_p)
        hk = [{"text": "Du landest im Jahr 1800."}, {"text": "Du hast kein Netz."}, {"text": "Kein Wunder, denn der erste Satellit startet erst 1957."}, {"text": "Ende."}]
        assert _w.hook_drops(hk, "Dein Handy im Jahr 1800.", "Am Ende ist es ein Museumsstück."), "Satz 3 begründet Satz 2: er bleibt"
        sy = stage.direct([{"text": "Der erste Satellit startet 1957.", "place": "space", "overlay": {"type": "counter", "label": "START", "value": 1957}}], [(0, 4)], "Satelliten", "fakten", "")
        assert sy[0].get("overlay") == {"type": "tag", "text": "START 1957"} or (sy[0].get("overlay") or {}).get("type") != "counter", sy[0].get("overlay")
        from .. import hyper as _hy
        assert "\u00a0" in "".join(_hy._badge({"type": "badge", "kicker": "ERSTES FOTO", "text": "JAHR 1826"}, 4.0)[0]), "Wortlücke in gesperrter Überschrift"
        s2 = stage.direct([{"text": "Im Jahr 1979 fliehen zwei Familien.", "place": "street", "actors": [{"id": "du"}]}], [(0, 4)], "Flucht im Jahr 1979", "storys", "")
        assert not s2[0].get("_era") and s2[0].get("place") == "street", "1979 ist keine Reise in die alte Zeit"
    check("Vergangenheit: Altstadt, Thronsaal, Kabinett, Kleidung der Zeit, Handy in der Hand", _past)

    def _balloon():                                              # Ballonflucht: Stoffberg und Gondel am Boden, Ballon mit acht Köpfen am Himmel, Suchscheinwerfer, Landung im Gebüsch – keine Figur „schwebt“ auf der Wiese
        from PIL import Image
        T = ["Zwei Familien fliehen mit einem selbst genähten Heißluftballon.", "Im Keller nähen sie heimlich über tausend Quadratmeter Stoff zusammen.",
             "Heimlich kaufen sie den Stoff in vielen Geschäften.", "Acht Personen müssen in eine winzige Gondel passen.",
             "Mitten in der Nacht bauen sie den Ballon auf einer Wiese auf.", "Mit vier Gasflaschen erzeugen sie das Feuer für den Auftrieb.",
             "Der gigantische Stoffbeutel füllt sich langsam und hebt in die Dunkelheit ab.", "Dort oben herrscht eiskalte Temperatur von minus acht Grad.",
             "Plötzlich erfassen Suchscheinwerfer der Grenze den Ballon am Himmel.", "Genau jetzt geht ihnen das Gas aus.",
             "Der Ballon beginnt abzustürzen.", "Nach achtundzwanzig Minuten krachen sie hart in ein Gebüsch.", "Sie sind endlich frei."]
        sb = stage.direct([{"text": t_, "place": "basement" if n_ < 4 else "fields", "time": "night", "status": "FALL: 15 M/S" if n_ == 10 else "", "overlay": {"type": "thermo", "value": -8} if n_ == 7 else None,
                            "actors": [{"id": "du", "action": "float" if n_ in (6, 11) else "talk"}], "props": ["fire"] if n_ == 5 else []}
                           for n_, t_ in enumerate(T)], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Flucht mit dem Heißluftballon", "storys", "")
        kinds = [sc.get("_balloon") for sc in sb]
        assert kinds == ["open", None, None, "gondola", "ground", "fill", "fly", "fly", "light", "dark", "fall", "down", None], kinds   # Thermometer: Ballon von fern, nicht die Gondel nah
        keys = [[extras.PROP_ALIASES.get(str(q.get("type")), str(q.get("type"))) for q in sc.get("props") or [] if isinstance(q, dict)] for sc in sb]
        assert keys[0] == ["searchlight", "balloon"] and keys[8] == ["searchlight", "balloon"] and keys[9] == ["balloon_dark"] and keys[10] == ["balloon_out"], keys
        assert "sewing" in keys[1] and "fabric" in keys[2] and keys[11] == ["balloon_down"], keys
        assert all(places.resolve(stage.backdrop(sb[n_])) == "highsky" and not sb[n_].get("actors") for n_ in (0, 3, 7, 8, 9, 10)), "Flug vor hohem Himmel, ohne Figuren"
        assert all(sb[n_].get("_ov_low") == 3 for n_ in (5, 7, 8)), "Einblendung über dem Ballon"
        assert not any(str(a.get("action")) == "float" for sc in sb for a in sc.get("actors") or []), "niemand schwebt"
        assert not sb[10].get("status"), "Zustands-Zeile mit nicht gesprochener Zahl"
        for sc in sb:
            assert frame(sc, {"du": {}}) is not None
        T2 = ["Acht Menschen fliehen im selbst genähten Heißluftballon.", "Und kurz vor dem Ziel geht plötzlich das Gas aus.", "Vier Erwachsene und vier Kinder wollen in den Westen.",
              "Die Gondel besteht nur aus einer kleinen Plattform aus Blech.", "Als Geländer dient eine Wäscheleine, mittig stehen vier Gasflaschen.",
              "Mitten in der Nacht bauen sie alles im Wald auf.", "Acht Menschen drängen sich zusammen und heben ab.", "Sie landen in einem Gebüsch.", "Sie sind endlich in Sicherheit."]
        s2 = stage.direct([{"text": t_, "place": "supermarket" if n_ == 2 else "forest", "time": "night", "hud": "02:00 UHR · WALD" if n_ == 5 else "",
                            "props": ["heißluftballon", "fire"] if n_ in (2, 5) else [], "actors": [{"id": "du", "action": "walk", "to": "right"}],
                            "overlay": {"type": "counter", "value": 8, "unit": "MENSCHEN"} if n_ == 6 else {"type": "choice", "a": "Freiheit", "b": "Sicherheit"} if n_ == 8 else None}
                           for n_, t_ in enumerate(T2)], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T2))], "Flucht mit dem Heißluftballon", "storys", "")
        k2 = [sc.get("_balloon") for sc in s2]
        assert k2 == ["open", "dark", None, "gondola", "basket", "ground", "fly", "down", None], k2
        assert [a.get("id") for a in s2[2].get("actors") or []] == ["du", "_frau", "_kind"] and places.resolve(stage.backdrop(s2[2])) == "livingroom" and not s2[2].get("props"), s2[2]
        assert s2[5].get("hud") == "WALD" and s2[6]["overlay"] == {"type": "card", "text": "8 MENSCHEN"} and not s2[8].get("overlay"), (s2[5].get("hud"), s2[6].get("overlay"), s2[8].get("overlay"))
        for sc in s2:
            assert frame(sc, {"du": {}}) is not None
        s3 = stage.direct([{"text": t_, "place": "street", "time": "night", "props": ["car"] if n_ == 4 else [], "actors": [{"id": "du"}],
                            "shot": "graphic" if n_ in (1, 3) else "", "graphic": {"type": "number", "value": "8", "label": "MENSCHEN"} if n_ in (1, 3) else None,
                            "overlay": {"type": "card", "text": "1000 METER STOFF"} if n_ == 0 else None}
                           for n_, t_ in enumerate(["Sie kaufen über tausend Quadratmeter Stoff für den Heißluftballon.", "Acht Menschen steigen ein, der Ballon hebt ab.", "Er fliegt über die Grenze.",
                                                    "Nach achtundzwanzig Minuten landen sie in einem Gebüsch.", "Sie sind in Bayern, alle haben überlebt."])],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(5)], "Flucht mit dem Heißluftballon", "storys", "")
        assert [sc.get("_balloon") for sc in s3][1:4] == ["fly", "fly", "down"] and s3[1].get("shot") != "graphic" and s3[3].get("shot") != "graphic", [(sc.get("_balloon"), sc.get("shot")) for sc in s3]
        assert places.resolve(stage.backdrop(s3[4])) != "street" and not s3[4].get("props"), s3[4]
        s4 = stage.direct([{"text": t_, "place": "street", "backdrop": {"sky": "night", "ground": "road", "elements": ["street"]} if n_ >= 3 else None, "time": "night",
                            "shot": "event" if n_ == 3 else "", "props": ["police"] if n_ >= 3 else [], "actors": [{"id": "du"}] if n_ < 3 else []}
                           for n_, t_ in enumerate(["Sie fliehen im Heißluftballon.", "Der Ballon hebt ab.", "Sie landen in einem Gebüsch.", "Dann taucht ein Streifenwagen auf.", "Alle acht haben überlebt."])],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(5)], "Flucht mit dem Heißluftballon", "storys", "")
        for n_ in (3, 4):                                         # Schluss: Wiese am Dorfrand mit den Geretteten – nicht nur ein Streifenwagen vor leeren Häusern
            assert isinstance(s4[n_].get("backdrop"), dict) and s4[n_]["backdrop"].get("ground") == "grass" and [a.get("id") for a in s4[n_].get("actors") or []] == ["du"], s4[n_]
            assert frame(s4[n_], {"du": {}}) is not None

        assert s3[0]["overlay"]["text"] == "1000 QUADRATMETER STOFF", s3[0]["overlay"]
        from .. import writer as _wr
        echo = _wr.polish({"title": "x", "scenes": [{"text": "Acht Menschen fliehen im Ballon aus der DDR."}] + [{"text": f"Satz Nummer {n_} erzählt etwas anderes."} for n_ in range(8)] + [{"text": "Acht Menschen fliehen im Ballon aus der DDR."}]})
        assert len(echo["scenes"]) == 9, len(echo["scenes"])
        party = stage.direct([{"text": "Zum Geburtstag gibt es einen Luftballon.", "place": "livingroom", "actors": [{"id": "du"}]}] * 4, [(n_ * 3, n_ * 3 + 3) for n_ in range(4)], "Geburtstag")
        assert not any(sc.get("_balloon") for sc in party), "Luftballon ist kein Heißluftballon"
        for k_ in extras.BALLOON_KINDS + ("sewing", "fabric"):
            for t_ in (0.2, 1.7, 3.3):
                lay = Image.new("RGBA", (places.W, places.H), (0, 0, 0, 0))
                extras.draw_prop(lay, k_, 540, t_)
                assert lay.getbbox(), k_
        assert places.background("highsky", True).size == (places.W, places.H) and places.background("highsky", False) is not None

    def _lake():                                                 # Schatz im See: Taucher statt Goldfisch, Seegrund, Holzkisten, sinkende Kisten, Baumstämme, Scheine am Ufer
        T = [("Im Toplitzsee liegen bis heute geheimnisvolle Kisten.", "underwater", [{"id": "taucher", "kind": "fish", "action": "talk"}], ["box"], "event"),
             ("Soldaten bringen schwere Holzkisten an den See.", "lake", [{"id": "du", "action": "point"}], [], ""),
             ("Sie versenken alles im über hundert Meter tiefen Wasser.", "underwater", [{"id": "taucher", "kind": "fish"}], ["box"], "event"),
             ("Schatzsucher riskieren im kalten See ihr Leben.", "underwater", [{"id": "taucher", "kind": "fish"}], ["submersible"], ""),
             ("Doch darin liegt kein Gold, sondern gefälschte Banknoten.", "office", [{"id": "du", "action": "shocked"}], [], ""),
             ("Am Grund liegt eine dicke Schicht aus Baumstämmen.", "underwater", [], [], "event"),
             ("Ein Tauchboot entdeckt dort unten alte Raketenteile.", "underwater", [], ["rocket", "submersible"], "event"),
             ("Dort unten gibt es keinen Sauerstoff.", "underwater", [{"id": "du", "kind": "fish"}], [], ""),
             ("Dort unten verrottet nichts.", "underwater", [{"id": "du", "kind": "fish"}], [], "")]
        sd = stage.direct([{"text": t_, "place": pl_, "time": "night", "actors": a_, "props": pr_, "shot": sh_, "crowd": "walk"} for t_, pl_, a_, pr_, sh_ in T],
                          [(i_ * 4.0, i_ * 4.0 + 4.0) for i_ in range(len(T))], "Der Schatz im Toplitzsee: Was liegt am Grund?", "mysterien")
        ks = [[extras.PROP_ALIASES.get(str(q.get("type")), str(q.get("type"))) for q in sc_.get("props") or []] for sc_ in sd]
        kinds = [[str(a.get("kind") or "") for a in sc_.get("actors") or []] for sc_ in sd]
        assert not any("fish" in k_ for k_ in kinds), f"Fisch im See: {kinds}"
        assert not any(k_ in ("box", "rocket") for ks_ in ks for k_ in ks_), f"Karton/Rakete im See: {ks}"
        assert kinds[0] == ["diver"] and "crates" in ks[0] and sd[0].get("_lake"), (kinds[0], ks[0])
        assert len(sd[1]["actors"]) == 2 and all((a.get("look") or {}).get("hat") == "army" for a in sd[1]["actors"]) and "crates" in ks[1] and places.resolve(stage.backdrop(sd[1])) != "underwater", sd[1]
        assert ks[2] == ["crates_sink"] and not sd[2]["actors"], sd[2]
        assert kinds[3] == ["diver"] and "submersible" not in ks[3], sd[3]
        assert "cashcrate" in ks[4] and places.resolve(stage.backdrop(sd[4])) not in ("office", "underwater") and not sd[4].get("crowd"), sd[4]
        assert ks[5] == ["logs"], sd[5]
        assert ks[6] == ["submersible", "rocketpart"] and not sd[6]["actors"], sd[6]
        assert (ks[7], kinds[7]) != (ks[8], kinds[8]) or sd[7]["actors"][0].get("facing") != sd[8]["actors"][0].get("facing"), "zweimal dasselbe Bild am Seegrund"
        for sc_ in sd:
            im_ = frame(sc_, {"du": {"shirt": "orange"}})
            assert im_.size == (places.W, places.H)
        sea = stage.direct([{"text": "Ein Taucher schwimmt durch das Korallenriff im Ozean.", "place": "underwater", "actors": [{"id": "taucher", "kind": "fish"}], "props": []},
                            {"text": "Der Goldfisch schwimmt im Riff.", "place": "underwater", "actors": [{"id": "fisch", "kind": "fish"}], "props": []}], [(0, 4), (4, 8)], "Leben im Ozean", "fakten")
        assert sea[0]["actors"][0]["kind"] == "diver" and not sea[0].get("_lake") and sea[1]["actors"][0]["kind"] == "fish", sea
        g_ = stage.direct([{"text": "Es gab Gerüchte über Milliarden an Gold.", "shot": "graphic", "graphic": {"type": "number", "value": "BILLIONEN", "label": "REICHSMARK IN GOLD"}},
                           {"text": "Tauchen ist dort streng verboten.", "shot": "graphic", "graphic": {"type": "question", "text": "STRENG VERBOTEN"}}], [(0, 4), (4, 8)], "Gold", "fakten")
        assert g_[0]["graphic"]["value"] == "MILLIARDEN" and not g_[0]["graphic"].get("label"), g_[0]["graphic"]
        assert g_[1]["graphic"]["type"] == "badge", g_[1]["graphic"]
        from PIL import Image as Image_
        assert stage.year_digits("FRÜHJAHR NEUNZEHNHUNDERTFÜNFUNDVIERZIG") == "FRÜHJAHR 1945" and stage.year_digits("EXPEDITION neunzehnhundertneunundfünfzig") == "EXPEDITION 1959" \
            and stage.year_digits("NEUNZEHNHUNDERT") == "1900" and stage.year_digits("HUNDERT METER") == "HUNDERT METER" and stage.year_digits("ZWEITAUSENDACHT") == "2008"
        end_ = stage.direct([{"text": "Im Toplitzsee liegt ein Schatz am Grund.", "place": "underwater"}, {"text": "Im Jahr neunzehnhundertneunundfünfzig holte eine Expedition Kisten aus dem See.", "place": "underwater", "overlay": {"type": "tag", "text": "EXPEDITION NEUNZEHNHUNDERTNEUNUNDFÜNFZIG"}},
                             {"text": "Am dunklen Alpenufer beginnt das Rätsel von vorn.", "backdrop": {"sky": "night", "ground": "water", "elements": ["mountains", "lake"]}, "props": ["ship"], "actors": []}],
                            [(0, 4), (4, 8), (8, 12)], "Der Schatz im Toplitzsee", "mysterien")
        assert end_[1]["overlay"]["text"] == "EXPEDITION 1959", end_[1]["overlay"]
        ng_ = stage.direct([{"text": "Im Toplitzsee liegt ein Schatz am Grund.", "place": "underwater"}, {"text": "Echtes Gold wurde im dunklen Toplitzsee nämlich niemals gefunden.", "place": "lake"},
                            {"text": "Mit dem Falschgeld sollte die Wirtschaft Großbritanniens geschwächt werden.", "place": "germany", "actors": [{"id": "du"}]},
                            {"text": "Unterhalb von zwanzig Metern gibt es keinen Sauerstoff.", "place": "underwater", "actors": [{"id": "taucher", "kind": "diver"}], "overlay": {"type": "card", "text": "KEIN SAUERSTOFF"}}],
                           [(0, 4), (4, 8), (8, 12), (12, 16)], "Der Schatz im Toplitzsee", "mysterien")
        assert not any(extras.PROP_ALIASES.get(str(q.get("type")), str(q.get("type"))) == "goldbars" for q in ng_[1].get("props") or []), ng_[1]
        assert places.resolve(stage.backdrop(ng_[2])) not in stage.MAPS and ng_[2]["actors"], ng_[2]
        assert ng_[3].get("_ov_low") == 3, ng_[3]
        mo_ = stage.direct([{"text": "Im Toplitzsee liegt ein Schatz am Grund.", "place": "underwater"}, {"text": "Im Frühjahr neunzehnhundertfünfundvierzig kamen Lastwagen.", "place": "lake", "overlay": {"type": "tag", "text": "MAI 1945"}},
                            {"text": "Im August 1914 begann es.", "place": "street", "overlay": {"type": "tag", "text": "AUGUST 1914"}},
                            {"text": "Taucher holen eine Kiste vom Grund.", "place": "underwater"}, {"text": "Darin liegen gefälschte Banknoten.", "place": "underwater"}],
                           [(0, 4), (4, 8), (8, 12), (12, 16), (16, 20)], "Der Schatz im Toplitzsee", "mysterien")
        assert mo_[1]["overlay"]["text"] == "1945" and mo_[2]["overlay"]["text"] == "AUGUST 1914", (mo_[1]["overlay"], mo_[2]["overlay"])
        assert any(extras.PROP_ALIASES.get(str(q.get("type")), str(q.get("type"))) == "cashcrate" for q in mo_[4].get("props") or []), mo_[4]
        assert not end_[2]["props"] and len(end_[2]["actors"]) == 1 and not end_[2]["actors"][0].get("kind"), end_[2]
        for k_ in extras.LAKE_KINDS:
            lay_ = Image_.new("RGBA", (places.W, places.H), (0, 0, 0, 0))
            extras.draw_prop(lay_, k_, 540, 1.2)
            assert lay_.getbbox(), k_
        assert extras.creature("diver", 1.0) is not None and places.lakebed().size == (places.W, places.H)

    check("See-Schatz", _lake)

    def _game():                                                 # Videospiel-Thema: Spielwelt als Pixel-Bild, Menschen-Sätze am Rechner – keine Straße, kein Goldfisch (Video 140)
        T = ["Drei geheime Orte in Videospielen, die fast niemand je betreten hat.",
             "Nummer eins: 1980 versteckt ein Programmierer einen geheimen Raum in einem Abenteuerspiel.",
             "Seine Firma nennt ihre Entwickler damals nirgends.",
             "Du trägst einen winzigen grauen Punkt durch eine Wand.",
             "Nummer zwei steckt in einem berühmten Hüpfspiel von 1985.",
             "Das Level liegt unter Wasser und wiederholt sich endlos.",
             "Nach über zwölf Millionen Blöcken zerbricht die Landschaft am Rand der Welt.",
             "Welchen Ort würdest du zuerst suchen?"]
        sd = stage.direct([{"text": t_, "place": "underwater" if i_ % 2 else "street", "time": "night", "actors": [{"id": "du", "kind": "fish", "action": "fall"}] if i_ % 2 else [],
                            "props": ["car"], "shot": "event" if i_ % 3 == 0 else "", "crowd": "walk"} for i_, t_ in enumerate(T)],
                          [(i_ * 4.0, i_ * 4.0 + 4.0) for i_ in range(len(T))], "Drei geheime Orte in Videospielen, die es wirklich gibt", "mysterien")
        subs = [(sc_.get("graphic") or {}).get("sub") if sc_.get("shot") == "graphic" and (sc_.get("graphic") or {}).get("type") == "game" else None for sc_ in sd]
        assert subs[0] == "world" and subs[1] == "room" and subs[3] == "room" and subs[4] == "minus" and subs[5] == "minus" and subs[6] == "far", subs
        labs = [(sc_.get("graphic") or {}).get("label") for sc_ in sd]
        assert labs[3] == "1" and labs[4] == "3" and labs[5] == "2" and labs[6] in ("1", "2"), labs
        assert stage._game_step("room", "im geheimen raum blinkt sein name", {}) == "2" and stage._game_step("minus", "wer durch eine mauer rutscht, landet in welt minus eins", {}) == "0"
        assert stage._game_step("far", "riesige wände voller löcher", {"far": "2"}) == "3"
        for i_ in (2, 7):
            assert subs[i_] is None and sd[i_]["place"] in ("office", "livingroom") and not sd[i_].get("crowd") and sd[i_]["actors"] and not sd[i_]["actors"][0].get("kind"), sd[i_]
        for sc_ in sd:
            frame(sc_)
        for sub_ in graphics.GAME_SUBS + ("x",):
            for st_ in ("0", "1", "2", "3", "9", ""):
                for t_ in (0.0, 0.4, 2.0, 3.9):
                    graphics.frame(graphics.clean({"type": "game", "sub": sub_, "label": st_, "kicker": "Nummer 1", "value": "12 Mio. Blöcke", "text": "x" * 40}), t_, 4.0)
        other = stage.direct([{"text": "Ein geheimer Raum liegt hinter der Wand im Keller.", "place": "basement", "actors": [{"id": "du", "action": "point"}]}], [(0.0, 4.0)], "Das Geheimnis im Keller", "mysterien")
        assert other[0].get("shot") != "graphic", other[0]
        assert not stage.game_story([], "Videospiel-Regeln im Alltag") and not stage.game_story([], "Wie eine Gaming-Bude zum Tech-Giganten wurde") \
            and stage.game_story([], "3 versteckte Orte in Videospielen, die fast kein Spieler je betreten hat"), "Videospiel-Thema falsch erkannt"
        assert overlays.frames_for({"type": "counter", "label": "Jahre", "value": 10, "unit": "bis zur Entdeckung"}), "Zähler mit langer Einheit"
    check("Videospiel-Welt", _game)

    def _refuted():                                              # Stempel zu einem Wort, das der Satz gleich verneint
        sd = stage.direct([{"text": "Du denkst, das war verboten? Falsch, die Firma ließ das Versteck im Spiel.", "place": "office", "actors": [{"id": "du", "action": "talk"}],
                            "overlay": {"type": "stamp", "text": "VERBOTEN", "color": "red"}},
                           {"text": "Das Betreten ist streng verboten.", "place": "office", "actors": [{"id": "du", "action": "talk"}], "overlay": {"type": "stamp", "text": "VERBOTEN", "color": "red"}}],
                          [(0.0, 4.0), (4.0, 8.0)], "Der Wald", "fakten")
        assert "VERBOTEN" not in str(sd[0].get("overlay")), sd[0].get("overlay")
        assert "VERBOTEN" in str(sd[1].get("overlay")), sd[1].get("overlay")
        assert stage.refuted("verbo", "du denkst, das war verboten? falsch, es war erlaubt.") and not stage.refuted("verbo", "das ist verboten. warum?")
    check("Stempel verneint", _refuted)

    def _surface():                                              # Meeresoberfläche: kein Mensch auf dem Wasser, Treibgut statt Karton, Radarschirm, Satellit im All statt Länderkarte
        T = [("Ein Passagierflugzeug verschwindet mitten über dem Ozean.", "space", [], ["plane"], "event", None, {"type": "card", "text": "SIGNAL VERLOREN"}),
             ("Aber moderne Satelliten empfangen noch stumme Pings.", "worldmap", [{"id": "du"}], [], "graphic", {"type": "map", "value": "germany,uk", "text": "PING"}, None),
             ("Also berechnen Physiker kreisförmige Streifen auf dem Ozean.", "worldmap", [{"id": "du"}], [], "", None, None),
             ("Meeresströmungen treiben Trümmerteile über Hunderte Kilometer auseinander.", "ocean", [{"id": "du"}], ["box"], "", None, None),
             ("Dann verschwindet der Punkt plötzlich vom Radar.", "lab", [{"id": "du"}], ["computer"], "", None, None),
             ("Schiffe und Flugzeuge starten eine Suchaktion auf dem Meer.", "ocean", [], ["ship", "plane"], "event", None, {"type": "tag", "text": "STUNDEN SPÄTER"}),
             ("Folg für mehr.", "lab", [{"id": "du"}], [], "", None, None)]
        sd = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "shot": sh_, "time": "day", "graphic": g_, "overlay": o_,
                            "backdrop": {"sky": "day", "ground": "water", "elements": ["sea"]} if pl_ in ("ocean", "space") else None} for t_, pl_, a_, pr_, sh_, g_, o_ in T],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Was passiert, wenn ein Flugzeug spurlos verschwindet?", "whatif")
        keys = [[extras.PROP_ALIASES.get(str(q.get("type")).lower(), str(q.get("type")).lower()) for q in sc_.get("props") or []] for sc_ in sd]
        assert sd[0].get("_ov_low") == 1 and not sd[0].get("actors"), f"Schild über dem Flugzeug: {sd[0].get('_ov_low')} {sd[0].get('actors')}"
        assert sd[1].get("shot") != "graphic" and places.resolve(stage.backdrop(sd[1])) == "space" and "satellite" in keys[1], f"Satellit: {sd[1].get('shot')} {sd[1].get('place')} {keys[1]}"
        for n_ in (2, 3):
            bd_ = stage.backdrop(sd[n_])
            assert isinstance(bd_, dict) and bd_.get("ground") == "water", f"Meeresoberfläche {n_}: {bd_}"
            assert not [a_ for a_ in sd[n_].get("actors") or [] if not a_.get("kind")] and keys[n_], f"Mensch auf dem Wasser / leeres Meer {n_}: {sd[n_].get('actors')} {keys[n_]}"
        assert keys[3][:1] == ["debris"] and "box" not in keys[3], f"Treibgut: {keys[3]}"
        assert sd[4].get("shot") == "graphic" and (sd[4].get("graphic") or {}).get("type") == "radar" and sd[4]["graphic"].get("sub") == "lost", f"Radar: {sd[4].get('shot')} {sd[4].get('graphic')}"
        assert sd[5].get("_ov_low") == 2, f"Schild unter dem Schiff: {sd[5].get('_ov_low')}"
        assert [x_ for k_, x_ in stage._prepare(sd[5], {"du": {}})[4] if k_ == "plane"] == [540], "Flugzeug über dem Schiff nicht mittig"
        for sc_ in sd:
            for t_ in (0.2, 1.3, 3.0):
                frame(sc_, {"du": {"shirt": "blau"}}, t=t_)
        land = stage.direct([{"text": "Die Trümmerteile liegen im Labor auf dem Tisch.", "place": "lab", "actors": [{"id": "du"}]}, {"text": "Folg für mehr.", "place": "lab", "actors": [{"id": "du"}]}],
                            [(0, 4), (4, 8)], "Flugzeug", "whatif")
        assert places.resolve(stage.backdrop(land[0])) == "lab" and land[0].get("actors"), f"Trümmer im Labor: {land[0].get('place')} {land[0].get('backdrop')}"
    check("Meeresoberfläche: Treibgut, Radar, Satellit", _surface)
    check("Ballonflucht: Ballon am Boden, am Himmel, im Gebüsch", _balloon)
    check("Titelbild", lambda: stage.cover({"place": "street", "props": ["meteor"], "actor": "du"}, {"du": {}}, "/tmp/_selftest_cover.jpg"))
    check("Titelbild kaputt", lambda: stage.cover({"place": None, "props": [None, 3], "actor": None, "backdrop": "x"}, {}, "/tmp/_selftest_cover.jpg"))
    def _garage():                                               # Werkstatt-Video: Ort, Motor am Kran, Auto drinnen, Teile aus dem Satz
        from PIL import Image
        assert places.resolve("Werkstatt") == "garage" and places.resolve("workshop") == "garage", "Werkstatt landet nicht in der Garage"
        scs = stage.direct([{"text": "Was passiert, wenn man einen V8-Motor in einen Kleinwagen baut?", "place": "garage", "actors": [{"id": "du"}], "props": ["car"]},
                            {"text": "Zuerst hebt der Motorkran den alten Motor aus dem Auto.", "place": "werkstatt", "actors": [{"id": "du", "action": "point"}], "props": ["enginehoist"]},
                            {"text": "Das alte Getriebe hält die Kraft niemals aus.", "place": "garage", "actors": [{"id": "du"}]},
                            {"text": "Von 0 auf 100 in unter vier Sekunden.", "place": "garage", "actors": [{"id": "du"}]}],
                           [(k * 3.0, k * 3.0 + 3.0) for k in range(4)], "V8 im Kleinwagen", "technik")
        kinds = [[extras.PROP_ALIASES.get(str(q.get("type")).lower(), str(q.get("type")).lower()) for q in (sc_.get("props") or []) if isinstance(q, dict)] for sc_ in scs]
        assert "car" in kinds[0], f"Auto fehlt in der Werkstatt: {kinds[0]}"
        assert "enginehoist" in kinds[1] and "engine" not in kinds[1], f"Motor doppelt am Kran: {kinds[1]}"
        for sc_ in scs:
            assert frame(sc_) is not None
        for k in ("engine", "enginestand", "crane", "enginehoist", "tire", "tires", "radiator", "gearbox", "toolbox", "wrench", "speedometer",
                  "scale", "piston", "carlift", "oilcan"):
            for t_ in (0.0, 1.0, 5.0):
                lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                extras.draw_prop(lay, k, 540, t_)
                assert lay.getbbox(), f"{k} zeichnet nichts"
    check("Werkstatt: Motor, Kran, Auto, Getriebe, Tacho", _garage)
    def _word_caps():                                            # Motivation: ein großes Wort nach dem anderen in der Bildmitte
        import tempfile
        from pathlib import Path
        from .. import render
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "w.ass"
            render.build_ass([("Du", 0.0, 0.3), ("bist", 0.3, 0.6), ("unaufhaltsam!", 0.6, 1.4)], [{"highlight": ["unaufhaltsam"]}], [(0, 1.6)], f, style="word")
            big = [ln for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("Dialogue") and ",Big," in ln]
            assert len(big) == 3 and big[2].endswith("UNAUFHALTSAM") and "\\fs" in big[2], big
            assert not [ln for ln in f.read_text(encoding="utf-8").splitlines() if ",Cap," in ln and ln.startswith("Dialogue")]
        import json
        cats = {c["slug"]: c for c in json.loads((Path(__file__).resolve().parents[2] / "docs" / "data" / "config.json").read_text(encoding="utf-8"))["categories"]}
        assert cats["motivation"]["enabled"] and cats["motivation"]["caption_style"] == "word" and cats["vergleich"]["enabled"]
        assert cats["liebe"]["own_voice"] and cats["liebe"]["gemini_voice"] == "Despina"   # ob die Rubrik eingeschaltet ist, entscheidet der Inhaber in der App (24.11.2026: aus)
        from .. import sound
        assert sound.MOOD_OF["liebe"] == "romantisch" and sound.MUSIC["romantisch"]
        sc_ = stage.direct([{"text": "Sie sahen sich an.", "place": "beach", "actors": [{"id": "lena"}], "mood": "calm"},
                      {"text": "Dann ging er für immer.", "place": "station", "actors": [{"id": "lena"}], "mood": "sad"}], [(0, 2), (2, 4)], "Liebe", "liebe")
        assert sc_[0]["mood"] == "love" and sc_[1]["mood"] == "sad", [s["mood"] for s in sc_]
        from .. import fresh, state as st_
        keep, sv = json.loads(json.dumps(st_.CONFIG)), fresh.save
        fresh.save = lambda *a, **k: None
        try:
            fresh.sync_admin_settings(json.loads(json.dumps(keep)), {"rubriken": True}, ["liebe", "tiere"])
            want_ = sorted(c["slug"] for c in keep["categories"] if c["slug"] in ("liebe", "tiere") and c.get("enabled"))   # was der Inhaber in der App ausgeschaltet hat (Liebe, 24.11.2026), bleibt aus
            assert sorted(c["slug"] for c in st_.CONFIG["categories"] if c.get("enabled")) == want_, (want_, sorted(c["slug"] for c in st_.CONFIG["categories"] if c.get("enabled")))
        finally:
            st_.CONFIG.clear(); st_.CONFIG.update(keep); fresh.save = sv
    check("Motivation: Wort für Wort, Rubriken da (auch Liebe), freigegebene Rubriken je Zugang", _word_caps)

    def _speech173():                                            # Prüfung 21.11.2026, Video 173 („Niemand kommt, um dich zu retten“)
        import tempfile
        from pathlib import Path
        from .. import render, writer
        with tempfile.TemporaryDirectory() as tmp:               # das große Wort steht über dem Kopf – nicht quer über dem Gesicht
            f = Path(tmp) / "w.ass"
            render.build_ass([("Du", 0.0, 0.3), ("bist", 0.3, 0.6)], [{}], [(0, 1.0)], f, style="word")
            st = next(ln for ln in f.read_text(encoding="utf-8").splitlines() if ln.startswith("Style: Big,"))
            assert int(st.split(",")[-2]) >= 1150, st   # über dem Kopf (auch in der Großaufnahme), nicht auf Gesicht oder Hals
        sc = stage.direct([{"text": "Schlag den Wecker morgen früh um sechs Uhr aus.", "place": "bedroom", "time": "night", "props": ["clock"],
                            "actors": [{"id": "du", "action": "shake", "hold": "clock"}], "mood": "tense"},
                           {"text": "Lauf diese eine Meile, wenn deine Beine brennen.", "see": "Du rennst entschlossen im Park.", "place": "park", "time": "day",
                            "backdrop": {"sky": "day", "ground": "road", "elements": ["street"]},
                            "actors": [{"id": "du", "action": "run", "emotion": "angry", "pos": "offleft", "to": "center"}], "mood": "tense"},
                           {"text": "Lern diese Formel, bis sie sitzt.", "place": "classroom", "time": "day", "actors": [{"id": "du", "action": "sit"}], "mood": "calm"},
                           {"text": "Nicht morgen. Fang genau jetzt in dieser Sekunde an.", "place": "office", "time": "day", "actors": [], "mood": "happy"}],
                          [(0, 4), (4, 8), (8, 12), (12, 16)], "Niemand kommt, um dich zu retten", "motivation")
        keys = [[str((q.get("type") if isinstance(q, dict) else q) or "") for q in (x.get("props") or [])] for x in sc]
        assert "clock" not in keys[0] and not sc[0]["actors"][0].get("hold"), (keys[0], sc[0]["actors"])
        assert not [k for k in keys[1] + keys[2] if "wecker" in k or k == "clock"], keys      # der Wecker wandert nicht in Park und Klassenzimmer
        assert not isinstance(sc[1].get("backdrop"), dict) and sc[1]["place"] == "park", sc[1]
        a1 = sc[1]["actors"][0]
        assert a1["action"] == "run" and a1.get("_jog") and a1["pos"] != a1["to"], a1
        pr = stage._prepare(sc[1], {"du": {}})
        assert pr[3][0]["jog"] and pr[3][0]["x0"] != pr[3][0]["x1"], pr[3]
        assert [a.get("id") for a in sc[3]["actors"]] == ["du"] and not sc[3].get("crowd"), sc[3]   # die Hauptfigur, keine jubelnden Fremden
        sc3 = stage.direct([{"text": "Niemand kommt, um dich zu retten.", "place": "bedroom", "time": "day", "props": ["clock"], "actors": [{"id": "du", "action": "talk", "emote": "!"}]},
                            {"text": "Abends liegst du im Bett und scrollst stundenlang durch den Feed.", "place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "sleep", "hold": "phone"}]},
                            {"text": "Drittens: Lerne zwanzig Minuten lang konzentriert am Schreibtisch.", "place": "office", "time": "day", "crowd": "panic", "mood": "panic",
                             "actors": [{"id": "du", "action": "sit", "emotion": "scared", "hold": "lehrbuch"}]},
                            {"text": "Du stehst auf dem Gipfel und schaust ins Tal.", "place": "mountain", "time": "day", "props": ["rock"], "actors": [{"id": "du", "action": "talk"}]}],
                           [(0, 3), (3, 6), (6, 9), (9, 12)], "Niemand kommt, um dich zu retten", "motivation")
        assert not [q for q in sc3[0].get("props") or [] if "clock" in str(q)], sc3[0]["props"]
        assert sc3[1]["actors"][0].get("_awake") is True and sc3[1]["actors"][0].get("hold") == "phone", sc3[1]["actors"]   # liegt wach im Bett am Handy (seit Video 216: Augen offen, kein „zzz“)
        assert not sc3[2].get("crowd") and sc3[2].get("mood") != "panic" and sc3[2]["actors"][0].get("emotion") != "scared", sc3[2]
        assert [a.get("id") for a in sc3[3]["actors"]] == ["du"] and sc3[3].get("shot") != "event", sc3[3]
        assert all(a.get("emote") == "none" for x in sc3 for a in x["actors"]), sc3
        assert not stage._prepare(sc3[0], {"du": {}})[3][0]["emote"] or stage._prepare(sc3[0], {"du": {}})[3][0]["emote"] == "none"
        sc4 = stage.direct([{"text": "Lerne zwanzig Minuten am Schreibtisch.", "place": "office", "time": "day", "actors": [{"id": "du", "action": "sit"}]},
                            {"text": "Das Handy bleibt dabei konsequent im anderen Zimmer liegen.", "place": "livingroom", "time": "day", "props": ["phone"], "actors": [{"id": "du", "action": "sit", "hold": "phone"}]},
                            {"text": "Du gehst los.", "place": "mountain", "time": "day", "actors": [{"id": "du", "action": "walk"}]},
                            {"text": "Speicher dir das für die harten Tage.", "place": "attic", "time": "day", "actors": [{"id": "du", "action": "think"}]}],
                           [(0, 3), (3, 6), (6, 9), (9, 12)], "Niemand kommt, um dich zu retten", "motivation")
        assert not sc4[1]["actors"][0].get("hold") and not [q for q in sc4[1].get("props") or [] if "phone" in str(q)], sc4[1]
        assert sc4[3]["place"] == "mountain", sc4[3]["place"]
        sc2 = stage.direct([{"text": "Du steckst neunundneunzig Wassermelonen ein.", "place": "kitchen", "actors": [{"id": "du"}], "props": ["watermelon"]},
                            {"text": "Aber in echt wiegen diese Früchte zusammen fast eine Tonne.", "place": "kitchen", "actors": [{"id": "du"}]}], [(0, 4), (4, 8)], "x", "whatif")
        assert stage._carry_other("Lauf diese eine Meile.", "lib_wecker") and not stage._carry_other("Aber diese Früchte wiegen eine Tonne.", "lib_wecker")
        js = writer.polish({"title": "x", "description": "y", "scenes": [{"text": "Jeden Tagscrollst du stundenlang durch fremde Leben."}] + [{"text": f"Satz {i}."} for i in range(3)]})
        assert js["scenes"][0]["text"].startswith("Jeden Tag scrollst du"), js["scenes"][0]["text"]
    check("Motivation (Video 173): Wort unter dem Gesicht, Wecker bleibt im Schlafzimmer, Dauerlauf im Park, Hauptfigur statt Fremder", _speech173)

    def _speech216():                                            # Prüfung 26.11.2026, Video 216 („Fang an, bevor du bereit bist“)
        sc = stage.direct([{"text": "Du bist nicht faul. Du bist einfach extrem abgelenkt.", "see": "Du liegst nachts im Bett und starrst hypnotisiert auf dein Smartphone.",
                            "place": "bedroom", "time": "night", "props": ["phone"], "actors": [{"id": "du", "action": "sleep", "emotion": "shocked", "hold": "phone"}], "mood": "tense"},
                           {"text": "Motivation kommt nämlich fast nie vor der Arbeit.", "place": "zimmer", "time": "day",
                            "actors": [{"id": "du", "action": "jump", "emotion": "happy", "hold": "hantel"}], "mood": "happy"},
                           {"text": "Nachts schläfst du tief und fest.", "see": "Du schläfst, das Handy liegt daneben.", "place": "bedroom", "time": "night",
                            "actors": [{"id": "du", "action": "sleep"}], "mood": "calm"}],
                          [(0, 3), (3, 6), (6, 9)], "Fang an, bevor du bereit bist", "motivation")
        a0 = sc[0]["actors"][0]                                  # nur der Bildplan nennt das Handy: die Figur liegt wach im Bett, kein „zzz“
        assert a0.get("_awake") is True and a0["action"] == "sleep", a0
        pa = stage._prepare(sc[0], {"du": {}})[3][0]
        assert pa["awake"] and pa["action"] == "sleep", pa
        im_a = frame(sc[0], {"du": {}}, 1.3).convert("RGB")
        im_s = frame(sc[2], {"du": {}}, 1.3).convert("RGB")
        assert not sc[2]["actors"][0].get("_awake"), sc[2]
        box = (300, 760, 520, 1000)                              # über der Decke vor dem Gesicht: dort steht das leuchtende Handy
        blue = lambda im: sum(1 for px in im.crop(box).getdata() if px[2] > 200 and px[0] < 190)
        assert blue(im_a) > blue(im_s) + 40, (blue(im_a), blue(im_s))
        assert sc[1]["actors"][0]["action"] not in ("jump", "cheer", "dance", "wave"), sc[1]["actors"][0]   # Hantel nicht über dem Kopf im großen Wort
        sc7 = stage.direct([{"text": "Du bist nicht faul, du wartest nur auf den perfekten Moment.", "see": "Du stehst im Wohnzimmer und denkst nach.", "place": "livingroom", "time": "day",
                             "actors": [{"id": "du", "action": "think"}], "mood": "calm"},
                            {"text": "Nachts liegst du wach im Bett und starrst auf das Handy.", "place": "bedroom", "time": "night", "props": ["phone"],
                             "actors": [{"id": "du", "action": "idle", "hold": "phone"}], "mood": "tense"},
                            {"text": "Der perfekte Moment kommt niemals von allein zu dir.", "place": "mountain", "time": "day", "props": ["rock"], "actors": [], "mood": "calm"},
                            {"text": "Erstens: Schnapp dir die Laufschuhe und laufe nur zwei Minuten.", "place": "park", "time": "day", "props": ["schuh"],
                             "actors": [{"id": "du", "action": "run", "emotion": "happy"}], "mood": "happy"},
                            {"text": "Wer einmal angefangen hat, will weitermachen.", "place": "park", "time": "day", "actors": [{"id": "du", "action": "run", "emotion": "happy"}], "mood": "happy"},
                            {"text": "Speicher dir das für die harten Tage.", "place": "mountain", "time": "day", "actors": [{"id": "du", "action": "talk"}], "mood": "calm"}],
                           [(0, 3), (3, 6), (6, 9), (9, 12), (12, 15), (15, 18)], "Fang an, bevor du bereit bist", "motivation")
        assert places.resolve(stage.backdrop(sc7[0])) == "livingroom" and not sc7[0].get("_cold_open"), sc7[0]   # das erste Bild zeigt den ersten Satz, kein Dauerlauf im Park
        a1 = sc7[1]["actors"][0]
        assert a1["action"] == "sleep" and a1.get("_awake") is True and not a1.get("to"), a1                     # liegt wach im Bett, läuft nicht durchs Zimmer
        assert sc7[2]["actors"] and not sc7[2]["actors"][0].get("hold"), sc7[2]                                  # kein Felsbrocken in der Hand
        assert all(q.get("_no_insert") for q in sc7 if q.get("actors")), [q.get("_no_insert") for q in sc7]      # kein Schnitt auf ein Ding allein
        assert sc7[3]["actors"][0].get("_jog") is True, sc7[3]                                                   # „… und laufe nur zwei Minuten“: läuft die ganze Szene durch
        from .. import writer
        js7 = writer.polish({"title": "x", "description": "y", "scenes": [{"text": "Zweitens: Schlage das Buch auf und lese genau eine Seite."}, {"text": "Ich lese jeden Abend."}]
                             + [{"text": f"Satz {i}."} for i in range(3)]})
        assert "lies genau eine Seite" in js7["scenes"][0]["text"] and js7["scenes"][1]["text"].startswith("Ich lese"), js7["scenes"][:2]
    check("Motivation (Videos 216/217): liegt wach im Bett am Handy, erstes Bild zum ersten Satz, kein Felsbrocken in der Hand, Gehaltenes nicht im Wort", _speech216)

    def _hook_count():                                           # Hook-Titel im ersten Bild, Listen-Zähler „2/4“
        import tempfile
        from pathlib import Path
        from .. import render as rd
        sc_l = [{"text": "Vier Typen sitzen an Weihnachten an jedem Tisch."}, {"text": "Und den letzten kennst du."}, {"text": "Nummer eins, die Oma."},
                {"text": "Sie kocht zu viel."}, {"text": "Nummer zwei: der Onkel."}, {"text": "Typ Nummer drei ist der Handy-Neffe."}, {"text": "Und Nummer vier bist du."}]
        m_, n_ = rd.list_counter(sc_l, "Vier Typen am Tisch")
        assert n_ == 4 and m_ == {2: 1, 4: 2, 5: 3, 6: 4}, (m_, n_)
        assert rd.list_counter([{"text": "Was wäre, wenn die Sonne ausgeht?"}, {"text": "Es wird kalt."}, {"text": "Nummer eins der Gefahren."}])[1] == 0
        with tempfile.TemporaryDirectory() as td:
            f_ = Path(td) / "a.ass"
            tm = [(i * 2.0, i * 2.0 + 2.0) for i in range(len(sc_l))]
            rd.build_ass([("Vier", 0.1, 0.4)], sc_l, tm, f_, hook="VIER TYPEN AM WEIHNACHTSTISCH", title="Vier Typen am Tisch")
            ev = [ln for ln in f_.read_text(encoding="utf-8").splitlines() if ln.startswith("Dialogue")]
            hk = [ln for ln in ev if ",Hook," in ln]
            assert len(hk) == 1 and hk[0].startswith("Dialogue: 4,0:00:00.00") and "\\N" in hk[0], hk
            assert len([ln for ln in ev if ",Num," in ln]) == 4
            rd.build_ass([("Mut", 0.1, 0.4)], sc_l, tm, f_, style="word", hook="NIE AUFGEBEN")
            assert not [ln for ln in f_.read_text(encoding="utf-8").splitlines() if ",Hook," in ln or ",Num," in ln]
    check("Hook-Titel im ersten Bild, Listen-Zähler", _hook_count)

    def _ytcut():                                                # kürzere YouTube-Fassung: was darf raus, wer bekommt welche Datei
        from .. import ytcut, main as mn, uploaders as up
        sc_y = [{"text": f"Satz {i}."} for i in range(14)]
        sc_y[5]["text"] = "Nummer zwei ist der Onkel."
        tm = [(i * 5.0, i * 5.0 + 5.0) for i in range(14)]       # 70 s
        keep = ytcut.plan(sc_y, tm, 55, lambda *a: ({"drop": [0, 1, 4, 5, 7, 12, 13, "x"]}, ""))
        assert keep == [0, 1, 2, 3, 5, 6, 8, 9, 10, 11, 12, 13], keep        # nie Anfang/Ende/Listen-Nummer, nur gültige Nummern
        assert ytcut.plan(sc_y, tm, 0, lambda *a: ({"drop": [4]}, "")) is None
        assert ytcut.plan(sc_y[:8], tm[:8], 55, lambda *a: ({"drop": [4]}, "")) is None          # 40 s: schon kurz genug
        k2 = ytcut.plan(sc_y, tm, 55, lambda *a: ({"drop": [2, 3, 4, 6, 7, 8, 9, 10]}, ""))
        assert k2 and 70 - 5 * (14 - len(k2)) >= 47, k2                      # nicht zu viel wegschneiden
        calls, saved = [], (up.upload_video, up.zernio_ready, up.connected, mn.cfg)
        def fake(v, path):
            calls.append((path, bool(v.get("yt_id")), bool(v.get("tt_publish_id"))))
            if not v.get("yt_id"):
                v["yt_id"] = "Y1"
            if not v.get("tt_publish_id"):
                v["tt_publish_id"] = "T1"
            v["error"] = None
        try:
            up.upload_video, up.zernio_ready, up.connected = fake, (lambda: False), (lambda p: True)
            mn.cfg = lambda k: True if k == "youtube_enabled" else saved[3](k)
            import tempfile
            from pathlib import Path
            with tempfile.TemporaryDirectory() as td:
                short = Path(td) / "k.mp4"
                short.write_bytes(b"x")
                v_ = {"id": 1}
                mn.upload_split(v_, "voll.mp4", short)
                assert calls == [(short, False, True), ("voll.mp4", True, False)], calls
                assert v_["yt_id"] == "Y1" and v_["tt_publish_id"] == "T1" and v_["status"] == "published", v_
                calls.clear()
                mn.upload_split({"id": 2}, "voll.mp4", None)
                assert calls == [("voll.mp4", False, False)], calls
        finally:
            up.upload_video, up.zernio_ready, up.connected, mn.cfg = saved
    check("YouTube-Kurzfassung: Auswahl und getrennte Uploads", _ytcut)

    def _shape():                                                # KI schreibt eine Liste, wo ein Objekt stehen muss
        from .. import ai
        js_ = ai._shape({"scenes": [{"text": "a", "overlay": [{"type": "card", "text": "X"}], "graphic": [], "actors": ["du", {"id": "er"}, 3]}, "kaputt"],
                         "thumbnail": [{"text": "T"}], "cast": [{"id": "du", "shirt": "rot"}], "fixes": [{"i": 1}]})
        assert js_ == {"scenes": [{"text": "a", "overlay": {"type": "card", "text": "X"}, "graphic": None, "actors": [{"id": "du"}, {"id": "er"}]}],
                       "thumbnail": {"text": "T"}, "cast": {"du": {"shirt": "rot"}}, "fixes": [{"i": 1}]}, js_
    check("KI-Antwort: Liste statt Objekt wird bereinigt", _shape)

    for g_m in ({"type": "message", "kicker": "UNBEKANNT", "lines": ["In sieben Tagen", "beginnt es.", "!Öffne niemals die Tür."]},
                {"type": "message", "text": "Geh zur Bank. / Heb alles ab. / !Alles."}, {"type": "message", "lines": ["x" * 80] * 9},
                {"type": "chapter", "value": "7", "text": "TAGE ÜBRIG"}, {"type": "chapter", "value": "1", "kicker": "LETZTER TAG", "text": "NOCH 24 STUNDEN"}):
        for t_m in (0.0, 0.5, 2.0, 4.9):
            check(f"Grafik {g_m['type']} t={t_m}", lambda: graphics.frame(graphics.clean(g_m), t_m, 5.0))
    assert graphics.clean({"type": "message"}) is None and graphics.clean({"type": "chapter", "text": "x"}) is None
    assert len(graphics.clean({"type": "message", "lines": ["a"] * 9})["lines"]) == 7   # seit Video 192 sieben: lange Zeilen werden umbrochen

    def _noir():                                                 # Rubrik „Unbekannte Nachricht“: düsterer Look, Nachricht, Kapitelkarte
        import json
        from pathlib import Path
        cats = {c["slug"]: c for c in json.loads((Path(__file__).resolve().parents[2] / "docs" / "data" / "config.json").read_text(encoding="utf-8"))["categories"]}
        assert cats["nachricht"]["enabled"] and cats["nachricht"]["look"] == "noir" and cats["nachricht"]["own_voice"]
        sc_n = [{"text": "Drei Uhr zwölf. Dein Handy vibriert.", "place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "sleep"}]},
                {"text": "Vertrau niemandem.", "shot": "graphic", "graphic": {"type": "message", "lines": ["Vertrau niemandem.", "!Öffne nicht die Tür."]}},
                {"text": "Noch sieben Tage.", "shot": "graphic", "graphic": {"type": "chapter", "value": "7", "text": "TAGE ÜBRIG"}}]
        stage.direct(sc_n, [(0, 3), (3, 6), (6, 8)], "Unbekannte Nachricht", "nachricht", "noir")
        assert [s.get("look") for s in sc_n] == ["noir"] * 3
        assert [(s.get("graphic") or {}).get("type") for s in sc_n[1:]] == ["message", "chapter"], [s.get("graphic") for s in sc_n]
        from PIL import Image
        bg = graphics.noir(Image.new("RGB", (graphics.W, graphics.H), (240, 200, 120)))
        r_, g_, b_ = bg.getpixel((10, 10))
        assert max(r_, g_, b_) < 200 and abs(r_ - b_) < 60, (r_, g_, b_)
    check("Unbekannte Nachricht: düsterer Look, Nachricht, Kapitelkarte", _noir)

    def _adopt():                                                # Gelerntes aus Kopien: nur Neues, keine fremden Wörter, nur nach Bild-Prüfung
        import tempfile
        from pathlib import Path
        from .. import adopt, state as st_
        good = [{"t": "rect", "x": 150, "y": 200, "w": 100, "h": 200, "c": "#88aa44"}, {"t": "ellipse", "cx": 200, "cy": 180, "rx": 60, "ry": 40, "c": "#cc4444"}]
        theirs = {"sextant": {"name": "sextant", "aliases": ["sextanten", "haus", "geld"], "shapes": good}, "auto": {"name": "auto", "shapes": good},
                  "kaputt": {"name": "kaputt", "shapes": [{"t": "rect"}]}, "boese": {"name": "boese", "shapes": good}, "x": "<script>"}
        saved = {}
        old = (adopt._repo_ok, adopt._fetch_shapes, adopt._looks_ok, adopt.load, adopt.save)
        try:
            adopt._repo_ok = lambda f: "main" if f == "freund/autoshorts" else None
            adopt._fetch_shapes = lambda f, b: theirs
            adopt._looks_ok = lambda n, png: (n != "boese", "test")
            adopt.load = lambda name, default: {}
            adopt.save = lambda name, obj: saved.update(obj)
            assert adopt.adopt("freund/autoshorts,fremd/repo") == 1
        finally:
            adopt._repo_ok, adopt._fetch_shapes, adopt._looks_ok, adopt.load, adopt.save = old
        assert set(saved) == {"sextant"} and saved["sextant"]["aliases"] == ["sextanten"], saved.keys()
    check("Kanäle: Übernahme aus Kopien nur geprüft", _adopt)

    def _size():                                                 # winzige Tiere: Größe mit Zoom und Lineal statt Tier so groß wie ein Bär
        assert graphics.size_mm("nur etwa einen halben Millimeter groß") == 0.5 and graphics.size_mm("50 Mikrometer") == 0.05
        assert graphics.size_mm("0,3 mm") == 0.3 and graphics.size_mm("Der Hai ist 4 Meter lang") is None
        assert graphics.fmt_size(0.5) == "0,5 mm" and graphics.fmt_size(0.05) == "50 µm"
        scs = [{"text": "Ein Löwe ist stark.", "place": "savannah", "actors": [{"id": "du"}]},
               {"text": "Das Bärtierchen ist nur etwa einen halben Millimeter groß.", "place": "forest", "actors": [{"id": "_t", "kind": "tardigrade"}]},
               {"text": "Es wird einen halben Millimeter groß.", "place": "forest", "actors": [{"id": "_t", "kind": "tardigrade"}]}]
        stage.direct(scs, [(k * 3.5, k * 3.5 + 3.5) for k in range(3)], "Bärtierchen", "tiere", "")
        assert scs[1].get("shot") == "graphic" and scs[1]["graphic"]["type"] == "size" and scs[1]["graphic"]["value"] == "0,5 mm", scs[1]
        assert scs[2].get("graphic", {}) is None or (scs[2].get("graphic") or {}).get("type") != "size"   # nur einmal je Video
        for v, k_ in (("0,5 mm", "tardigrade"), ("2 mm", "flea"), ("50 µm", "cell"), ("12 mm", "bee")):
            g_ = graphics.clean({"type": "size", "value": v, "kind": k_})
            for t_ in (0.0, 1.0, 3.0):
                assert graphics.frame(g_, t_, 3.4) is not None
        assert graphics.clean({"type": "size", "value": "groß"}) is None
    check("Größe: winzige Tiere mit Zoom und Lineal", _size)

    from ..writer import repeat_trouble as _w_rep
    def _ice():                                                  # zugefrorenes Meer: Eisfläche statt Wellen/Gebirge, Schiff im Eis, Eisdecke über dem Wasser, Atemloch
        from PIL import Image
        sea_bd = {"sky": "day", "ground": "snow", "elements": ["sea"]}
        T = [("Wenn die Ostsee schlagartig komplett zufriert.", "beach", [], ["ship"], "event", sea_bd, None),
             ("Riesige Containerschiffe stecken sofort bombenfest.", "snow", [], ["ship", "ice"], "event", sea_bd, None),
             ("Fische geraten unter dem Eis in Atemnot.", "underwater", [{"id": "ecky"}], ["ice"], "event", None, None),
             ("Nur Delfine finden an Atemlöchern noch Sauerstoff.", "snow", [], ["ice"], "event", sea_bd, None),
             ("Nach drei Tagen wächst die Eisschicht auf mehrere Meter an.", "snow", [{"id": "du"}], [], "", None, None),
             ("An den Küsten sinken die Temperaturen um über fünfzehn Grad.", "snow", [], ["house"], "", sea_bd, {"type": "thermo", "value": 15}),
             ("Es fällt weniger Regen und die Dürregefahr steigt.", "fields", [], ["crack"], "event", {"sky": "day", "ground": "dry", "elements": ["fields"]}, None),
             ("Du denkst, das sei unmöglich.", "livingroom", [{"id": "du"}], [], "", None, None),
             ("Damals wurden auf dem Eis sogar Wirtshäuser für Reisende aufgebaut.", "snow", [], ["house"], "event", sea_bd, None)]
        sd = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "shot": sh_, "time": "day", "backdrop": bd_, "overlay": o_} for t_, pl_, a_, pr_, sh_, bd_, o_ in T],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Was wäre, wenn die Ostsee plötzlich komplett zufriert?", "whatif")
        keys = [[extras.PROP_ALIASES.get(str(q.get("type")).lower(), str(q.get("type")).lower()) for q in sc_.get("props") or [] if isinstance(q, dict)] for sc_ in sd]
        rp = [places.resolve(stage.backdrop(sc_)) for sc_ in sd]
        assert rp[0] == rp[1] == rp[4] == rp[8] == "icesea", f"Eisfläche: {rp}"
        assert "ship_ice" in keys[0] and "ship_ice" in keys[1] and "ship" not in keys[1] and "ice" not in keys[1], f"Schiff im Eis: {keys[:2]}"
        assert rp[2] == "underwater" and sd[2].get("_ice") and "ice" not in keys[2] and sd[2].get("actors"), f"unter dem Eis: {rp[2]} {keys[2]} {sd[2].get('actors')}"
        assert keys[3] == ["icehole"] and not sd[3].get("actors"), f"Atemloch: {keys[3]}"
        assert not (isinstance(sd[5].get("overlay"), dict) and sd[5]["overlay"].get("type") == "thermo"), f"Thermometer bei „um fünfzehn Grad“: {sd[5].get('overlay')}"
        assert rp[6] != "icesea" and rp[7] == "livingroom", f"Acker/Zimmer auf dem Eis: {rp[6]} {rp[7]}"
        for sc_ in sd:
            assert frame(sc_, {"du": {}, "ecky": {"kind": "fish"}}) is not None
        plain = stage.direct([{"text": "Im Winter liegt Schnee auf dem Berg.", "place": "snow", "actors": [{"id": "du"}]},
                              {"text": "Ein Schiff fährt über das Meer.", "place": "beach", "props": ["ship"], "backdrop": {"ground": "water", "elements": ["sea"]}}],
                             [(0, 4), (4, 8)], "Winter in den Bergen", "fakten")
        assert all(places.resolve(stage.backdrop(sc_)) != "icesea" for sc_ in plain), "Eisfläche ohne zugefrorenes Meer"
        for k_ in ("ship_ice", "icehole"):
            for t_ in (0.0, 1.0, 5.0):
                lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
                extras.draw_prop(lay, k_, 540, t_)
                assert lay.getbbox(), f"{k_} zeichnet nichts"
        places.ICE[0] = True
        try:
            assert places.background("underwater") is not None
        finally:
            places.ICE[0] = False
        T2 = [("Wenn die Ostsee zufriert, stecken Schiffe im Eis fest.", "icesea", [], ["ship"]),
              ("Und am Ende marschiert eine ganze Armee zu Fuß über das Eis.", "icesea", [{"id": "du", "action": "walk"}], []),
              ("Du könntest zu Fuß von Deutschland direkt nach Dänemark und Schweden laufen.", "germany", [{"id": "du", "action": "walk"}], []),
              ("Du denkst, das ist nur Science-Fiction? Falsch, das ist schon so passiert.", "germany", [{"id": "du", "action": "walk"}], [])]
        s2 = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "mood": "tense"} for t_, pl_, a_, pr_ in T2], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T2))],
                          "Was wäre, wenn die Ostsee plötzlich komplett zufriert?", "whatif")
        assert not s2[1].get("actors") and s2[1].get("crowd") == "walk", f"Armee auf dem Eis: {s2[1].get('actors')} {s2[1].get('crowd')}"
        assert s2[2].get("shot") == "graphic" and "denmark" in str((s2[2].get("graphic") or {}).get("value")), f"Länderkarte: {s2[2].get('shot')} {s2[2].get('graphic')}"
        assert places.resolve(stage.backdrop(s2[3])) not in stage.MAPS and s2[3].get("actors"), f"Karte ohne Land im Satz: {s2[3].get('place')}"
        for sc_ in s2:
            assert frame(sc_, {"du": {}}) is not None
        s3 = stage.direct([{"text": "Wenn die Ostsee zufriert, stecken Schiffe im Eis fest.", "place": "icesea", "props": ["ship"]},
                           {"text": "Unter dem Eis wird für die Fische der Sauerstoff knapp.", "place": "underwater", "overlay": {"type": "bar", "label": "SAUERSTOFF", "value": 15}},
                           {"text": "Nur noch fünfzehn Prozent Sauerstoff bleiben den Fischen.", "place": "underwater", "overlay": {"type": "bar", "label": "SAUERSTOFF", "value": 15}},
                           {"text": "Und auch in der moderneren Geschichte gab es einen solchen Rekordwinter.", "place": "icesea", "shot": "event"},
                           {"text": "Schweinswale sind die einzigen Wale hier und müssen regelmäßig atmen.", "place": "icesea", "shot": "event"}],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(5)], "Was wäre, wenn die Ostsee plötzlich komplett zufriert?", "whatif")
        assert not (isinstance(s3[1].get("overlay"), dict) and s3[1]["overlay"].get("type") == "bar"), f"Füllstand mit erfundener Zahl: {s3[1].get('overlay')}"
        assert isinstance(s3[2].get("overlay"), dict) and s3[2]["overlay"].get("type") == "bar", f"gesprochener Füllstand fehlt: {s3[2].get('overlay')}"
        assert s3[3].get("actors") and not s3[3].get("crowd"), f"leere Eisfläche: {s3[3].get('actors')} {s3[3].get('crowd')}"
        assert [str(q.get("type")) for q in s3[4].get("props") or []] == ["icehole"], f"Schweinswal ohne Atemloch: {s3[4].get('props')}"
        assert _w_rep({"scenes": [{"text": t_} for t_ in ("Die Ostsee friert leichter zu als die Nordsee, weil ihr Wasser weniger Salz enthält.", "Unter dem Eis wird der Sauerstoff knapp.",
                                                          "Die Ostsee friert viel leichter zu als die Nordsee.", "Ganz im Norden friert die Ostsee jeden Winter zu.",
                                                          "Ganz im Norden friert die Ostsee bis heute jeden Winter zu.")]}), "doppeltes Drehbuch nicht erkannt"
        from .. import writer as _w
        fy = _w.fix_years({"scenes": [{"text": "Im Winter neunzehnhunderteinundachtzig war die Ostsee fast zu.", "overlay": {"type": "tag", "text": "WINTER 1981"}}]},
                          "Ostsee – Vorgaben: 1658 Armee, 1987 fast zugefroren. Keine anderen Jahreszahlen.")
        assert "neunzehnhundertsiebenundachtzig" in fy["scenes"][0]["text"] and fy["scenes"][0]["overlay"]["text"] == "WINTER 1987", fy
    check("Zugefrorenes Meer: Eisfläche, Schiff im Eis, Eisdecke, Atemloch", _ice)

    def _animals():                                              # Tiere aus dem Satz stehen im Bild; im „Tiere sprechen“-Video bewegen sie den Mund
        T = [("Kühe fordern freie Weidezeiten und protestieren auf den Wiesen.", "farm", []),
             ("Niemand isst ein Schnitzel, wenn das Schwein fragt.", "kitchen", [{"id": "du", "action": "shocked", "speaks": True}]),
             ("Nach einem Monat kooperieren Forscher mit Schimpansen.", "lab", [{"id": "du", "action": "walk"}]),
             ("Bis auf eine winzige Mücke, die dir sagt, dass sie dich liebt.", "bedroom", [{"id": "du", "action": "shocked"}]),
             ("Da hast du noch einmal Schwein gehabt.", "livingroom", [{"id": "du"}])]
        sd = stage.direct([{"text": t_, "place": pl_, "actors": a_} for t_, pl_, a_ in T], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))],
                          "Was wäre, wenn alle Tiere plötzlich sprechen könnten?", "whatif")
        kinds = [[str(a_.get("kind") or "") for a_ in sc_.get("actors") or []] for sc_ in sd]
        assert kinds[0] == ["cow"] * 3, f"Kühe: {kinds[0]}"
        assert kinds[1] == ["", "pig"] and kinds[2] == ["", "chimp"] and kinds[3] == ["", "mosquito"], f"Tier neben dem Menschen: {kinds[1:4]}"
        assert "pig" not in kinds[4], f"Redewendung: {kinds[4]}"
        assert [a_ for a_ in sd[1]["actors"] if a_.get("kind")][0].get("speaks"), "sprechendes Tier bewegt den Mund nicht"
        for sc_ in sd:
            assert frame(sc_, {"du": {}}) is not None
    check("Tiere aus dem Satz im Bild (Kuh, Schwein, Schimpanse, Mücke)", _animals)
    def _pruef_1116():                                           # Prüfung 16.11.: halber Schlusssatz, erfundenes Siegertreppchen, Plakette mit Fragezeichen, zweimal derselbe Einschub
        from .. import writer as _w
        js = _w.polish({"title": "x", "scenes": [{"text": f"Satz Nummer {n_} erzählt etwas ganz anderes."} for n_ in range(8)]
                        + [{"text": "Und genau aus diesem Grund passiert das jedes Mal wieder, sobald..."}]})
        assert js["scenes"][-1]["text"] == "Und genau aus diesem Grund passiert das jedes Mal wieder.", js["scenes"][-1]["text"]
        js = _w.polish({"title": "x", "scenes": [{"text": f"Satz Nummer {n_} erzählt etwas ganz anderes."} for n_ in range(8)] + [{"text": "Und das passiert, weil."}]})
        assert len(js["scenes"]) == 8, js["scenes"][-1]
        js = _w.polish({"title": "x", "scenes": [{"text": f"Satz Nummer {n_} erzählt etwas ganz anderes."} for n_ in range(8)] + [{"text": "Genau so fühlt sich das an, und zwar jedes Mal."}]})
        assert js["scenes"][-1]["text"] == "Genau so fühlt sich das an, und zwar jedes Mal.", js["scenes"][-1]["text"]
        sd = stage.direct([{"text": "Nicht jeder Mensch spürt dieses Gefühl gleich stark, doch woran liegt dieser Unterschied?", "place": "lab", "shot": "graphic",
                            "graphic": {"type": "podium", "kicker": "KÖRPER", "text": "ARME", "left": "NACKEN", "right": "RÜCKEN"}, "actors": [{"id": "du"}]},
                           {"text": "Es ist ein uralter Überlebensreflex aus der Steinzeit.", "place": "lab", "shot": "graphic", "graphic": {"type": "badge", "text": "ÜBERLEBENSREFLEX?"}},
                           {"text": "Platz eins geht an die Arme, dann kommen Nacken und Rücken.", "place": "lab", "shot": "graphic",
                            "graphic": {"type": "podium", "kicker": "KÖRPER", "text": "ARME", "left": "NACKEN", "right": "RÜCKEN"}}],
                          [(0, 5), (5, 10), (10, 15)], "Warum du bei Musik Gänsehaut bekommst", "fakten")
        assert not sd[0].get("graphic") and sd[0].get("shot") != "graphic", f"erfundenes Siegertreppchen bleibt: {sd[0].get('graphic')}"
        assert not sd[1].get("graphic") or not str(sd[1]["graphic"].get("text")).endswith("?"), sd[1].get("graphic")
        assert isinstance(sd[2].get("graphic"), dict) and sd[2]["graphic"].get("type") == "podium", f"genanntes Siegertreppchen fehlt: {sd[2].get('graphic')}"
        sd = stage.direct([{"text": "Das passiert kurz vor dem Fernseher.", "place": "livingroom", "shot": "insert", "props": [{"type": "tv"}]},
                           {"text": "Schon vor dem Fernseher passiert etwas Verrücktes im Kopf.", "place": "livingroom", "props": [{"type": "tv"}], "actors": [{"id": "du"}]}],
                          [(0, 4), (4, 9)], "Fernsehen", "fakten")
        if sd[0].get("shot") == "insert" and all(any((q_.get("type") if isinstance(q_, dict) else q_) == "tv" for q_ in sx_.get("props") or []) for sx_ in sd):
            assert sd[1].get("_no_insert"), "zweimal hintereinander Einschub auf dasselbe Ding"
        for sc_ in sd:
            assert frame(sc_, {"du": {}}) is not None
    check("Prüfung 16.11.: halber Schlusssatz, erfundenes Siegertreppchen, Plakette mit Fragezeichen", _pruef_1116)

    def _pruef_1116b():                                          # Prüfung 16.11., 1. Neubau: Nacht ohne Grund, Oberarm statt Haarbalgmuskeln, Mensch statt Vorfahre, Blitz bei „blitzschnell“
        T = [{"text": "Manche Songs treffen dich so hart, dass dir plötzlich Gänsehaut kommt.", "place": "livingroom", "time": "night", "actors": [{"id": "du"}]},
             {"text": "In diesem Moment ziehen sich winzige Muskeln zusammen, aber warum reagiert dein Körper so?", "place": "livingroom", "time": "night",
              "props": [{"type": "lib_muskel"}], "shot": "insert"},
             {"text": "Das ist ein alter Reflex von deinen behaarten Vorfahren.", "place": "forest", "time": "day", "actors": [{"id": "du", "action": "think"}]},
             {"text": "Die blitzschnelle Erleichterung danach fühlt sich extrem gut an.", "place": "livingroom", "time": "night", "actors": [{"id": "du"}]},
             {"text": "Das funktioniert bei traurigen Songs genauso wie bei wilden Party-Hits.", "place": "livingroom", "time": "night", "actors": [{"id": "du"}]}]
        sd = stage.direct([dict(x_) for x_ in T], [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Warum du bei Musik Gänsehaut bekommst – Vorgaben: keine Zahlen", "fakten")
        assert all(sc_.get("time") != "night" for sc_ in sd), f"Nacht ohne Grund: {[sc_.get('time') for sc_ in sd]}"
        k1 = [str(q_.get("type") if isinstance(q_, dict) else q_) for q_ in sd[1].get("props") or []]
        assert "lib_muskel" not in k1, f"Oberarm statt Haarbalgmuskeln: {k1}"
        assert [str(a_.get("kind") or "") for a_ in sd[2].get("actors") or []] == ["chimp"], f"Vorfahren: {sd[2].get('actors')}"
        assert "lightning" not in [str(q_.get("type") if isinstance(q_, dict) else q_) for q_ in sd[3].get("props") or []], "Blitz bei blitzschnell"
        sn = stage.direct([dict(x_, text=x_["text"] + (" Mitten in der Nacht." if n_ == 0 else "")) for n_, x_ in enumerate(T)],
                          [(n_ * 4, n_ * 4 + 4) for n_ in range(len(T))], "Musik in der Nacht", "fakten")
        assert sn[0].get("time") == "night", "genannte Nacht wird Tag"
        for sc_ in sd:
            assert frame(sc_, {"du": {}}) is not None
        sg = stage.direct([{"text": "Winzige Muskeln an jeder einzelnen Haarwurzel ziehen sich in diesem Moment zusammen.", "place": "lab", "props": [{"type": "goosebumps"}],
                            "shot": "event", "actors": [{"id": "du", "action": "walk"}]}], [(0, 4)], "Warum du bei Musik Gänsehaut bekommst", "fakten")
        a_g = [a_ for a_ in sg[0].get("actors") or [] if not a_.get("kind")][0]
        assert a_g.get("pos") == "left" and a_g.get("action") == "point" and sg[0].get("shot") != "event", f"Figur läuft durch das Schaubild: {a_g} {sg[0].get('shot')}"
        assert frame(sg[0], {"du": {}}) is not None
        assert stage.poster_hero("Warum du bei Musik Gänsehaut bekommst", [{"actors": [{"kind": "chimp"}]}] * 2 + [{"actors": [{"kind": "brain"}]}] * 5 + [{}] * 13, None, ["brain"]) == "brain", "Nebenfigur auf dem Titelbild"
        assert not any(k_ == "money" for pat_, k_ in stage.TEXT_PROPS if __import__("re").search(pat_, "gesteuert wird das ganze vom unwillkürlichen nervensystem")), "gesteuert → Geld"
        assert stage._hint("Schon in den Sekunden vor deiner Lieblingsstelle steigt der Spiegel im Kopf an.") != "bathroom", "Dopaminspiegel → Badezimmer"
        assert stage._hint("Du schaust morgens in den Spiegel.") == "bathroom"
        from .. import overlays as _ov
        assert _ov.quote("FORSCHER VERMUTEN", "…dass die plötzliche Wende der Musik im Gehirn kurz wie ein Alarm wirkt.") is not None
    check("Prüfung 16.11.: Nacht ohne Grund, Haarbalgmuskeln, Vorfahren, blitzschnell", _pruef_1116b)
    def _hybrid():                                               # Prüfung 19.11.2026 (Video 152): Super-Tier aus vier Arten – das Misch-Wesen ist zu sehen, kein Wal im Labor
        T = ["Du baust im Labor das perfekte Super-Tier aus vier Tieren.", "Zutat eins: die Beine vom Gepard.", "In freier Wildbahn wurden 93 Kilometer pro Stunde gemessen.",
             "Dein Super-Tier sprintet jetzt los.", "Zutat drei: die Zähigkeit vom Bärtierchen.", "Es übersteht fast minus 272 Grad.", "Zutat vier: das Herz vom Blauwal.",
             "Du denkst, dieses Monster ist unbesiegbar?", "Dein Super-Tier bricht unter seinem eigenen Herzen zusammen.", "Übrig bleibt nur ein Haufen verwirrter Zellen auf dem Tisch.",
             "Welche Tier-Superkraft hättest du gern?"]
        sc = [{"text": t_, "place": "street", "time": "day", "crowd": "walk", "actors": [{"id": "du", "action": "walk", "speaks": True}]} for t_ in T]
        sc[2].update(shot="graphic", graphic={"type": "number", "value": "93", "label": "KM"})
        sc[5]["overlay"] = {"type": "counter", "label": "", "value": 272, "unit": "GRAD"}
        sc[7]["props"] = [{"type": "scale", "pos": 600}]
        sd = stage.direct(sc, [(i_ * 4, i_ * 4 + 4) for i_ in range(len(sc))], "Was wäre, wenn du ein Super-Tier aus vier Tierarten baust?", "whatif")
        kinds = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sd]
        assert not sd[4]["actors"][0].get("hero") and [q_.get("type") for q_ in sd[4].get("props") or []] == ["moss"], "Bärtierchen klein am Moos"
        assert sd[4].get("place") == "forest" and sd[1].get("place") == "savannah" and sd[6].get("place") == "underwater", "genanntes Tier in seinem Lebensraum, nicht auf der Straße"
        sf = stage.direct([{"text": t_, "place": "lab", "actors": [{"id": "du"}]} for t_ in ("Du baust ein Super-Tier.", "Zutat drei ist das Bärtierchen.", "Es übersteht extreme Kälte.",
                                                                                              "Im Jahr 2007 überlebte es sogar den offenen Weltraum.", "Das Herz wiegt 180 Kilogramm.")],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(5)], "Was wäre, wenn du ein Super-Tier aus vier Tierarten baust?", "whatif")
        kf = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sf]
        assert kf[2] == ["tardigrade"] and kf[3] == ["tardigrade"] and sf[3].get("place") == "space", f"Folgesätze bleiben beim Tier: {kf} {sf[3].get('place')}"
        assert "chimera" in kf[4] and "tardigrade" not in kf[4], f"Herz-Satz zeigt das Wesen, nicht das Tier von eben: {kf[4]}"
        for i_ in (0, 7, 8, 9, 10):
            assert "chimera" in kinds[i_] and "" in kinds[i_] and sd[i_].get("place") == "lab", f"Satz {i_}: Misch-Wesen und Hauptfigur im Labor erwartet: {kinds[i_]} {sd[i_].get('place')}"
            assert not sd[i_].get("crowd") and not sd[i_].get("props"), f"Satz {i_}: Passanten/Waage im Labor"
        assert kinds[3] == ["chimera"] and sd[3]["actors"][0].get("action") == "run" and sd[3].get("place") == "savannah", f"Sprint: {kinds[3]} {sd[3].get('place')}"
        assert kinds[1] == ["cheetah"] and kinds[4] == ["tardigrade"] and kinds[6] == ["whale"], f"genannte Tiere: {kinds[1]} {kinds[4]} {kinds[6]}"
        assert [a_ for a_ in sd[8]["actors"] if a_.get("kind")][0].get("action") == "down", "bricht zusammen: Wesen liegt"
        assert sd[2]["graphic"].get("label") == "KM/H", sd[2]["graphic"]
        assert sd[5]["overlay"].get("label") == "MINUS", sd[5]["overlay"]
        assert all(not (str(a_.get("id") or "") in ("_tier", "_meer") and not a_.get("kind")) for s_ in sd for a_ in s_.get("actors") or [])
        for s_ in sd:
            assert frame(s_, {"du": {}}) is not None
        assert stage.poster_hero("Was wäre, wenn du ein Super-Tier aus vier Tierarten baust? – Herz vom Blauwal", sd, None, []) == "chimera", "Titelbild: das Misch-Wesen"
        for act_ in ("idle", "run", "down"):
            for mood_ in ("", "sad", "scared"):
                assert extras.creature("chimera", 0.7, 1, 0.0, mood_, 1.0, act_)[0].getbbox()
        other = stage.direct([{"text": "Dieses Monster wohnt unter deinem Bett.", "place": "bedroom", "actors": [{"id": "du"}]}], [(0, 4)], "Warum Kinder Angst vor Monstern haben", "fakten")
        assert "chimera" not in [str(a_.get("kind") or "") for a_ in other[0].get("actors") or []], "Misch-Wesen in fremdem Video"
        from .. import writer as _w
        js_ = {"title": "x", "description": "y", "hashtags": ["#fakte"], "tags": [], "scenes": [{"text": "Es sieht eine Maus aus mehrerenhundert Metern Höhe."}]}
        js_ = _w.polish(js_) or js_
        assert js_["hashtags"] == ["#fakten"] and "mehreren hundert" in js_["scenes"][0]["text"], js_
        js_ = {"title": "x", "description": "y", "hashtags": [], "tags": [], "scenes": [{"text": "In freier Wildbahn wurden neunzig und drei Kilometer pro Stunde gemessen."}]}
        js_ = _w.polish(js_) or js_
        assert "dreiundneunzig Kilometer" in js_["scenes"][0]["text"], js_
        sn = stage.direct([{"text": t_, "place": "lab", "actors": [{"id": "du"}]} for t_ in ("Du baust ein Super-Tier.", "Zutat eins sind die Beine vom Gepard.",
                                                                                              "In freier Wildbahn wurden dreiundneunzig Kilometer pro Stunde gemessen.", "Aber jede Superkraft hat ihren Preis.")],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(4)], "Was wäre, wenn du ein Super-Tier aus vier Tierarten baust?", "whatif")
        kn = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sn]
        assert sn[2].get("shot") == "graphic" or kn[2] == ["cheetah"], f"Messwert gehört zum Gepard: {kn[2]}"
        assert "cheetah" not in kn[3], f"neuer Gedanke: nicht mehr der Gepard: {kn[3]}"
        sw = stage.direct([{"text": "Du baust ein Super-Tier.", "place": "lab", "actors": [{"id": "du"}]},
                           {"text": "Der Gepard hält seinen Sprint nur wenige hundert Meter durch.", "place": "savannah", "actors": [{"id": "du"}],
                            "overlay": {"type": "counter", "label": "", "value": 100, "unit": "METER"}}], [(0, 4), (4, 8)], "Was wäre, wenn du ein Super-Tier aus vier Tierarten baust?", "whatif")
        assert not sw[1].get("overlay"), f"Zähler aus „wenige hundert“: {sw[1].get('overlay')}"
        js_ = _w.polish({"title": "x", "description": "y", "hashtags": ["#baertierchen"], "tags": ["baertierchen"], "scenes": [{"text": "a."}]})
        assert js_["hashtags"] == ["#bärtierchen"] and js_["tags"] == ["bärtierchen"], js_
    check("Super-Tier aus vier Arten: Misch-Wesen im Bild (Prüfung 19.11., Video 152)", _hybrid)

    def _devices():                                              # Prüfung 19.11.2026 (Videos 156/157): sprechende Geräte, Bus-Innenraum, Verneinung, Kurve stürzt ab
        T = ["Deine Geräte packen heute aus.", "Morgens verkündet der Wecker laut, dass du neunmal auf Schlummern gedrückt hast.",
             "In der vollen Bahn liest dein Handy laut deine Bildschirmzeit vor.", "Es sind sieben Stunden, und alle Fahrgäste drehen sich um.",
             "Mittags in der Küche meldet der Kühlschrank den Zustand deiner Vorräte.", "Er sagt, dass der Joghurt seit drei Wochen abgelaufen ist.",
             "Abends schaltet sich im Wohnzimmer der Fernseher von alleine ein.", "Die Passanten starren fassungslos auf den Bildschirm.",
             "Er zählt laut auf, wer um drei Uhr nachts noch online war.", "Die Börsenkurse stürzen ab.",
             "Nach einer Woche leben wir wie im Mittelalter, nur ohne Burgen.", "Nur das alte Radio läuft noch, weil es keinen Chip besitzt.",
             "Und dein Router führt eine Liste aller verbundenen Geräte."]
        sc = [{"text": t_, "place": "livingroom", "time": "day", "props": [], "actors": [{"id": "du", "action": "walk", "pos": "offleft", "to": "center"}]} for t_ in T]
        sc[1].update(place="bedroom", props=[{"type": "clock"}])
        sc[2].update(place="station", crowd="walk")
        sc[3].update(place="station", crowd="walk", overlay={"type": "counter", "label": "STUNDEN", "value": 7, "unit": "HEUTE"})
        sc[4].update(place="kitchen", shot="insert", props=[{"type": "fridge"}, {"type": "cans"}])
        sc[5].update(place="kitchen")
        sc[6].update(props=[{"type": "tv"}])
        sc[8].update(place="hallway", props=[{"type": "clock"}])
        sc[9].update(shot="graphic", graphic={"type": "chart", "kicker": "DAX", "label": "PUNKTE", "dark": False}, actors=[])
        sc[10].update(place="village", props=[{"type": "lib_burg"}])
        sc[11].update(props=[{"type": "lib_mikrochip"}])
        sc[12].update(place="serverroom")
        sd = stage.direct(sc, [(i_ * 4, i_ * 4 + 4) for i_ in range(len(sc))], "Was wäre, wenn deine Geräte die Wahrheit sagen?", "whatif")
        keys = [[stage._pkey(q_) for q_ in s_.get("props") or []] for s_ in sd]
        kinds = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sd]
        assert "clock" not in keys[1] and "lib_wecker" in keys[1], ("Wecker statt Wanduhr", keys[1])
        assert sd[2]["place"] == "transit" and sd[3]["place"] == "transit", ("Bahn-Innenraum statt Bahnsteig", sd[2]["place"], sd[3]["place"])
        assert sd[3].get("crowd") == "watch" and all(a_.get("action") != "walk" for s_ in sd[2:4] for a_ in s_.get("actors") or []), "in der Bahn läuft niemand"
        assert "HEUTE" not in str((sd[3].get("overlay") or {}).get("unit") or ""), "Zähler ohne Wort, das niemand sagt"
        assert "fridge" in kinds[4] and sd[4].get("shot") != "insert" and "fridge" not in keys[4], ("Kühlschrank als Figur", kinds[4], sd[4].get("shot"))
        assert "fridge" in kinds[5], ("„Er sagt …“ bleibt beim Kühlschrank", kinds[5])
        assert "tv" in keys[6], ("Fernseher im Wohnzimmer ist zu sehen", keys[6])
        assert "barrel" not in keys[7], "fassungslos ist kein Fass"
        assert "clock" not in keys[8], ("Uhrzeit ist keine Wanduhr", keys[8])
        assert sd[9].get("shot") != "graphic" or (sd[9]["graphic"].get("dark") and sd[9]["graphic"].get("kicker") != "DAX"), "Kurve stürzt ab, kein DAX"
        assert "lib_burg" not in keys[10], ("ohne Burgen: keine Burg", keys[10])
        assert "lib_mikrochip" not in keys[11], ("keinen Chip: kein Chip", keys[11])
        assert places.resolve(sd[12]["place"]) != "serverroom", "Router zu Hause steht nicht im Rechenzentrum"
        assert stage.denied(r"burg", "nur ohne burgen") and stage.denied(r"chip", "weil er keinen chip besitzt") and not stage.denied(r"chip", "ein chip, aber kein chip aus gold")
        assert "tv" in stage._prepare({"place": "livingroom", "props": [{"type": "tv"}], "actors": [{"id": "du"}]}, {"du": {}})[4][0][0], "Fernseher wird gezeichnet"
        frame({"place": "transit", "crowd": "watch", "actors": [{"id": "du", "hold": "phone"}]})
        frame({"place": "transit", "time": "night", "actors": [{"id": "du"}]})
        assert stage._hint("Nach zwei Sekunden liest es deinen Suchverlauf laut im Bus vor.") == "transit" and stage._hint("Der Bus fährt los.") != "transit"
        from .. import writer as wr_
        js_ = wr_.polish({"title": "T", "hashtags": ["#fy", "#geraete"], "tags": ["kuehlschrank"], "scenes": [{"text": "Warum du jeden Abend hineinschaußt."}, {"text": "Es war nämlich nur du."}]})
        assert "hineinschaust" in js_["scenes"][0]["text"], js_["scenes"][0]["text"]
        assert js_["scenes"][1]["text"] == "Es warst nämlich nur du." and js_["hashtags"] == ["#fyp", "#geräte"] and js_["tags"] == ["kühlschrank"], (js_["scenes"][1], js_["hashtags"], js_["tags"])
        sd2 = stage.direct([{"text": "Das ist der Anfang.", "place": "livingroom", "actors": [{"id": "du"}]},
                            {"text": "Plötzlich drehen sich alle Fahrgäste um und mustern dich mit großen Augen.", "place": "transit", "crowd": "worried", "props": [{"type": "lib_auge"}], "actors": [{"id": "du", "action": "cower"}]},
                            {"text": "Auf dem Weg zum Bäcker sagt das Navi im Auto, dass du auch zu Fuß gehen kannst.", "place": "street", "props": [{"type": "car"}], "actors": [{"id": "du", "action": "sit"}]},
                            {"text": "Ende.", "place": "livingroom", "actors": [{"id": "du"}]}], [(i_ * 4, i_ * 4 + 4) for i_ in range(4)], "Geräte sagen die Wahrheit", "whatif")
        assert "lib_auge" not in [stage._pkey(q_) for q_ in sd2[1].get("props") or []], "kein einzelnes Auge in der Bahn"
        assert all(a_.get("action") != "sit" for a_ in sd2[2].get("actors") or []), "niemand sitzt auf dem Gehweg vor dem Auto"
    check("Sprechende Geräte, Bus-Innenraum, Verneinung, fallende Kurve (Prüfung 19.11., Videos 156/157)", _devices)
    def _cute():                                                 # Prüfung 19.11.2026 (Plan „Tödlich niedlich“): Pfeilgiftfrosch, Schnabeltier, Kugelfisch als Wesen; Koch mit Mütze
        T = ["Drei Tiere, die niedlich aussehen.", "Nummer eins: Der Pfeilgiftfrosch ist knallgelb.", "Sein Hautgift reicht für zehn Menschen.",
             "Schon eine Berührung ist gefährlich.", "Nummer zwei: das Schnabeltier.", "Männchen tragen am Hinterbein einen Giftsporn.",
             "Das Gift tötet dich zwar nicht, verursacht aber extreme Schmerzen.", "Nummer drei: der Kugelfisch.", "Bei Gefahr bläst er sich zur Stachelkugel auf.",
             "Nur ausgebildete Köche dürfen den Kugelfisch zubereiten.", "Ich habe einen Frosch im Hals."]
        sc = [{"text": t_, "place": "livingroom", "time": "day", "props": [], "actors": [{"id": "du", "action": "walk", "pos": "offleft", "to": "center"}]} for t_ in T]
        sc[1].update(place="forest", actors=[], props=["pfeilgiftfrosch"], shot="insert")
        sc[4].update(place="river", actors=[{"id": "pete", "kind": "cat"}])
        sc[7].update(place="underwater", actors=[], props=["kugelfisch"], shot="event")
        sd = stage.direct(sc, [(i_ * 4, i_ * 4 + 4) for i_ in range(len(sc))], "Tiere, die niedlich aussehen, aber gefährlich sind", "tiere")
        kinds = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sd]
        acts = [[str(a_.get("action") or "") for a_ in s_.get("actors") or []] for s_ in sd]
        assert kinds[1] == ["frog"] and sd[1].get("shot") != "insert" and not sd[1].get("props"), ("Pfeilgiftfrosch als Wesen", kinds[1], sd[1].get("shot"))
        assert kinds[2] == ["frog"], ("„Sein Hautgift …“ bleibt beim Frosch", kinds[2])
        assert kinds[3] == ["", "frog"] and acts[3][0] == "cower", ("Berührung: Mensch weicht vor dem Frosch zurück", kinds[3], acts[3])
        assert kinds[4] == ["platypus"] and kinds[5] == ["platypus"] and acts[5] == ["spur"], ("Schnabeltier zeigt den Sporn", kinds[4], kinds[5], acts[5])
        assert "platypus" not in kinds[6], ("Satz über den Menschen: kein Schnabeltier", kinds[6])
        assert kinds[7] == ["puffer"] and acts[7] == ["idle"] and places.resolve(sd[7]["place"]) == "underwater", ("Kugelfisch unter Wasser", kinds[7], acts[7])
        assert kinds[8] == ["puffer"] and acts[8] == ["puff"], ("Kugelfisch bläst sich auf", kinds[8], acts[8])
        assert kinds[9] == [""] and (sd[9]["actors"][0].get("look") or {}).get("hat") == "chef" and places.resolve(sd[9]["place"]) == "kitchen", ("Koch mit Mütze in der Küche", sd[9]["actors"])
        assert "frog" not in kinds[10], "Frosch im Hals ist kein Frosch"
        sd3 = stage.direct([{"text": "Drei süße Tiere, die giftig sind.", "place": "river", "actors": [{"id": "du"}]},
                            {"text": "Nummer eins, der Pfeilgiftfrosch, ist knallgelb.", "place": "forest", "actors": [{"id": "du"}]},
                            {"text": "Er passt problemlos auf deine Handfläche.", "place": "forest", "shot": "close", "actors": [{"id": "du"}]},
                            {"text": "Das Gift eines einzigen Froschs würde für rund zehn Menschen reichen.", "place": "forest", "shot": "graphic", "graphic": {"type": "number", "value": "10", "label": "MENSCHEN"}},
                            {"text": "Es sitzt direkt in seiner Haut, und die grelle Farbe warnt alle Fressfeinde.", "place": "forest", "actors": [{"id": "du", "action": "talk"}]},
                            {"text": "Nummer zwei ist das Schnabeltier.", "place": "river", "actors": [{"id": "du"}]},
                            {"text": "Welches der drei hättest du gestreichelt?", "place": "river", "actors": [{"id": "du"}], "overlay": {"type": "choice", "a": "Frosch", "b": "Schnabeltier"}}],
                           [(i_ * 4, i_ * 4 + 4) for i_ in range(7)], "Drei niedliche Tiere, die du besser nie anfasst", "tiere")
        k3 = [[str(a_.get("kind") or "") for a_ in s_.get("actors") or []] for s_ in sd3]
        assert k3[0] == ["frog", "platypus"], ("erstes Bild zeigt die Tiere", k3[0])
        assert k3[2] == ["frog"] and sd3[2].get("shot") != "close", ("Handfläche: der Frosch bleibt im Bild", k3[2])
        assert k3[4] == ["frog"], ("nach der Zahl-Grafik bleibt „Es sitzt in seiner Haut“ beim Frosch", k3[4])
        assert not sd3[6].get("overlay"), "Auswahl mit zwei Antworten zur Frage nach den dreien entfällt"
        frame(sd3[0])
        sd4 = stage.direct([{"text": "Drei Tiere sind giftig.", "place": "park", "actors": [{"id": "du"}]},
                            {"text": "Und das Gift der Nummer drei schlägt jedes Zyankali.", "place": "underwater", "actors": [{"id": "fisch", "kind": "fish"}]},
                            {"text": "Nummer drei ist der Kugelfisch.", "place": "underwater", "actors": []},
                            {"text": "Ende.", "place": "park", "actors": [{"id": "du"}]}], [(i_ * 4, i_ * 4 + 4) for i_ in range(4)], "Drei niedliche Tiere", "tiere")
        assert [str(a_.get("kind") or "") for a_ in sd4[1].get("actors") or []] == ["puffer"], "Goldfisch der Text-KI wird im Kugelfisch-Video zum Kugelfisch"
        assert stage.poster_hero("Süß, aber giftig – das Schnabeltier aus Australien", sd) != "alien", "Australien ist kein Alien (Titelbild von Video 163 zeigte einen Außerirdischen)"
        assert stage.poster_hero("Aliens landen auf der Erde", []) == "alien"
        for k_, a_ in (("frog", ""), ("frog", "hop"), ("platypus", ""), ("platypus", "spur"), ("puffer", ""), ("puffer", "puff")):
            for f_ in (1, -1):
                assert extras.creature(k_, 1.3, facing=f_, action=a_)[0].getbbox(), (k_, a_)
        for i_ in (1, 3, 5, 8, 9):
            frame(sd[i_])
        frame({"place": "kitchen", "actors": [{"id": "k", "look": {"hat": "chef", "shirt": "weiß"}}]})
    check("Niedliche Gifttiere: Pfeilgiftfrosch, Schnabeltier, Kugelfisch; Koch mit Mütze (Prüfung 19.11., Plan 21 Uhr)", _cute)

    def _funeral():                                              # Prüfung 20.11.2026 (Plan „Unpassend lachen“): Kirche von innen, Trauerkleidung, Staubsauger
        T = [("Ich stand auf einer Beerdigung und musste plötzlich lachen.", "graveyard", [{"id": "du", "action": "jump"}], [], "sad"),
             ("Alles begann, als mein Staubsauger mit einem lauten Knall explodierte.", "livingroom", [{"id": "du", "action": "shocked"}], ["staubsauger", "smoke"], ""),
             ("In der Kirche war es so leise, dass man Stecknadeln hören konnte.", "church", [{"id": "du", "action": "freeze"}], ["car"], "walk"),
             ("Oma weinte leise und alle blickten betroffen auf den Boden.", "church", [{"id": "oma", "action": "sad"}], [], ""),
             ("Vor der Kirche atmete ich tief durch.", "church", [{"id": "du", "action": "pant"}], [], ""),
             ("In der Kirche dachte ich nur an den Staubsauger.", "church", [{"id": "du", "action": "think"}], ["staubsauger"], ""),
             ("Zwecklos: Ich pruste laut los und die ganze Trauergemeinde dreht sich um.", "chapel", [{"id": "du", "action": "shocked", "emotion": "sad"}], [], "worried"),
             ("Aber warum passiert so etwas immer im schlimmsten Augenblick?", "kirche", [], [], "worried")]
        sf = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "crowd": cr_} for t_, pl_, a_, pr_, cr_ in T],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(len(T))], "Warum wir in unpassenden Situationen lachen", "comedy")
        kn = lambda i_: [str(q.get("type") if isinstance(q, dict) else q) for q in sf[i_].get("props") or []]
        assert sf[0].get("_mourn") and sf[0].get("crowd") == "sad" and stage.crowd_ok(sf[0]), "Trauergäste am Grab"
        assert "vacuum_broken" in kn(1) and "smoke" not in kn(1), f"kaputter Staubsauger im Bild: {kn(1)}"
        assert sf[2]["place"] == "chapel" and sf[2].get("crowd") == "sad" and "car" not in kn(2), f"in der Kirche: Kirchenraum, Trauergäste, kein Auto: {sf[2]['place']} {sf[2].get('crowd')} {kn(2)}"
        assert sf[3]["place"] == "chapel" and sf[3].get("_mourn"), "Folgesatz bleibt im Kirchenraum"
        assert sf[4]["place"] == "church", "vor der Kirche bleibt draußen"
        assert sf[5]["place"] == "chapel" and not kn(5), f"an den Staubsauger denken stellt ihn nicht in die Kirche: {kn(5)}"
        assert kn(1).count("vacuum_broken") == 1, f"nur ein Staubsauger: {kn(1)}"
        assert sf[6]["actors"][0]["action"] == "laugh" and sf[6]["actors"][0]["emotion"] == "happy", f"losprusten ist Lachen: {sf[6]['actors']}"
        assert sf[7]["place"] == "chapel" and sf[7].get("actors"), "Frage ohne Figur: Hauptfigur im Kirchenraum, kein leeres Bild"
        gp = stage.direct([{"text": "Ich stand auf einer Beerdigung.", "place": "graveyard", "actors": [{"id": "du"}]},
                           {"text": "Aber warum passiert so etwas immer im schlimmsten Augenblick?", "place": "kirche", "shot": "graphic", "graphic": {"type": "pulse", "value": "1", "label": "MOMENT DER STILLE"}},
                           {"text": "Dein Puls steigt auf hundertachtzig.", "place": "lab", "shot": "graphic", "graphic": {"type": "pulse", "value": "180", "label": "PULS"}}],
                          [(0, 4), (4, 8), (8, 12)], "Warum wir in unpassenden Situationen lachen", "comedy")
        assert (gp[1].get("graphic") or {}).get("type") != "pulse" and (gp[2].get("graphic") or {}).get("type") == "pulse", "Herzschlag-Kurve nur zu einem Satz über Puls oder Herz"
        assert places.resolve("kapelle") == "chapel" and stage._prepare({"place": "chapel", "_mourn": True, "actors": [{"id": "oma"}]}, {"oma": {"shirt": "lila", "hat": "beanie"}})[3][0]["look"].hat == ""
        no = stage.direct([{"text": "In der Kirche heiraten zwei.", "place": "church", "actors": [{"id": "du"}]}], [(0, 4)], "Hochzeit", "fakten")
        assert no[0]["place"] == "church" and not no[0].get("_mourn"), "ohne Beerdigung greift die Regel nicht"
        co = [{"text": "Ich stand auf einer Beerdigung und musste lachen.", "place": "graveyard", "actors": [{"id": "du", "action": "talk"}]},
              {"text": "Zwei.", "place": "livingroom", "actors": [{"id": "du"}]},
              {"text": "Ich rannte los.", "place": "livingroom", "props": ["fire"], "weather": "storm", "actors": [{"id": "du", "action": "run"}]}] + [
              {"text": "Und weiter.", "place": "livingroom", "actors": [{"id": "du"}]} for _ in range(3)]
        stage._cold_open(co)
        assert co[0]["place"] == "graveyard" and not co[0].get("_cold_open"), "der erste Satz nennt seinen Ort: kein Vorgriff aufs Wohnzimmer (Video 167)"
        for sc_ in sf:
            frame(sc_, {"du": {"shirt": "schwarz"}, "oma": {"hat": "beanie"}})
        frame({"place": "chapel", "time": "night", "actors": [{"id": "du"}]})
        for k_ in ("vacuum", "vacuum_broken"):
            for t_ in (0.1, 0.6, 2.4):
                frame({"place": "livingroom", "props": [k_], "actors": [{"id": "du"}]}, None, t_)
    check("Beerdigung: Kirchenraum, Trauerkleidung, Staubsauger (Prüfung 20.11., Plan 18 Uhr)", _funeral)
    def _studios():                                              # Prüfung 20.11.2026 (Plan „Tattoo-Studio gegen Nagelstudio“): beide Orte, Werkzeug in der Hand
        T = [("Tobi sticht ein großes Tattoo und verlangt achtzig Euro pro Stunde.", "tattoo_shop", [{"id": "tobi", "action": "talk"}], ["car"], "walk"),
             ("Nina feilt den ganzen Tag Nägel im Nagelstudio.", "nail_salon", [{"id": "nina", "action": "talk"}], [], ""),
             ("Er schafft nur einen Kunden am Tag.", "plain", [{"id": "tobi", "action": "think"}], [], ""),
             ("Sie schafft locker acht Termine am Tag.", "plain", [{"id": "nina", "action": "happy"}], [], ""),
             ("Wer verdient am Ende mehr?", "plain", [{"id": "tobi", "action": "think"}, {"id": "nina", "action": "think"}], [], "")]
        sf = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_, "crowd": cr_} for t_, pl_, a_, pr_, cr_ in T],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(len(T))], "Tattoo-Studio gegen Nagelstudio: Wer verdient mehr?", "vergleich")
        kn = lambda i_: [str(q.get("type") if isinstance(q, dict) else q) for q in sf[i_].get("props") or []]
        hold = lambda i_: [extras.PROP_ALIASES.get(str(a.get("hold") or ""), str(a.get("hold") or "")) for a in sf[i_].get("actors") or [] if isinstance(a, dict)]
        assert places.resolve(sf[0]["place"]) == "tattoostudio" and "car" not in kn(0) and not sf[0].get("crowd"), f"Tattoo-Studio ohne Auto und Passanten: {sf[0]['place']} {kn(0)} {sf[0].get('crowd')}"
        assert "tattoomachine" in hold(0), f"Tätowierer hält die Maschine: {hold(0)}"
        assert places.resolve(sf[1]["place"]) == "nailstudio" and "nailfile" in hold(1), f"Nagelstudio, Feile in der Hand: {sf[1]['place']} {hold(1)}"
        assert places.resolve(sf[2]["place"]) == "tattoostudio", f"Folgesatz ohne Ort: Tobi bleibt in seinem Studio: {sf[2]['place']}"
        assert places.resolve(sf[3]["place"]) == "nailstudio", f"Folgesatz ohne Ort: Nina bleibt in ihrem Studio: {sf[3]['place']}"
        assert places.resolve(sf[4]["place"]) not in ("tattoostudio", "nailstudio"), "beide zusammen: neutraler Ort"
        for k_ in ("tattoo_shop", "Tattoo-Studio", "nail_salon", "Nagelstudio", "tätowierstudio"):
            assert places.resolve(k_) in ("tattoostudio", "nailstudio"), k_
        assert places.resolve("fitnessstudio") == "plain" and places.resolve("neutral_studio") == "plain"
        no = stage.direct([{"text": "Ich schneide mir die Nägel im Bad.", "place": "bathroom", "actors": [{"id": "du"}]}], [(0, 4)], "Morgenroutine", "fakten")
        assert places.resolve(no[0]["place"]) == "bathroom", "ein genannter Ort bleibt"
        up = stage.direct([{"text": "Beratung und Motive zeichnen bezahlt Tobi leider niemand.", "place": "tattoostudio", "actors": [{"id": "tobi", "action": "think", "hold": "money"}], "props": ["money"]},
                           {"text": "Einfache Gelnägel bei Nina kosten vierzig Euro.", "place": "nagelstudio", "actors": [{"id": "nina", "action": "point"}], "props": ["nailpolish"]}],
                          [(0, 4), (4, 8)], "Tattoo-Studio gegen Nagelstudio", "vergleich")
        assert not [q for q in up[0].get("props") or [] if "money" in str(q)] and not str(up[0]["actors"][0].get("hold") or ""), f"unbezahlt: kein Geld im Bild: {up[0].get('props')} {up[0]['actors'][0].get('hold')}"
        assert not [q for q in up[1].get("props") or [] if "nailpolish" in str(q)] and up[1]["actors"][0].get("hold"), f"Fläschchen in der Hand statt am Boden: {up[1].get('props')} {up[1]['actors'][0].get('hold')}"
        wp = stage.direct([{"text": "Tobi sticht ein Tattoo.", "place": "tattoostudio", "actors": [{"id": "tobi"}], "graphic": None},
                           {"text": "Nina feilt Nägel im Nagelstudio.", "place": "nailstudio", "actors": [{"id": "nina"}]},
                           {"text": "Pro Stunde nimmt Tobi also dreimal so viel ein.", "place": "nailstudio", "actors": [{"id": "nina", "action": "walk"}]},
                           {"text": "Tätowierer verdienen rund zweitausendachthundert Euro brutto.", "place": "tattoostudio", "actors": [{"id": "nina", "action": "walk"}]},
                           {"text": "Duell.", "place": "plain", "shot": "graphic", "graphic": {"type": "versus", "left": "TATTOO", "right": "NÄGEL"}},
                           {"text": "Ausgleich.", "place": "plain", "shot": "graphic", "graphic": {"type": "score", "left": "TATTOO", "right": "PUNKT NÄGEL", "value": "1:1"}}],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(6)], "Tattoo-Studio gegen Nagelstudio", "vergleich")
        who_ = lambda i_: [str(a.get("id")) for a in wp[i_].get("actors") or [] if isinstance(a, dict)]
        assert who_(2) == ["tobi"] and places.resolve(wp[2]["place"]) == "tattoostudio", f"Satz über Tobi: Tobi in seinem Studio: {who_(2)} {wp[2]['place']}"
        assert who_(3) == ["tobi"] and places.resolve(wp[3]["place"]) == "tattoostudio", f"Tätowierer-Satz: nicht Nina im Tattoo-Studio: {who_(3)} {wp[3]['place']}"
        sg_ = [sc_.get("graphic") for sc_ in wp if isinstance(sc_.get("graphic"), dict) and sc_["graphic"].get("type") == "score"]
        assert not sg_ or sg_[0].get("right") == "NÄGEL", f"Punktestand trägt die Namen des Duells: {sg_}"
        for sc_ in sf + up + wp:
            frame(sc_, {"tobi": {"shirt": "schwarz", "hat": "beanie"}, "nina": {"shirt": "pink", "hair": "ponytail", "gender": "w"}})
        for pl_ in ("tattoostudio", "nailstudio"):
            frame({"place": pl_, "time": "night", "actors": [{"id": "du"}]})
        for k_ in ("tattoomachine", "nailfile", "nailpolish"):
            assert extras.held_key(k_) == "prop:" + k_
            frame({"place": "plain", "props": [k_], "actors": [{"id": "du", "hold": k_}]}, None, 0.7)
    check("Tattoo-Studio und Nagelstudio: Orte, Werkzeug in der Hand (Prüfung 20.11., Plan 21 Uhr)", _studios)

    def _ausbau2811():                                           # Ausbau 28.11.2026 (Plan „Barbershop gegen Friseursalon“): beide Läden, Werkzeug, Akku, Magazin
        import json as json_
        import os as os_
        import re as re_
        from engine import main as _main
        from . import library
        T = [("Im Barbershop kostet der Haarschnitt plus Bartpflege meistens dreißig Euro.", "tattoostudio", [{"id": "leo", "action": "point"}], ["money"]),
             ("Leo schneidet am Tag zehn Kunden.", "tattoostudio", [{"id": "leo", "action": "point"}], ["car"]),
             ("Im Friseursalon nimmt Mia für Waschen und Schneiden fünfzig Euro.", "nailstudio", [{"id": "mia", "action": "talk"}], []),
             ("Sie schafft acht Kunden täglich.", "plain", [{"id": "mia", "action": "point"}], []),
             ("Leo rasiert und stutzt den Bart seines Kunden.", "plain", [{"id": "leo", "action": "talk"}], []),
             ("Mia föhnt und stylt in aller Ruhe.", "nailstudio", [{"id": "mia", "action": "talk"}], []),
             ("Wer verdient am Ende mehr?", "plain", [{"id": "leo", "action": "think"}, {"id": "mia", "action": "think"}], [])]
        sf = stage.direct([{"text": t_, "place": pl_, "actors": a_, "props": pr_} for t_, pl_, a_, pr_ in T],
                          [(i_ * 4, i_ * 4 + 4) for i_ in range(len(T))], "Barbershop gegen Friseursalon – wer verdient mehr?", "vergleich")
        pl = lambda i_: places.resolve(sf[i_]["place"])
        kn = lambda i_: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q), str(q.get("type") if isinstance(q, dict) else q)) for q in sf[i_].get("props") or []]
        hold = lambda i_: [extras.PROP_ALIASES.get(str(a.get("hold") or ""), str(a.get("hold") or "")) for a in sf[i_].get("actors") or [] if isinstance(a, dict)]
        assert pl(0) == "barbershop" and pl(1) == "barbershop", f"Barbershop statt Tattoo-Studio, Leo bleibt dort: {pl(0)} {pl(1)}"
        assert pl(2) == "hairsalon" and pl(3) == "hairsalon", f"Friseursalon statt Nagelstudio, Mia bleibt dort: {pl(2)} {pl(3)}"
        assert hold(0)[0] in ("scissors", "clippers", "razor") and hold(1)[0] in ("scissors", "clippers"), f"Werkzeug in der Hand: {hold(0)} {hold(1)}"
        assert "car" not in kn(1) and not set(kn(0) + kn(1)) & {"tattoomachine", "nailfile", "nailpolish"}, f"kein Auto, kein fremdes Werkzeug: {kn(0)} {kn(1)}"
        assert pl(4) == "barbershop" and hold(4) == ["razor"], f"Bart: Rasiermesser im Barbershop: {pl(4)} {hold(4)}"
        assert pl(5) == "hairsalon" and hold(5) == ["hairdryer"], f"Föhnen: Föhn im Friseursalon: {pl(5)} {hold(5)}"
        assert pl(6) not in stage.STUDIOS, f"beide zusammen: neutraler Ort: {pl(6)}"
        ns = stage.direct([{"text": "Nina feilt Nägel in ihrem Salon.", "place": "nail_salon", "actors": [{"id": "nina"}]}], [(0, 4)], "Nagelstudio: So viel bleibt übrig", "vergleich")
        assert places.resolve(ns[0]["place"]) == "nailstudio", f"Nagelstudio bleibt Nagelstudio: {ns[0]['place']}"
        assert not re_.search(dict((v, k) for k, v in stage.TEXT_PROPS)["scissors"], "die schere zwischen arm und reich"), "Redensart: keine Schere"
        missing = [w_ for w_ in ("friseursalon", "haarschnitt", "bartpflege", "barbershop", "friseur", "föhn", "akku", "magazin") if not _main.known_thing(w_)]
        assert not missing, f"Engine kennt: {missing}"
        for al_, pl_ in (("friseursalon", "hairsalon"), ("Friseur", "hairsalon"), ("barber shop", "barbershop"), ("herrenfriseur", "barbershop"), ("nail salon", "nailstudio")):
            assert places.resolve(al_) == pl_, f"{al_} → {places.resolve(al_)}"
        cast_ = {"leo": {"shirt": "schwarz", "hat": "cap", "gender": "m"}, "mia": {"shirt": "türkis", "hair": "bob", "gender": "w"}}
        for sc_ in sf:
            frame(sc_, cast_)
        for pl_ in ("barbershop", "hairsalon"):
            assert pl_ in stage.INDOOR and pl_ in stage.NO_FURNITURE
            frame({"place": pl_, "time": "night", "actors": [{"id": "du"}]})
        for k_ in ("scissors", "clippers", "razor", "hairdryer"):
            assert extras.held_key(k_) == "prop:" + k_
            for t_ in (0.1, 0.7, 2.4):
                frame({"place": "plain", "props": [k_], "actors": [{"id": "du", "hold": k_}]}, None, t_)
            frame({"place": "plain", "shot": "insert", "props": [k_], "actors": []}, None, 0.7)
        shp = json_.load(open(os_.path.join(os_.path.dirname(__file__), "..", "..", "docs", "data", "shapes.json"), encoding="utf-8"))
        for k_ in ("akku", "magazin"):
            assert not shp[k_].get("auto") and library.clean(shp[k_]) and len(shp[k_]["shapes"]) >= 8, k_
    check("Barbershop und Friseursalon: Orte, Schere, Haarschneider, Rasiermesser, Föhn; Akku, Magazin (Ausbau 28.11.)", _ausbau2811)

    def _ausbau2911():                                           # Ausbau 29.11.2026: Lenkrad, Armbanduhr, Lichtschalter, Stecker von Hand gezeichnet (Plan „Unbekannte Nummer … Smart-Home spinnt“: stecker)
        import re
        from .library import LIB
        from .. import main
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]  # noqa: E731
        for txt_, k_ in (("du ziehst die stecker von fernseher, lautsprechern und der heizung heraus", "lib_stecker"), ("den letzten stecker nicht rechtzeitig gezogen", "lib_stecker"),
                         ("der netzstecker hängt lose", "lib_stecker"), ("beide hände am lenkrad", "lib_lenkrad"), ("zwei lenkräder im fahrschulauto", "lib_lenkrad"),
                         ("eine teure armbanduhr", "lib_armbanduhr"), ("drei armbanduhren", "lib_armbanduhr"), ("du drückst den lichtschalter", "lib_schalter"),
                         ("ein schalter an der wand", "lib_schalter")):
            assert k_ in hit(txt_), f"{txt_}: {hit(txt_)}"
        for txt_ in ("es ist drei uhr nachts", "um welche uhrzeit", "die uhr tickt", "er will switchen", "im versteck", "der bankschalterraum", "lenkt ab"):
            assert not [k_ for k_ in hit(txt_) if k_ in ("lib_armbanduhr", "lib_schalter", "lib_stecker", "lib_lenkrad")], f"zu weiter Alias: {txt_}: {hit(txt_)}"
        for n_ in ("lenkrad", "armbanduhr", "schalter", "stecker"):
            assert not LIB[n_].get("auto") and main.known_thing(n_), f"{n_}: von Hand gezeichnet und bekannt"
            k_ = LIB[n_]["key"]
            assert extras.prop_fit(k_), f"{k_} fehlt in der Bibliothek"
            frame({"place": "street", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
        sd = stage.direct([{"text": "Du ziehst die Stecker von Fernseher, Lautsprechern und der Heizung heraus.", "place": "livingroom", "props": ["tv"], "actors": [{"id": "du", "action": "point"}]}],
                          [(0, 5)], "Unbekannte Nummer schickt Countdown und Smart-Home spinnt", "nachricht", "")
        ks = [stage._pkey(p_) for p_ in sd[0].get("props") or []] + [extras.held_key(str(a_.get("hold") or "")) for a_ in sd[0].get("actors") or []]
        assert "prop:lib_stecker" in ks, f"Stecker ziehen: die Figur hält den Stecker in der Hand: {ks}"
        assert not re.search(stage.UNPLUG_RE, "weil du den letzten stecker nicht rechtzeitig gezogen hast"), "„nicht gezogen“ ist kein Stecker-Ziehen"
        frame(sd[0])
    check("Ausbau 29.11.: Lenkrad, Armbanduhr, Lichtschalter, Stecker", _ausbau2911)

    def _ausbau2211():                                           # Ausbau 22.11.2026: Handy-Display, Kontrollraum, aufgeräumte Bibliothek
        import re
        from engine import main as _main
        sd = stage.direct([{"text": "Du willst panisch auflegen.", "place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "talk"}]},
                           {"text": "Das Display flackert kurz auf, während die Verbindung plötzlich von alleine abbricht.", "place": "bedroom", "time": "night", "shot": "insert", "props": ["phone"]}],
                          [(0, 4), (4, 8)], "Doppelgänger-Stimmen beim Telefonieren", "grusel", "")
        kn = [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q).lower(), str(q.get("type") if isinstance(q, dict) else q).lower()) for q in sd[1].get("props") or []]
        assert "display" in kn, f"Display im Satz: das Handy-Display steht im Bild: {kn}"
        assert _main.known_thing("display") and extras.prop_fit("display"), "display ist der Engine bekannt"
        for t_ in (0.3, 0.75, 1.3, 2.2):
            assert frame({"shot": "insert", "props": [{"type": "display"}], "mood": "scary"}, None, t_) is not None
        frame({"place": "bedroom", "time": "night", "actors": [{"id": "du", "action": "shocked"}], "props": [{"type": "display"}]})
        for w_ in ("kontrollraum", "Leitwarte", "mission control", "control_room"):
            assert places.resolve(w_) == "controlroom", w_
        assert stage._hint("Im Kontrollraum der Bodenstation warten alle auf das Signal.") == "controlroom"
        assert "controlroom" in stage.INDOOR and _main.known_thing("kontrollraum")
        for ng_ in (False, True):
            assert frame({"place": "controlroom", "time": "night" if ng_ else "day", "actors": [{"id": "du", "action": "point"}], "props": [{"type": "computer"}]}) is not None
        for w_ in ("lib_raumsonde", "lib_kontrollraum", "lib_tarantel", "lib_nachricht"):
            assert w_ not in extras.PROPS, f"vorläufige Zeichnung entfernt: {w_}"
        assert extras.PROP_ALIASES.get("raumsonde") == "probe" and extras.PROP_ALIASES.get("satellit") != "lib_raumsonde"
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]
        assert hit("echos in der leitung") == [], f"„Leitung“ beim Telefonieren ist kein Wasserrohr: {hit('echos in der leitung')}"
        assert hit("eine nachricht von dir") == [] and hit("ein briefumschlag liegt da") == ["lib_briefumschlag"]
        assert hit("das multimeter zeigt null") == ["lib_messgeraet"] and hit("eine zigarette") == ["lib_zigarette"] and hit("ein käfer krabbelt") == ["lib_insekt"]
        for k_ in ("lib_messgeraet", "lib_insekt", "lib_zigarette", "lib_briefumschlag"):
            frame({"place": "livingroom", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
    check("Ausbau 22.11.: Handy-Display, Kontrollraum, Bibliothek aufgeräumt", _ausbau2211)
    def _ausbau2311():                                           # Ausbau 23.11.2026: Kutsche, Funkmast, Steckdose, Mikrofon, Schädel, Fotoapparat, Erdloch; „Raum“
        import re
        from engine import main as _main
        from . import library  # noqa: F401
        assert _main.known_thing("raum") and _main.known_thing("Räume"), "„Raum“ ist kein Ding, das fehlen kann"
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]
        for txt_, k_ in (("eine kutsche rollt vorbei", "lib_kutsche"), ("zwei postkutschen", "lib_kutsche"), ("kein einziger funkmast", "lib_funkmast"),
                         ("die mobilfunkmasten", "lib_funkmast"), ("du suchst eine steckdose", "lib_steckdose"), ("sein mikrofon", "lib_mikrofon"),
                         ("ein totenkopf", "lib_schaedel"), ("mit dem fotoapparat", "lib_fotoapparat"), ("eine kamera", "lib_fotoapparat"),
                         ("ein erdloch", "lib_erdloch"), ("in der grube", "lib_erdloch")):
            assert hit(txt_) == [k_], f"{txt_}: {hit(txt_)}"
        for txt_ in ("ein loch im zaun", "der wagen bremst", "die überwachungskamera", "durch den schädelknochen", "dein mic ist an"):
            assert hit(txt_) == [], f"zu weiter Alias: {txt_}: {hit(txt_)}"
        for k_ in ("lib_kutsche", "lib_funkmast", "lib_steckdose", "lib_mikrofon", "lib_schaedel", "lib_fotoapparat", "lib_erdloch"):
            assert k_ in extras.PROPS and extras.prop_fit(k_), f"{k_} fehlt in der Bibliothek"
            frame({"place": "park", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
    check("Ausbau 23.11.: Kutsche, Funkmast, Steckdose, Mikrofon, Schädel, Fotoapparat, Erdloch", _ausbau2311)
    def _ausbau2511():                                           # Ausbau 25.11.2026: Karten-Markierungen, Mini-Karte, Rucksack, Socke, Stift, Geschenk, Pizza, Eiskristall
        import re
        from engine import main as _main
        for w_ in ("minimap", "markierung", "symbol", "rucksack", "socke", "stift", "zahl", "eiskristall", "pizza", "geschenk"):
            assert _main.known_thing(w_), f"{w_} ist der Engine bekannt"
        assert "markers" in extras.SKY and "minimap" in extras.SKY and extras.PROP_ALIASES.get("markierung") == "markers"
        sd = stage.direct([{"text": "Sechstausend Orte auf einer echten Karte sind purer Wahnsinn.", "place": "livingroom", "actors": [{"id": "du", "action": "shocked"}]},
                           {"text": "In den ersten Sekunden ploppen Tausende Symbole direkt in deinem Sichtfeld auf.", "place": "street", "props": ["minimap"], "actors": [{"id": "du", "action": "cower"}]},
                           {"text": "Unten links blinkt deine Minimap.", "place": "street", "props": ["markierung"], "actors": [{"id": "du", "action": "point"}]},
                           {"text": "Das Herz ist ein Symbol der Liebe.", "place": "livingroom", "actors": [{"id": "du", "action": "talk"}]}],
                          [(0, 4), (4, 8), (8, 12), (12, 16)], "Was wäre, wenn du die Karte eines Open-World-Spiels in der echten Welt erkunden müsstest?", "whatif", "")
        kn = lambda sc_: [extras.PROP_ALIASES.get(str(q.get("type") if isinstance(q, dict) else q).lower(), str(q.get("type") if isinstance(q, dict) else q).lower()) for q in sc_.get("props") or []]
        assert "markers" in kn(sd[1]) and "minimap" not in kn(sd[1]), f"Symbole im Sichtfeld: Markierungen, nicht beides übereinander: {kn(sd[1])}"
        assert "minimap" in kn(sd[2]) and "markers" not in kn(sd[2]), f"Minimap im Satz: die Mini-Karte: {kn(sd[2])}"
        assert "markers" not in kn(sd[3]), f"ein bloßes „Symbol“ stellt keine Karten-Markierungen ins Bild: {kn(sd[3])}"
        for k_ in ("markers", "minimap"):
            for t_ in (0.05, 0.4, 1.3, 2.6):
                assert frame({"shot": "insert", "props": [{"type": k_}]}, None, t_) is not None
            frame({"place": "street", "actors": [{"id": "du", "action": "shocked"}], "props": [{"type": k_}]})
            frame({"place": "street", "time": "night", "mood": "scary", "actors": [{"id": "du", "action": "shocked"}], "props": [{"type": k_}]})
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]
        for txt_, k_ in (("ohne echte rucksäcke", "lib_rucksack"), ("dein schulranzen", "lib_rucksack"), ("ein altes paar gebrauchte socken", "lib_socke"),
                         ("schnapp dir einen stift", "lib_stift"), ("zwei bleistifte", "lib_stift"), ("ein geschenk für dich", "lib_geschenk"),
                         ("viele geschenke", "lib_geschenk"), ("eine pizza", "lib_pizza"), ("winzige eiskristalle", "lib_eiskristall"), ("eine schneeflocke", "lib_eiskristall")):
            assert hit(txt_) == [k_], f"{txt_}: {hit(txt_)}"
        for txt_ in ("das ist geschenkt", "er stiftet unruhe", "die pakete kommen an", "ganz present sein"):
            assert hit(txt_) == [], f"zu weiter Alias: {txt_}: {hit(txt_)}"
        from .library import LIB
        for n_ in ("rucksack", "socke", "stift", "geschenk", "pizza", "eiskristall"):
            k_ = LIB[n_]["key"]
            assert extras.prop_fit(k_), f"{k_} fehlt in der Bibliothek"
            frame({"place": "park", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
        assert extras.held_key("lib_geschenk"), "das Päckchen lässt sich in der Hand halten (Überraschung im Paar-Video)"
    check("Ausbau 25.11.: Karten-Markierungen, Mini-Karte, Rucksack, Socke, Stift, Geschenk, Pizza, Eiskristall", _ausbau2511)

    def _ausbau2611():                                           # Ausbau 26.11.2026: Hantel, Kasse, Lieferwagen, Spätkauf, Tabellendokument, Hose, Fritteuse, Kunststoffbecken
        import re
        from .library import LIB
        from .. import main
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]  # noqa: E731
        for txt_, k_ in (("du stemmst eine hantel", "lib_hantel"), ("zwei kurzhanteln", "lib_hantel"), ("an der kasse zahlst du", "lib_kasse"),
                         ("der lieferwagen kommt", "lib_lieferwagen"), ("zwei transporter", "lib_lieferwagen"), ("im späti um die ecke", "lib_spaetkauf"),
                         ("der kiosk nebenan", "lib_spaetkauf"), ("eine tabelle voller zahlen", "lib_tabellendokument"), ("eine alte jeans", "lib_hose"),
                         ("ab in die fritteuse", "lib_friteuse"), ("ein plastikbecken", "lib_kunststoffbecken")):
            assert hit(txt_) == [k_], f"{txt_}: {hit(txt_)}"
        for txt_ in ("die krankenkasse zahlt", "das becken", "im schwimmbecken", "das dokument", "eine excel-datei", "handy in der hosentasche", "mach fünf liegestütze"):
            assert hit(txt_) == [], f"zu weiter Alias: {txt_}: {hit(txt_)}"
        for n_ in ("hantel", "kasse", "lieferwagen", "spätkauf", "tabellendokument", "hose", "friteuse", "kunststoffbecken"):
            assert not LIB[n_].get("auto") and main.known_thing(n_), f"{n_}: von Hand gezeichnet und bekannt"
            k_ = LIB[n_]["key"]
            assert extras.prop_fit(k_), f"{k_} fehlt in der Bibliothek"
            frame({"place": "street", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
        assert extras.held_key("hantel") == "prop:lib_hantel", "die Hantel lässt sich in der Hand halten"
        sd = stage.direct([{"text": "Du bist nicht faul.", "place": "zimmer", "actors": [{"id": "du", "action": "idle"}]},
                           {"text": "Motivation kommt nämlich fast nie vor der Arbeit. Sie entsteht erst währenddessen.", "place": "zimmer", "props": ["hantel"],
                            "actors": [{"id": "du", "action": "jump", "emotion": "happy", "hold": "hantel"}]},
                           {"text": "Bei der Arbeit sitzt du am Schreibtisch.", "place": "zimmer", "actors": [{"id": "du", "action": "idle"}]}],
                          [(0, 4), (4, 8), (8, 12)], "Motivation: Fang einfach an, bevor du bereit bist", "motivation", "")
        assert places.resolve(stage.backdrop(sd[1])) != "office", "„vor der Arbeit“ ist eine Zeitangabe – die Hantel-Szene spielt nicht im Büro"
        assert places.resolve(stage.backdrop(sd[2])) == "office", f"„bei der Arbeit“ bleibt das Büro: {sd[2].get('place')}"
        assert sd[1]["actors"] and sd[1]["actors"][0].get("hold") == "hantel", f"die Figur stemmt die Hantel: {sd[1].get('actors')}"
        frame(sd[1])
    check("Ausbau 26.11.: Hantel, Kasse, Lieferwagen, Spätkauf, Tabellendokument, Hose, Fritteuse, Kunststoffbecken", _ausbau2611)

    def _ausbau2711():                                           # Ausbau 27.11.2026: Haferbrei, Sirene, Zahnprothese, Dach, Polyp, Steuererklärung; Ohr entfernt
        import re
        from .library import LIB
        from .. import main
        tp = stage._lib_props()
        hit = lambda txt: [k_ for pat_, k_ in tp if re.search(pat_, txt)]  # noqa: E731
        for txt_, k_ in (("frischen haferbrei", "lib_haferbrei"), ("eine schüssel porridge", "lib_haferbrei"), ("der wecker spielte sirenen ab", "lib_wecker lib_sirene"),
                         ("eine sirene heult", "lib_sirene"), ("opas zahnprothese", "lib_zahnprothese"), ("seine dritten zähne", "lib_zahnprothese"),
                         ("auf dächern wächst moos", "lib_dach"), ("ein winziger polyp", "lib_polyp"), ("zwei korallenpolypen", "lib_polyp"),
                         ("die steuererklärung ist fällig", "lib_steuererklaerung"), ("ein steuerformular", "lib_steuererklaerung")):
            assert sorted(hit(txt_)) == sorted(k_.split()), f"{txt_}: {hit(txt_)}"
        for txt_ in ("ich dachte nach", "auf dem dachboden", "das gebiss des hais", "über alle ohren verliebt", "die steuer steigt", "ein brei aus zellen"):
            assert hit(txt_) == [], f"zu weiter Alias: {txt_}: {hit(txt_)}"
        for n_ in ("haferbrei", "sirene", "zahnprothese", "dach", "polyp", "steuererklärung"):
            assert not LIB[n_].get("auto") and main.known_thing(n_), f"{n_}: von Hand gezeichnet und bekannt"
            k_ = LIB[n_]["key"]
            assert extras.prop_fit(k_), f"{k_} fehlt in der Bibliothek"
            frame({"place": "street", "actors": [{"id": "du"}], "props": [{"type": k_}]})
            frame({"shot": "insert", "props": [{"type": k_}]})
        assert "ohr" not in LIB, "die vorläufige Zeichnung „ohr“ ist entfernt (Körperteil allein im Bild)"
        for w_ in ("ohr", "nase", "knie", "handfläche", "nerv", "miete", "algorithmus", "statistik", "knall", "countdown", "primzahl"):
            assert main.known_thing(w_), f"„{w_}“ ist kein Gegenstand – dafür wird nichts gelernt"
        sd = stage.direct([{"text": "Ich drückte auf Snooze.", "place": "bedroom", "props": ["wecker"], "actors": [{"id": "du", "action": "shake"}]},
                           {"text": "Der Wecker spielte Sirenen ab und drohte lautstark mit Ruhestörung.", "place": "bedroom", "props": ["wecker"],
                            "actors": [{"id": "du", "action": "cower", "emotion": "scared"}]},
                           {"text": "Mittlerweile koche ich ihm morgens sogar frischen Haferbrei.", "place": "kitchen", "props": ["suppe"],
                            "actors": [{"id": "du", "action": "talk"}]}],
                          [(0, 4), (4, 8), (8, 12)], "Mein Wecker terrorisiert mich jeden Tag", "comedy", "")
        k1 = [stage._pkey(p_) for p_ in sd[1].get("props") or []]
        assert "lib_sirene" in k1 and ("lib_wecker" in k1 or any(a_.get("kind") == "wecker" for a_ in sd[1].get("actors") or [])), f"die Sirene steht neben dem Wecker im Schlafzimmer: {k1}"
        k2 = [stage._pkey(p_) for p_ in sd[2].get("props") or []] + [extras.held_key(str(a_.get("hold") or "")) for a_ in sd[2].get("actors") or []]
        assert any("haferbrei" in str(x_) for x_ in k2) and "lib_suppe" not in k2, f"Haferbrei statt der Suppenschüssel des Drehbuchs: {k2}"
        frame(sd[1])
        frame(sd[2])
    check("Ausbau 27.11.: Haferbrei, Sirene, Zahnprothese, Dach, Polyp, Steuererklärung", _ausbau2711)

    def _pruef2711():                                            # Prüfung 27.11.2026 (Video 225 „Mein Wecker terrorisiert mich jeden Tag“)
        from .. import writer
        T = [("Mein neuer Wecker hat mich heute komplett terrorisiert.", "bedroom", ["wecker"], "shocked"),
             ("Er lobte mein Lächeln und spielte meine Lieblingsmusik.", "bedroom", ["wecker"], "dance"),
             ("Doch ab Tag zwei änderte sich der Ton komplett.", "bedroom", ["wecker"], "cower"),
             ("Ich drückte auf Snooze und das Drama nahm seinen Lauf.", "bedroom", ["wecker"], "shake"),
             ("Die Nachbarn klopften schon genervt an meine Tür.", "hallway", ["door"], "shocked"),
             ("Am dritten Tag verriegelte er per Smarthome-App meine Tür.", "hallway", ["vorhängeschloss", "door"], "shake"),
             ("Der Wecker antwortete nur mit einem eiskalten Roboterlachen.", "livingroom", ["wecker"], "cower"),
             ("Mittlerweile koche ich ihm morgens sogar frischen Haferbrei.", "kitchen", ["lib_haferbrei"], "talk"),
             ("Gestern hat er sogar mein WLAN gehackt und meine Mutter blockiert.", "livingroom", ["router"], "shocked"),
             ("Er sagte mir mit sanfter Stimme, dass mein neues Leben beginnt.", "bedroom", ["wecker"], "shiver")]
        scs = [{"text": t_, "place": pl_, "time": "day", "props": [{"type": x_} for x_ in pr_], "shot": "insert" if i_ == 6 else "close" if i_ == 9 else "",
                "actors": [{"id": "du", "action": ac_, "emotion": "scared", "pos": "center"}]} for i_, (t_, pl_, pr_, ac_) in enumerate(T)]
        scs[8]["actors"].append({"id": "mama", "look": {"hair": "long", "gender": "w"}, "action": "talk", "emotion": "happy", "pos": 780})
        sd = stage.direct(scs, [(i_ * 3.5, i_ * 3.5 + 3.5) for i_ in range(len(scs))], "Ich habe mir einen intelligenten Wecker gekauft, der mich erst motiviert und dann komplett terrorisiert", "comedy", "")
        wk = lambda i_: next((a_ for a_ in sd[i_].get("actors") or [] if a_.get("kind") == "wecker"), None)  # noqa: E731
        keys = [[stage._pkey(p_) for p_ in s_.get("props") or []] for s_ in sd]
        for i_ in (0, 1, 3, 5, 6, 7, 8, 9):
            assert wk(i_) and "lib_wecker" not in keys[i_] and sd[i_].get("shot") not in ("insert", "close"), f"Satz {i_ + 1}: der Wecker steht als Figur im Bild ({sd[i_].get('actors')}, {keys[i_]}, {sd[i_].get('shot')})"
        assert wk(0)["emotion"] == "angry" and wk(1)["emotion"] == "happy" and wk(6)["action"] == "laugh" and wk(9)["action"] == "soft", "Zustand des Weckers folgt dem Satz"
        assert not wk(2) and not wk(4), "ohne Bezug auf den Wecker steht keine Wecker-Figur im Bild"
        me3 = next(a_ for a_ in sd[3]["actors"] if not a_.get("kind"))
        assert me3["action"] == "point" and abs(float(me3["pos"]) - float(wk(3)["pos"])) <= 300, f"Snooze: die Figur drückt auf den Wecker ({me3})"
        assert len(sd[4]["actors"]) == 2 and all(str(a_.get("id")).startswith("_nachbar") for a_ in sd[4]["actors"]) and "door" in keys[4], f"Nachbarn stehen vor der Tür: {sd[4]['actors']}"
        assert "door_locked" in keys[5] and "lib_vorhaengeschloss" not in keys[5] and "door" not in keys[5], f"verriegelte Tür statt losem Schloss: {keys[5]}"
        assert len(sd[6]["actors"]) == 1, "Roboterlachen: der Wecker allein und groß"
        assert not any(str(a_.get("id")) == "mama" for a_ in sd[8]["actors"]), "die blockierte Mutter steht nicht fröhlich im Zimmer"
        assert any("haferbrei" in str(a_.get("hold") or "") for a_ in sd[7]["actors"]), f"Haferbrei in der Hand: {sd[7]['actors']}"
        for s_ in sd:
            frame(s_)
        for act_, mood_ in (("idle", "happy"), ("ring", "angry"), ("laugh", "happy"), ("soft", ""), ("idle", "")):
            for t_ in (0.2, 1.1):
                assert extras.creature("wecker", t_, 1, 0.5, mood_, 1.0, act_)[0].getbbox(), "Wecker-Figur leer"
        frame({"place": "hallway", "actors": [{"id": "du"}], "props": [{"type": "door_locked"}]})
        sd2 = stage.direct([{"text": "Morgens verkündet der Wecker laut, dass du neunmal auf Schlummern gedrückt hast.", "place": "bedroom", "props": ["wecker"], "actors": [{"id": "du", "action": "talk"}]},
                            {"text": "Dein Kühlschrank meldet, was du nachts gegessen hast.", "place": "kitchen", "props": [], "actors": [{"id": "du", "action": "talk"}]},
                            {"text": "Die Nachbarn feiern laut.", "place": "hallway", "props": [], "actors": [{"id": "du", "action": "talk"}]}],
                           [(0, 4), (4, 8), (8, 12)], "Deine Geräte packen aus", "comedy", "")
        assert not any(a_.get("kind") == "wecker" for s_ in sd2 for a_ in s_.get("actors") or []), "ein einzelner Wecker-Satz macht noch kein Wecker-Video"
        assert not any(str(a_.get("id")).startswith("_nachbar") for a_ in sd2[2].get("actors") or []), "feiernde Nachbarn klopfen nicht"
        js = {"title": "Mein Wecker terrorisiert mich jeden Tag", "description": "Mein Wecker terrorisiert mich jeden Tag\nZeile zwei.\nFrage?",
              "scenes": [{"text": t_} for t_ in ("Mein Wecker war am Anfang nett.", "Dann wurde er laut.", "Die Nachbarn kamen vorbei.", "Der Hund bellte dazu.", "Meine Tür blieb zu.", "Im Flur brannte Licht.", "Der Kaffee wurde kalt.", "Draußen regnete es stark.", "Am Abend gab ich auf.")] + [{"text": "Ich habe mir einen intelligenten Wecker gekauft, der mich erst motiviert."}]}
        js = writer.polish(js, "Ich habe mir einen intelligenten Wecker gekauft, der mich erst motiviert und dann komplett terrorisiert")
        assert len(js["scenes"]) == 9 and js["description"].startswith("Zeile zwei"), "abgeschriebenes Thema als Schlusssatz / Titel als erste Beschreibungszeile entfallen"
        js = writer.polish({"title": "A", "description": "B\nC\nD", "scenes": [{"text": t_} for t_ in ("Mein Wecker war am Anfang nett.", "Dann wurde er laut.", "Die Nachbarn kamen vorbei.", "Der Hund bellte dazu.", "Meine Tür blieb zu.", "Im Flur brannte Licht.", "Der Kaffee wurde kalt.", "Draußen regnete es stark.", "Am Abend gab ich auf.")] + [{"text": "Und am Ende lachte der Wecker ganz allein weiter."}]}, "Ich habe mir einen Wecker gekauft")
        assert len(js["scenes"]) == 10 and js["description"] == "B\nC\nD", "ein echter Schlusssatz bleibt"
    check("Prüfung 27.11. (Video 225): Wecker als Figur, Nachbarn an der Tür, verriegelte Tür, blockierte Mutter, Schlusssatz", _pruef2711)

    def _pruef2711b():                                           # Prüfung 27.11.2026 (Video 227 „Exoskelett im Alltag“): die Figur TRÄGT das Exoskelett
        T = [("Was wäre, wenn du ein Exoskelett im Alltag tragen würdest?", "street", ["car"], "run", ""),
             ("Du hebst neunzig Kilo, und sie fühlen sich an wie viereinhalb.", "street", ["lib_exoskelett"], "jump", ""),
             ("Die Motoren an deinen Gelenken nehmen dir die Last ab.", "street", ["lib_muskel", "engine"], "idle", "insert"),
             ("Rennen kannst du damit nicht, der Anzug schafft nur Schritttempo.", "street", ["car"], "run", ""),
             ("Nach rund zwei Stunden ist der Akku leer.", "livingroom", [], "walk", ""),
             ("Ohne Strom drückt dich der Anzug zu Boden.", "street", ["scale"], "cower", ""),
             ("In Fabriken stützen leichte Exoskelette die Arme bei Arbeit über dem Kopf.", "factory", ["car"], "talk", "event"),
             ("In Reha-Kliniken helfen sie gelähmten Menschen, wieder Schritte zu gehen.", "street", [], "walk", "")]
        scs = [{"text": t_, "place": pl_, "time": "day", "props": [{"type": x_} for x_ in pr_], "shot": sh_,
                "actors": [{"id": "du", "action": a_, "emotion": "", "pos": "center", "speaks": False}]} for t_, pl_, pr_, a_, sh_ in T]
        topic_x = "Was wäre, wenn du mit einem Exoskelett im Alltag Superkräfte hättest? – Vorgaben: kein Roboter"
        sb = stage.direct(scs, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(scs))], topic_x)
        me = [next(a for a in sc["actors"] if a.get("id") == "du") for sc in sb]
        assert [a.get("_outfit") for a in me] == ["exo", "exo", "exo", "exo", "exo_off", "exo_off", "exo", "exo"], [a.get("_outfit") for a in me]
        assert places.resolve(sb[6].get("place")) == "garage" and places.resolve(sb[7].get("place")) == "hospital", (sb[6].get("place"), sb[7].get("place"))
        assert me[1].get("_lift") == "barbell" and not any(a.get("_lift") for a in me[2:]), "Langhantel nur beim Heben"
        assert me[3]["action"] == "walk" and me[4]["action"] == "sad" and me[5]["action"] == "sad", [a["action"] for a in me]
        assert sb[2].get("shot") != "insert" and not any(stage._pkey(q) in stage.EXO_JUNK for sc in sb for q in (sc.get("props") or [])), "kein loser Roboter/Motor/Waage"
        assert not sb[1].get("props") and not any(str(sc.get("shot") or "") == "event" for sc in sb), "keine zweite Hantel, keine Totale mit winziger Figur"
        st_ = stage.direct([{"text": "Fazit: keine Superkräfte, aber ein geschonter Rücken.", "place": "lab", "overlay": {"type": "stamp", "text": "GESCHONTER RÜCKEN", "color": "green"},
                             "actors": [{"id": "du", "action": "talk"}]}], [(0.0, 4.0)], topic_x)
        assert (st_[0].get("overlay") or {}).get("type") != "stamp", st_[0].get("overlay")
        cast_x = {"du": {"shirt": "rot", "hair": "curly", "gender": "m", "skin": "mittel"}}
        acts_x = stage._prepare(sb[1], cast_x)[3]
        assert acts_x[0]["look"].outfit == "exo" and acts_x[0]["lift"], acts_x[0]
        assert stage._prepare(sb[4], cast_x)[3][0]["look"].outfit == "exo_off"
        plain = frame(dict(sb[1], actors=[dict(me[1], _outfit="", _lift="")]), cast_x)
        for sc in sb:
            assert frame(sc, cast_x).size == (1080, 1920)
        assert __import__("PIL.ImageChops", fromlist=["x"]).difference(frame(sb[1], cast_x).convert("RGB"), plain.convert("RGB")).getbbox(), "Exoskelett und Hantel sind zu sehen"
        for fit_ in ("exo", "exo_off"):
            for f_ in (1, -1):
                for ly_ in (False, True):
                    assert rig.draw(rig.Look.from_spec(dict(cast_x["du"], outfit=fit_), "du", 0), rig.Pose(lying=ly_), f_, 1.0)[0].getbbox()
        assert not stage.exo_story([{"text": "Ein Roboter kommt."}], "Was wäre, wenn Roboter kochen?")
        from .. import main as main_
        assert main_.known_thing("exoskelett"), "für das Exoskelett wird nichts gelernt"
    check("Prüfung 27.11. (Video 227): Exoskelett wird getragen, Akku leer, Langhantel, kein loser Roboter", _pruef2711b)

    def _pruef2711c():                                           # Prüfung 27.11.2026 (Video 231 „Tetris-Effekt“): die Bausteine fallen wirklich durchs Bild
        cast_t = {"du": {"shirt": "lila"}, "gehirn": {"kind": "brain"}}
        mk = lambda: [{"text": "Überall fallen plötzlich Blöcke, wenn du stundenlang Tetris zockst.", "place": "zimmer", "time": "night", "props": ["computer"], "actors": [{"id": "du", "action": "shocked"}]},
                      {"text": "Du liegst im Bett und vor deinem inneren Auge fallen weiter Steine.", "place": "zimmer", "time": "night", "actors": [{"id": "du", "action": "sleep"}]},
                      {"text": "Forscher ließen Unfallopfer in der Notaufnahme Tetris spielen.", "place": "hospital", "actors": [{"id": "du", "action": "talk"}]},
                      {"text": "Schon neunzehnhundertvierundneunzig bekam das Ganze seinen Namen.", "place": "office", "shot": "graphic", "graphic": {"type": "number", "value": "1994", "label": "NAME"}}]
        sd = stage.direct(mk(), [(0, 4), (4, 8), (8, 12), (12, 16)], topic="Der Tetris-Effekt – warum dein Gehirn weiterspielt")
        assert sd[0].get("_blocks") and sd[1].get("_blocks"), "fallende Blöcke/Steine im Satz: Bausteine im Bild"
        assert not sd[2].get("_blocks") and not sd[3].get("_blocks"), "kein Baustein-Regen ohne Bausteine im Satz bzw. über einer Zahlen-Tafel"
        a_ = frame(dict(sd[0], _blocks=False), cast_t, 1.6).convert("RGB")
        b_ = frame(sd[0], cast_t, 1.6).convert("RGB")
        from PIL import ImageChops
        box = ImageChops.difference(a_, b_).getbbox()
        assert box and (box[2] - box[0]) > 500, f"die Bausteine sind über die Bildbreite zu sehen: {box}"
        so = stage.direct([{"text": "Am Hang fallen plötzlich Steine auf die Straße.", "place": "mountain", "actors": [{"id": "du", "action": "shocked"}]},
                           {"text": "Die Blöcke aus Eis sind riesig.", "place": "mountain", "actors": [{"id": "du", "action": "talk"}]}], [(0, 4), (4, 8)], topic="Steinschlag in den Alpen")
        assert not any(x.get("_blocks") for x in so), "Steinschlag ist kein Tetris-Effekt"
        sf = stage.direct([{"text": "Auf der Straße schweben plötzlich Symbole in der Luft über Türen und Autos.", "place": "street", "actors": [{"id": "du", "action": "point"}]},
                           {"text": "Forscher ließen Unfallopfer in der Notaufnahme Tetris spielen.", "place": "hospital", "shot": "insert", "props": ["bed"], "actors": [{"id": "du", "action": "sit"}]}],
                          [(0, 4), (4, 8)], topic="Der Tetris-Effekt – warum dein Gehirn weiterspielt")
        assert not sf[0].get("float") and not any(a.get("action") == "float" for a in sf[0]["actors"]), f"schwebende Symbole heben weder Figur noch Autos an: {sf[0].get('float')}"
        assert sf[1].get("shot") != "insert" and sf[1]["actors"][0].get("hold") == "phone", "Tetris spielen in der Notaufnahme: die Figur spielt auf dem Handy"
        sg = stage.direct([{"text": "Der früheste Beleg ist ein Artikel im Magazin Wired vom Mai 1994.", "place": "office", "shot": "graphic", "graphic": {"type": "news", "kicker": "WIRED-MAGAZIN", "text": "MAI 1994"}},
                           {"text": "Im Jahr 2000 berichteten Schlafforscher im Fachblatt Science darüber.", "place": "lab", "shot": "graphic", "graphic": {"type": "badge", "kicker": "2000", "text": "SCHLAFFORSCHUNG"}, "actors": [{"id": "du", "action": "walk"}]},
                           {"text": "Wer tagsüber Tetris gespielt hatte, sah beim Einschlafen wieder fallende Steine.", "place": "bedroom", "time": "day", "props": ["tetrisblock"], "actors": [{"id": "du", "action": "sleep", "emote": "music"}]},
                           {"text": "Dein Gehirn übt Gelerntes beim Einschlafen weiter.", "place": "bedroom", "time": "night", "overlay": {"type": "note", "title": "GEHIRN", "text": "Übt im Schlaf"}, "actors": [{"id": "gehirn", "action": "run"}]}],
                          [(0, 4), (4, 8), (8, 12), (12, 16)], topic="Der Tetris-Effekt – warum dein Gehirn weiterspielt")
        assert sg[2].get("time") == "night" and sg[2].get("_blocks") and not sg[2]["actors"][0].get("hold") and not any("tetris" in str(q.get("type")) for q in sg[2].get("props") or []), "Einschlafen: Nacht, kein Handy, kein gelernter Tetris-Klotz"
        assert sg[3]["actors"][0].get("small"), "Gehirn unter dem Notizzettel: klein"
        from engine import main as _m
        assert _m.known_thing("tetrisblock") and "lib_tetrisblock" not in extras.PROPS, "für Tetris-Steine wird nichts gelernt"
    check("Prüfung 27.11. (Video 231): Tetris-Effekt – Bausteine fallen durchs Bild", _pruef2711c)

    def _pruef2511():                                            # Prüfung 25.11.2026 (Video 206, Open-World-Karte)
        import tempfile
        from pathlib import Path
        from .. import render
        mk = lambda: [  # noqa: E731
            {"text": "Du stehst mitten auf der Straße.", "place": "stadt", "actors": [{"id": "du", "action": "idle", "pos": "center"}]},
            {"text": "Und der letzte Punkt wird dein Gehirn komplett zerstören.", "place": "stadt", "actors": [{"id": "du", "action": "look_around", "pos": "center"}]},
            {"text": "Du denkst, du kannst endlos Gegenstände tragen.", "place": "zimmer", "actors": [], "props": [], "shot": "graphic",
             "graphic": {"type": "number", "kicker": "INVENTAR", "value": "300 KG", "label": "GEWICHT"}},
            {"text": "Nach drei Tagen ist die Stadt leer.", "place": "stadt", "actors": [{"id": "du", "action": "idle", "pos": "center"}], "status": "TAG 3: CHAOS"}]
        sc = mk()
        stage.direct(sc, [(k * 3.0, k * 3.0 + 3.0) for k in range(len(sc))], "Was wäre, wenn die Welt ein Spiel wäre", "whatif")
        assert not any(isinstance(a_, dict) and a_.get("kind") == "brain" for a_ in sc[1].get("actors") or []), "Redewendung „Gehirn zerstören“ stellt kein Gehirn auf die Straße"
        assert sc[2].get("shot") != "graphic" and places.resolve(stage.backdrop(sc[2])) == places.resolve(stage.backdrop(sc[1])), \
            f"entfallene Grafik spielt am Ort der Szene davor, nicht im Platzhalter-Zimmer: {sc[2].get('place')}"
        assert [a_.get("id") for a_ in sc[2].get("actors") or []] == ["du"] and sc[2]["actors"][0].get("action") != "walk", sc[2].get("actors")
        frame(sc[2], {"du": {"shirt": "lila"}})
        sc2 = [{"text": "Dein Gehirn prüft jede Bewegung.", "place": "zimmer", "actors": [{"id": "du", "action": "idle", "pos": "center"}]}]
        stage.direct(sc2, [(0.0, 3.0)], "Was dein Gehirn im Schlaf tut", "fakten")
        assert any(isinstance(a_, dict) and a_.get("kind") == "brain" for a_ in sc2[0].get("actors") or []), "ein echter Gehirn-Satz zeigt das Gehirn weiterhin"
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "h.ass"
            sc3, tm = mk(), [(k * 3.0, k * 3.0 + 3.0) for k in range(4)]
            render.build_ass([("Du", 0.2, 0.8)], sc3, tm, f, hud="OPEN WORLD · TAG 1")
            assert "TAG 1" not in f.read_text(encoding="utf-8") and ",Hud," not in f.read_text(encoding="utf-8"), "stehender Zähler „TAG 1“ entfällt, wenn die Geschichte in der Zeit springt"
            sc4 = [{"text": "Du wachst auf."}, {"text": "Es ist still."}]
            render.build_ass([("Du", 0.2, 0.8)], sc4, tm[:2], f, hud="WALDHÜTTE · TAG 1")
            assert "TAG 1" in f.read_text(encoding="utf-8"), "ohne Zeitsprung bleibt die Angabe"
            sc5 = [{"text": "Du wachst auf."}, {"text": "Nach zwei Wochen bist du allein."}]
            render.build_ass([("Du", 0.2, 0.8)], sc5, tm[:2], f, hud="STATION 7 · TAG 1")
            t5 = f.read_text(encoding="utf-8")
            assert "TAG 1" not in t5 and "STATION 7" in t5, "der Ort der Zeile bleibt, nur der stehende Zähler entfällt"
    check("Prüfung 25.11.: Redewendung Gehirn, entfallene Grafik am Ort der Geschichte, stehender Tages-Zähler", _pruef2511)

    def _pruef2511b():                                           # Prüfung 25.11.2026 (Video 207): leerer Wald statt Landkarte, Einkaufstüte statt Rucksack
        sc = [{"text": "Du läufst los.", "place": "park", "actors": [{"id": "du", "action": "walk", "pos": "center"}]},
              {"text": "Ohne Mini-Karte im Blickfeld musst du auf Papier schauen.", "place": "wald", "props": ["map"], "actors": [], "shot": "event"},
              {"text": "Dein Rucksack darf höchstens zwanzig Prozent deines Körpergewichts wiegen.", "place": "park", "props": ["rucksack"],
               "actors": [{"id": "du", "action": "cower", "hold": "bag", "pos": "center"}]},
              {"text": "Ein Auto steht am Straßenrand.", "place": "stadt", "props": ["car"], "actors": [], "shot": "event"}]
        stage.direct(sc, [(k * 3.0, k * 3.0 + 3.0) for k in range(len(sc))], "Was wäre, wenn du eine Spielkarte zu Fuß erkunden müsstest", "whatif")
        a1 = [a_ for a_ in sc[1].get("actors") or [] if isinstance(a_, dict)]
        assert a1 and a1[0].get("id") == "du" and a1[0].get("hold") == "map", f"Landkarte ohne Figur: die Hauptfigur hält sie – kein leerer Wald: {a1}"
        a2 = [a_ for a_ in sc[2].get("actors") or [] if isinstance(a_, dict)]
        if extras.held_key("lib_rucksack"):
            assert a2 and a2[0].get("hold") == "lib_rucksack", f"Rucksack-Satz: die Figur hält den Rucksack, keine Einkaufstüte: {a2}"
        assert not [a_ for a_ in sc[3].get("actors") or [] if isinstance(a_, dict) and a_.get("hold")], "ein Auto nimmt niemand in die Hand"
        for sc_ in sc[1:3]:
            frame(sc_, {"du": {"shirt": "gelb", "hat": "cap"}})
    check("Prüfung 25.11.: Landkarte in der Hand statt leerem Wald, Rucksack statt Einkaufstüte", _pruef2511b)

    def _pruef2511c():                                           # Prüfung 25.11.2026 (Video 209, Phantom-Vibration): Hose durchs Labor getragen, Prozent-Zahl verschwunden, Anruf-Display bei „steht rein gar nichts“
        du = lambda act, **kw: [{"id": "du", "action": act, "pos": "center", **kw}]   # noqa: E731
        sc = [{"text": "Dein Handy vibriert, obwohl niemand anruft oder schreibt.", "place": "zimmer", "props": ["phone"], "actors": du("shocked", hold="phone")},
              {"text": "Über neunzig Prozent aller Smartphone-Nutzer kennen dieses seltsame Phänomen im Alltag.", "place": "zimmer", "actors": [], "shot": "graphic",
               "overlay": {"type": "card", "text": "90 % BETROFFEN"}, "graphic": {"type": "number", "kicker": "STUDIENERGEBNIS", "value": "90 %", "label": "ALLER NUTZER"}},
              {"text": "Dein Gehirn deutet Reize falsch.", "place": "labor", "actors": [{"id": "gehirn", "action": "think", "pos": "center"}]},
              {"text": "Schon das leichte Reiben deiner Hose löst winzige Signale auf der Haut aus.", "place": "strasse", "actors": du("walk", pos="left", to="right")},
              {"text": "Denn du könntest schwören: Dein Handy vibriert in der Hosentasche, aber auf dem Display steht rein gar nichts.", "place": "zimmer", "props": ["phone"],
               "actors": du("shocked", hold="phone")}]
        stage.direct(sc, [(k * 4.5, k * 4.5 + 4.5) for k in range(len(sc))], "Warum du den Phantom-Vibrations-Effekt hast", "fakten")
        assert sc[1].get("shot") == "graphic" and isinstance(sc[1].get("graphic"), dict) and "90" in str(sc[1]["graphic"].get("value")), \
            f"gesprochene Prozent-Zahl ohne Füllstand: die große Zahl bleibt: {sc[1].get('shot')!r} {sc[1].get('graphic')}"
        assert places.resolve(sc[3].get("place")) == "street", f"„strasse“ ist die Straße, nicht der Ort der Szene davor: {sc[3].get('place')}"
        worn = [str(q.get("type") if isinstance(q, dict) else q) for q in sc[3].get("props") or []] + [str(a_.get("hold") or "") for a_ in sc[3].get("actors") or [] if isinstance(a_, dict)]
        assert not [w_ for w_ in worn if "hose" in w_ or "jeans" in w_], f"die Hose hat die Figur an – keine zweite in der Hand oder am Boden: {worn}"
        assert not [q for q in sc[4].get("props") or [] if "display" in str(q)] and str(sc[4].get("shot") or "") != "insert", f"leeres Display: kein Großbild mit Anruf: {sc[4]}"
        sc3 = [{"text": "Der Stoff deiner Hose reibt am Bein, ein Muskel zuckt kurz.", "place": "park", "actors": du("look_around")}]
        stage.direct(sc3, [(0.0, 4.0)], "Warum dein Handy vibriert", "fakten")
        held3 = [str(a_.get("hold") or "") for a_ in sc3[0].get("actors") or [] if isinstance(a_, dict)] + [str(q.get("type") if isinstance(q, dict) else q) for q in sc3[0].get("props") or []]
        assert not [h_ for h_ in held3 if "muskel" in h_ or "hose" in h_], f"zuckender Muskel und reibende Hose: nichts davon in der Hand oder am Boden: {held3}"
        sc2 = [{"text": "Das Display flackert kurz auf.", "place": "bedroom", "time": "night", "actors": du("shocked")}]
        stage.direct(sc2, [(0.0, 4.0)], "Die Nachricht um Mitternacht", "grusel")
        assert [q for q in sc2[0].get("props") or [] if "display" in str(q)], f"ein Display, das etwas zeigt, bleibt im Bild: {sc2[0]}"
        g2 = [{"text": "Der Akku hat noch elf Prozent.", "place": "zimmer", "actors": du("talk"), "shot": "graphic", "graphic": {"type": "number", "value": "11 %", "label": "AKKU"}}]
        stage.direct(g2, [(0.0, 4.0)], "Dein Handy", "fakten")
        assert g2[0].get("shot") != "graphic", f"Prozent mit Bezug bleibt ein Füllstand über der Szene: {g2[0]}"
        for sc_ in sc:
            frame(sc_, {"du": {"shirt": "lila", "gender": "w", "hair": "ponytail"}, "gehirn": {"kind": "brain"}})
    check("Prüfung 25.11.: Prozent-Zahl bleibt, getragene Hose ist kein Ding, leeres Display ohne Anruf-Großbild", _pruef2511c)

    def _pruef2511d():                                           # Prüfung 25.11.2026 (Video 213, Spätkauf gegen Supermarkt): Murat und Sandra als Zwillinge im blauen Pulli, Plakette „WENIGER ALS MINDESTL“
        sc = [{"text": "Dazu kommt der Besitzer Murat mit seinem Spruch.", "place": "street", "actors": [{"id": "murat", "action": "point", "pos": "center"}]},
              {"text": "Hier regiert Filialleiterin Sandra mit strengem Blick.", "place": "supermarket", "actors": [{"id": "sandra", "action": "talk", "pos": "center"}]},
              {"text": "Die Ärztin Kim hilft dem Forscher und dem Vogel.", "place": "labor", "actors": [{"id": "kim"}, {"id": "forscher"}, {"id": "vogel"}]}]
        cast = stage.name_cast({"du": {"shirt": "blau", "hair_color": "blond"}}, sc)
        assert rig.Look.from_spec(cast.get("sandra")).fem and rig.Look.from_spec(cast.get("kim")).fem, f"Frauennamen und „Ärztin Kim“ sind Frauen: {cast}"
        assert cast.get("murat") and not rig.Look.from_spec(cast["murat"]).fem, f"Murat ist ein Mann mit eigenem Aussehen: {cast}"
        shirts = [str(v.get("shirt") or "blau") for v in cast.values()]
        assert len(set(shirts)) == len(shirts), f"keine zwei Figuren im selben Pulli: {shirts}"
        assert "forscher" not in cast and "vogel" not in cast, f"Rollen und Tiere bekommen kein erfundenes Aussehen: {cast}"
        c2 = stage.name_cast({"du": {}, "sandra": {"shirt": "grün"}, "tom": {"shirt": "rot", "hat": "cap"}}, sc)
        assert rig.Look.from_spec(c2["sandra"]).fem and c2["tom"] == {"shirt": "rot", "hat": "cap"}, f"besetzte Sandra ohne Frisur ist eine Frau, andere Besetzung bleibt: {c2}"
        for sc_ in sc[:2]:
            frame(sc_, cast)
        px = lambda txt: sum(1 for v in frame({"shot": "graphic", "text": "x", "graphic": {"type": "badge", "kicker": "WARNUNG", "text": txt}}, t=2.0).convert("L").crop((150, 600, 930, 900)).getdata() if v < 70)   # noqa: E731
        assert px("WENIGER ALS MINDESTLOHN") != px("WENIGER ALS MINDESTL"), "lange Plakette zeigt den ganzen Text zweizeilig, nicht nach 20 Zeichen abgeschnitten"
        g_t = graphics.clean({"type": "timer", "kicker": "ARBEITSZEIT PRO WOCHE", "value": "80 STD"})
        assert g_t and g_t["type"] == "number" and g_t["value"] == "80 STD", f"Dauer „80 STD“ ist keine Uhr (lief von 72:00:00 herunter, Video 214): {g_t}"
        assert graphics.clean({"type": "timer", "value": "48:00:00"})["type"] == "timer", "echte Uhrzeit bleibt eine Uhr"
        frame({"text": "Bei Tom bleiben dreitausendsechshundert Euro, Sandra fährt dreizehntausend ein.", "place": "supermarket", "crowd": "cheer", "mood": "happy",
               "actors": [{"id": "murat", "action": "talk", "pos": "left"}, {"id": "sandra", "action": "talk", "pos": "right"}]}, cast)
        end = [{"text": "Und du: Zu wem gehst du abends eher? Schreib es in die Kommentare.", "place": "street", "actors": [{"id": "murat", "action": "wave", "pos": "left"}, {"id": "sandra", "action": "wave", "pos": "right"}]}]
        stage.direct(end, [(0.0, 4.5)], "Spätkauf gegen Supermarkt", "vergleich")
        assert str(end[0].get("crowd") or "") != "panic", f"„Schreib es in die Kommentare“ ist kein Schrei – keine Panik auf der Straße: {end[0].get('crowd')}"
        for w_n, v_n in (("dreitausendsechshundert", 3600), ("eintausendzweihundert", 1200), ("viertausendsiebenhundertfünfzig", 4750), ("tausendeins", 1001),
                         ("dreizehntausend", 13000), ("sechshundertfünfzigtausend", 650000), ("neunzehnhundertsiebenundachtzig", 1987)):
            assert stage._number(w_n) == v_n, f"Zahlwort {w_n}: {stage._number(w_n)} statt {v_n}"
        assert stage._number("tausendsassa") is None and stage._number("jahrtausendwende") is None, "Wörter mit „tausend“ sind keine Zahlen"
        assert stage.spoken_number(3600, "Bei Tom bleiben grob gerechnet dreitausendsechshundert Euro im Monat."), "3.600 ist gesprochen – die Einblendung bleibt"
    check("Prüfung 25.11.: unbesetzte Vornamen mit eigenem Aussehen (Frauen als Frauen), lange Plakette zweizeilig", _pruef2511d)

    def _pruef2811():
        from engine import main as main_
        barber = "Barbershop gegen Friseursalon – wer verdient mehr? Barbershop gegen Friseursalon: Wer verdient mehr?"
        assert not (main_._stems(barber) & main_._stems("Spätkauf gegen Supermarkt: Wer verdient mehr?")), \
            "Gerüst der Rubrik („gegen“, „verdient“) ist kein gemeinsames Thema – das vorbereitete Drehbuch wurde deshalb verworfen (Video 234)"
        assert len(main_._stems(barber) & main_._stems("Barbershop gegen Friseursalon: Wer verdient wirklich mehr?")) >= 2, "dasselbe Thema bleibt erkennbar"
        cast = {"leo": {"shirt": "grau", "hat": "cap"}, "mia": {"shirt": "türkis", "hair": "bob", "gender": "w"}}
        sc = [{"text": "Zwölf Kunden am Tag bringen ihm im Barbershop dreihundertsechzig Euro Umsatz.", "place": "barbershop", "props": ["money"],
               "actors": [{"id": "leo", "action": "jump", "pos": "left"}]},
              {"text": "Davon gehen Miete, Material, Versicherungen und Steuern ab.", "place": "barbershop", "props": [],
               "actors": [{"id": "leo", "action": "sad", "pos": "center"}]},
              {"text": "Im Friseursalon nimmt Mia fünfundfünfzig Euro für Waschen, Schneiden, Föhnen.", "place": "hairsalon", "props": ["money"],
               "actors": [{"id": "mia", "action": "talk", "pos": "center", "hold": "scissors"}]}]
        stage.direct(sc, [(0.0, 3.5), (3.5, 6.5), (6.5, 10.5)], "Barbershop gegen Friseursalon", "vergleich")
        mon = lambda x: [q for q in (x.get("props") or []) if (q.get("type") if isinstance(q, dict) else q) == "money"]   # noqa: E731
        assert len(mon(sc[0])) == 1 and mon(sc[0])[0].get("pos") == 230 and sc[0]["actors"][0]["pos"] == "right", \
            f"Geldtisch links vor der Ablage, Figur rechts – nicht im Barbierstuhl: {sc[0].get('props')} {sc[0]['actors'][0].get('pos')}"
        assert len(mon(sc[1])) <= 1, f"kein dreifacher Geldtisch im Laden: {sc[1].get('props')}"
        assert not mon(sc[2]), f"Figur hält die Schere: kein Geldtisch daneben: {sc[2].get('props')}"
        for sc_ in sc:
            frame(sc_, cast)
    check("Prüfung 28.11.: Rubrik-Gerüst ist kein doppeltes Thema, Geldtisch im Barbershop/Friseursalon steht frei", _pruef2811)

    def _pruef2911():                                            # Prüfung 29.11.2026 (Video 242 „Die besten Ausreden für Hausarbeit“): Staubsauger als Figur mit Gesicht, Sitzen auf dem Sofa, kein Schuh auf dem Tisch
        du = lambda act, **kw: [{"id": "du", "action": act, "emotion": "", "pos": "center", **kw}]      # noqa: E731
        T = [{"text": "Drei absurde Ausreden, um nie wieder Hausarbeit zu machen.", "place": "livingroom", "actors": du("think")},
             {"text": "Ich habe ernsthaft behauptet, mein Staubsauger leidet an schwerer Existenzangst.", "place": "hallway", "props": ["vacuum"], "actors": du("point")},
             {"text": "Er braucht erst eine Therapie, sonst streikt das ganze Wohnzimmer.", "place": "livingroom", "props": ["vacuum"], "shot": "insert", "actors": []},
             {"text": "Aber mein Staubsauger ließ sich nicht erweichen und drohte mit sofortiger Kündigung.", "place": "livingroom", "props": ["vacuum"], "shot": "insert", "actors": du("shocked")},
             {"text": "Also musste Plan B her.", "place": "livingroom", "props": ["sofa"], "actors": du("sit")},
             {"text": "Der Boden klebt so stark, dass ich festhänge.", "place": "hallway", "props": ["schuh"], "actors": du("freeze")},
             {"text": "Perfekt, dachte ich, bis mein Staubsauger plötzlich anfing, fließend Latein zu sprechen.", "place": "livingroom", "props": ["vacuum"], "actors": du("shocked")},
             {"text": "Er verlangte ab sofort die Weltherrschaft.", "place": "livingroom", "props": ["vacuum"], "shot": "insert", "actors": []}]
        scs = stage.direct(T, [(n_ * 4.0, n_ * 4.0 + 4.0) for n_ in range(len(T))], "Die lustigsten Ausreden, um sich vor Hausarbeit zu drücken", "comedy", "cartoon") or T
        vac = lambda sc_: [a_ for a_ in sc_.get("actors") or [] if a_.get("kind") == "vacuum"]      # noqa: E731
        for n_ in (1, 2, 3, 6, 7):
            assert len(vac(scs[n_])) == 1 and scs[n_].get("shot") != "insert" and not any(stage._pkey(q) == "vacuum" for q in scs[n_].get("props") or []), \
                (n_, "Staubsauger ist die Figur mit Gesicht – kein stummes Gerät, kein leeres Bild", scs[n_].get("actors"), scs[n_].get("props"))
        assert vac(scs[1])[0]["emotion"] == "worried" and vac(scs[3])[0]["emotion"] == "angry" and vac(scs[7])[0]["emotion"] == "angry" and vac(scs[6])[0]["speaks"], "Gefühl aus dem Satz"
        assert len(scs[2]["actors"]) == 1 and len(scs[3]["actors"]) == 2 and len(scs[7]["actors"]) == 1, "„Er …“ allein und groß, danach wieder mit der Hauptfigur"
        assert not vac(scs[0]) and not vac(scs[4]), "ohne Staubsauger im Satz steht er nicht im Bild"
        assert stage.SOFA_SEAT[0] <= scs[4]["actors"][0]["pos"] <= stage.SOFA_SEAT[1], ("Sitzen im Wohnzimmer: auf dem Sofa", scs[4]["actors"])
        assert scs[4].get("_no_cut"), "Sitzen auf dem Sofa: kein Gegenschnitt (Figur stünde halb abgeschnitten am Bildrand)"
        assert not any("schuh" in stage._pkey(q) for q in scs[5].get("props") or []), "Schuh auf dem Tischchen, von dem der Satz nicht spricht"
        one = stage.direct([{"text": "Mein Staubsauger steht im Flur.", "place": "hallway", "props": ["vacuum"], "actors": du("point")}], [(0, 4)], "Putzen", "fakten", "")
        assert not vac(one[0]) and any(stage._pkey(q) == "vacuum" for q in one[0].get("props") or []), "ein gewöhnlicher Staubsauger bleibt ein Gerät"
        cast_s = {"du": {"shirt": "grün", "gender": "w", "hair": "curly"}}
        for sc_ in (scs[1], scs[2], scs[3], scs[4], scs[6], scs[7]):
            for t_ in (0.05, 0.4, 1.7, 3.2):
                frame(dict(sc_, actors=[dict(a_) for a_ in sc_["actors"]], look="cartoon"), cast_s, t_)
        for mood_, act_ in (("", "idle"), ("angry", "point"), ("worried", "idle"), ("shocked", "idle"), ("", "talk")):
            for f_ in (1, -1):
                im_ = extras.creature("vacuum", 1.1, f_, 0.6 if act_ == "talk" else 0.0, mood_, 1.0, act_)[0]
                assert im_.getbbox() and im_.getbbox()[2] - im_.getbbox()[0] > 300, "Staubsauger-Figur wird gezeichnet"
        seat = frame(dict(scs[4], actors=[dict(a_) for a_ in scs[4]["actors"]], look="cartoon"), cast_s, 2.0).convert("RGB")
        px = seat.getpixel((845, places.GROUND - 45))               # auf Höhe des Hockers, nicht am Boden: dort lag der Schlagschatten der Figur auf dem Holzboden fast in der Hockerfarbe (Fehlalarm im vollen Lauf, Prüfung 4.12.2026)
        keep_seat = stage.SOFA_SEAT
        try:                                                         # Gegenprobe: ohne Sofa-Ausnahme steht dort der Hocker
            stage.SOFA_SEAT = (0, 0)
            px_h = frame(dict(scs[4], actors=[dict(a_) for a_ in scs[4]["actors"]], look="cartoon"), cast_s, 2.0).convert("RGB").getpixel((845, places.GROUND - 45))
        finally:
            stage.SOFA_SEAT = keep_seat
        assert sum(abs(px[i_] - px_h[i_]) for i_ in range(3)) > 60, ("kein Hocker vor dem Sofa", px, px_h)   # stünde der Hocker auch im echten Bild, wären beide Punkte gleich
    check("Video 242: Staubsauger als Figur, Sitzen auf dem Sofa, kein Schuh ohne Anlass", _pruef2911)

    def _speech237():                                            # Prüfung 28.11.2026, Video 237 („Dein größter Gegner schaut dich jeden Morgen im Spiegel an“)
        def T(text, see, place, **kw):
            return {"text": text, "see": see, "place": place, "actors": [{"id": "du", "action": "talk", "emotion": "", "emote": "", "speaks": True, "pos": "center"}], **kw}
        raw = [T("Du bist nicht faul. Du bist einfach nur extrem abgelenkt.", "Du stehst morgens im Bad und starrst müde in den Spiegel.", "bad"),
               T("Dein größter Gegner schaut dich jeden Morgen im Spiegel an.", "Das gegnerische Spiegelbild sieht dich herausfordernd an.", "bad"),
               T("Es ist drei Uhr nachts. Warum scrollst du schon wieder stundenlang durch wertlose Clips?", "Du liegst nachts im dunklen Bett und scrollst am blau leuchtenden Handy.", "schlafzimmer"),
               T("Jedes Mal wenn es schwer wird, flüchtest du in schnelle Belohnung.", "Du sitzt am Schreibtisch vor Büchern, greifst nach dem Handy.", "schreibtisch", place_desc="office"),
               {"text": "Dein Gehirn passt sich jeden Tag an das an, was du tust.", "see": "Ein Schiffsanker wird im Wasser gekappt.", "place": "underwater", "actors": []},
               T("Also leg den Schalter um. Nicht morgen. Nicht nächste Woche. Jetzt.", "Du schiebst das Handy energisch zur Seite.", "schreibtisch"),
               {"text": "Schritt zwei: Fünf Minuten Arbeiten ohne Ablenkung. Mehr verlangst du nicht.", "see": "Stoppuhr zählt fünf Minuten abwärts.", "place": "schreibtisch", "actors": []},
               T("Nach fünf Minuten läuft der Motor. Wie verhinderst du jetzt den nächsten Rückfall?", "Du schreibst konzentriert und schnell Wörter auf.", "schreibtisch"),
               T("Erinnere dich daran: Der Mensch im Spiegel wartet auf deine Entscheidung.", "Du starrst wieder im Bad in den Spiegel, jetzt mit selbstbewusstem Lächeln.", "bad")]
        sc = stage.direct(raw, [(i * 4, i * 4 + 4) for i in range(len(raw))], "Dein größter Gegner schaut dich jeden Morgen im Spiegel an", "motivation")
        assert sc[1]["shot"] == "mirror" and sc[1]["mirror"] == "day", sc[1]                       # Blick in den Spiegel, helles Bad am Morgen
        assert sc[8]["shot"] == "mirror" and sc[8]["mirror"] == "clear", sc[8]                     # am Schluss lächelt das Spiegelbild
        a2 = sc[2]["actors"][0]
        assert sc[2].get("shot") != "insert" and a2["action"] == "sleep" and a2.get("_awake") is True, sc[2]   # liegt wach im Bett am Handy – keine Armbanduhr allein
        assert [places.resolve(stage.backdrop(q)) for q in sc[3:8]] == ["office"] * 5, [places.resolve(stage.backdrop(q)) for q in sc]   # Schreibtisch, nicht unter Wasser
        assert all(q.get("shot") not in ("insert", "graphic") and any(a.get("id") == "du" for a in q["actors"]) for q in sc[3:8]), [(q.get("shot"), q.get("actors")) for q in sc[3:8]]
        assert not any("schalter" in str(q) or "engine" in str(q) for q in (sc[5].get("props") or []) + (sc[7].get("props") or [])), (sc[5].get("props"), sc[7].get("props"))
        day = frame({"text": "x", "place": "bathroom", "time": "day", "shot": "mirror", "mirror": "day", "actors": [{"id": "du"}]}, {"du": {}}, 1.2).convert("RGB")
        dark = frame({"text": "x", "place": "bathroom", "shot": "mirror", "mirror": "stare", "actors": [{"id": "du"}]}, {"du": {}}, 1.2).convert("RGB")
        lum = lambda im: sum(sum(px) for px in im.resize((27, 48)).getdata())
        assert lum(day) > lum(dark) * 2, (lum(day), lum(dark))
        assert sc[1].get("_mirror_low") is True, sc[1]
        low_im = frame(dict(sc[1], time="day"), {"du": {"hair": "curly", "hair_color": "dunkelbraun"}}, 1.2).convert("RGB")
        band = low_im.crop((300, 540, 780, 660))                 # hier steht das große Wort: dahinter nur die Wand im Spiegel, kein Haar und kein Gesicht
        assert sum(1 for px in band.resize((48, 12)).getdata() if px[0] > px[2] + 12 and sum(px) < 420) < 8, "Kopf im Spiegel reicht ins große Wort"
        sb = stage.direct([{"text": "Dein Gehirn passt sich jeden Tag an das an, was du tust.", "place": "park", "time": "day",
                            "actors": [{"id": "du", "action": "wave", "pos": "left"}, {"id": "gehirn", "kind": "brain", "action": "wave", "pos": "right"}]}],
                          [(0, 4)], "Dein größter Gegner schaut dich jeden Morgen im Spiegel an", "motivation")[0]
        hb, bb = sb["actors"][0], sb["actors"][1]
        assert hb["pos"] == 250 and bb["pos"] == 790 and bb.get("_ksz") == 0.8, sb["actors"]      # Gehirn kleiner und mit Abstand neben dem Menschen
        from .. import writer
        assert not writer.has_storyboard({"scenes": raw_plan}) and writer.has_storyboard({"scenes": [dict(q, props=["phone"]) for q in raw_plan]})
    def _speech264():                                            # Prüfung 1.12.2026, Video 264 („Disziplin ist die einzige Form von echter Selbstliebe“)
        def T(text, see, place, action="talk", **kw):
            act = {"id": "du", "action": action, "emotion": kw.pop("emotion", ""), "emote": "none", "speaks": True, "pos": kw.pop("pos", "center")}
            if kw.get("to"):
                act["to"] = kw.pop("to")
            return {"text": text, "see": see, "place": place, "time": "day", "actors": [act], **kw}
        raw = [T("Du bist nicht faul. Du bist einfach nur abgelenkt.", "Du sitzt am Schreibtisch und starrst abgelenkt auf dein Handy.", "office", "shocked", emotion="shocked", props=[{"type": "phone"}]),
               T("Jeden Tag stahl man dir stundenlang deine wertvolle Lebenszeit.", "Eine Uhr läuft im Zimmer ab.", "livingroom", "walk", emotion="worried", pos="offleft", to="center", props=[{"type": "clock"}], shot="event", mood="tense"),
               T("Wer dich wirklich liebt, lässt dich nicht in deinen schlechten Gewohnheiten versinken.", "Du sitzt auf dem Sofa und siehst nachdenklich aus.", "livingroom", "think"),
               {"text": "Motivation kommt erst nach der Handlung, doch wie entsteht dieser erste Funke im Kopf?", "see": "Das Gehirn leuchtet auf und ein Funke springt über.",
                "place": "lab", "time": "day", "shot": "event", "actors": [{"id": "du", "action": "walk", "pos": "offleft", "to": "center"}]},
               T("Räum dein Zimmer auf. Starte dieses eine wichtige Projekt sofort.", "Du räumst eifrig dein Zimmer auf.", "bedroom", "walk", pos="offright", to="center", props=[{"type": "box"}]),
               T("Jeder harte Moment formt dein neues Ich aus purem Stahl.", "Du stehst vor einer Fabrik.", "street", "look_around", emotion="worried", mood="tense"),
               T("Geh den schweren Weg, weil du es dir verdammt noch mal wert bist.", "Du läufst einen steilen Bergpfad nach oben.", "mountain", "run", emotion="happy", pos="left", to="center")]
        sc = stage.direct(raw, [(i * 4, i * 4 + 4) for i in range(len(raw))], "Disziplin ist die einzige Form von echter Selbstliebe", "motivation")
        a0 = sc[0]["actors"][0]
        assert a0["action"] == "sit" and a0.get("emotion") != "shocked", a0                         # sitzt am Schreibtisch, kein erschrockener Sprung
        _, _, _, ac0, _, _ = stage._prepare(dict(sc[0]), {"du": {}})
        assert ac0[0]["hold"], ac0[0]                                                              # … mit dem Handy in der Hand
        _, _, _, ac1, pr1, _ = stage._prepare(dict(sc[1]), {"du": {}})
        assert pr1 and all(abs(ac1[0]["x1"] - x) >= 300 for _, x in pr1), (ac1[0]["x1"], pr1)     # die Figur läuft nicht in die Uhr hinein
        im = frame(dict(sc[1]), {"du": {}}, 2.5).convert("RGB")
        im0 = frame(dict(sc[1], props=[]), {"du": {}}, 2.5).convert("RGB")
        from PIL import ImageChops as _IC
        box = _IC.difference(im, im0).point(lambda v: 255 if v > 40 else 0).getbbox()
        assert box and box[3] < 1700, ("Wanduhr hängt nicht an der Wand", box)                       # Ereignis-Einstellung vergrößert: der Boden beginnt weit darunter
        a2 = sc[2]["actors"][0]
        assert a2["action"] == "sit" and stage.SOFA_SEAT[0] <= a2["pos"] <= stage.SOFA_SEAT[1], a2  # sitzt auf dem Sofa
        assert places.resolve(stage.backdrop(sc[3])) == "livingroom", sc[3].get("place")            # kein leeres Labor
        assert [a.get("kind") or "" for a in sc[3]["actors"]] == ["", "brain"] and sc[3]["actors"][0]["pos"] == 250, sc[3]["actors"]
        assert sc[4]["actors"][0].get("hold") == "box" and not sc[4].get("props"), sc[4]            # trägt den Karton
        assert sc[5]["actors"][0].get("emotion") == "", sc[5]["actors"]                             # „aus purem Stahl“: nicht besorgt
        assert sc[1]["actors"][0].get("emotion") == "worried", sc[1]["actors"]                      # „stahl man dir“ ist Stehlen, kein Stahl
        a6 = sc[6]["actors"][0]
        assert a6.get("_jog") and a6["pos"] == 190 and a6["to"] == 890, a6                          # „den schweren Weg“ ist kein Weglaufen: die Figur läuft durchs ganze Bild
    def _speech266():                                            # Nachtrag Video 266: Karton nicht bis an den Bildrand, „Arme hoch“ mit beiden Armen
        sc = stage.direct([{"text": "Räum dein Zimmer auf und trag den alten Karton endlich weg.", "see": "Du trägst einen Karton.", "place": "livingroom", "time": "day", "props": [{"type": "box"}],
                            "actors": [{"id": "du", "action": "walk", "pos": "center", "to": "right", "hold": "box", "speaks": True}]},
                           {"text": "Irgendwann stehst du oben auf dem Berg und reckst die Arme hoch.", "see": "Du stehst auf dem Berg.", "place": "mountain", "time": "day",
                            "actors": [{"id": "du", "action": "wave", "emotion": "happy", "pos": "center", "speaks": True}]}],
                          [(0, 4), (4, 8)], "Disziplin ist die einzige Form von echter Selbstliebe", "motivation")
        a0, a1 = sc[0]["actors"][0], sc[1]["actors"][0]
        assert a0.get("to") == 760 and a0.get("pos") == 320, a0
        assert a1["action"] == "cheer", a1
    def _giant267():                                             # Prüfung 1.12.2026, Video 267 („Was wäre, wenn Tiere gigantisch groß würden?“)
        def T(text, place="street", **kw):
            return {"text": text, "see": text, "place": place, "time": "day", "mood": "tense",
                    "actors": [{"id": "du", "action": "look_around", "emotion": "worried", "pos": "center", "emote": "?"}], **kw}
        raw = [T("Alle Tiere auf der Erde wachsen plötzlich gigantisch nach oben.", "park", props=[{"type": "scale"}]),
               T("Die Riesenkatze wiegt vier Tonnen und ihre Beine knicken einfach ein."),
               T("Auch der Adler hat ein Problem.", "mountain", weather="storm"),
               T("Die Flügelfläche wächst nur auf das Hundertfache, also kann er nicht mehr abheben.", "mountain"),
               T("Nach einem Monat wandern riesige Rudel durch die verlassenen Straßen der Städte.", crowd="worried"),
               T("Nach einem Jahr gehört die Wildnis wieder den Riesen.", "space", overlay={"type": "card", "text": "NEUE ÄRA"}),
               T("Deshalb ist der Blauwal schon heute das größte Tier der Erde.", "beach"),
               T("Unsere Zivilisation existiert nur noch in Geschichtsbüchern.", "classroom")]
        topic = "Was wäre, wenn Tiere riesenhaft nach oben wachsen würden? Was wäre, wenn Tiere gigantisch groß würden?"
        sc = stage.direct(raw, [(i * 4, i * 4 + 4) for i in range(len(raw))], topic, "whatif")
        beast = lambda q: next((a for a in q["actors"] if a.get("kind")), None)
        human = lambda q: next((a for a in q["actors"] if not a.get("kind")), None)
        assert all(beast(q) and beast(q).get("_ksz", 0) >= 1.2 for q in sc[:7]), [q["actors"] for q in sc[:7]]   # in jeder Außen-Szene ein Tier, das den Menschen überragt
        assert beast(sc[0]).get("_grow") and not sc[0].get("props"), sc[0]                           # „wachsen“ wächst im Bild, keine Waage
        assert beast(sc[1])["kind"] == "cat" and beast(sc[1]).get("_down"), sc[1]["actors"]          # „Beine knicken ein“: liegt auf dem Rücken
        assert beast(sc[2])["kind"] == "eagle" and not sc[2].get("weather"), sc[2]
        assert beast(sc[3])["kind"] == "eagle" and beast(sc[3]).get("_ground"), sc[3]["actors"]      # „Hundertfache“ ist kein Hund; „kann er nicht mehr abheben“ steht am Boden
        assert [a.get("kind") for a in sc[4]["actors"]] == ["dog", "dog"] and not sc[4].get("crowd"), sc[4]   # Rudel in verlassenen Straßen: mehrere Tiere, kein Mensch
        assert places.resolve(stage.backdrop(sc[5])) in ("forest", "street") and not sc[5].get("overlay"), sc[5]   # spielt auf der Erde, nicht auf dem Mond; kein erfundenes Schlagwort auf dem Tier
        assert places.resolve(stage.backdrop(sc[6])) == "underwater" and beast(sc[6])["kind"] == "whale" and human(sc[6]) is None, sc[6]
        assert beast(sc[7]) is None, sc[7]["actors"]                                                # im Klassenzimmer kein Riesentier
        assert all("?" not in str(a.get("emote") or "") for q in sc for a in q["actors"]), "Fragezeichen ohne Frage"
        assert all(human(q)["pos"] != human(p_)["pos"] for q, p_ in zip(sc[1:4], sc[:3])), "zweimal derselbe Aufbau"
        for q in (sc[0], sc[1], sc[3]):                                                              # Tier und Mensch stehen nebeneinander, nicht ineinander; nichts ragt aus dem Bild
            _, _, _, ac, _, _ = stage._prepare(dict(q), {"du": {}})
            im = frame(dict(q), {"du": {}}, 2.8).convert("RGB")
            im0 = frame(dict(q, actors=[a for a in q["actors"] if not a.get("kind")]), {"du": {}}, 2.8).convert("RGB")
            from PIL import ImageChops as _IC
            hx = human(q)["pos"]
            diff = _IC.difference(im, im0).convert("L").point(lambda v: 255 if v > 90 else 0)
            col = diff.crop((hx - 70, 760, hx + 70, 1220)).resize((14, 46)).getdata()
            assert sum(1 for v in col if v > 127) < len(col) * 0.3, ("Tier steht auf dem Menschen", hx, sum(1 for v in col if v > 127))
            far = diff.crop((560, 700, 1040, 1230) if hx < 540 else (40, 700, 520, 1230)).resize((48, 53)).getdata()
            assert sum(1 for v in far if v > 127) > len(far) * 0.05, ("Tier nicht riesig", hx, sum(1 for v in far if v > 127))
        small = frame(dict(sc[0]), {"du": {}}, 0.1).convert("RGB")
        big = frame(dict(sc[0]), {"du": {}}, 2.9).convert("RGB")
        assert small.tobytes() != big.tobytes()
        assert stage.poster_hero("Was wäre, wenn alle Tiere zehnmal so groß wären? " + topic + " – Vorgaben: keine Riesenspinnen", sc) in ("cat", "eagle"), "Titelbild: das Riesentier aus den Szenen"
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td_g:               # Titelbild: Riesentier, kein Lieferwagen aus dem Vergleich im Text
            stage.poster({"text": "TIERE WERDEN RIESIG", "props": ["truck"], "hero_kind": "cat", "palette": 1}, {"du": {}}, Path(td_g) / "a.jpg", topic)
            stage.poster({"text": "TIERE WERDEN RIESIG", "props": [], "hero_kind": "cat", "palette": 1}, {"du": {}}, Path(td_g) / "b.jpg", topic)
            assert (Path(td_g) / "a.jpg").read_bytes() == (Path(td_g) / "b.jpg").read_bytes(), "Titelbild zeigt einen Gegenstand statt des Riesentiers"
        assert not stage.giant_story([], "Der Riesenkonzern und seine Zentrale")                     # „riesig“ ohne Tiere: keine Riesentier-Regie
    check("Riesentiere (Video 267): Tier überragt den Menschen in jeder Außen-Szene, wächst/liegt/steht am Boden nach dem Satz, Rudel ohne Menschen, kein Mond, kein Tier im Zimmer", _giant267)
    check("Motivation (Video 266): Karton-Träger bleibt im Bild, „Arme hoch“ hebt beide Arme", _speech266)

    def _speech293():                                            # Prüfung 4.12.2026, Video 293 („Du hast Angst vor deinem Potenzial“): Bildplan in der dritten Person
        def T(text, see, place, action="talk", **kw):
            act = {"id": "du", "action": action, "emotion": kw.pop("emotion", ""), "emote": "none", "speaks": True, "pos": kw.pop("pos", "center"), "hold": kw.pop("hold", "")}
            return {"text": text, "see": see, "place": place, "time": kw.pop("time", "day"), "actors": [act], **kw}
        raw = [T("Du hast keine Angst vor dem Scheitern, sondern vor deinem eigenen Potenzial.", "Ein junger Mann liegt nachts im dunklen Bett und starrt hypnotisiert aufs Handy.", "zimmer", "idle", time="night", shot="close", hold="phone", props=[{"type": "phone"}]),
               T("Du scrollst bis drei Uhr nachts, weil Stille dich nervös macht.", "Das Handy-Display flackert mit endlosen Social-Media-Meldungen.", "zimmer", "think", time="night", pos=750, props=[{"type": "phone"}]),
               T("Nicht morgen. Nicht nächste Woche. Dein Leben passiert exakt jetzt.", "Der Mann sitzt verzweifelt am Schreibtisch vor geschlossenen Büchern.", "buero", "think", emotion="angry", props=[{"type": "computer"}]),
               T("Denn wenn du alles gibst, gibt es keine Ausreden mehr.", "Ein riesiger Schatten der Figur wirft sich über eine Hauswand.", "flur", "idle", time="night", emotion="worried"),
               T("Dein Kopf schützt dich vor der Arbeit, die dich verändern würde.", "Das Gehirn als rosa Figur schlägt verzweifelt Alarm.", "buero", "cower", emotion="scared", props=[{"type": "computer"}]),
               T("Die meisten Ausreden entstehen durch einfaches Zögern.", "Zwei Balken steigen gegeneinander auf einer Grafik.", "zimmer", "point", pos=330),
               T("Disziplin bedeutet einfach nur, deinem zukünftigen Ich zu vertrauen.", "Der Mann tippt fokussiert am Laptop und ignoriert das Handy.", "buero", "think", emotion="happy", hold="phone", props=[{"type": "computer"}, {"type": "phone"}])]
        sc = stage.direct(raw, [(i * 4, i * 4 + 4) for i in range(len(raw))], "Du hast keine Angst vor dem Scheitern Du hast Angst vor deinem Potenzial", "motivation")
        a0 = sc[0]["actors"][0]
        assert places.resolve(stage.backdrop(sc[0])) == "bedroom" and a0["action"] == "sleep" and a0.get("_awake") and sc[0].get("shot") != "close", sc[0]   # liegt wach im Bett am Handy
        a1 = sc[1]["actors"][0]
        assert places.resolve(stage.backdrop(sc[1])) == "bedroom" and sc[1].get("shot") == "close" and a1.get("hold") == "phone" and a1["pos"] == "center", sc[1]   # scrollt weiter: Gesicht groß, nicht am Bildrand
        assert sc[2]["actors"][0]["action"] == "sit", sc[2]["actors"]                                # „Der Mann sitzt am Schreibtisch“
        a3 = sc[3]["actors"][0]
        assert a3.get("_wallshadow") and a3["action"] == "idle", a3
        _, _, _, ac3, _, _ = stage._prepare(dict(sc[3]), {"du": {}})
        assert ac3[0].get("wallshadow"), ac3[0]
        im = frame(dict(sc[3]), {"du": {}}, 2.0).convert("L")
        a3b = dict(a3); a3b.pop("_wallshadow")
        im0 = frame(dict(sc[3], actors=[a3b]), {"du": {}}, 2.0).convert("L")
        from PIL import ImageChops as _IC2
        box = _IC2.difference(im, im0).point(lambda v: 255 if v > 14 else 0).getbbox()
        assert box and box[3] - box[1] > 700 and box[0] > 300, ("kein riesiger Schatten an der Wand", box)   # deutlich größer als die Figur, rechts hinter ihr
        assert [a.get("kind") or "" for a in sc[4]["actors"]] == ["", "brain"], sc[4]["actors"]       # „Dein Kopf schützt dich“ + Gehirn im Bildplan
        assert sc[5]["actors"][0]["action"] != "point", sc[5]["actors"]                              # zeigt nicht ins Leere
        a6 = sc[6]["actors"][0]
        assert a6["action"] == "sit" and not a6.get("hold"), a6                                      # tippt am Laptop, ignoriert das Handy
        assert not any(stage._pkey(q) == "phone" for q in sc[6].get("props") or []), sc[6].get("props")
        _, _, _, ac6, _, _ = stage._prepare(dict(sc[6]), {"du": {}})
        assert not ac6[0]["hold"], ac6[0]
    check("Motivation (Video 293): Bildplan in der dritten Person – im Bett, am Schreibtisch, Schatten an der Wand, Gehirn, Handy ignoriert", _speech293)
    check("Motivation (Video 264): Bildplan-Satz bestimmt Sitzen/Handy/Karton, Gehirn als Figur statt leerem Labor, Wanduhr an der Wand, Figur läuft nicht ins Ding", _speech264)
    raw_plan = [{"text": f"Satz {i}.", "see": "Du stehst da.", "place": "bad", "actors": [{"id": "du", "action": "talk", "speaks": True}]} for i in range(9)]
    check("Motivation (Video 237): Spiegel-Blick hell am Morgen, wach im Bett statt Armbanduhr, Schreibtisch nicht unter Wasser, Redewendung ohne Ding, „see“ allein ist kein Bildplan", _speech237)
    def _robovac295():                                           # Prüfung 4.12.2026, Video 295 („KI-Staubsauger führt Krieg gegen Katze“): Saugroboter als flache Scheibe mit Gesicht
        import copy
        from PIL import Image
        cast_ = {"du": {"shirt": "blau", "gender": "w"}, "felix": {"kind": "cat"}, "sauger": {"kind": "robot"}}
        A = lambda i_, act_="idle", **kw: dict({"id": i_, "action": act_, "emotion": "", "emote": "", "pos": "center", "speaks": False}, **kw)   # noqa: E731
        raw = [{"text": "Mein neuer KI-Staubsauger führt seit zwei Tagen Krieg gegen meine Katze.", "place": "livingroom", "props": ["vacuum", "box"], "actors": [A("du", "wave")]},
               {"text": "Punkt eins: Der Sauger hat den Napf meiner Katze Felix als Dreck markiert.", "place": "kitchen", "props": ["vacuum", "futternapf"], "actors": [A("sauger", "run", pos="offleft", to="center")]},
               {"text": "Aber Felix gab nicht auf und startete direkt die Gegenoffensive.", "place": "hallway", "shot": "insert", "props": ["vacuum"], "actors": [A("felix", "look_around", pos="left")]},
               {"text": "Er warf nachts eine Plüschmaus exakt in die Ladekontakte der Station.", "place": "livingroom", "time": "night", "props": ["vacuum"], "actors": [A("felix", "point", pos="left"), A("sauger", "sleep", pos="right")]},
               {"text": "Ab da fuhr das Teil gezielt Patrouille und verfolgte Felix bis unters Bett.", "place": "hallway", "props": ["vacuum"], "actors": [A("felix", "run", pos="offleft", to="right"), A("sauger", "run", pos="offleft", to="center")]},
               {"text": "Du denkst, Felix hat Angst. Falsch: Er nutzt den Sauger jetzt als Taxi.", "place": "livingroom", "props": ["vacuum"], "actors": [A("felix"), A("sauger", "walk", pos="left", to="right")]},
               {"text": "Er lässt sich täglich dreihundert Meter durch die Wohnung fahren und schnurrt laut.", "place": "kitchen", "props": ["vacuum"], "actors": [A("felix", "sit"), A("sauger", "walk")],
                "overlay": {"type": "counter", "label": "", "value": 300, "unit": "DREIHUNDERT METER"}},
               {"text": "Ich wohne mittlerweile auf dem Balkon und darf nur zum Putzen rein.", "place": "balcony", "actors": [A("du", "shiver")]},
               {"text": "Und genau deshalb habe ich mir jetzt einen zweiten KI-Staubsauger bestellt.", "place": "balcony", "props": ["phone", "vacuum"], "actors": [A("du", "wave")]}]
        topic_ = "Ich habe einen Roboter-Staubsauger mit 'AI-Persönlichkeit' gekauft KI-Staubsauger führt Krieg gegen Katze"
        sc = stage.direct(copy.deepcopy(raw), [(i * 4.0, i * 4.0 + 4.0) for i in range(len(raw))], topic_, "comedy", "", cast_)
        kinds = lambda s_: [stage._prepare(dict(s_), cast_)[3][j]["kind"] for j in range(len(stage._prepare(dict(s_), cast_)[3]))]   # noqa: E731
        for n_, s_ in enumerate(sc):
            ks = kinds(s_)
            assert "robot" not in ks and "agent" not in ks and "vacuum" not in ks, (n_, "kein Blechroboter, kein KI-Kästchen, kein Bodenstaubsauger als Figur", ks)
            assert not any(stage._pkey(q) in ("vacuum", "vacuum_broken") for q in s_.get("props") or []), (n_, "kein Bodenstaubsauger als Requisite", s_.get("props"))
            assert s_.get("shot") != "insert", (n_, "kein Einschub auf ein Gerät vor leerem Grund")
            if n_ != 7:
                assert any(k_ in ("robovac", "robovac_cat") for k_ in ks), (n_, "der Saugroboter ist im Bild", ks)
        assert "robovac" not in kinds(sc[7]), "auf den Balkon verbannt: ohne Sauger im Satz steht er nicht daneben"
        assert kinds(sc[5]) == ["robovac_cat"] and kinds(sc[6]) == ["robovac_cat"], (kinds(sc[5]), kinds(sc[6]), "die Katze fährt auf dem Sauger")
        assert (sc[5]["actors"][0]["pos"] < sc[5]["actors"][0]["to"]) != (sc[6]["actors"][0]["pos"] < sc[6]["actors"][0]["to"]), "zweimal Taxi: einmal nach rechts, einmal nach links"
        pk3 = [stage._pkey(q) for q in sc[3].get("props") or []]
        assert "robodock" in pk3 and "toymouse" in pk3 and sc[3]["actors"][-1]["action"] == "sleep", (pk3, sc[3]["actors"])
        cat4, vac4 = sc[4]["actors"][0], sc[4]["actors"][1]
        assert stage._x(cat4["to"], 0) > stage._x(vac4["to"], 0) + 200, ("die Katze flieht voraus", cat4, vac4)
        assert str(sc[6]["overlay"].get("unit")) == "METER", sc[6].get("overlay")                     # nicht „300 DREIHUNDERT METER“
        assert stage.poster_hero(topic_, sc, cast_, []) == "robovac"
        one = stage.direct([{"text": "Mein Staubsauger steht im Flur.", "place": "hallway", "props": ["vacuum"], "actors": [A("du", "point")]}], [(0, 4)], "Putzen", "fakten", "")
        assert any(stage._pkey(q) == "vacuum" for q in one[0].get("props") or []), "ein gewöhnlicher Staubsauger bleibt ein Bodenstaubsauger"
        for k_, act_, mood_ in (("robovac", "idle", ""), ("robovac", "run", "angry"), ("robovac", "sleep", ""), ("robovac", "shake", "sad"), ("robovac_cat", "walk", "happy")):
            for f_ in (1, -1):
                im_ = extras.creature(k_, 1.1, f_, 0.0, mood_, 1.0, act_)[0]
                bb_ = im_.getbbox()
                assert bb_ and bb_[2] - bb_[0] > 380 and bb_[0] > 0 and bb_[2] < im_.width, (k_, act_, f_, bb_, "Saugroboter ganz gezeichnet, nichts abgeschnitten")
                if k_ == "robovac" and act_ == "idle":
                    assert bb_[3] - bb_[1] < 260, ("flache Scheibe, kein stehender Roboter", bb_)
        top_v = extras.creature("robovac", 1.1, 1, 0.0, "", 1.0, "walk")[0].getbbox()[1]
        top_c = extras.creature("robovac_cat", 1.1, 1, 0.0, "happy", 1.0, "walk")[0].getbbox()[1]
        assert top_v - top_c > 120, ("die Katze sitzt sichtbar auf dem Sauger", top_v, top_c)
        assert frame(sc[5], cast_, 1.5).size == (1080, 1920)
        lay = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        for k_ in ("robodock", "toymouse"):
            extras.draw_prop(lay, k_, 540, 1.0)
            assert lay.getbbox(), k_
    check("Video 295: Saugroboter als flache Scheibe mit Gesicht, Katze fährt Taxi, Ladestation und Plüschmaus, kein KI-Kästchen", _robovac295)
    def _stall303():
        """Prüfung 5.12.2026 (Video 303 „Foodtruck vs. Imbissbude“): jeder steht an seinem Stand, Burger und Currywurst sind zu sehen, „Gewinn“ ist kein Jubel."""
        A = lambda i, act="talk", emo="happy", **k: dict({"id": i, "action": act, "emotion": emo, "pos": "center"}, **k)   # noqa: E731
        T = [("Foodtruck oder Imbissbude: Wer hat am Monatsende mehr Geld in der Kasse?", [A("tom"), A("lisa")], ["foodtruck", "pommesbude"], "street", ""),
             ("Rechnen wir ein Beispiel: Foodtruck-Chef Tom gegen Imbiss-Besitzerin Lisa.", [A("tom"), A("lisa")], [], "restaurant", ""),
             ("Tom verkauft seinen Burger für zwölf Euro.", [A("tom", "sit")], ["pizza"], "gasstation", ""),
             ("An einem Festivaltag gehen bei ihm hundert Burger über die Theke.", [A("tom")], ["foodtruck"], "street", "queue"),
             ("Aber nach Abzug der Standgebühr bleiben ihm nur drei Euro Gewinn.", [A("tom", "think", "worried")], ["money"], "street", ""),
             ("Lisa nimmt für ihre Currywurst mit Pommes nur sechs Euro.", [A("lisa")], ["döner"], "supermarket", ""),
             ("Bei Regen bleiben die Gäste weg.", [], ["foodtruck"], "street", ""),
             ("Am Monatsende gewinnt also die Imbissbude.", [A("lisa", "jump")], ["pommesbude"], "restaurant", "cheer"),
             ("Mehr Geld oder mehr freie Tage: Welchen Laden würdest du aufmachen?", [A("tom"), A("lisa")], [], "office", "")]
        cast_ = {"tom": {"shirt": "schwarz", "hat": "cap", "gender": "m"}, "lisa": {"shirt": "rot", "hair": "ponytail", "gender": "w"}}
        sc = [{"text": x, "actors": a_, "props": list(p_), "place": pl, "crowd": cr, "mood": "calm", "time": "day", "weather": "rain" if "Regen" in x else ""} for x, a_, p_, pl, cr in T]
        tm, t0 = [], 0.0
        for s_ in sc:
            tm.append((t0, t0 + 4.0))
            t0 += 4.0
        topic_ = "Foodtruck gegen Imbissbude Foodtruck gegen Imbissbude: Wer verdient mehr?"
        assert stage.stall_story(sc, topic_) == ["truck", "booth"]
        assert not stage.stall_story([{"text": "Im Imbiss um die Ecke gibt es Pommes."}], "Fünf Fakten über Pommes"), "ein Imbiss allein ist kein Stand-Duell"
        stage.direct(sc, tm, topic_, "vergleich", "cartoon", cast_)
        pk = lambda s_: [stage._pkey(q).replace("lib_", "") for q in s_.get("props") or []]   # noqa: E731
        ids = lambda s_: [str(a_.get("id")) for a_ in s_.get("actors") or [] if isinstance(a_, dict)]   # noqa: E731
        hold = lambda s_, i: next((str(a_.get("hold") or "") for a_ in s_["actors"] if a_.get("id") == i), "")   # noqa: E731
        for n_ in (0, 1, 8):
            assert sc[n_].get("shot") == "graphic" or (ids(sc[n_]) == ["tom", "lisa"] and hold(sc[n_], "tom") == "burger" and hold(sc[n_], "lisa") == "currywurst"
                                                       and stage.places.resolve(stage.backdrop(sc[n_])) == "street"), (n_, sc[n_].get("place"), ids(sc[n_]))
        for n_ in (2, 3, 4, 6):
            assert pk(sc[n_])[0] == "foodtruck" and ids(sc[n_])[0] == "tom" and stage.places.resolve(stage.backdrop(sc[n_])) == "street", (n_, pk(sc[n_]), ids(sc[n_]), sc[n_].get("place"))
        assert hold(sc[2], "tom") == "burger" and "pizza" not in pk(sc[2]) and sc[2]["actors"][0]["action"] != "sit", "Tom hält am Foodtruck den Burger hoch"
        assert ids(sc[3])[1:] == ["_kunde1", "_kunde2"], "Kunden stehen am Foodtruck an"
        assert not sc[4].get("crowd") and ids(sc[4]) == ["tom"] and sc[4]["actors"][0]["emotion"] == "worried", ("„nur drei Euro Gewinn“: niemand jubelt", sc[4].get("crowd"), sc[4]["actors"])
        assert pk(sc[5])[0] == "pommesbude" and hold(sc[5], "lisa") == "currywurst" and "döner" not in pk(sc[5]) and stage.places.resolve(stage.backdrop(sc[5])) == "street"
        assert ids(sc[6]) == ["tom"] and sc[6]["actors"][0]["emotion"] in ("sad", "worried") and sc[6].get("weather") == "rain", "bei Regen steht Tom allein und traurig am Stand"
        assert pk(sc[7])[0] == "pommesbude" and ids(sc[7]) == ["lisa"] and stage.places.resolve(stage.backdrop(sc[7])) == "street", "die Bude steht nicht im Gastraum"
        import re as _re
        rx_ = stage.MOOD_HINTS[1][0]
        assert not _re.search(rx_, "bleiben ihm nur drei euro gewinn netto") and not _re.search(rx_, "umsatz ist kein gewinn") and _re.search(rx_, "am ende gewinnt die bude") and _re.search(rx_, "sie hat gewonnen")
        for n_ in (0, 2, 3, 5, 6, 7):
            assert frame(sc[n_], cast_, 1.5).size == (1080, 1920)
        from PIL import Image as Image_
        for k_ in ("foodtruck", "foodtruck_closed", "burger", "currywurst"):
            lay2 = Image_.new("RGBA", (1080, 1920), (0, 0, 0, 0))
            extras.draw_prop(lay2, k_, 540, 1.0)
            bb_ = lay2.getbbox()
            assert bb_ and bb_[0] > 0 and bb_[2] < 1080, (k_, bb_, "ganz gezeichnet")
        import tempfile
        from pathlib import Path as Path_
        with tempfile.TemporaryDirectory() as td_:                 # Video 304: die Kamera schnitt Tom am linken Rand und das Fahrerhaus ab
            still_ = Path_(td_) / "s.png"
            stage.render_scene(dict(sc[4]), cast_, 1.2, Path_(td_) / "s.mp4", (), 0.0, still_)
            if still_.exists():
                px_ = Image_.open(still_).convert("RGB")
                edge_ = sum(1 for y_ in range(900, 1250, 10) if sum(px_.getpixel((2, y_))) < 150)
                assert edge_ < 6, ("Figur am linken Bildrand angeschnitten", edge_)
        assert extras.held_key("burger") == "prop:burger" and extras.held_key("currywurst") == "prop:currywurst"
        g_ = graphics.clean({"type": "compare", "kicker": "GEWINN IM MONAT", "left": "TOM", "right": "LISA", "value": "3000 €", "sub": "4500 €"})
        assert g_ and graphics.frame(g_, 2.0, 4.0, "").size == (1080, 1920)
    check("Video 303: Foodtruck und Imbissbude – jeder an seinem Stand, Burger und Currywurst in der Hand, Kunden stehen an, Gewinn ist kein Jubel", _stall303)

    def _ausbau0612():                                           # Ausbau 6.12.2026: Tunnel durch die Erde (Orte, Schaubild, Vakuumpumpe, Hitzeschutzanzug, Regie); pokal von Hand gezeichnet
        from .. import main
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        words = ("schutzkleidung", "vakuum", "erdmantel", "erdmittelpunkt", "tunnel", "pokal", "daumen", "erdkern", "vakuumpumpe")
        assert not [w for w in words if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in words if not main.known_thing(w)])
        assert not sh["pokal"].get("auto") and "cup" not in sh["pokal"]["aliases"], "Pokal von Hand gezeichnet, ohne den Alias cup (das ist der Kaffeebecher in der Hand)"
        key_ = library.LIB["pokal"]["key"]
        assert frame({"place": "livingroom", "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox() and frame({"shot": "insert", "props": [{"type": key_}]}).getbbox()
        for pl_ in stage.SHAFTS:
            assert pl_ in places.PLACES and places.background(pl_).size == (1080, 1920), pl_
            for md_ in ("", "fall", "fast", "air", "up", "still", "unsinn"):
                for t_ in (0.0, 1.3, 7.7):
                    assert frame({"place": pl_, "_shaft": md_, "float": "float", "aloft": True, "actors": [{"id": "du", "action": "float"}]}, None, t_).size == (1080, 1920)
        assert places.resolve("erdmantel") == "earthmantle" and places.resolve("Erdmittelpunkt") == "earthcore" and places.resolve("tunnel durch die erde") == "earthtunnel"
        assert places.resolve("u-bahn-tunnel") != "earthtunnel", "ein beliebiger Tunnel ist nicht der Schacht durch die Erde"
        for sub_ in graphics.EARTH_SUBS + ("", "quatsch"):
            g_ = graphics.clean({"type": "earth", "sub": sub_, "text": "6000 Grad", "kicker": "Im Inneren"})
            assert g_, sub_
            for t_ in (0.0, 0.2, 1.0, 2.6, 6.0):
                assert graphics.frame(g_, t_, 4.5, "").size == (1080, 1920)
        assert "airpump" in extras.PROPS and extras.prop_fit("vakuumpumpe") and extras.PROP_ALIASES.get("vakuum") == "airpump"
        for t_ in (0.0, 0.4, 1.3, 5.0):
            assert frame({"place": "park", "actors": [{"id": "du", "pos": 250}], "props": [{"type": "airpump", "pos": 700}]}, None, t_).getbbox()
        assert frame({"shot": "insert", "props": [{"type": "airpump"}]}).getbbox()
        lk_ = rig.Look.from_spec({"shirt": "orange", "outfit": "heatsuit", "skin": "hell"})
        assert lk_.outfit == "heatsuit"
        a_ = stage._prepare({"place": "earthmantle", "actors": [{"id": "du", "action": "float", "_outfit": "heatsuit"}]}, {"du": {"shirt": "orange"}})[3][0]
        assert a_["look"].outfit == "heatsuit" and a_["look"].hat == "helmet", ("Hitzeschutzanzug mit Helm", a_["look"])
        im_a = rig.draw(lk_, rig.pose_at("idle", 0.5, 3.0, "", 0.0, 0.0)[0], 1, 1.0)[0].convert("RGB")
        im_b = rig.draw(rig.Look.from_spec({"shirt": "orange", "skin": "hell"}), rig.pose_at("idle", 0.5, 3.0, "", 0.0, 0.0)[0], 1, 1.0)[0].convert("RGB")
        silver_ = lambda im: sum(1 for p in im.resize((90, 160)).getdata() if abs(p[0] - p[1]) < 14 and abs(p[1] - p[2]) < 22 and 140 < p[0] < 245)      # noqa: E731
        assert silver_(im_a) > silver_(im_b) + 150, ("der Anzug ist silbern, kein oranger Pulli", silver_(im_a), silver_(im_b))
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Ein Loch quer durch die Erde graben?", "place": "fields", "backdrop": {"sky": "day", "ground": "grass", "elements": ["hills"]}, "props": ["erdloch"], "actors": [A("look_around", emotion="shocked")]},
             {"text": "Und das Beste kommt gleich, denn die Physik dahinter ist absolut verrückt.", "place": "space", "shot": "graphic", "graphic": {"type": "distance", "value": "12.742 km", "left": "START", "right": "ZIEL"}, "actors": []},
             {"text": "Schon nach wenigen Kilometern scheitert dein Bohrer an extrem heißen Gesteinsschichten.", "place": "cave", "props": ["bohrer"], "shot": "event", "actors": []},
             {"text": "Im Erdmantel herrschen nämlich brutale Temperaturen von über eintausend Grad Celsius.", "see": "Der Kerl schwitzt extrem in einer Schutzkleidung", "place": "cave", "props": ["schutzkleidung"], "shot": "close", "weather": "heat", "actors": [A("shiver", emotion="scared")]},
             {"text": "Im inneren Kern steigen die Werte sogar auf extrem heiße sechstausend Grad an.", "place": "cave", "shot": "graphic", "graphic": {"type": "counter", "label": "KERNTEMPERATUR", "value": 6000, "unit": "°C"}, "actors": []},
             {"text": "Angenommen du besitzt ein unzerstörbares Schutzschild und springst trotzdem hinein.", "place": "cave", "actors": [A("fall", emotion="happy")]},
             {"text": "Falsch, denn ohne Evakuierung bremst die Luft im Tunnel deinen freien Fall stark ab.", "place": "cave", "weather": "wind", "actors": [A("shake", emotion="scared")]},
             {"text": "Aber was passiert, wenn wir das gesamte Loch vorher evakuieren?", "place": "cave", "shot": "event", "actors": []},
             {"text": "Im Vakuum rast du ungebremst mit Höchstgeschwindigkeit in die Tiefe.", "place": "cave", "actors": [A("fall", emotion="shocked")]},
             {"text": "Nach etwa einundzwanzig Minuten erreicht deine Reise den eigentlichen Erdmittelpunkt.", "place": "cave", "shot": "insert", "props": ["speedometer"], "overlay": {"type": "card", "text": "21 MINUTEN"}, "actors": []},
             {"text": "Hier wiegst du plötzlich absolut gar nichts mehr und bist schwerelos.", "place": "cave", "actors": [A("float", emotion="happy")]},
             {"text": "Doch dein Schwung schießt dich einfach direkt weiter nach oben.", "place": "cave", "actors": [A("jump", emotion="shocked")]},
             {"text": "Die Gravitation bremst dich auf der anderen Seite wieder ab.", "place": "worldmap", "shot": "graphic", "graphic": {"type": "compare", "left": "TEMPO START", "right": "TEMPO ZIEL", "value": "28.000 km/h", "sub": "0 km/h"}, "actors": []},
             {"text": "Nach insgesamt zweiundvierzig Minuten kommst du am Ende genau zum Stillstand.", "place": "beach", "backdrop": {"sky": "day", "ground": "sand", "elements": ["palms"]}, "props": ["erdloch"], "actors": [A("blink", emotion="happy")]},
             {"text": "Wenn dich dort niemand festhält, fällst du endlos hin und her.", "place": "space", "shot": "graphic", "graphic": {"type": "timer", "value": "00:42:00", "kicker": "ENDLOSE SCHLEIFE"}, "actors": []},
             {"text": "Die Erdrotation lässt dich außerdem seitlich gegen die Wände krachen.", "place": "cave", "shot": "close", "actors": [A("shocked", emotion="scared")]}]
        cast_ = {"du": {"shirt": "orange", "hat": "helmet", "hair": "curly", "gender": "m", "skin": "weiß"}}
        topic_ = "Was wäre, wenn du versuchst, ein Loch quer durch die Erde zu graben? Erde durchbohren: Was passiert, wenn du durch die Erde fällst?"
        assert stage.earth_story(T, topic_)
        stage.direct(T, [(i * 4.5, i * 4.5 + 4.5) for i in range(len(T))], topic_, "whatif", "", cast_)
        pl = lambda n: "bd" if isinstance(stage.backdrop(T[n]), dict) else places.resolve(stage.backdrop(T[n]))      # noqa: E731
        gf = lambda n: (T[n].get("graphic") or {}).get("sub") if T[n].get("shot") == "graphic" and (T[n].get("graphic") or {}).get("type") == "earth" else None      # noqa: E731
        assert pl(0) == "bd" and gf(0) is None, "erstes Bild: die Wiese mit dem Loch bleibt"
        assert gf(1) == "tunnel", ("Satz 2: Schnitt durch die Erde mit Schacht statt der weggefallenen Entfernungs-Grafik", T[1].get("shot"), T[1].get("graphic"))
        assert pl(2) == "cave", ("der Bohrer scheitert in der Höhle, wie das Drehbuch es will", pl(2))
        assert pl(3) == "earthmantle" and T[3]["actors"][0].get("_outfit") == "heatsuit" and not T[3].get("props"), ("Erdmantel: Figur im Hitzeschutzanzug, kein loses Ding", pl(3), T[3]["actors"], T[3].get("props"))
        assert gf(4) == "core" and "6000" in str(T[4]["graphic"].get("text")), ("Kern-Temperatur am Schnitt durch die Erde", T[4].get("graphic"))
        assert pl(5) == "earthtunnel" and T[5].get("float") == "float" and T[5].get("_shaft") == "fall", ("Sprung: freier Fall im Schacht", pl(5), T[5].get("_shaft"))
        assert pl(6) in stage.SHAFTS and T[6].get("_shaft") == "air" and not T[6].get("weather"), ("Luft bremst", pl(6), T[6].get("_shaft"))
        assert pl(7) == "bd" and sorted(stage._pkey(q) for q in T[7]["props"])[0] == "airpump" and len(T[7]["props"]) == 2 and not T[7].get("float"), ("Evakuieren: Vakuumpumpe am Loch an der Oberfläche", pl(7), T[7].get("props"))
        assert pl(8) in stage.SHAFTS and T[8].get("_shaft") == "fast" and not T[8].get("props"), ("im Vakuum ungebremst", T[8].get("_shaft"), T[8].get("props"))
        assert gf(9) == "center" and "21" in str(T[9]["graphic"].get("text")), ("Erdmittelpunkt erreicht: Punkt fällt bis zur Mitte", T[9].get("graphic"))
        assert pl(10) == "earthcore" and T[10].get("_shaft") == "still" and not T[10].get("props"), ("schwerelos am Erdmittelpunkt, ohne Stuhl und Kaffeetasse", pl(10), T[10].get("props"))
        assert pl(11) in stage.SHAFTS and T[11].get("_shaft") == "up", ("Schwung nach oben", T[11].get("_shaft"))
        assert gf(12) == "fall" and gf(14) == "swing", ("Abbremsen und Pendeln als Schaubild", gf(12), gf(14))
        assert pl(13) == "bd", "Ankunft am Strand bleibt"
        assert pl(15) in stage.SHAFTS and T[15]["actors"][0].get("pos") in (330, 750), ("kracht gegen die Wand: dicht an der Schachtwand", T[15]["actors"])
        for n in range(len(T)):
            assert not (n and gf(n) and gf(n - 1)), ("nie zwei Erd-Schaubilder hintereinander", n)
            for a in T[n].get("actors") or []:
                assert pl(n) not in stage.SHAFTS or str(a.get("action")) == "float", ("im Schacht steht und läuft niemand", n, a)
            for t_ in (0.1, 1.3):
                assert frame(T[n], cast_, t_).getbbox()
        N = [{"text": "Im Erdmantel ist das Gestein zäh wie Honig.", "place": "erdmantel", "actors": [A("walk", to="offright")], "props": ["box"]},
             {"text": "Der Tunnel unter der Stadt ist zehn Kilometer lang.", "place": "street", "actors": [A("talk")]},
             {"text": "Im Vakuum des Weltalls hört dich niemand.", "place": "space", "actors": [A("talk")]}]
        stage.direct(N, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(N))], "Fünf Fakten über unseren Planeten", "fakten")
        assert not stage.earth_story(N, "Fünf Fakten über unseren Planeten")
        assert places.resolve(stage.backdrop(N[0])) == "earthmantle" and N[0].get("float") == "float" and all(a.get("action") == "float" and not a.get("to") for a in N[0]["actors"]) and not N[0].get("props"), ("auch ohne Erd-Regie: im Schacht schwebt die Figur", N[0])
        assert places.resolve(stage.backdrop(N[1])) not in stage.SHAFTS and not [q for q in N[2].get("props") or [] if stage._pkey(q) == "airpump"], "Straßentunnel und Vakuum des Alls bleiben, wie sie sind"
    check("Ausbau 6.12.: Tunnel durch die Erde (Schacht, Erdmantel, Erdmittelpunkt, Schaubild, Vakuumpumpe, Hitzeschutzanzug), Pokal", _ausbau0612)

    def _pruef306():                                             # Prüfung 6.12.2026, Video 306 „Erde durchbohren“: Zeile des Schaubilds hinter den Untertiteln, Stempel quer über dem Kopf der schwebenden Figur
        from PIL import ImageChops
        for g_ in ({"type": "earth", "sub": "core", "text": "6000 Grad"}, {"type": "earth", "sub": "center", "text": "21 Minuten"}):
            a_ = graphics.frame(graphics.clean(g_), 2.6, 4.5, "").convert("RGB")
            b_ = graphics.frame(graphics.clean({k: v for k, v in g_.items() if k != "text"}), 2.6, 4.5, "").convert("RGB")
            box = ImageChops.difference(a_.crop((0, 1150, 1080, 1920)), b_.crop((0, 1150, 1080, 1920))).getbbox()
            assert box and 1150 + box[3] <= 1306, ("die Zeile unter der Erde endet über den Untertiteln (ab etwa 1310)", g_["text"], box and 1150 + box[3])
        assert graphics.TEXT_Y + 64 + 26 <= 1306
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Ein Loch quer durch die Erde graben?", "place": "fields", "props": ["erdloch"], "actors": [A("look_around")]},
             {"text": "Schon nach wenigen Kilometern scheitert dein Bohrer an extrem heißen Gesteinsschichten.", "place": "cave", "weather": "steam", "props": ["bohrer"], "actors": [A("think")]},
             {"text": "Angenommen du besitzt ein unzerstörbares Schutzschild und springst trotzdem hinein.", "place": "cave", "actors": [A("fall")], "overlay": {"type": "stamp", "text": "SCHUTZSCHILD", "color": "purple"}},
             {"text": "Falsch, denn die Luft im Tunnel bremst deinen freien Fall stark ab.", "place": "cave", "actors": [A("shake")], "overlay": {"type": "card", "text": "LUFTREIBUNG"}},
             {"text": "Aber was passiert, wenn wir vorher die gesamte Luft aus dem Loch absaugen?", "place": "cave", "actors": []},
             {"text": "Im Vakuum rast du ungebremst mit Höchstgeschwindigkeit in die Tiefe.", "place": "cave", "actors": [A("fall")]}]
        topic_ = "Was wäre, wenn du versuchst, ein Loch quer durch die Erde zu graben?"
        stage.direct(T, [(i * 4.5, i * 4.5 + 4.5) for i in range(len(T))], topic_, "whatif", "", {"du": {"shirt": "orange"}})
        assert not T[1].get("weather"), ("kein Dampf quer über dem Gesicht, wenn der Bohrer scheitert", T[1].get("weather"))
        for n in (2, 3):
            assert not T[n].get("overlay") or T[n].get("_ov_low") == 3, ("im Schacht steht die Einblendung ganz oben, über der schwebenden Figur", n, T[n].get("overlay"), T[n].get("_ov_low"))
        assert T[2].get("overlay") and T[2].get("_ov_low") == 3 and T[2]["overlay"].get("type") == "card" and "SCHUTZSCHILD" in str(T[2]["overlay"].get("text")).upper(), ("SCHUTZSCHILD bleibt, steht oben und ist dort eine Karte (der Stempel schrumpfte auf Briefmarkengröße, Video 307)", T[2].get("overlay"), T[2].get("_ov_low"))
        E = [dict(T0) for T0 in ({"text": "Ein Loch quer durch die Erde graben?", "place": "fields", "props": ["erdloch"], "actors": [A("look_around")]},
                                 {"text": "Angenommen du springst trotzdem hinein.", "place": "cave", "actors": [A("fall")]},
                                 {"text": "Ohne Schutzschild würdest du allerdings niemals lebend auf der anderen Seite ankommen.", "place": "cave", "actors": [A("float", emotion="sad", emote="?")]})]
        stage.direct(E, [(i * 4.5, i * 4.5 + 4.5) for i in range(len(E))], topic_, "whatif", "", {"du": {"shirt": "orange"}})
        assert E[2]["actors"] and E[2]["actors"][0].get("emotion") == "scared" and E[2]["actors"][0].get("emote") != "?", ("niemals lebend ankommen: erschrocken, kein Fragezeichen", E[2]["actors"])
        assert [q for q in T[4].get("props") or [] if stage._pkey(q) == "airpump"], ("„Luft aus dem Loch absaugen“: Vakuumpumpe am Loch", T[4].get("props"))
        assert T[5].get("_shaft") == "fast", ("nach dem Absaugen: ungebremst", T[5].get("_shaft"))
        assert stage._card_lines("42 MINUTEN GESAMT") == 2 and stage._card_lines("LUFTREIBUNG") == 1
    check("Prüfung 6.12. (306): Zeile unter dem Erd-Schnitt über den Untertiteln, Einblendung im Schacht ganz oben, kein Dampf vor dem Gesicht", _pruef306)

    def _pruef309():                                             # Prüfung 6.12.2026, Video 309 „Mein Wecker liest meinen Browserverlauf vor“
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Mein neuer Wecker liest jeden Morgen meinen Browserverlauf vor.", "place": "bedroom", "props": ["wecker", "table"], "actors": [A("shocked")]},
             {"text": "Guten Morgen, du hast gestern um drei Uhr nachts nach Katzen in Pullovern gesucht.", "place": "bedroom", "time": "night", "props": ["wecker"],
              "backdrop": {"sky": "night", "ground": "road", "elements": []}, "actors": [A("shocked", emotion="shocked")]},
             {"text": "Warum kaufst du im Internet dreißig Dosen billigen Bohneneintopf?", "place": "kitchen", "props": ["cans", "table"], "actors": [A("talk")]},
             {"text": "Meine Mutter hat bereits dreimal angerufen und fragt nach meiner mentalen Gesundheit.", "place": "livingroom", "props": ["sofa"], "actors": [A("sit", emotion="worried")]},
             {"text": "Gestern Abend habe ich versucht, das WLAN Kabel mit einer Schere durchzuschneiden.", "place": "office", "props": ["scissors", "router"], "actors": [A("talk", emotion="angry")]},
             {"text": "Der Wecker hat einfach die Polizei gerufen und behauptet, ich sei ein Cyberterrorist.", "place": "hallway", "props": ["wecker", "phone"], "actors": [A("shocked")]},
             {"text": "Jetzt sitze ich im Flur, trinke kalten Kaffee aus einer Tasse und warte auf das SEK.", "place": "hallway", "props": ["cup"], "actors": [A("sit", emotion="sad")], "overlay": {"type": "tag", "text": "FLUR"}},
             {"text": "Das Gerät steht drinnen auf dem Nachttisch und zählt laut den Countdown bis zum Zugriff.", "place": "bedroom", "props": ["wecker", "table"], "actors": [A("cower", emotion="scared")]},
             {"text": "Ich habe mir einen intelligenten Wecker gekauft, der mich morgens weckt.", "place": "bedroom", "props": ["wecker"], "actors": [A("talk", emotion="happy")]}]
        stage.direct(T, [(i * 4.2, i * 4.2 + 4.2) for i in range(len(T))], "Ich habe mir einen Wecker gekauft, der mir jeden Morgen meinen Browser-Verlauf vorliest Mein Wecker liest meinen Browserverlauf vor", "comedy", "cartoon", {"du": {"shirt": "blau"}, "wecker": {"kind": "wecker"}})
        kinds = lambda sc: [str(a.get("kind") or "") for a in sc.get("actors") or [] if isinstance(a, dict)]      # noqa: E731
        me = lambda sc: next((a for a in sc.get("actors") or [] if isinstance(a, dict) and not a.get("kind")), {})      # noqa: E731
        assert stage.backdrop(T[1]) == "bedroom" and T[1].get("time") != "night" and T[1].get("shot") != "insert" and "wecker" in kinds(T[1]), ("„Guten Morgen, du hast gestern …“: der Wecker spricht am Morgen im Schlafzimmer", T[1].get("time"), T[1].get("shot"), kinds(T[1]), stage.backdrop(T[1]))
        assert T[2].get("shot") != "graphic" or (T[2].get("graphic") or {}).get("type") != "question", ("lange Warum-Frage mit Dosen: kein Fragezeichen-Schaubild", T[2].get("graphic"))
        assert stage.auto_graphic("Warum ist das so?")["type"] == "question"
        assert not any(str(a.get("id")) == "mama" for a in T[3]["actors"]) and me(T[3]).get("hold") == "call", ("Mutter hat angerufen: sie steht nicht im Zimmer, die Figur telefoniert", T[3]["actors"])
        assert me(T[4]).get("hold") == "scissors" and not [q for q in T[4].get("props") or [] if stage._pkey(q) == "scissors"], ("mit der Schere schneiden: Schere in der Hand", T[4].get("actors"), T[4].get("props"))
        assert extras.held_key(me(T[5]).get("hold")) not in ("phone", "call") and not [q for q in T[5].get("props") or [] if extras.held_key(stage._pkey(q)) in ("phone", "call")], ("der Wecker ruft die Polizei: die Figur hält kein Handy", T[5].get("actors"), T[5].get("props"))
        assert not T[6].get("overlay"), ("Schild FLUR im Flur entfällt", T[6].get("overlay"))
        assert me(T[6]).get("hold"), ("trinkt aus der Tasse: Tasse in der Hand", T[6].get("actors"), T[6].get("props"))
        assert kinds(T[7]) == ["wecker"], ("„steht drinnen auf dem Nachttisch“: der Wecker allein", T[7].get("actors"))
        assert "wecker" in kinds(T[8]) and "wecker" not in str(me(T[8]).get("hold") or "") and str(me(T[8]).get("hold") or "") != "clock", ("kein zweiter Wecker in der Hand", T[8].get("actors"))
        frame({"place": "bedroom", "shot": "", "props": [], "actors": [A("shocked")]})
    check("Prüfung 6.12. (309): Wecker spricht in wörtlicher Rede, Mutter am Telefon, Schere/Tasse in der Hand, kein Schild mit dem Ort, kein leerer Baukasten im Zimmer", _pruef309)

    def _pruef311():                                             # Prüfung 6.12.2026, Video 311 „Diese unheimliche Nummer schickt dir einen Countdown“
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Drei Uhr zwölf. Dein Handy vibriert. Eine fremde Nummer schickt dir einen unheimlichen Countdown.", "place": "schlafzimmer", "time": "night", "props": ["display", "clock"], "actors": [A("sleep")]},
             {"text": "Du hältst es für einen dummen Streich und willst die Zeilen sofort löschen.", "place": "schlafzimmer", "time": "night", "props": ["display"], "actors": [A("think", emotion="worried", hold="phone")]},
             {"text": "Aber die nächste Nachricht beweist, dass der Absender in deiner Wohnung steht.", "place": "schlafzimmer", "time": "night", "props": ["display"], "actors": [A("shocked", emotion="scared", emote="!", hold="phone")]},
             {"text": "Anweisung eins: Schraube sofort jede Lampe heraus, doch was lauert danach im Schatten?", "place": "livingroom", "time": "night", "props": ["chair"], "actors": [A("point", emotion="worried")]},
             {"text": "Der nächste Text befiehlt dir, genau dreihundert Konservendosen aufzustapeln.", "place": "kitchen", "time": "night", "props": ["cans", "table"], "actors": [A("shake")],
              "status": "DOSEN: 300", "overlay": {"type": "counter", "label": "KONSERVEN", "value": 300}},
             {"text": "Dein Nachbar wird langsam misstrauisch und beobachtet dich auf dem Flur.", "place": "flur", "time": "night", "actors": [{"id": "nachbar", "action": "think", "emotion": "angry", "pos": "left"}]},
             {"text": "Der letzte Tag. Die Frist läuft ab und die Spannung zerreißt dich.", "place": "flur", "time": "night", "shot": "graphic", "graphic": {"type": "chapter", "value": "1", "text": "1 TAG ÜBRIG"}, "actors": []},
             {"text": "Mit zitternden Händen hebelst du eine knarzende Dielenplanke im Flur hoch.", "place": "flur", "time": "night", "props": ["schraubenzieher"], "actors": [A("tremble", emotion="scared")]},
             {"text": "Ein blendend helles Licht bricht plötzlich von ganz tief unten hervor.", "place": "flur", "time": "night", "shot": "event", "actors": [A("shocked", emotion="shocked")], "overlay": {"type": "card", "text": "HELLER ALS SONNE"}},
             {"text": "Du blickst in den Spalt und auf dem Handy erscheint eine letzte Zeile.", "place": "flur", "time": "night", "props": ["display"], "actors": [A("pupils", emotion="shocked", hold="phone")]},
             {"text": "Erschrocken starrst du auf den Bildschirm und hörst wieder ein bekanntes Geräusch.", "place": "schlafzimmer", "time": "night", "props": ["display"], "actors": [A("freeze", emotion="shocked", hold="phone")]}]
        stage.direct(T, [(i * 4.6, i * 4.6 + 4.6) for i in range(len(T))], "Eine unbekannte Nummer schickt dir einen Countdown und befiehlt dir, jede Lampe in deiner Wohnung herauszuschrauben Diese unheimliche Nummer schickt dir einen Countdown",
                     "nachricht", "noir", {"du": {"shirt": "grau"}, "nachbar": {"shirt": "braun"}})
        keys = lambda sc: [stage._pkey(q) for q in sc.get("props") or []]      # noqa: E731
        me = lambda sc: next((a for a in sc.get("actors") or [] if isinstance(a, dict) and not a.get("kind")), {})      # noqa: E731
        assert "phone_floor" in keys(T[0]), ("„Dein Handy vibriert“ neben dem Schlafenden: das Handy liegt leuchtend im Bild", keys(T[0]), T[0].get("actors"))
        assert places.resolve(stage.backdrop(T[1])) == "bedroom", ("„Zeilen löschen“ ist kein Feuerwehr-Einsatz auf der Straße", stage.backdrop(T[1]))
        assert stage._hint("Die Feuerwehr muss den Brand löschen.") == "street"
        assert places.resolve(stage.backdrop(T[2])) == "bedroom" and me(T[2]).get("emotion") == "scared", ("„in deiner Wohnung steht“: bleibt im Schlafzimmer, die Angst bleibt", stage.backdrop(T[2]), me(T[2]))
        assert keys(T[3]) == ["lamp_bulb"] and me(T[3]).get("action") == "point", ("Lampe herausschrauben: Figur dreht die Birne aus der Lampe", keys(T[3]), me(T[3]))
        assert keys(T[4]) == ["cans_wall"] and not T[4].get("status"), ("dreihundert Dosen aufstapeln: hoher Stapel, keine doppelte Zeile oben rechts", keys(T[4]), T[4].get("status"))
        assert [a.get("id") for a in T[6].get("actors") or []] in ([], ["du"]), ("nach der Kapitelkarte kommt die Hauptfigur, nicht der Nachbar", T[6].get("actors"))
        assert keys(T[7]) == ["floorgap"] and T[7].get("shot") != "insert", ("Diele aufhebeln: Spalt im Boden", keys(T[7]), T[7].get("shot"))
        assert keys(T[8]) == ["floorgap_light"] and me(T[8]).get("id") == "du" and T[8].get("shot") != "event", ("Licht von unten: Lichtkegel aus dem Spalt, Figur im Bild", keys(T[8]), T[8].get("actors"), T[8].get("shot"))
        assert keys(T[9]) == ["floorgap_light"] and me(T[9]).get("hold") == "phone", ("Blick in den Spalt: das Licht bleibt, Handy in der Hand", keys(T[9]), me(T[9]))
        assert "display" not in keys(T[10]), ("„starrst auf den Bildschirm“ mit Handy in der Hand: kein Ständer-Display daneben", keys(T[10]))
        for sc_ in (T[3], T[4], T[7], T[8]):
            frame(sc_, {"du": {"shirt": "grau"}})
        img_a, img_b = frame(T[7], {"du": {"shirt": "grau"}}, 1.5).convert("L"), frame(T[8], {"du": {"shirt": "grau"}}, 1.5).convert("L")
        box_ = (400, 700, 1000, 1250)
        assert sum(img_b.crop(box_).resize((30, 28)).getdata()) > 1.3 * sum(img_a.crop(box_).resize((30, 28)).getdata()), "Licht aus dem Spalt: das Bild über dem Spalt ist deutlich heller als vorher"
    check("Prüfung 6.12. (311): Dielenspalt mit Licht von unten, Birne aus der Lampe drehen, Dosenstapel, Handy neben dem Bett, „löschen“/„Wohnung“ wechseln den Ort nicht, Angst bleibt im Noir-Look", _pruef311)

    def _ausbau0712():                                           # Ausbau 7.12.2026: Plan „Perioden-Fakten“ (holzstäbchen, papyrus, binde; dazu wollbausch) und die vorläufigen Zeichnungen müslischüssel, schraubenzieher, glühbirne, dielenbrett
        import re
        from .. import main
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        names_ = ("holzstäbchen", "papyrus", "binde", "wollbausch", "müslischüssel", "schraubenzieher", "glühbirne", "dielenbrett")
        assert not [w for w in names_ if not main.known_thing(w)], ("Wörter der Pläne gelten als bekannt", [w for w in names_ if not main.known_thing(w)])
        # nur die Zeichnungen dieses Ausbaus: Jedes spätere Video kann eine neue vorläufige Zeichnung anlegen (8.12.2026: „lupe“ aus Video 317) – die ersetzt der nächste Ausbau
        assert not [n for n in names_ if sh[n].get("auto")], ("keine vorläufige Zeichnung mehr", [n for n in names_ if sh[n].get("auto")])
        for n in names_:
            assert n in library.LIB and 8 <= len(sh[n]["shapes"]) <= library.MAX_SHAPES, n
            key_ = library.LIB[n]["key"]
            assert frame({"place": "livingroom", "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox() and frame({"shot": "insert", "props": [{"type": key_}]}).getbbox(), n
        assert "birne" not in sh["glühbirne"]["aliases"] and "diele" not in sh["dielenbrett"]["aliases"], "die Birne ist auch Obst, die Diele auch der Flur – beides kein Alias"
        hit = lambda t: sorted(k for pat, k in stage._lib_props() + stage.TEXT_PROPS if re.search(pat, t.lower()) and k in ("lib_binde", "lib_wollbausch", "lib_holzstaebchen", "lib_papyrus", "lib_gluehbirne"))      # noqa: E731
        assert hit("Die alten Römer wickelten bereits weiche Wolle um Holzstäbchen.") == ["lib_holzstaebchen", "lib_wollbausch"]
        assert hit("Im alten Ägypten nutzten Frauen dafür sogar Papier aus Papyrus.") == ["lib_papyrus"]
        assert hit("Viele Frauen nutzten feuchtes Waldmoos als Binde.") == ["lib_binde"] and hit("Die ersten Einwegbinden entstanden.") == ["lib_binde"]
        for t_ in ("Ich binde mir die Schuhe.", "Bäume binden Kohlendioxid.", "Binde dir ein Tuch um.", "Wir wollen mehr.", "Er sagte, er wolle das nicht.", "Diese Birne schmeckt süß."):
            assert not hit(t_), ("Tätigkeitswort bzw. Obst, kein Ding", t_, hit(t_))
    check("Ausbau 7.12.: Holzstäbchen, Wollbausch, Papyrus, Binde; Müslischüssel, Schraubenzieher, Glühbirne, Dielenbrett von Hand gezeichnet", _ausbau0712)
    def _ausbau0912():                                           # Ausbau 9.12.2026: vorläufige Zeichnung lupe (Video 317) von Hand gezeichnet; Wunsch umspannwerk (Ort substation seit der Prüfung vom 8.12.) steht in der Drehbuch-Anleitung
        import re
        from .. import main, writer
        from ..state import load
        from . import library
        sh = load("shapes.json", {})
        library.load_all(sh)
        assert main.known_thing("lupe") and main.known_thing("umspannwerk") and not sh["lupe"].get("auto"), "Lupe und Umspannwerk gelten als bekannt, die Lupe ist nicht mehr vorläufig"
        assert 8 <= len(sh["lupe"]["shapes"]) <= library.MAX_SHAPES and "magnifying glass" not in sh["lupe"]["aliases"]
        key_ = library.LIB["lupe"]["key"]
        assert frame({"place": "livingroom", "actors": [{"id": "du", "pos": 300}], "props": [{"type": key_}]}).getbbox() and frame({"shot": "insert", "props": [{"type": key_}]}).getbbox()
        hit = lambda t: [k for pat, k in stage._lib_props() if re.search(pat, t.lower()) and k == key_]      # noqa: E731
        assert hit("Der Detektiv hält eine Lupe über den Brief.") and hit("Zwei Lupen liegen auf dem Tisch.") and hit("Nimm ein Vergrößerungsglas.") and not hit("Der Akku ist leer.")
        src_ = __import__("inspect").getsource(writer)
        assert "substation (Umspannwerk" in src_ and "airport (Flughafen" in src_, "die Text-KI kennt die Orte substation und airport"
        assert frame({"place": "substation", "actors": [{"id": "du", "pos": 330}]}).getbbox()
    check("Ausbau 9.12.: Lupe von Hand gezeichnet; Umspannwerk und Flughafen in der Drehbuch-Anleitung", _ausbau0912)
    def _pruef313():                                             # Prüfung 7.12.2026, Video 313 „Perioden-Fakten“ (verworfen: Fakten falsch, Bilder am Thema vorbei)
        import re
        from .. import writer
        from ..state import load
        from . import library
        library.load_all(load("shapes.json", {}))
        assert writer.hud_checked("1800 · MITTELALTER", [{"text": "Im Mittelalter nutzten viele Frauen Moos."}, {"text": "Die alten Römer hatten Wolle."}]) == "", "Jahr in der Ecke, das niemand sagt: weg"
        assert writer.hud_checked("JAHR 1800 · ANKUNFT", [{"text": "Du landest im Jahr achtzehnhundert auf dem Markt."}]) == "JAHR 1800 · ANKUNFT"
        assert writer.hud_checked("TAG 1 · WALD", [{"text": "Du gehst los."}]) == "TAG 1 · WALD"
        assert writer.polish({"hud": "1800 · MITTELALTER", "title": "x", "description": "y", "scenes": [{"text": "Im Mittelalter gab es Moos."}]}, "")["hud"] == ""
        assert stage.spoken_number("5", "Der saugte fünfmal so viel auf wie Baumwolle.") and stage.spoken_number("3", "Das Dreifache ist möglich.")
        assert not stage.spoken_number("1", "Das passiert nur einmal im Jahr.") and not stage.spoken_number("5", "Manchmal regnet es vielfach.")
        cmp_ = {"type": "compare", "left": "BAUMWOLLE", "right": "ZELLSTOFF", "value": "1×", "sub": "5×"}
        assert not stage.unspoken_figures(cmp_, "Der saugte fünfmal so viel auf wie Baumwolle."), "„1×“ ist die Bezugsgröße, „5×“ ist gesagt"
        assert stage.unspoken_figures(dict(cmp_, sub="8×"), "Der saugte fünfmal so viel auf wie Baumwolle.") and stage.unspoken_figures({"type": "number", "value": "1×"}, "Der saugte fünfmal so viel.")
        bare = {"sky": "day", "ground": "rock", "elements": []}
        assert stage.backdrop({"place": "museum", "backdrop": dict(bare)}) == "museum" and stage.backdrop({"place": "krankenhaus", "backdrop": dict(bare)}) == "krankenhaus", "Raum mit leerem Baukasten: der Raum gilt"
        assert isinstance(stage.backdrop({"place": "wald", "backdrop": dict(bare)}), dict)
        key_ = library.LIB["stoffstreifen"]["key"]
        hit = lambda t: sorted(k for pat, k in stage._lib_props() if re.search(pat, t.lower()) and k == key_)      # noqa: E731
        assert hit("Forscher fanden dort gefaltete Stoffstreifen aus dem Mittelalter.") and hit("Leinenreste waren der Schutz von damals.") and not hit("Der Stoff ist rot.")
        assert frame({"shot": "insert", "props": [{"type": key_}]}).getbbox() and frame({"place": "altstadt", "actors": [{"id": "du", "pos": 330}], "props": [{"type": key_}]}).getbbox()
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Keine Binden, keine Tampons. Wie haben Frauen früher ihre Periode überstanden?", "place": "altstadt", "actors": [A("think")]},
             {"text": "Forscher fanden dort gefaltete Stoffstreifen aus dem Mittelalter, einer davon mit Blutspuren.", "place": "altstadt", "shot": "insert", "props": ["stoffstreifen"], "actors": []},
             {"text": "Richtig wild wird es in der Schriftrolle eines römischen Gelehrten, fast zweitausend Jahre alt.", "place": "altstadt", "shot": "insert", "props": ["papyrus"], "actors": []},
             {"text": "Der Durchbruch kam im Ersten Weltkrieg: Krankenschwestern benutzten Verbandsmaterial aus Zellstoff.", "place": "krankenhaus", "actors": [A("think")]},
             {"text": "Der saugte fünfmal so viel auf wie Baumwolle.", "place": "krankenhaus", "shot": "graphic", "graphic": dict(cmp_), "actors": []}]
        stage.direct(T, [(i * 4.5, i * 4.5 + 4.5) for i in range(len(T))], "Wie Frauen früher mit ihrer Periode umgingen Periode früher: Was Frauen wirklich benutzten", "fakten", "", {"du": {"shirt": "lila", "gender": "w"}})
        keys = lambda sc: [stage._pkey(q) for q in sc.get("props") or []]      # noqa: E731
        assert places.resolve(stage.backdrop(T[0])) == "oldtown", stage.backdrop(T[0])
        assert T[1].get("shot") == "insert" and keys(T[1]) == [key_], (T[1].get("shot"), keys(T[1]))
        assert T[2].get("shot") == "insert" and keys(T[2]) == ["lib_papyrus"], (T[2].get("shot"), keys(T[2]))
        assert T[4].get("shot") == "graphic" and (T[4].get("graphic") or {}).get("type") == "compare", ("Vergleich „fünfmal so viel“ bleibt als Balken", T[4].get("shot"), T[4].get("graphic"))
    check("Prüfung 7.12. (313): Jahr in der Ecke nur, wenn es gesagt wird; „fünfmal“ ist eine gesagte Zahl; Raum mit leerem Baukasten bleibt Raum; Stoffstreifen gezeichnet", _pruef313)
    def _pruef315():                                             # Prüfung 7.12.2026, Video 315 „Du bist nicht faul“ (verworfen: Figur stand fast nur herum, Hocker vor dem Bett, Handy bei „gute Nachricht“)
        from ..state import load
        from . import library
        library.load_all(load("shapes.json", {}))
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Du bist nicht müde. Du machst nur die falschen Dinge.", "place": "bedroom", "actors": [A("sit")], "shot": "wide"},
             {"text": "Morgens greifst du als Erstes zum Handy, noch im Bett.", "place": "bedroom", "actors": [A("sit", hold="phone")], "shot": "wide"},
             {"text": "Die gute Nachricht: Das kannst du schon morgen ändern.", "place": "livingroom", "actors": [A("think")], "shot": "close"},
             {"text": "Eine Nachricht leuchtet auf deinem Handy auf.", "place": "livingroom", "actors": [A("idle")], "shot": "wide"}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Du bist nicht müde Du bist nicht müde, du machst das Falsche", "motivation", "", {"du": {"shirt": "blau", "gender": "w"}})
        for sc in T[:2]:
            pos = sc["actors"][0].get("pos")
            assert isinstance(pos, (int, float)) and stage.BED_SEAT[0] <= pos <= stage.BED_SEAT[1], ("sitzt auf der Bettkante", pos)
        assert str(T[2]["actors"][0].get("hold") or "") == "", ("„gute Nachricht“ ist kein Handy", T[2]["actors"][0].get("hold"))
        assert frame(T[0]).getbbox() and frame(T[1]).getbbox()
    check("Prüfung 7.12. (315): Sitzen im Schlafzimmer auf der Bettkante statt auf einem Hocker; „gute Nachricht“ gibt kein Handy in die Hand", _pruef315)
    def _pruef329():                                             # Prüfung 9.12.2026, Videos 329 → 330 „Fokusproblem“: Arbeiten am Schreibtisch = Arbeitstisch mit Laptop vor der Figur; Jubel bleibt in der Totalen
        from ..state import load
        from . import library
        library.load_all(load("shapes.json", {}))
        A = lambda act="idle", **kw: {"id": "du", "action": act, "emotion": "", "pos": "center", **kw}      # noqa: E731
        T = [{"text": "Fünf Minuten schaffst du immer.", "see": "Du sitzt am Schreibtisch und tippst konzentriert am Computer.", "place": "office", "props": ["computer"], "actors": [A("sit")], "shot": "close"},
             {"text": "Und wer einmal angefangen hat, bleibt meistens dran.", "see": "Du sitzt am Schreibtisch und arbeitest am Laptop.", "place": "bedroom", "actors": [A("sit")], "shot": "wide"},
             {"text": "Nur gehört dir deine Aufmerksamkeit fast nie am Stück.", "see": "Du sitzt am Schreibtisch und starrst aufs Handy.", "place": "office", "actors": [A("sit", hold="phone")], "shot": "wide"},
             {"text": "Fokus ist kein Talent. Fokus ist eine Entscheidung.", "see": "Du stehst auf dem Berg und jubelst.", "place": "mountain", "actors": [A("cheer")], "shot": "wide"}]
        stage.direct(T, [(i * 4.0, i * 4.0 + 4.0) for i in range(len(T))], "Du hast kein Zeitproblem Du hast kein Zeitproblem – du hast ein Fokusproblem", "motivation", "", {"du": {"shirt": "blau", "gender": "w"}})
        for sc in T[:2]:
            keys = [stage._pkey(q) for q in sc.get("props") or []]
            me = sc["actors"][0]
            assert keys == ["workdesk"] and me.get("action") == "sit" and me.get("pos") == stage.WORKDESK_SEAT[sc["place"]], ("Arbeitstisch vor der Figur", keys, me)
            assert sc["props"][0]["pos"] == me["pos"] + stage.WORKDESK_DX and sc.get("shot") == "" and sc.get("_no_cut"), sc
            assert frame(sc).getbbox()
        assert "workdesk" not in [stage._pkey(q) for q in T[2].get("props") or []] and T[2]["actors"][0].get("hold") == "phone", ("mit dem Handy in der Hand tippt niemand", T[2])
        assert T[3].get("_no_cut") and T[3].get("_no_punch"), ("Jubel bleibt in der Totalen", T[3])
        assert "workdesk" in extras.PROPS and extras.PROP_ALIASES.get("arbeitstisch") == "workdesk"
    check("Prüfung 9.12. (329): Arbeiten am Schreibtisch zeigt Arbeitstisch mit Laptop vor der sitzenden Figur; Jubel ohne Kamerasprung", _pruef329)
    print(f"{count[0]} Prüfungen, {len(errors)} Fehler")
    import collections
    for line, n in collections.Counter(e.strip().splitlines()[-1] + "  @ " + e.strip().splitlines()[-3].strip()[:90] for e in errors).most_common(30):
        print(f"{n:4d}× {line}")
    for e in errors[:6]:
        print("-" * 60 + "\n" + e)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
