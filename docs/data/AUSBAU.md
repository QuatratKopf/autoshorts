# Ausbau der AutoShorts-Engine (Anleitung für die nächtliche Ausbau-Sitzung)

Die Engine zeichnet alle Videos selbst (`engine/toon/`). Was einem Video gefehlt hat, steht in `docs/data/wishes.json`
(`{"wort": {"n": Anzahl, "last": "Videotitel", "done": true|fehlt}}`). Vorläufige, automatisch von der Text-KI gezeichnete
Gegenstände stehen in `docs/data/shapes.json` mit `"auto": true`.

## Zuerst: was das nächste Video braucht
`docs/data/plans.json` enthält die vorbereiteten Videos der nächsten Termine (`{"2026-11-11 18:00": {"topic", "title", "script", "needs": [...]}}`).
Alles in `needs` MUSS vor dem Termin gebaut sein – sonst wird das Video nicht hochgeladen. Diese Wörter haben Vorrang vor der
übrigen Wunschliste. Lies dazu das Drehbuch im Plan (`script.scenes[].text`), damit das Gebaute zu den Sätzen passt, und sorge
dafür, dass es auch erscheint: Bibliotheks-Gegenstände erscheinen automatisch, wenn ihr Name oder ein Alias im Satz vorkommt;
für Code-Requisiten einen Eintrag in `TEXT_PROPS` (engine/toon/stage.py) ergänzen. Prüfe am Ende mit
`python3 -c "from engine import main; print([w for w in NEEDS if not main.known_thing(w)])"`, dass nichts mehr fehlt.

## Stil seit dem Umbau vom 11.11.2026 (bitte einhalten)
- Figuren (`rig.py`): großer Kopf mit Frisur, Augenbrauen, Wangenrot; Kapuzenpulli mit Schattenkante, Jeans, Turnschuhe. Jede Farbfläche
  hat eine dunklere Schattenseite (`_dark`) – neue Kleidung/Kopfbedeckungen genauso zeichnen.
- Frauenfiguren (`rig.py`): Frisuren long, bob (fließend mit runden Spitzen und Strähnen am Gesicht), ponytail, curly, bun; `fem`
  (automatisch bei diesen Frisuren oder `gender: "w"`) gibt Wimpern, feinere Brauen, Lippenfarbe und einen eigenen Seitenscheitel-Pony.
  `stage.balance_cast`: „du“ ist in jedem zweiten Video eine Frau (benannte Figuren und „ich“ bleiben); GROUP_LOOKS sind gemischt.
- Hintergründe (`places.py`): weiche Bausteine `grad` (Verlauf), `veil`/`fade` (Licht, Schatten, Dunst), `blobs` (Kronen/Büsche als eine
  Form mit Licht und Schatten), `cloud`, `window(…, curtain=…)`, `rug`, `books`, `floor_lamp`, `plant`. Jeder Ort endet mit `p.vignette()`
  – das legt Fensterlicht, Dunst, leichte Weichzeichnung und Körnung darüber. Kein kahler Raum: mindestens Fenster oder Bild, ein Möbel,
  eine Pflanze oder ein Teppich.
- Bewegung (`stage.py`): Kamera (`_camera`) mit Ruck beim Schnitt und Sprung auf das Schlüsselwort (`highlight`), Dinge springen ins Bild,
  Figuren federn. Neue Requisiten brauchen dafür nichts Besonderes.
- Requisiten (`extras.py`): Grundformen `_o` (Ellipse) und `_r` (abgerundetes Rechteck) zeichnen automatisch Umriss, Schattenseite unten
  rechts und Glanz; für freie Flächen `_poly`, für Kronen/Wolken/Büsche `_blobs`. Neue Requisiten mit diesen Bausteinen zeichnen, nicht mit
  nackten `d.ellipse`/`d.polygon`-Flächen.
- Tiere/Wesen (`extras.creature`): nach rechts blickend in Wesen-Koordinaten zeichnen (Helfer `ell`, `rr`, `poly`, `stroke`, `eye`, `brow`,
  `cheek`, `mouthf`), gespiegelt wird automatisch. Augen wie bei den Figuren (`rig._eye`), Wangenrot, Kopf immer mit Hals/Körper verbunden.
- Bildgestaltung wie in den Vorbild-Shorts: Halbnahe statt Totale (`_camera` mit `tight`, Zoom passt sich an die Breite von
  Gruppe und Requisiten an, nichts wird angeschnitten); Licht (`stage._light`): bei unheimlich/angespannt/traurig und nachts drinnen
  Halbdunkel mit Lichtkegel auf den Figuren, nachts draußen dunkelblau mit warmen Fenstern und Lichtfleck um die Figuren, sonst läuft der
  Boden unten weich ins Dunkle. Großaufnahme (`shot: close`, automatisch bei starkem Gefühl): Figur 2,6-fach groß und scharf vor
  unscharfer Kulisse. Beschriftungs-Schild `{"type": "tag", "text": "AUGUST 1914"}`; Datum/Jahr/Anlass im Satz setzt es automatisch.
- Bild passt zum Satz (Vorrang vor allem anderen): Nennt der Satz einen Ort („in deinen Garten“, „im Keller“, „im Kino“), gilt er
  (`stage._said_place`) – auch gegen das Drehbuch. Ergibt der Titel einen Schauplatz (Hollywood → `cinema`), spielen ortlose
  Wohnzimmer-Szenen dort (`TOPIC_PLACES`). Das Ding des Themas steht auch drinnen jede zweite Szene und immer, wenn der Satz es nennt.
  Kleines (Spinne, Chip, Schuh) wird nie kleiner als `MIN_PROP_PX` gezeichnet. Ohne Einblendung im Drehbuch erklärt
  `stage._auto_explain` den Satz selbst: Aufzählung → Liste/„SPEISEKARTE“, Temperatur → `thermo`, Prozent mit Bezug → `bar`,
  Signalwort → `stamp` (Liste `STAMPS`, verneinte Wörter zählen nicht). Experten-Aussage („Forscher warnen, dass …“) →
  `quote` (nur die Rolle, nie ein Name). `_time_weather`: „nachts“, „um Mitternacht“ → Nacht; Regen, Schnee, Sturm, Wind, Hitze → Wetter
  (nur draußen, verneint zählt nicht). Nennt der Titel ein Tier/Wesen aus `TOPIC_CREATURES`
  (Spinne, Katze, Hund, Biene, Hai, Roboter …), ist es die Hauptfigur: groß (`HERO_SIZE`), mit Gefühl, in fast jeder Szene (`_topic_creature`).
  Abstrakte Begriffe als Figur: `agent` (KI, Bot, Assistent), `virus` (Virus, Bakterie, Erreger), `cell` (Zelle, Immunsystem). Mehrzahl ohne
  Menschen („Die Agenten arbeiten …“) → Gruppe aus drei. Schnitt mitten im Satz (`_cut_plan`, ab `CUT_MIN` s): beim Schlüsselwort hart auf
  das genannte Ding groß oder die Großaufnahme der Figur – jede dritte Szene bleibt ruhig. Neue Orte: `cinema` (Kinosaal), `restaurant` mit Essen.
- Meerestiere und Winzlinge (`extras.creature`: `shrimp` Pistolenkrebs mit Knallschere, `mantis` Fangschreckenkrebs mit Keulenschlag, `jelly` Qualle,
  `axolotl`, `tardigrade` Bärtierchen; Requisite `aquarium` mit Goldfisch): Nennt der Satz das Tier (`stage.SEA_CREATURES`, `ANY_CREATURES`), ist es
  groß und allein die Figur der Szene – Meerestiere unter Wasser, das Bärtierchen an dem Ort, von dem der Satz spricht. Folgesätze bleiben beim Tier
  (höchstens drei, bis ein Satz von Menschen handelt – `HUMAN_RE`), Ankündigungen („Nummer drei“) zeigen schon das nächste. Unter Wasser stehen nur
  Dinge, auf die das Tier zielt (`SEA_TARGETS`); kein Mensch, keine Explosion, keine Symbole. Neue Tiere dieser Art: zeichnen, in die Liste eintragen,
  Größe in `HERO_SIZE`/`CREATURE_SIZE`, Breite in `LONG_KINDS`, Fall im Selbsttest (`_sea`) ergänzen.
- Mimik und Gesten (`stage.lips`, `stage._mouth`, `stage.gesture_plan`, `rig.GESTURES`): Die Figur bewegt die Lippen nur, wenn sie selbst
  spricht (Ich-/Wir-Satz oder wörtliche Rede) – erzählt die Stimme über sie („Du wachst auf …“), hört sie mit geschlossenem Mund zu.
  Beim Sprechen öffnet jede Silbe den Mund in der Form ihres Vokals (a offen, o/u rund, e/i breit), in Pausen ist er zu. Gesten kommen aus
  den Wörtern: Frage → Schultern hoch, nie/kein → Kopfschütteln, riesig/Millionen → Arme weit, plötzlich/gefährlich → Hände an den Kopf,
  vielleicht/warum → Hand ans Kinn, leider → traurig, toll/endlich → Freude, ja/genau → Nicken, ich/du nur beim Selbst-Sprechen;
  dazwischen mindestens `GAP` Sekunden ruhige Grundhaltung. Neue Gesten: Eintrag in `rig.GESTURES` und Wörter in `stage.CUES`.
- Bewegung und Schnitt: Jede Szene hat eine echte Kamerafahrt (`_camera`, `move`: push, pull, pan_l, pan_r im Wechsel). Übergänge sind
  meist harte Schnitte (`render.TOON_TRANSITIONS`, „cut“), dazwischen ein Wisch – keine Unschärfe-Blende. Ruhige Szenen ohne Schnitt
  höchstens `CALM_MAX` Sekunden; geht kein Insert oder keine Großaufnahme, schneidet `_cut_plan` auf den Gegenschnitt („flip“: gespiegelt,
  näher, andere Fahrt). Großaufnahmen nur bei einer Figur; bei Tieren zielt sie auf den Kopf. `_vary_repeats`: gleiches Bild wie die
  Szene davor → Wesen bewegt sich durchs Bild, Seiten gespiegelt oder Großaufnahme. Wesen ohne Bewegung treiben sanft hin und her.
- Himmels-Dinge (Sonne, Mond, Wolken) rücken in der Regie selbst an eine Stelle mit freiem Himmel (`stage._open_sky_x`) – nicht hinter Bäume.
- Grafik-Einschübe (`number`, `question`, `badge`, `round`, `versus`, `score`, `compare`, `share`, `timer`, `calendar`) rendert
  HyperFrames als HTML/GSAP-Animation (`engine/hyper.py`); fehlt HyperFrames oder scheitert es, zeichnet `graphics.py` sie wie bisher.
  Neue Grafik-Arten zuerst in `graphics.py` (Rückfall), dann optional in `hyper.BUILD`. Abschalten: `AS_HYPER=0`.

- Bibliothek: englische „falsche Freunde“ (`library.FALSE_FRIENDS`: bug, gift, rock …) sind nie Alias; für Begriffe in `main.NO_THINGS`
  (Bug, Glitch, Regel …) wird nichts gelernt. Aufzählungen prüft `writer.list_trouble` (nie mehr Punkte als angekündigt, höchstens fünf).
  Nummern-Schilder und Stempel bleiben nur am Satz, der Nummer bzw. Wort nennt; `stage._carry_thing` lässt das zuvor genannte Ding im
  Folgesatz stehen („diese Früchte … eine Tonne“), bei großer Zahl dreifach.

- Handlung mit einem kleinen Ding (`stage.GIVE_RE`, `TAKE_RE`): „teilt sein Stück Kuchen“, „schenkt“, „isst einen Apfel“ → eine Figur hält das genannte
  Ding vor sich (beim Geben die zweite Figur, sonst die Hauptfigur) statt es nur auf den Boden zu stellen; Kleines in der Hand ist mindestens 84 px groß.
  Einsatzfahrzeuge: `ambulance` (Rettungswagen; Einsatzkräfte, Notruf, Sanitäter) und `police` (Streifenwagen) – ersetzen das beliebige rote Auto.
  Konfetti gibt es nur noch, wenn gefeiert wird (`PARTY_RE`) oder eine Menge jubelt, nicht in jeder fröhlichen Szene. Schilder (`tag`) mit einer Zahl,
  die der Satz nicht nennt, entfallen (Jahreszahlen bleiben). Die Handy-Einblendung zeigt höchstens drei Nachrichten in großer Schrift, ohne Emojis.

- Nie zweimal hintereinander dieselbe Karte/Weltkugel (die zweite Szene spielt mit der Hauptfigur im Zimmer) und nie zweimal hintereinander dieselbe
  Grafik-Art (zwei Zahlen-Tafeln); Zahl-Grafik „3 PRO KETTE“ behält nur die Zahl. Schilder (`tag`) bis 30 Zeichen in kleinerer Schrift; gekürzte
  Einblendungen enden nie auf Artikel oder Verhältniswort (`overlays._DANGLING`).

- Tiefsee-Technik (Flugzeug-Suche, Wracks): `places.underwater(night=True)` zeichnet die dunkle Tiefsee (`_deepsea`: Schlick, Felsrücken, Schlot,
  Meeresschnee). Requisiten `submersible` (Forschungs-Tauchboot mit Scheinwerfer und Sonar-Ringen; Wörter Sonar, Tauchboot, Tauchroboter, U-Boot –
  `stage.SUB_RE`) und `ping` (Signal-Ringe über einem Sender, setzt nur die Regie); Bibliothek: `blackbox` (orange, wie echte Flugschreiber), `wrack`.
  Regie: Nennt der Satz Meeresboden/Tiefsee/„Metern Tiefe“ (`DEEP_RE`) oder gibt das Drehbuch `underwater` an, spielt die Szene unter Wasser – auch
  gegen eine Baukasten-Landschaft mit Meeresoberfläche. Mit Blackbox, Wrack oder Tauchboot im Satz (`DEEP_THING_RE`) wird es die Tiefsee: nur die
  Technik im Bild (Boot links, Wrack/Blackbox rechts am Grund, beim Wrack leuchtet ein Tauchboot), kein Flugzeug, kein Mensch, kein Fisch, keine
  Zahlen-Tafel. Tauchboot und Sonar erscheinen nur unter Wasser (Fledermaus-„Sonar“ im Wald bleibt ohne Boot). Selbsttest: `_deep`.

- Meeresoberfläche (`stage.SURFACE_RE`, `DEBRIS_RE`, Schlussdurchgang in `direct`): „auf dem Ozean“, „über dem Meer“, treibende Trümmerteile spielen auf dem
  Meer mit Himmel (Baukasten `ground: water`) – nicht am Meeresgrund, nicht am Palmenstrand. Dort steht kein Mensch und kein Karton auf dem Wasser:
  Es treibt die Requisite `debris` (Rumpfstück, Sitzkissen, Koffer), sonst fährt ein Schiff. Steht nur ein Flugzeug/Satellit am Himmel, rückt die
  Einblendung tiefer ins freie Bild (`_ov_low`, `render.scene_clip`). Satelliten-Sätze spielen im All (Satellit vor der Erde); eine Europakarte ohne
  Land im Satz (`GEO_RE`) entfällt. Grafik `radar` (Radarschirm, mit `"sub": "lost"` erlischt der Leuchtpunkt) – ab dem zweiten Satz automatisch bei
  „Radar“, „Funkkontakt“, „Transponder“. Bibliothek: `muschel`. Selbsttest: `_surface`.

- Mathe-Themen (Prüfung 24.11.2026, Video 197 „Riemann-Vermutung“): Grafiken `primes` (Zahlenfeld 1–30, Primzahlen leuchten nacheinander auf; `"sub": "100"` = Feld bis 100)
  und `zeros` (Nullstellen erscheinen auf einer leuchtenden Linie; `"sub": "doubt"` = Fragezeichen daneben). Die Regie setzt sie ab dem zweiten Satz selbst: `zeros` bei
  „Nullstellen“ und bei „liegt auf einer Linie“ kurz danach, mit „Ausnahme/Gegenbeispiel“ die Zweifel-Fassung, `primes` bei „Primzahl“ (höchstens zweimal, nicht bei
  Verschlüsselung/Konto); ein Zähler des Drehbuchs bleibt, nach einem Schaubild folgt nur die Kernaussage „auf einer Linie“ als weiteres. Ort `mathroom` = Klassenzimmer mit
  Mathe-Tafel (Zahlenstrahl mit eingekreisten Primzahlen, Kurve mit Nullstellen) – die Regie tauscht `classroom` am Schluss dagegen, wenn Thema oder Satz von Mathe handeln
  (`stage.MATH_RE`). `stage._stay`: stand dieselbe Figur im Bild davor schon am selben Ort, kommt sie nicht noch einmal herein, sondern zeigt/überlegt/redet an wechselnden
  Plätzen; im Klassenzimmer bleibt der Lehrer, statt dass Fremde durchlaufen. Ein Schild mit dem Namen einer echten Person nach einer Berufsangabe („der Mathematiker …“)
  entfällt. „Schnapp dir/nimm dir/hol dir einen Stift“: die Figur hält das Ding (`TAKE_RE`). Kalender-Beschriftung wird am Wortende gekürzt; „10 BII.“ wird „10 BIO.“.
  Nach Video 198: Im Feld bis 100 steht das Schild über dem Feld (darunter lag es auf den Untertiteln); eine Jahreszahl als kleine Überschrift einer Grafik entfällt, wenn der
  Satz sie nicht nennt („1859“ über „10 BIO.“); „tauchten … auf“ mit bis zu zwölf Wörtern dazwischen ist kein Tauchgang; bei Mathe-Themen wird auch `lab` zur Mathe-Tafel,
  wenn der Satz weder Labor noch Experiment nennt. Selbsttest: `_math`.
- Spiegel-Video (Prüfung 24.11.2026, Video 204 „Starre nie im Dunkeln in den Spiegel“ – 74 Sekunden lang stand nur die erschrockene Figur von vorn im dunklen
  Bad, kein Spiegelbild, keine Fratze; das Gehirn verdeckte die Figur; der Schluss „erleichtert ins Bett“ war ängstlich und dunkel; Titelbild: eine Kerze):
  Einstellung `"shot": "mirror"` mit `"mirror": normal | stare | fade | void | monster | snap | clear` (`stage._mirror_frame`, `stage.mirror_glass`): Blick über
  die Schulter in den Badezimmerspiegel (Rahmen, Ablage, Kerze, unscharfer Hinterkopf); im Glas die Figur von vorn – der Rand versinkt im Dunkeln (fade), die
  Augen werden zu schwarzen Höhlen (`pose.extra["void"]`), Fratze mit starrem Grinsen (`pose.extra["grin"]`), bei snap erst die Fratze, dann mit einem Blitz
  wieder das echte Gesicht; clear = Licht an. Regie `stage._mirror_story` (ganz am Schluss von `direct`; greift, wenn Thema/Titel „Spiegel“ plus Starren,
  Dunkel, Gesicht oder Troxler nennen – `mirror_story`): führt Buch über den Zustand (Wortlisten `MIRROR_FADE_RE`, `MIRROR_VOID_RE`, `MIRROR_MON_RE`,
  `MIRROR_BACK_RE`), erstes Bild = schwarze Augen als Vorgriff, höchstens zwei Spiegel-Bilder hintereinander (Fratze und Auflösung immer). Das Gehirn erklärt
  ohne Angstgesicht; „Licht an“ macht das Bad hell, erleichterte Sätze sind froh. Titelbild: `stage.mirror_sticker` (Spiegel mit Fratze).
  Für alle Videos: Die Großaufnahme des Gehirns steht mittig (war links angeschnitten); stellt die Regie das Gehirn neben die Figur (`BODY_BRAIN_RE`), ist es
  kleiner und steht weiter rechts (stand halb vor ihr). Selbsttest: `_mirror`.
- Waldfrosch (Prüfung 24.11.2026, Video 199 „Der Waldfrosch: Der Zombie der Tierwelt friert einfach ein“ – gezeigt wurde ein knallgelber, lächelnder Pfeilgiftfrosch
  im Schnee, ein Gehirn auf Beinen, ein Eisbrocken ohne Tier, sechs Sekunden leerer Wald mit Sonne): Wesen `woodfrog` (`extras.creature`: braun mit dunkler Augenmaske;
  action `frozen` = blaugrau, Augen zu, im halb durchsichtigen Eisblock mit Reif-Sternen; `thaw` = Rest-Eis, Tropfen, Pfütze, blinzelt; `hop`). `stage._frost_frog`
  (ganz am Schluss von `direct`, greift bei „Waldfrosch“ plus Einfrier-Wort in Thema oder Sätzen – `stage.frost_frog`) führt Buch über den Zustand: Kälte-Wörter
  (`FF_COLD_RE`) und der Schlusssatz → gefroren im Schneewald, Auftau-Wörter (`FF_THAW_RE`) → auftauend im Frühlingswald mit Sonne, danach bzw. bei `FF_LIVE_RE`
  lebendig (hüpft bei „hüpft/springt“). In jedem Bild ohne Schaubild steht der Frosch groß (wechselnd Mitte/seitlich, gespiegelt); ein Mensch nur in Sätzen mit
  du/Forscher/Mensch (`FF_YOU_RE`), der Frosch dann klein daneben. Alle übrigen Wesen und Requisiten des Drehbuchs entfallen (kein Gehirn, kein loses Herz, kein
  Eisbrocken), nur ein groß gezeigter Gegenstand (`insert`, z. B. Zuckerhaufen) bleibt. Herz-Sätze bekommen das Schild „KEIN HERZSCHLAG“ bzw. „HERZ SCHLÄGT WIEDER“.
  Titelbild: der Frosch im Eisblock (`poster_hero`, `poster`). Der Pfeilgiftfrosch (`frog`) bleibt gelb. Selbsttest: `_frostfrog`.
  Offen: das Herz-Schaubild `pulse` zeigt auch bei „0“ Ausschläge (eine Nulllinie fehlt); andere einfrierende Tiere (Schildkröte, Insekten) kennt die Regie nicht.
- Telefonat (`stage._call_story`, greift, wenn das Thema vom Telefonieren handelt und zwei Sätze, sonst wenn drei Sätze `CALL_RE` treffen –
  Anruf, Telefon, „rufst … an“, auflegen, Freizeichen): Wer telefoniert, hält das Handy ans Ohr (Hand-Gegenstand `call`, Armhaltung
  `stage.CALL_ARM`) und bleibt allein zu Hause – keine Stadtstraße, kein Rechenzentrum, niemand kommt zur Tür herein. Der Angerufene
  („Er geht ran“, „bei ihm“, „sein Mikrofon“) ist allein in seinem eigenen Zimmer, nie im selben Raum. Nach dem Auflegen (`CALL_END_RE`) hält
  die Figur das Handy vor sich; ein neuer Anruf beginnt erst wieder mit `CALL_START_RE`. Technik-Sätze über Echo, Leitung, Lautsprecher,
  Mikrofon, Signal (`CALL_TECH_RE`) zeigen das Schaubild `echo` (`graphics._g_echo`: zwei Handys, die Stimme läuft oben hinüber und kommt unten
  blasser zurück; `"sub": "filter"` – eine Sperre hält das Echo auf, automatisch bei „unterdrückt/filtert/verschwindet“) im Wechsel mit dem
  Handy des Angerufenen auf laut. Sätze über Schädelknochen bzw. „so hören dich andere“ zeigen das Schaubild `voice` (`graphics._g_voice`: Kopf,
  Schall außen durch die Luft und innen durch den Knochen; `"sub": "air"` nur der Luftweg). „Kopfhörer“ beim Freund: er trägt sie – und nur dort (`_no_headphones` nimmt sie ihm in allen anderen Szenen ab, auch wenn die
  Besetzung sie als Kopfbedeckung vorgibt). Klang-Sätze (Tonhöhen, blechern) sind keine Echo-Sätze; eine Karte mit einem langen Wort wird kleiner
  gesetzt (`overlays.card`); `writer.hook_drops` behält Satz 2, wenn Satz 3 mit „Doch/Dann/Plötzlich“ an ihn anknüpft. Eine Ecken-Zeile mit vorangestellter Uhrzeit, die niemand sagt
  („23:42 UHR · ANRUF LÄUFT“), entfällt samt Zustand (`render.build_ass`). Selbsttest: `_call`.

- Raumsonde (`stage._probe_story`, greift bei `PROBE_RE` – Raumsonde, Weltraumsonde, Voyager – in Thema oder Sätzen): gezeichnete Sonde
  (`extras._probe`: Schüssel, Gerätekasten in Goldfolie, Ausleger, Gittermast; kein Schriftzug) als `probe` (groß), `probe_far` (klein, die Sonne
  nur noch ein Stern), `probe_signal` (funkt), `probe_uplink` (Befehl von der Erde, die Erde als blauer Punkt), `probe_glitch` (zerhackte rote
  Wellen, Datenmüll). Jeder Satz, der im All spielt und keine Figur hat, zeigt die zum Satz passende Fassung vor `places.space_deep` (Sterne und
  Nebel, kein Mondboden) – nie zweimal hintereinander dieselbe; Einblendungen stehen ganz oben. Im Kontrollraum kommt die Figur nur einmal zur Tür
  herein, danach arbeitet sie am Rechner. `SPACE_RE` kennt Raumsonde/Voyager/„des Alls“; „Speicher“ neben Computer-Wörtern ist kein Dachboden
  (`COMPUTER_MEM_RE`), „sendet nur noch Müll“ keine Müllkippe (`JUNK_TALK_RE`). Eine Ecken-Zeile mit Entfernung („… KM VON DER ERDE“) steht nur
  über Szenen im All (`render.build_ass`); der Zähler schreibt „1 TAG“ statt „1 TAGE“. Sonden-Szenen spielen auch dann im tiefen All, wenn das
  Drehbuch einen eigenen Hintergrund mitgibt (Wiese mit Mond); Schilder werden zur Karte ganz oben (`_ov_low` 3, die Ecken-Zeile entfällt dort),
  kein Schnitt und kein Kamerasprung (`_no_cut`). „zweiundzwanzig Komma fünf Stunden“ ergibt 22,5 (`find_figure`); handelt das Video von
  Computerspeicher (`MEM_TOPIC_RE`, `_CTX`), ist „im Speicher“ nie der Dachboden; eine Ecken-Zeile mit einer Jahreszahl, die der Satz nicht nennt,
  und Regie-Wörter als Ecken-Zeile („REHOOK“, „FINTE“) entfallen. Selbsttest: `_probe`.
- Heißluftballon (Ballonflucht, Ballonfahrt – `stage._balloon_story`, greift bei `HOTAIR_RE` in Thema oder Sätzen; ein „Luftballon“ zählt nicht): Requisiten
  `balloon` (fliegt, acht Köpfe in der Plattform-Gondel, Brennerflamme), `balloon_dark` (Gas aus), `balloon_out` (sackt schräg durch), `balloon_fill`
  (richtet sich am Boden mit Flamme auf), `balloon_ground` (Stoffberg mit Gondel), `balloon_down` (Hülle im Gebüsch), `gondola` (Gondel ganz nah),
  `searchlight` (zwei schwenkende Lichtkegel); dazu `sewing` (Nähmaschine mit Stoffbahnen, Wörter nähen/Nähmaschine) und `fabric` (Stoffballen).
  Ort `highsky` (`places.highsky`: hoher Himmel, Wolken, tief unten das Land). Die Regie führt Buch, ob der Ballon in der Luft ist (`B_UP_RE` …
  `B_DOWN_RE`): Flug-Sätze spielen ohne Figuren vor dem hohen Himmel (Suchscheinwerfer, Gas aus, Absturz je ein eigenes Bild), der erste Satz zeigt
  den Ballon im Scheinwerferlicht, am Boden steht die Wiese ohne Bäume und Windräder davor. Einblendungen stehen über dem Ballon (`_ov_low` 3),
  nachts leuchtet er im eigenen Schein (`GLOWS`, `_light`). Selbsttest: `_balloon`.
  Vorgriff am Anfang („kurz vor dem Ziel geht das Gas aus“) zeigt den dunklen Ballon, ohne dass die Geschichte schon fliegt; nach der Gondel ganz nah
  zeigt der Folgesatz (Geländer, Wäscheleine, Gasflaschen) die leere Gondel `gondola_empty` auf der Wiese; „bauen … auf“ zeigt den Stoffberg auch
  ohne das Wort Ballon; ein Ballon aus dem Drehbuch in einem Satz, der nicht vom Ballon handelt, entfällt; Zähler werden über dem Ballon zum Schild.
  Nähmaschine: Figur steht daneben, kein Schnitt auf die Maschine allein (`_no_cut`).
  Abheben und Landung zeigen den Ballon (eine Zahlen-Tafel wird dort zum Schild). Nach der Landung spielt der Schluss auf der Wiese am Dorfrand mit
  der Hauptfigur – keine Großstadtstraße, kein beliebiges Auto, nicht nur ein Streifenwagen vor leeren Häusern.
- Schatz im See (versenkte Kisten, Taucher – `stage._lake_story`, greift bei `LAKE_RE` im Thema oder in zwei Sätzen plus Wörtern wie versenkt/Grund/Taucher):
  Unter Wasser zeigt `places.lakebed` den dunklen Seegrund (Felswände, Schlick, Stämme) statt des Meeresbodens (`scene["_lake"]`, `places.LAKE`).
  Wesen `diver` (Taucher im Neoprenanzug mit Lampe und Blasen – in jedem Video statt des Ersatz-Fischs, wenn die Figur „taucher“ heißt oder der Satz von
  Tauchern spricht: `stage._divers`). Requisiten `crate`/`crates` (Holzkisten statt Pappkarton), `crates_sink` (Kisten sinken trudelnd), `cashcrate` (offene
  Kiste voller Scheine, ohne echtes Banknoten-Motiv), `goldbars`, `logs` (Schicht versunkener Baumstämme), `rocketpart` (verrostetes Versuchsteil am Grund
  statt startender Rakete). An Land spielt die Geschichte am Seeufer (nicht im Büro), ohne Passanten; „Soldaten bringen Kisten“ zeigt zwei Figuren mit
  schlichtem Helm (`hat: army`, ohne Abzeichen) neben dem Kistenstapel; „kein Gold“ zeigt keine Barren. Nie zweimal dasselbe Bild am Grund. Selbsttest: `_lake`.
- Videospiel-Themen (`stage._game_story`, greift bei `GAME_TOPIC_RE` im Kern des Themas): Die Grafik `game` (`graphics._g_game`) zeigt die Spielwelt als eigenes
  Pixel-Bild mit einer Spielfigur in den Farben der Kanal-Figur – `sub`: `world` (Landschaft mit verborgener Tür), `room` (Labyrinth, geheimer Raum hinter der
  Wand mit blinkender Schrift), `minus` (Mauer, dann endloses Unterwasser-Level), `far` (Blocklandschaft zerbricht am Rand der Welt zur löchrigen Riesenwand);
  `label` = welches Bild dieser Welt (0 davor, 1 der Moment, 2 danach, 3 Sonderbild: bei `far` nur Wand, bei `minus` die Vorstellung des Levels) – das bestimmt
  der Satz (`stage._game_step`: grauer Punkt/Wand → 1, Name/blinkt → 2, Mauer/rutscht → 0, Wasser/endlos → 2, Millionen/verrechnet → 1, zerbricht/Wände/Löcher → 2), nicht die Reihenfolge. Sätze über Menschen
  (`GAME_REAL_RE`: Programmierer, Firma, der Junge, Streamer) und der Schlusssatz spielen im Büro am Rechner bzw. im Wohnzimmer vor dem Bildschirm, bei Tag,
  ohne Passanten. Höchstens zwei Spielbilder hintereinander ohne neues Stichwort. Nie Figuren oder Welten echter Spiele nachzeichnen. Weitere Spielwelten:
  Zweig in `_g_game`, Kürzel in `GAME_SUBS`, Stichwörter in `GAME_*_RE`, Fall im Selbsttest (`_game`).
  Stempel: Fällt das Stempel-Wort nur in einer Frage, die der Satz gleich verneint („Du denkst, das war verboten? Falsch, …“ – `stage.refuted`), entfällt er.
  Zähler-Einblendung: Eine Einheit über 16 Zeichen („BIS ZUR ENTDECKUNG“) steht als Unterzeile statt abgeschnitten neben der Zahl.
- Grafiken: „Milliarden“ gesagt, aber „BILLIONEN“ gezeigt → wird berichtigt; Währung in der Unterzeile, die niemand nennt, entfällt; Fragezeichen-Grafik
  an einem Satz ohne Frage wird zur Plakette (`stage.direct`, Anfang).
- Familie im Bild (`stage._family`, `FAMILY_RE`): Spricht der Satz von Familien, Frauen und Kindern, stehen neben der Hauptfigur eine Frau und ein
  Kind (Nebenfiguren dürfen über `look` jetzt auch `size`, `gender`, `hair_color` mitbringen).
- Ecken-Zeilen (`render.build_ass`): Die Zeile oben links wird am Wortende gekürzt; bleibt sie das ganze Video gleich, entfällt eine Uhrzeit darin.
  Eine einzelne Zustands-Angabe oben rechts gilt nur zwei Sätze weiter; nennt sie eine Zahl, die niemand sagt, entfällt sie.
  Eine Uhrzeit in der Ecken-Zeile oder über einer Zahl-Grafik, die der Satz nicht nennt, entfällt (`stage.direct`, Anfang); eine Orts-Angabe je Szene
  („WALD“) gilt nur zwei Sätze weiter und ist keine Überschrift für eine Zahl. Auswahl-Einblendung (`choice`) nur an einer Frage oder einem „oder“.
- Motivationsrede (Rubrik `motivation`, `caption_style: word` – Prüfung 21.11.2026, Videos 173–175): Das große Wort steht ÜBER dem Kopf
  (`render.build_ass`, Stil `Big`, Rand 1220) – nie auf Gesicht oder Hals; deshalb zeichnet `stage._speech` dort keine Zeichen über dem Kopf (`emote: none`).
  `_speech` sorgt außerdem dafür, dass in jedem Bild die Hauptfigur steht (keine Menschenmenge, keine Panik ohne Anlass, kein Bild nur mit einem Ding).
  Für alle Videos: Wer im Bett am Handy scrollt, schläft nicht; eine Wanduhr steht nur bei Uhr/Zeit im Satz; „Handy bleibt im anderen Zimmer“ → kein Handy
  in der Hand; „Speicher dir das“ ist kein Dachboden. `stage._jogging`: „Lauf eine Runde“, „du rennst“ → die Figur läuft die ganze Szene quer durchs helle Bild.
  `_carry_thing`: eine Uhrzeit ist keine Menge, und „diese Meile/Formel“ nennt etwas Neues (`_carry_other`) – der Wecker wandert nicht in die nächsten Szenen.
  Leerer öffentlicher Raum in einem Du-Satz zeigt die Hauptfigur statt jubelnder Fremder. Selbsttest: `_speech173`.
  Prüfung 26.11.2026 (Videos 216/217): Liegt die Figur laut Satz oder Bildplan wach im Bett am Handy, bleibt sie im Bett liegen – Augen offen, kein „zzz“,
  das leuchtende Handy über der Decke (`_awake` am Darsteller, gezeichnet in `stage._frame`); sie schläft nicht und läuft nicht durchs Zimmer. In
  Motivationsreden gibt es keinen Vorgriff im ersten Bild (`_cold_open`) – das erste Bild zeigt den ersten Satz. Große Dinge (Fels, Tisch, Tür …) hält
  die Figur nur, wenn der Satz davon spricht; Gehaltenes wird nicht über den Kopf gerissen (dort steht das Wort). `_jogging` greift auch nach „und“
  („… und lauf zwei Minuten“; kein Schnitt mitten im Satz auf ein Ding allein – `_no_insert`) und wenn der Bildplan „Du rennst …“ sagt. `writer.polish`: Befehlsform „lese“ → „lies“. Selbsttest: `_speech216`.
- Reise in die Vergangenheit (`stage._past_story`, greift, wenn der Kern des Themas ein Jahr bis 1849 oder das Mittelalter nennt – `PAST_TOPIC_RE`;
  Prüfung 22.11.2026, Video 185 „Smartphone im Jahr 1800“ spielte vor Läden mit Markisen, mit Passanten im Kapuzenpulli, Wache mit Bauhelm, Bassbox,
  Trinkglas und Kühltürmen): Orte `oldtown` (Baukasten `ground: cobble`, `elements: [oldtown]` – Fachwerkhäuser, Kopfsteinpflaster, Brunnen, Öllaterne),
  `throneroom` (Steinsaal, Thron, Banner ohne Wappen, Fackeln), `royalmuseum` (Kabinett mit Gemälden und einer Vitrine, in der ein erloschenes Handy auf
  Samt liegt); „kein einziger Mobilfunkmast“ spielt im Dorf. Kleidung (`rig.Look.outfit`): `period` (Rock mit Knöpfen bzw. langes Kleid mit Schürze),
  `king` (roter Mantel mit Hermelin, Krone), `guard` (blauer Uniformrock, weiße Gurte); Hüte `tricorn` (Dreispitz) und `bonnet` (Haube). Die Regie gibt
  jeder Figur `_outfit` mit (Hauptfigur `modern` – sie bleibt im Pulli, das ist der Witz), Passanten tragen in solchen Szenen von selbst die Kleidung der
  Zeit (`stage.ERA`). Die Regie führt Buch, wo die Geschichte ist (Stadt → König/Thron/vorgeführt → Museum; Schlussfrage wieder auf dem Platz) und setzt je
  Satz das Bild: Foto/Blitz → Handy mit Blitz (`phoneflash`), zwei erschrockene Bürger; Hexerei → Bürger zeigen auf die Figur; Wachen/Ketten → zwei Wachen
  links und rechts; Taschenlampe → `phonelight` (Lichtkegel auf den König); Musik → `phonemusic` (Noten); Akku → Figur allein, erschrocken; „Display wird
  schwarz/geht aus“ → Requisite `phone_dead` groß (`insert`), danach hält die Figur `phonedead`; Museum → zwei Besucher an der Vitrine. Alle Requisiten,
  Wetter, Baukasten-Landschaften und Handy-/Zettel-Einblendungen des Drehbuchs entfallen dort (nichts Modernes im Bild); ein Zahlen-Schaubild zu
  „nach zwei Sekunden bemerkst du …“ wird zur Szene mit Schild, ein Zähler „5 MINUTEN“ zum Schild „NACH 5 MINUTEN“. „Die Gelehrten des Königs …“ zeigt zwei
  ratlose Gelehrte; ein zweiter Satz zum selben Moment (Musik) holt eine staunende Wache dazu statt dasselbe Bild zu wiederholen. Für alle Videos (Video 186):
  ein Zähler ohne Einheit mit einer Jahreszahl wird zum Schild („ERSTER SATELLIT 1957“ statt hochzählender „1.957“), unter einem Zähler schneidet
  `_cut_plan` nicht auf die Großaufnahme (die Zahl läge auf dem Gesicht), und die gesperrte Überschrift der Plakette (`hyper._badge`) behält ihre Wortlücken. Nennt ein Satz ein anderes Jahr als das der Geschichte („erst 1882“), zeigt er es als Plakette („ERST SPÄTER · JAHR 1882“) –
  nie zwei Schaubilder hintereinander. Kein Halbdunkel in diesen Szenen (`mood` leer). `writer.hook_drops` (Video 187): Satz 2 bleibt beim Schärfen des
  Einstiegs, wenn Satz 3 ihn begründet („Kein Wunder, denn …“, „Deshalb …“); wird ein Einstiegssatz ersetzt, entfällt seine Einblendung, wenn sie zum neuen
  Satz kein Wort mehr gemeinsam hat („KEIN EMPFANG“ über dem Museum). Nach Video 188: zeigt der Folgesatz dasselbe Jahr schon als Schaubild, entfällt die
  Plakette davor (13 Sekunden nur „1882“); liegt das Handy schon in der Vitrine, spielen spätere König-Sätze dort (König staunt neben einem Besucher) –
  die Hauptfigur hält es nicht wieder in der Hand. Offen: die Ecken-Zeile „1800 · MARKTPLATZ“ steht auch über Thronsaal-Szenen. Selftest: `_past`. Fehlt noch: Kutsche, Pferd, Kerker, Marktstände, Kirche der Zeit.
- Paar- und Liebes-Videos (Prüfung 23.11.2026, Video 190 „3 Zeichen, dass deine Situationship in dich verliebt ist“): „Plötzlich tauchen Dinge auf“
  ist kein Tauchgang (`HINTS`: `tauch… auf` ohne Ziel zählt nicht als `underwater` – vorher zwei Goldfische statt des Paars, auch im ersten Bild). Eine als
  `overlay` gelieferte Titelkarte (`round`) ersetzt das erste Bild nicht, wenn dort Figuren stehen. `stage._pair_sense` (Schlussdurchgang): kein loses
  Körperteil aus der Bibliothek neben einer Figur oder bei einer Redensart (`BODY_IDIOM_RE`, „über alle Ohren verliebt“); stehen zwei benannte Figuren im
  Bild, entfällt eine erschrockene/gaffende Menge, wenn der Satz nicht von Leuten oder Panik spricht (`PAIR_CROWD_RE`), im Restaurant/Büro auch Passanten;
  in der Kategorie `liebe` stehen in Sätzen ohne Figuren beide Figuren des Paars im Zimmer statt einer einzelnen, die hereinläuft. `rig.Look.male`
  (`gender: "m"`): nie Frauen-Gesicht, Locken nur als kurzer Schopf. `graphics.clean` streicht Emojis (leeres Kästchen im Chat). Selftest: `_pair`.
  Nach Video 191: „überrascht dich mit etwas“ ohne genanntes Ding → er hält ein Päckchen (`SURPRISE_RE`, `lib_geschenk`); im Restaurant/Café stellt ein
  allgemeines „Menschen“ keine Fremden an den Tisch des Paars (nur `PAIR_FULL_RE`: voll, Gäste, Kellner …); Titelkarte ohne doppelte Zeile (Kicker = Text).
  Offen: Händchenhalten, Umarmen, gemeinsam am Tisch sitzen gibt es nicht als Haltung; das Handy als Requisite steht kindsgroß auf dem Boden.
- Prüfung 25.11.2026 (Video 206, Open-World-Karte): Entfällt eine Grafik des Drehbuchs, weil sie eine nicht gesprochene Zahl zeigt, spielt der Satz
  am Ort der Szene davor mit der Figur von eben weiter (`stage.direct`, `was_gfx`) – nicht mehr im Platzhalter-Ort „zimmer“ der Grafik, durch den die
  Figur nur hereinlief. Redewendungen wie „wird dein Gehirn zerstören/sprengen“ (`stage.BRAIN_IDIOM_RE`) stellen kein Gehirn neben die Figur.
  Ecken-Zeile mit stehendem Zähler („OPEN WORLD · TAG 1“): springt die Geschichte in der Zeit („nach drei Tagen“, Zustands-Zeile „TAG 3“), entfällt
  der Zähler (`render.build_ass`); der Rest der Zeile bleibt nur, wenn er noch einen Ort nennt. Selbsttest-Fall `_pruef2511`.
  Video 207: Szene ohne Figur, deren einziges Ding man in die Hand nimmt (Landkarte, Handy – `extras.held_key`), und ein Satz über „du“: die Hauptfigur
  hält es (vorher 3,5 s leerer Wald). Nennt der Satz den Rucksack, hält die Figur `lib_rucksack` statt der Einkaufstüte (`hold: bag`). Fall `_pruef2511b`.
- Prüfung 25.11.2026 (Video 209, Phantom-Vibration): Eine gesprochene Prozent-Zahl als große Zahl (`number` mit „%“) wird nur noch dann durch einen
  Füllstand ersetzt, wenn wirklich einer entsteht (`stage._gauge_for`) – sonst bleibt die Zahl, statt dass die Figur bloß redet. Kleidung, die die Figur
  anhat („das Reiben deiner Hose“, `stage.WORN_THINGS`), und Körperteile („ein Muskel zuckt“) kommen weder in die Hand noch als Ding ins Bild. „auf dem Display steht rein gar nichts“
  (`stage.BLANK_DISPLAY_RE`) stellt kein Handy-Großbild mit eingehendem Anruf ins Bild. Ort „strasse“ (ohne ß) ist die Straße. Selbsttest `_pruef2511c`.
- Prüfung 25.11.2026 (Video 213, Spätkauf gegen Supermarkt): Vornamen im Bildplan ohne Eintrag in `cast` („murat“, „sandra“) bekommen über
  `stage.name_cast` (Aufruf in `main.make` nach `balance_cast`) ein eigenes Aussehen – Frauennamen (`FEM_NAMES`, „Filialleiterin Sandra“, „Frau …“)
  aus `FEM_LOOKS`, Männernamen (`MALE_NAMES`) aus `MALE_LOOKS`, keine zwei im selben Pulli; Rollen und Tiere bleiben unberührt. Plakette (`badge`):
  Text nicht mehr nach 20 Zeichen abgeschnitten, ab 15 Zeichen zweizeilig. Zähler (`overlays.counter`): kleine Zeile auf dunklem Schildchen.
  Supermarkt: roter Wandstreifen statt des leeren Schilds in der Bildmitte (Karten lagen halb darüber). Drehbuch-Vorgaben und Faktenprüfung
  (`writer.py`): Zahlen, die aufeinander aufbauen, müssen nachgerechnet zusammenpassen; Umsatz und Gewinn auseinanderhalten. Selbsttest `_pruef2511d`.
  Video 214 (Neubau): Uhr-Grafik (`timer`) mit einer Dauer statt Uhrzeit („80 STD“) wird in `graphics.clean` zur großen Zahl – die Uhr lief sonst von
  erfundenen 72:00:00 herunter. Stehende Zuschauer (`stage._crowd`: Jubel, Trauer, Staunen) halten Abstand zu Hauptfiguren und zueinander, drinnen steht
  niemand zwischen zwei Hauptfiguren. „Schreib es in die Kommentare“ löst keine Panik mehr aus (`PANIC_RE`: „schrei“ nicht in „schreib“).
  `stage._number` liest zusammengeschriebene Zahlwörter über tausend („dreitausendsechshundert“ = 3600) – vorher galt die Zahl als nicht gesprochen und
  ihre Einblendung fiel weg.

- Erzählte Geschichte mit Spiegeln (Prüfung 26.11.2026, Video 219 „Unbekannte Nummer: Verhäng alle Spiegel“, `stage._mirror_msg`): In den
  erzählten Video-Arten (`STORY_STYLES`) zeigt ein Satz über das Spiegelbild den Blick in den Spiegel (reglos → `stare`, bewegt sich von allein →
  `void`, lächelt fremd → `monster`), „verhängen/hinter Tüchern“ den verhängten Standspiegel (`extras.p_mirror_covered`) neben der Figur, ein sonst
  genannter Spiegel den offenen (`p_mirror`); im Bad hängt er schon an der Wand. Kapitel-Tafeln stehen höchstens `CHAPTER_MAX` Sekunden allein im
  Bild, danach sieht man die Figur am Ort. In erzählten Geschichten gibt es keinen „Blick nach draußen“ auf Passanten, die Nacht aus dem
  Drehbuch bleibt (auch bei `nachricht`), und „flackern“ ist kein „Acker“ (`\backer`). Selbsttest-Fall `_msg219`.
  „Reißt/öffnet den Kühlschrank (auf)“ zeigt den offenen, leuchtenden Kühlschrank neben der Figur (`stage._fridge_open`, `extras.p_fridge_open`).
  Countdown-Geschichten mit Kapitel-Tafeln zeigen keine feste Ecken-Zeile „TAG 1 · 3:12 UHR“ mehr (`render.build_ass`).
- Tiefsee-Anglerfisch (Prüfung 26.11.2026, Video 222 „Tiefsee-Anglerfisch“ – 80 Sekunden lang ein lächelnder orangefarbener Clownfisch mit Sprechblase „HI!“,
  die „nach innen gebogenen Zähne“ ein rosa Menschengebiss, bei „Kleine Fische schwimmen ins Licht“ leerer Meeresgrund): Wesen `angler` (`extras.creature`:
  dunkler Kugelkörper, Nadelzähne, Angel mit leuchtendem Köder; action `lure` Köder zappelt, `prey` kleiner Fisch schwimmt ins Licht, `gape` Maul reißt auf,
  `full` gedehnter Magen mit Beute-Umriss, `far` nur der Lichtpunkt, `dark` Licht aus, `pair`/`male`/`fuse`/`fused` Zwergmännchen daneben / festgebissen /
  Adern wachsen zusammen / nur noch Anhang). `stage._angler_story` (am Schluss von `direct`, greift bei `ANGLER_RE` in Thema oder Sätzen) zeigt in jedem Satz
  ohne Schaubild den Fisch im Zustand des Satzes (Wortlisten `ANG_*_RE`), nie zweimal hintereinander dasselbe Bild (Seite wechselt, zweites Maul-Bild größer);
  Menschen, Taucher, Requisiten, Sprechblasen und Zeichen über dem Kopf entfallen, nur der Vergleich mit dir (`ANG_YOU_RE`, „als würdest du …“) spielt bei dir.
  Licht (`stage._frame`, `lures`): Der Köder ist die Lichtquelle – sein Schein liegt hell über dem dunklen Bild, bei `far`/`dark` bleibt der Fisch ein Schatten.
  Einblendungen stehen ganz oben (`_ov_low` 3) – die Karte „PERFEKTER KÖDER“ lag im ersten Neubau (Video 223) genau auf Angel und Köder.
  Titelbild: der Anglerfisch (`poster_hero`). Selbsttest `_angler`. Offen: ein übergroßes Schnitzel für den Vergleich gibt es nicht; andere Tiefseefische
  (Vipernfisch, Pelikanaal) kennt die Regie nicht.

## Was zu tun ist
1. Offene Wünsche (ohne `"done": true`) und `"auto": true`-Einträge durchgehen, höchstens 8 pro Sitzung, häufigste zuerst.
2. Einzelne Gegenstände: sauber als Eintrag in `docs/data/shapes.json` zeichnen (Format siehe Kopf von `engine/toon/library.py`:
   Zeichenfläche 400×400, Boden bei y=400, 8–30 Formen, echte Höhe in Metern, sinnvolle `aliases` inkl. Mehrzahl) und `"auto"` entfernen.
   Stil: flach, klare Flächen, gedeckte Farben, passend zu den eingebauten Requisiten in `engine/toon/extras.py`.
3. Was kein einzelner Gegenstand ist (Ort, Landschafts-Baustein, Tier, Bewegung, Wetter, Einblendung): im Code ergänzen
   (`places.py`, `extras.py`, `rig.py`, `stage.py`, `overlays.py`) und in der Drehbuch-Anleitung `engine/writer.py` (Abschnitt TOON) eintragen,
   dazu passende Text-Hinweise in `stage.py` (`HINTS`, `TEXT_PROPS`).
4. Jedes neue Teil ansehen: Bild rendern (z. B. mit `engine.toon.selftest.frame(...)` oder `python -m engine.main learn` ist NICHT nötig)
   und mit eigenen Augen prüfen – Größenverhältnis zu den Figuren, Lesbarkeit, Stil.
5. `FONTS_DIR=/usr/share/fonts/truetype/google-fonts python3 -m engine.toon.selftest` muss mit 0 Fehlern enden.
6. Erledigte Wünsche in `wishes.json` mit `"done": true` markieren. Committen (`Engine-Ausbau: …`), `git pull --rebase`, auf `main` pushen.

## Grenzen
- Keine echten Personen, Marken, Logos oder geschützten Figuren zeichnen.
- Nichts an Zugangsdaten, `tokens/`, Upload-Code, Workflow-Zeitplan oder App-Einstellungen ändern. Keine Videos hochladen.
- Die App (`quellcode/`, `AutoShorts.cmd`) nur anfassen, wenn ein Ausbau ohne das nicht funktioniert.
- Schlägt der Selbsttest fehl und lässt sich das nicht beheben: nichts pushen, sondern berichten.

## Video nachbauen (Aktion `remake`)
Die App lädt ein Vorlagen-Video in das Release `inbox` und startet `-f 'inputs[action]=remake' -f 'inputs[video_id]=<Dateiname>'`.
`engine/remake.py` hört es an (Spracherkennung), schickt zehn Einzelbilder mit dem Text an die Text-KI (Ablauf, Thema, Video-Art) und
`writer.write_script(..., source=…)` schreibt daraus ein eigenes Drehbuch: gleiche Idee und gleiches Tempo, eigene Worte, keine Namen,
Marken oder Figuren der Vorlage. Danach wird die Vorlage aus `inbox` gelöscht. Statt einer Datei geht auch ein TikTok-/YouTube-Link:
die App lädt ihn auf dem PC mit yt-dlp (bei Bedarf einmal per `pip --user` eingerichtet) und legt die Datei in `inbox`; klappt das nicht,
bekommt der Lauf den Link als `video_id`, `remake.download` versucht es dort, und als letzter Ausweg baut `remake.analyze_link_text` nach
Titel/Beschreibung (oEmbed). „Als Nächstes einplanen“ (App): Vorlage wird ebenso bereitgelegt, aber statt eines Laufs entsteht ein
Warteschlangen-Eintrag `{"remake": Dateiname|Link, "url", "next": true, "category": ""}` – `pick` nimmt ihn zuerst, `queue_remake` baut
ihn nach (Video-Art aus der Vorlage, wenn keine gewählt) und überholt dabei ein schon vorbereitetes Drehbuch. Kategorie `comedy`: absurde Ich-Geschichten mit Humor.

## Einstieg (erste drei Sekunden)
`writer.sharpen_hook` schärft nach jedem Drehbuch die ersten zwei Sätze: Satz 1 nennt IMMER das Thema kurz und spannend (höchstens zwölf
Wörter, z. B. „Drei Tier-Superkräfte, die eigentlich unmöglich sind.“; bei Listen die Anzahl; nicht den Titel wörtlich, keine Floskel wie
„Was wäre, wenn“/„Stell dir vor“), Satz 2 ist der Cliffhanger, den erst das Ende einlöst („Und die letzte kann dir das Leben retten.“) –
übernommen wird nur, was die Prüfung (`hook_weak`: Thema genannt, kurz, ohne Floskel) besteht. Im ersten Bild steht der Titelbild-Text als
Schild (`tag`). `stage._opening`: im ersten Bild reagiert die Hauptfigur sichtbar; die Kamera ruckt kräftig ins Bild (`opener`), Musik und
ein Auftakt-Ton sind ab der ersten Sekunde da. `stage._cold_open`: zeigt das erste Bild nur Menschen, die dastehen, kommt dort schon das
stärkste Bild aus den ersten zwei Dritteln (Vorgriff, `_scene_punch`). Schluss ohne Aufforderung, als Schleife zurück zum ersten Satz;
die Frage an die Zuschauer steht in der Beschreibung. Spannungsbogen (`writer.loop_pass`, nach dem Einstieg): nach jeder Auflösung bzw.
jedem Listenpunkt ein Rehook (neue konkrete Frage), genau eine ehrliche Finte („Du denkst … Falsch – …“); die Text-KI formuliert höchstens fünf
Sätze um, übernommen wird nur, was die Information des alten Satzes behält (≥ 50 % der Inhaltswörter), keine neuen Zahlen, Satz 1/2 und Schluss bleiben. Der Sprecher wird für die Mindestlänge höchstens um 4 % verlangsamt.

## Zahlen und Kanal-Analyse
- TikTok-Follower ohne eigene TikTok-Anmeldung (Upload über Zernio): `uploaders.tiktok_followers_fallback` – erst Zernio-Kontodaten,
  sonst öffentliche Profilseite (`tiktok_handle` in den Einstellungen). YouTube ohne Anmeldung genauso über `youtube_handle` (`uploaders.yt_public`).
- Live im Dashboard (`/api/live` im App-Server, jede Minute): YouTube mit Anmeldung über die API (Abos, Aufrufe des Kanals, Likes der eigenen
  Videos; Anmeldung aus `tokens/youtube.enc`, alle 2 Minuten), sonst öffentliche Kanalseite; TikTok: Follower und Likes vom Profil, Aufrufe
  aus der Videoliste (yt-dlp) oder den einzelnen Video-Seiten. Was live nicht kommt, nimmt die App aus dem letzten gespeicherten Stand.
- `engine/niche.py`: je Video-Art die erfolgreichsten Shorts anderer Kanäle der letzten 14 Tage (YouTube-API, sonst öffentliche Suche),
  bewertet nach Aufrufen pro Tag und Faktor Aufrufe/Abonnenten; die Text-KI macht daraus eigene Themen. Läuft mit den Trends (höchstens
  alle 6 Stunden, „Aktualisieren“ in der App sofort), liegt in `trends.json` unter `niche` und fließt in `writer.new_topic` ein.
  Eigene Suchbegriffe je Video-Art: Feld `niche_queries` in der Kategorie.


## Ton (earshot, Openverse, real-sfx)
- `engine/sound.py`: Klang-Bibliothek in `assets/sfx/` (Liste `manifest.json`, Quellen `CREDITS.md`), gebaut mit der Aktion `sounds`:
  earshot-Soundeffekte (MIT, im Code gebaut, je Rolle mehrere Takes mit gemessenem Einsatz/Spitze) und Openverse-Aufnahmen
  (nur CC0/Public Domain) als Hintergrund-Geräusch je Ort/Wetter, dazu freie Musik in `music/<Video-Art>/`.
- Platzierung nach real-sfx: Whoosh-Spitze 37 ms nach dem Schnitt, Pop 30 ms danach, Tick/Knock leicht davor; Mindestabstand je Rolle;
  kleiner Klang neben großem fällt weg; Musik wird unter der Stimme abgesenkt (sidechain). Ereignisse kommen aus der Animation
  (`scene["_sfx"]`: Dinge springen ins Bild → pop, Schreck → hit, Schnitt im Satz → swish/shutter, Geste „shock“ → hit …) und aus
  Einblendungen (stamp → stamp, tag → shutter, thermo/bar → tick). Ohne Bibliothek bleiben die alten ffmpeg-Klänge.
- Skills für Claude-Sitzungen liegen in `.claude/skills/` (earshot: Ton „hören“ und prüfen; real-sfx: Ton-Design echter Aufnahmen).

- Ausbau 15.11.2026: Bibliothek von Hand neu gezeichnet: `pistole` (schlichte Pistole ohne Vorbild-Modell), `sprungfeder`, `geländewagen`, `lüftungsschacht`,
  `schweißbrenner`, `usb-stick`. Die vorläufige Zeichnung `tuer` ist entfernt – die eingebaute Tür (`door`) kennt jetzt auch „tuer“, „Türe“, „Türen“,
  „Haustür“. Die vorläufige Krabbe `krebs` ist entfernt: ein bloßes „Krebs“ ist im Meer der Krebs als Figur (`stage._sea_kind`), sonst die Krankheit –
  als Bibliotheks-Gegenstand stünde bei jedem Satz über die Krankheit eine rote Krabbe im Bild. `main.known_thing` kennt „Krebs“ deshalb fest.

- Video über ein einziges Meerestier (Prüfung 15.11.2026, „Fangschreckenkrebs“): Nennt das Thema genau ein Meerestier (`stage._sea_default`), meint ein bloßes
  „Krebs“ – im Satz wie als Figuren-Kennung – dieses Tier und nicht mehr den Pistolenkrebs. Damit nicht jede Szene dasselbe Bild ist: Stellt das Drehbuch bei einem
  Satz über Menschen („ein menschlicher Wimpernschlag“, „Menschen haben drei Farbrezeptoren“ – `SEA_HUMAN_RE`) einen Menschen unter Wasser, spielt der Satz als
  Großaufnahme der Figur im Zimmer; mit Becken/Aquarium im Satz (`TANK_RE`) steht die Figur im Labor neben dem Forschungsbecken `tank` (Aquarium mit Krebs).
  Vor der Keule erscheint, wovon der Satz spricht (`SEA_TARGETS`): die Requisite `cavitation` (Dampfblase wächst, fällt zusammen, blitzt mit Druckringen – Wörter
  Dampfblase, Kavitation, Blase kollabiert, Druckwelle: `CAVI_RE`) oder die Sprungfeder aus der Bibliothek; zweimal hintereinander steht das Bild gespiegelt.
  Dinge neben dem groß gezeichneten Tier sind mindestens 300 px hoch (`_PROP_MIN`), Blitz, Glasscheibe und Feder stehen auch bei dunkler Stimmung im Licht (`GLOWS`).
  Küchendampf (`steam`) gibt es unter Wasser nicht. „Mehrere tausend Grad“ ergibt keinen Zähler „1.000 GRAD“ (`find_figure`). `writer.polish` streicht den
  Schlusssatz auch dann, wenn er den ersten mit Vorspann wiederholt („Und hier kommen drei Fakten …“). Selbsttest: `_one_animal`.
  Zielt das Tier auf ein Ding (Glas, Dampfblase, Feder), schwimmt es nicht aus dem Bild (`_vary_repeats` lässt solche Szenen in Ruhe). Eine Figur „taucher“
  bleibt in einem Satz über Taucher ein Taucher und wird nicht zum Krebs. Titelbild (`stage.poster`): Nennt der Kern des Themas das Tier, steht das Tier auf dem
  Titelbild – Gegenstände werden nur noch im Kern des Themas gesucht, nicht in den Vorgaben dahinter („kein Panzerglas“ ergab eine Glasscheibe als Motiv).
  `poster_hero`: Das Tier, das Titel/Thema nennen, steht immer auf dem Titelbild – auch wenn es beim letzten (verworfenen) Bau schon dort war. Tier und Ziel
  stehen sich gegenüber (Tier 400, Ding 860); ein Notizzettel/eine Liste über einer solchen Szene entfällt (schob den Krebs an den Rand). Der Menschen-Satz
  bleibt eine Großaufnahme (Figur läuft nicht durchs Zimmer). `writer.polish` streicht einen abgebrochenen Schlusssatz („Und genau deshalb –“); die Unterzeile
  einer Zahl-Grafik, die nur die Zahl wiederholt, entfällt.
  Menschen-Sätze werden auch erkannt, wenn das Drehbuch dort das Tier hinstellt („Menschen haben drei Arten von Farbrezeptoren“, „schneller als ein
  Wimpernschlag“ – `SEA_PEOPLE_RE`): Dann steht die Hauptfigur im Bild.

- Zugefrorenes Meer (Prüfung 15.11.2026, „Was wäre, wenn die Ostsee zufriert?“ – `stage._ice_story`, Schlussdurchgang in `direct`; greift, wenn Thema oder
  Sätze von Zufrieren/Eisdecke sprechen (`FROZEN_RE`) und ein Meer genannt ist (`FROZEN_SEA_RE`)): Ort `icesea` (`places.OUTDOOR_SPECS`: Boden `ice`, Elemente
  `packice` = aufgeschobene Schollen bis zum Horizont, `icecracks` = Risse und Glanz) statt offener Wellen, Palmenstrand oder Hochgebirge (`snow`). Der einzelne
  Eisberg (`ice`) steht nur noch, wenn der Satz „Eisberg“ sagt. Schiffe stecken fest: Requisite `ship_ice` (Containerschiff schief im Eis, Schollen am Rumpf) statt
  des fahrenden Dampfers. Unter Wasser (`ICE_UNDER_RE` oder Ort `underwater`): `scene["_ice"]` → `places.underice` (Eisdecke oben, dämmriges Wasser) – kein
  Eisberg am Meeresgrund, kein Tiefsee-Schwarz; ohne Tier schwimmt ein Fisch. Delfin/Schweinswal + Atemloch/Sauerstoff: Requisite `icehole` (Loch im Eis, der
  Delfin taucht auf und atmet aus); sonst unter Wasser das Wesen `dolphin`. Küsten-Sätze (`ICE_LAND_RE`) zeigen ein verschneites Dorf vor dem Packeis (`ICE_COAST`),
  „auf dem Eis“ mit Reisenden/Soldaten/Wirtshäusern bekommt Leute aufs Eis. Dürre-, Zimmer- und Karten-Szenen bleiben, wie sie sind. Selftest: `_ice`.
  Thermometer: „sinken um fünfzehn Grad“ ist ein Unterschied, kein Stand – kein Thermometer, das auf +15 °C steigt (Zahl bleibt als Tafel/Zähler);
  „minus zwanzig Grad“ lässt die Säule unter null fallen. Schluss: `writer.polish` beendet einen Schlusssatz, der im Gedankenstrich hängen bleibt, mit Punkt;
  die Drehbuch-Vorgabe verlangt einen vollständigen letzten Satz.
- Neue Wesen (`extras.creature`, Größen in `HERO_SIZE`/`CREATURE_SIZE`): `dolphin` (Delfin/Schweinswal, schwimmt), `cow` (Kuh), `pig` (Schwein), `chimp`
  (Schimpanse, sitzt aufrecht), `mosquito` (Mücke), `fly` (Fliege). Die Text-KI darf sie besetzen (`writer`: "kind"). `stage._named_animals`
  (Schlussdurchgang, `NAMED_ANIMALS`): Nennt der Satz Kuh/Rind, Schwein, Schimpanse/Affe, Mücke, Fliege, Spinne, Katze oder Hund und steht noch kein Tier im
  Bild, kommt es dazu – neben dem Menschen (der rückt nach links), in der Mehrzahl ohne Menschen-Satz als Dreiergruppe in normaler Größe. Redewendungen
  („Schwein gehabt“, `ANIMAL_IDIOM_RE`) zählen nicht. Spricht das Thema von sprechenden Tieren (`TALKING_RE`), bewegt das Tier den Mund, der Mensch hört zu.
  Selftest: `_animals`.
- Karten nur bei Ländern (`stage._map_sense`): Ort `germany` (Leuchtpunkt-Karte) mit zwei oder mehr Ländern im Satz („von Deutschland nach Dänemark und
  Schweden“) wird zur Europakarte mit leuchtenden Ländern (`graphic: map`); eine Karte zu einem Satz ohne Land/Welt („Du denkst, das ist Science-Fiction?“)
  entfällt – die Figur steht in Großaufnahme am Ort der Szene davor. Armee/Soldaten auf dem Eis (`ICE_ARMY_RE`): viele Leute ziehen übers Eis, nicht eine Figur.
  Auf der Eisfläche am Tag gibt es kein Halbdunkel mit Lichtkegel (angespannt/traurig) – es macht aus Weiß Grau.
- Keine leere Eisfläche (`stage._ice_story`, nach Video 110 – dort zeigte ein Drittel des Videos nur Eis mit einem Schild): Hat eine Eis-Szene am Ende weder
  Figur noch Requisite noch Leute, steht die Hauptfigur staunend auf dem Eis. Passanten laufen nur übers Eis, wenn der Satz von Leuten, Armee oder „zu Fuß“
  spricht (sonst füllte die Regie jede leere Eis-Szene mit Spaziergängern). Schweinswal/Delfin in einem Satz, der nicht unter Wasser spielt, zeigt immer das
  Atemloch `icehole` – auch ohne das Wort „Atemloch“ („müssen regelmäßig atmen“).
- Doppelt erzähltes Drehbuch (`writer.repeat_trouble`, nach Video 109): Stehen zwei oder mehr Aussagen fast wortgleich doppelt im Drehbuch (die Text-KI
  schreibt die Vorgaben ab und erzählt dann alles noch einmal, der Schlusssatz steht mitten im Video), lässt `write_script` es bis zu zweimal neu schreiben
  und baut sonst kein Video. `fix_years` läuft nach Lektorat und Spannungsbogen noch einmal.
- Füllstand (`bar`) aus dem Drehbuch mit einer Zahl, die der Sprecher nicht nennt („SAUERSTOFF 15 %“ zu „der Sauerstoff wird knapp“), entfällt – wie schon
  Zähler und Thermometer mit ungesagter Zahl. Selftest: `_ice`.
- Geprüfte Jahreszahlen (`writer.fix_years`): Nennt das Thema Jahreszahlen und verlangt „Keine anderen Jahreszahlen“, wird eine abweichende Jahreszahl
  desselben Jahrhunderts im Sprechertext (ausgeschrieben, `year_words`) und in Einblendungen auf die vorgegebene gesetzt („neunzehnhunderteinundachtzig“ → 1987).
- Alltags-Geschichten mit Dingen als Figur (Prüfung 15.11.2026, „Ich lebte wie 1348“ – `stage._household`, Schlussdurchgang in `direct`): Heißt eine Figur
  „kuehlschrank“ (`FRIDGE_ID_RE`), ist sie das Wesen `fridge` (`extras.creature`: Kühlschrank mit Gesicht, Armen, Beinen; wütend/zeigend hebt er den Arm) –
  kein Roboter neben einem Kühlschrank, kein zweiter Kühlschrank als Requisite, keine gesichtslose Großaufnahme. Nennt der Satz Katze oder Hund (`PET_RE`) und
  steht kein Tier im Bild, kommt es dazu; „gerannt/flieht“ lässt es aus dem Bild laufen. Abmahnung, Brief, Einschreiben (`LETTER_RE`): die Figur hält den
  Umschlag `letter` (`extras.HELD`); ein Radio in der Hand, von dem der Satz nicht spricht, entfällt. „Zähne … grün/gelb/schwarz“ (`TEETH_RE`): die Figur zeigt
  verfärbte Zähne in Großaufnahme (`rig`: `pose.teeth`). „Schrubben/putzen/reiben mit <kleines Ding>“ (`SCRUB_RE`): das Ding liegt in der Hand. Plakette
  (`badge`), die kein einziges Wort des Satzes aufgreift, entfällt – der Satz bekommt ein echtes Bild. Ich-Geschichten: `balance_cast` lässt die Figur, wie das
  Drehbuch sie besetzt (sie ist die erzählende Stimme). Großaufnahme steht höher (`CLOSE_FOOT`), damit die Untertitel nicht über dem Gesicht liegen. Zustands-Zeile
  oben rechts wird nicht mehr mitten im Wort gekappt („KLAGE EINGER“): bis 20 Zeichen in kleinerer Schrift, sonst am Wortende gekürzt. Bibliothek: `salbeiblatt`.
  Selftest: `_household`.
  Ist der Kühlschrank eine Figur der Geschichte, steht er nirgends mehr als gesichtsloses „Ding des Themas“ (Bad, Flur) und kommt mit Gesicht aufs Titelbild.
  Auch „Gebiss … grün“ färbt die Zähne. Titelbild-Text: Eine Zahl, die im Titel steht („1348“), bleibt; nach dem Streichen einer Zahl bleibt nie ein Rest, der auf
  „WIE“, „MIT“, „DER“ … endet (`writer.polish`).
  Neben der Kühlschrank-Figur steht keine Zimmertür („schließt seine Tür“ meint die Kühlschranktür). Das Haustier aus dem Satz kommt auch in
  Ereignis-Einstellungen dazu. Ein Notizzettel ohne Nummern-Titel, dessen Text kein Wort des Satzes aufgreift („FAZIT: …“), entfällt. Schrubben/Putzen mit
  einem Ding in der Hand ist kein Ausschütteln (nichts rieselt heraus).

- Ausbau 16.11.2026 (Musik-Video „Warum du bei Musik Gänsehaut bekommst“ und Hafen):
  Bibliothek von Hand gezeichnet: `kopfhörer`, `bassbox` (Lautsprecher, pulsiert; erscheint auch bei „Bassdrop“, „Lautsprecher“, „Subwoofer“), `muskel`
  (angespannter Oberarm), `achterbahn` (Hügel, Looping, Wagen; als Bild 14 m hoch, damit der Wagen oben nicht aus dem Bild ragt – steht nie im Zimmer,
  beim Wort „Achterbahnfahren“ kann der Schnitt sie groß zeigen); neu gezeichnet statt der vorläufigen Fassung: `wecker` (ohne Alias „uhr“ – das ist die
  eingebaute Wanduhr), `döner` (spitze Brottasche im Papier).
  Kopfhörer auf dem Kopf (`rig`: `hat: "headphones"`, Farbe über `hat_color`): `stage._music` (Schlussdurchgang) setzt sie der Hauptfigur im ganzen Video
  auf, wenn der Kern des Themas von Musik, Songs, Liedern, Playlist, Kopfhörern spricht (`MUSIC_TOPIC_RE`), sonst nur im Satz, der Kopfhörer nennt
  (Feld `wear` an der Figur; Gehirn-/Kühlschrank-Figuren bekommen keine). Die Kopfhörer liegen dann nicht zusätzlich am Boden.
  Requisite `goosebumps` (Schautafel: Hautschnitt, Haarbalgmuskeln ziehen sich zusammen, Haare richten sich auf, Haut wölbt sich): erscheint bei
  Haarwurzel/Haarbalg/Härchen (`TEXT_PROPS`) und drinnen bei „Gänsehaut“ (`GOOSE_RE`, in `_music` – bewusst nicht als „Ding des Themas“ in jeder
  zweiten Szene). Steht die Tafel im Video, bleibt der Oberarm-`muskel` nur in Sätzen, die Muskel/Bizeps nennen. Selbsttest: `_music`.
  Ort `harbor` (`places.OUTDOOR_SPECS`: Boden `quay` = Betonkai mit gelber Kante, Pollern, Kranschienen; Element `harbor` = Pier mit Containerstapeln,
  zwei Containerbrücken, Frachter an der Kaimauer, fernes Ufer). Wörter Hafen, Häfen, Kai, Containerterminal, Werft (`stage.HARBOR_RE`, `HINTS`;
  „haftet“ zählt nicht). Im Hafenbecken laufen keine Wellen-Bögen (sie liefen über Pier und Schiff). Zugefrorenes Meer: Hafen-Sätze spielen am Kai vor
  dem Eis (`ICE_HARBOR`: `packice` + `harbor`) – ohne zusätzliches Schiff im Eis, der Frachter liegt schon an der Mauer.
  Noch offen (vorläufige Zeichnungen der Text-KI): kaffeebohne, tarantel, insekt, erdloch, schloss, keule, radar, kunststoffbecken, knoblauch, kessel,
  kamin, pinzette, nachricht, zigarette. Offene Wünsche ohne Zeichnung: staub, raum, polyp, knie, anwaltstitel, toplitzsee, miete, algorithmus,
  statistik, musik, kompass (davon sind nur polyp, knie und kompass greifbare Dinge).

- Ausbau 17.11.2026 (Video „Warum bekommen wir Gänsehaut?“, 13-Uhr-Termin: fell, luftschicht, kälte, adrenalin):
  Schautafel `fur` (`extras.p_fur`: dichtes Fell liegt flach, die Kälte – blaue Pfeile – kommt bis an die Haut; dann richtet es sich auf und schließt
  eine warme Luftschicht ein, an der die Kälte abprallt). Wörter Luftschicht, Luftpolster, „Fell stellt sich auf“ (`stage.FUR_RE`, `TEXT_PROPS`);
  Schlussdurchgang `stage._fur_story`: ersetzt dort die Gänsehaut-Tafel des Drehbuchs, der Folgesatz über Kälte/Wärme/Schutz behält die Fell-Tafel,
  nie beide Tafeln nebeneinander. Ein bloßes „Fell“ zeigt weiter den Affen (`ANCESTOR_RE`, jetzt auch „Vorfahren hatten … viel dichteres Fell“ und
  „Aufgestellt wirkten unsere Vorfahren größer“): mit „aufgestellt/sträubt/größer“ sträubt er das Fell (`extras.creature` chimp, `action: "puff"`).
  Schautafel `adrenaline` (`extras.p_adrenaline`: Oberkörper, Nieren mit gelben Nebennieren, die pulsieren; Tropfen strömen durch die Adern zum
  rasenden Herzen und in den Kopf). Wörter Adrenalin, Nebenniere, Stresshormon; ein Herz aus der Bibliothek daneben entfällt, die Figur steht links
  und zeigt darauf. Beide Tafeln teilen sich den Rahmen `extras._board`.
  Wetter `cold` (`extras.draw_weather`, `extras.COLD`): kaltes blaues Licht, treibende Eiskristalle; `stage._frame` zeichnet jeder stehenden Figur eine
  Atemwolke vor den Mund (`extras.draw_breath`). Regie: `stage.COLD_RE` in `WEATHER_RE` (Kälte, Frost, eisig, Minusgrade, frieren – nur draußen,
  verneint zählt nicht); Menschen frieren dann sichtbar (`rig.pose_at`: `shiver`, Arme um den Körper, bibbert – `stage._shiver`, auch bei Schnee +
  Kälte-Satz). Ton: Wind. `main.known_thing` kennt „kälte“ und „frost“.
  Bibliothek von Hand gezeichnet: `vorhängeschloss` und `burg` statt der vorläufigen Zeichnung `schloss` – das Wort „schloss“ ist meist das Verb
  („schloss eine Luftschicht ein“, „schloss die Augen“) und stellte ein Märchenschloss in drei Szenen des Gänsehaut-Videos; ein bloßes „Schloss“ zeigt
  deshalb nichts mehr, nur Vorhänge-/Tür-/Zahlenschloss bzw. Burg, Märchenschloss, Festung, Palast. Neu: `vokabel` (Karteikarten; Vokabeln,
  Karteikarte); neu gezeichnet statt der vorläufigen Fassung: `synapse` (Endknöpfchen mit Bläschen, Spalt, Empfänger – pulsiert), `festplatte`.
  „Hautschnitt“ ist die Gänsehaut-Tafel. Selbsttest: `_fur`.
  Noch offen (vorläufige Zeichnungen der Text-KI): kaffeebohne, tarantel, insekt, erdloch, keule, radar, kunststoffbecken, knoblauch, kessel, kamin,
  pinzette, nachricht, zigarette, notenschluessel, schwamm, maus, ohr. Offene Wünsche ohne Zeichnung: staub, raum, polyp, knie, anwaltstitel,
  toplitzsee, miete, algorithmus, statistik, musik, kompass, knall (greifbar davon: polyp, knie, kompass).

- Prüfung 17.11.2026 (Video „Warum bekommen wir Gänsehaut?“): `writer.named_person` – ein Trend-Thema, das eine echte Person, Firma oder Marke
  beim Namen nennt („Warum König Charles … Spudbros-Kiosk“), wird nicht gebaut (die Text-KI meldet Namen im Feld `names`, dazu Titel + Name im Thema
  und Namen aus dem Trend-Titel). `writer.given_meta`: „Titel: …?“ endet am Frage-/Ausrufezeichen und vor „Titelbild-Text:“.
  Katze sträubt ihr Fell (`stage.CAT_PUFF_RE`): die Katze mit Buschschwanz und abstehendem Rückenfell (`extras.creature` cat, `action: "puff"`) –
  nicht der Affen-Vorfahre. Figur mit Kennung „vorfahre“/„urahn“ ist in einem Fell-Video der Affe (`stage._fur_ancestor`), steht rechts neben dem
  Menschen. „Das wirkte wie eine dickere Jacke“ (`FUR_LIKE_RE`) behält die Fell-Tafel statt einer einzelnen Jacke im Schnee. Adrenalin- und
  Gänsehaut-Tafel nie an derselben Stelle (nennt der Satz Adrenalin, bleibt die Adrenalin-Tafel). „Dir ist kalt“ zählt als Kälte (`COLD_RE`,
  verneint nicht). Bibliothek von Hand gezeichnet: `maus` (weiße Labormaus statt der vorläufigen Computermaus), `gans`, `gerupfte gans`;
  `library.text_props`: ein mehrteiliger Name („gerupfte Gans“) sperrt den einfachen („Gans“) an derselben Stelle. Selbsttest: `_goose`.
  `writer.hook_drops`: Der geschärfte Einstieg ersetzt Satz 2 nicht, wenn dieser eine Tatsache trägt, die sonst nirgends im Drehbuch steht (in
  Fassung 132 fehlte so die ganze Erklärung mit dem Muskel an der Haarwurzel); der Einstieg darf nichts behaupten, was das Thema nicht hergibt.
  „… Luftschicht ein, wie eine dickere Jacke“: keine Jacke neben der Fell-Tafel. Der Muskel an der Haarwurzel zeigt keinen Oberarm (`muskel`).
  Kälte-Wetter (`cold`: Eiskristalle, Atemwolke) entfällt am Ende von `direct`, wenn die Szene drinnen spielt (in Video 133 schneite es im Wohnzimmer).
- Prüfung 17.11.2026, Termin 21:00 („Dieses winzige Tier ist zäher als ein Löwe“, Bärtierchen): Neues Wesen `lion` (Löwe mit Mähne; `roar` brüllt,
  `walk` schreitet), neuer Ort `savannah` (trockenes Grasland, Schirmakazien `acacia`), neue Requisite `moss` (Moospolster), Bärtierchen-Haltung `tun`
  (eingerolltes, ausgetrocknetes Tönnchen). `stage._one_tiny`/`_tiny_story`: Nennt das Drehbuch genau einen Winzling (`TINY_KINDS`), ist er das Tier des
  ganzen Videos – jeder Satz ohne Menschen zeigt ihn (vorher nur der Satz mit seinem Namen), Menschen-Sätze über das Tier zeigen es kleiner neben dem
  Menschen (`_ksz`: Größe je Figur), im All treibt es schwerelos, der Vergleich mit dem Löwen zeigt Löwe und Winzling in der Savanne, ab „trocknet aus“
  bleibt es Tönnchen bis „erwacht/krabbelt/lebt“ (`TUN_RE`, `WAKE_RE`). „Löwe“ steht in `NAMED_ANIMALS` (nicht „Löwenanteil“).
  `main.too_similar`: Frage- und Fürwörter („warum“, „dieses“) zählen nicht als Thema, bei alten Videos zählt nur der Kern vor dem Gedankenstrich
  (`_topic_core`) – der vorbereitete Bärtierchen-Plan wurde als „gab es gerade erst (Warum du bei Musik Gänsehaut bekommst)“ übergangen. Selbsttest: `_tiny`.
  Nach den Neubauten 137–139: Stehen nur Tiere am Boden im Bild, zoomt die Kamera um einen Punkt unter der Bodenlinie (`cam["ay"]`) – der Fixpunkt oben
  schob das Tier in die Untertitel. Ein Einschub über das Tier oder Moos wird zur Szene (vorher Tür und Moos frei vor leerem Grund). „Enormer Druck“ spielt
  in der Tiefsee, Hitze-Zahlen stehen als Zähler über dem Tönnchen, „auf Dächern und Mauern“ zeigt das Tier klein am Moospolster, das Schutz-Eiweiß als
  neue Requisite `shield` (Schild mit Erbgut-Strang). Größe je Figur `_ksz` überlebt jetzt `sanitize`. Titelbild eines Winzling-Videos zeigt das Tier
  (die Bibliothek hatte „tönnchen“ als Holzfass mit Alias „tonne“ gelernt – entfernt, `main.NO_THINGS` ergänzt). `writer.polish`: Beschreibung ohne
  „ · “ als Zeilentrenner und ohne Zeilen mit Zahlen, die niemand sagt.

## Musik-Kugel (Video-Art `musik`, einmal am Tag)
- `engine/bounce.py`: Eine Kugel springt durch Glasscheiben, jeder Aufprall ist ein Ton der Melodie. Der Flugweg wird aus den Tonzeiten
  rückwärts gebaut (echte Wurfparabel zwischen zwei Tönen, die Scheibe liegt so, dass sie die Richtungsänderung erklärt) – deshalb sitzt
  jeder Aufprall exakt auf dem Ton. Ton selbst erzeugt (Glockenspiel + Glasklirren + Hall), oben „Erkennst du das Lied?“, am Ende die Auflösung.
- NUR gemeinfreie Melodien in `SONGS` (Komponist seit über 70 Jahren tot oder Volkslied) – Chart-Songs sind auch nachgespielt geschützt.
  Neue Melodie: Eintrag `slug: (Name, Komponist, Tempo, _seq("E5:.25 D#5:.25 …"))`, Dauer in Schlägen, `r` = Pause.
- Physik (`path`): an jedem Ton ein echter Abprall (`_reflect`: Einfallswinkel = Ausfallswinkel, Schwung 0,86–1,08; nur wenn ein
  langer Ton sonst unerreichbar ist, federt die Scheibe stärker, `SPRINGY`). Gesucht wird mit Rückwärtssuche (geht einen Ton zurück, wenn es
  nicht weitergeht). Pausen über `MAX_AIR` bekommen stille Zwischen-Aufpralle (`with_ghosts`). `appear_times`: eine Scheibe erscheint erst,
  wenn die Kugel nicht mehr durch ihren Platz fliegt.
- Eigene Lieder: App → „Musik-Kugel: eigene Lieder“ lädt Audiodateien ins Release `songs` (Name „Künstler - Titel.mp3“). Sie haben Vorrang
  (das am längsten nicht gespielte); `song_hits` nimmt die lautesten 40 s (Refrain) und findet die Einsätze (Spektral-Fluss), `file_song`
  mischt den Original-Ton mit leisem Glasklirren. Rechte an den Liedern liegen beim Nutzer – die Engine lädt keine Lieder selbst aus dem Netz.
- Remixe (`engine/remix.py`): ohne eigene Lieder wird automatisch eine bekannte gemeinfreie Melodie als moderner Track produziert
  (Stile `STYLES`: Phonk, Trap, EDM, Lo-Fi, Sped Up – im Wechsel): Schlagzeug, 808/Bass, Akkorde je Takt aus der Melodie (`harmonize`), Lead
  spielt die Melodie, jeder Melodie-Ton ist ein Aufprall. Neue Melodie: Eintrag in `bounce.SONGS` UND Tonart/Takt in `remix.KEYS`.
- Freie Tracks (`bounce.cc_track`): ccMixter/Jamendo über Openverse, nur CC0 und CC BY (kein NC/ND); die Namensnennung (`credit`) kommt in die
  Beschreibung und ans Videoende. `make_bounce` wechselt ohne eigene Lieder zwischen Remix und freiem Track (`STATE["bounce_src"]`);
  Thema „cc“ oder „remix“ im Studio erzwingt die Quelle.
- Kategorie mit `every_days: 1` und `special: "bounce"`: `main.pick` nimmt sie, sobald ein Tag seit der letzten um ist (`STATE["last_musik"]`),
  sonst nie; `make_bounce` rendert ohne Drehbuch und Sprecher und lädt hoch wie jedes Video.
- Prüfung 17.11.2026 (Video 134, erste geprüfte Musik-Kugel): Nach dem letzten Ton lief der Beat vier Sekunden über einem leeren Bild weiter.
  `bounce.end_time`: Das Video endet `END_HOLD` (0,8 s) nachdem die Kugel aus dem Bild ist, der Ton blendet aus (`END_FADE`). Ab dem letzten Ton
  steht oben „Welches Lied war das? / Schreib es in die Kommentare“ (`OUTRO`, nur beim Rate-Video). Stille Zwischen-Aufpralle (`with_ghosts`)
  sind keine bunten Glasscheiben mehr, sondern blasse Banden (`GHOST_COL`), die nicht zerspringen – „Jede Scheibe ist ein Ton“ stimmt wieder.
  `remix.PEAK` 0,6 statt 0,89 (Spitzen lagen über Vollausschlag). Neubau derselben Fassung: Thema „saints pop“ (Melodie-Schlüssel aus
  `bounce.SONGS`, optional Stil aus `remix.STYLES`) bei `make` mit Kategorie `musik`.
- Prüfung 20.11.2026 (Video 165, „Bella Ciao“ im Glas-Stil): Zwei Scheiben lagen über Eck aufeinander, gleich im ersten Bild und noch einmal
  bei 20 s. `bounce._candidates` verwirft jetzt jede Neigung, bei der die neue Scheibe eine gleichzeitig dastehende berührt (`_pane_rect`,
  `_rects_touch`, Abstand `PANE_GAP`); findet sich keine, geht die Suche wie bisher einen Ton zurück. Ton: Das Klirren (`remix.shatter`) ist
  zweifach differenziertes Rauschen mit der meisten Energie an der halben Abtastrate – bei 0,6 Abtast-Spitze lag die Spitze zwischen den
  Abtastwerten auf +4,4 dBTP, im fertigen Video waren Abtastwerte abgeschnitten. `remix.build` blendet den Mix über 15 kHz weich aus
  (`_lowpass`, `LOWPASS`) und steuert nach der überabgetasteten Spitze aus (`true_peak`, `TRUE_PEAK` = −2,5 dBTP; `PEAK` gilt nicht mehr).
  Gemessen danach: Glas rund −15 LUFS, Pop rund −11 LUFS, nach AAC kein abgeschnittener Abtastwert. Selftest: beides in `_bounce`.

- Ausbau 22.11.2026 (13-Uhr-Termin „Doppelgänger am Telefon: Hörst du dich selbst?“: display; dazu die Wünsche aus dem Raumsonden-Video):
  Neue Requisite `display` (`extras.p_display`: Smartphone aufrecht im Ständer, der Bildschirm flackert – hell, fast aus, Störstreifen –, darauf ein
  Anrufbild ohne Schrift mit rotem Auflegen-Knopf). Wörter Display, Handydisplay, Handybildschirm, Touchscreen, Sperrbildschirm (`TEXT_PROPS`);
  leuchtet nachts im eigenen Schein (`GLOWS`), als Einschub (`shot: insert`) groß allein im Bild. Der Plan-Satz „Das Display flackert kurz auf …“
  gab vorher ein leeres Bild (das Drehbuch setzte dort `phone`, das es nur in der Hand gibt).
  Neuer Ort `controlroom` (`places.controlroom`: dunkler Kontrollraum mit Anzeigewand – Erde mit Flugbahn, Balken, Messkurve, Rundanzeige,
  Meldezeilen –, links und rechts Bedienpulte mit Monitoren; Lämpchen blinken, das Ziel pulsiert: `extras.draw_ambient`). Wörter Kontrollraum,
  Kontrollzentrum, Leitwarte, Leitstand, Leitstelle, Bodenstation, Flugleitung, Mission Control (`HINTS`, `places.ALIASES`); die Text-KI darf
  ihn wählen. Die Raumsonden-Regie (`_probe_story`) lässt Labor-Szenen, wie sie sind – der Kontrollraum kommt nur, wenn Satz oder Drehbuch ihn nennen.
  Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `messgerät` (gelbes Multimeter mit Anzeige, Drehschalter und zwei Messspitzen),
  `insekt` (Marienkäfer von der Seite; auch Käfer, Krabbeltier), `zigarette` (im Aschenbecher mit Rauchfaden; auch Kippe, Aschenbecher).
  Entfernt: `raumsonde` (es gibt die gezeichnete Sonde `probe`; die Notfassung hängte sich mit dem Alias „satellit“
  zusätzlich an jeden Satelliten-Satz), `kontrollraum` (ein Ort, kein Gegenstand – jetzt `controlroom`), `tarantel` (Alias „spinne“; Tarantel und
  Vogelspinne sind das Wesen `spider`, auch in `NAMED_ANIMALS`), `nachricht` (stellte bei jedem „Nachricht“ einen Briefumschlag ins Bild –
  jetzt `briefumschlag` mit Siegel, nur bei Briefumschlag/Kuvert; „Nachricht“ steht in `main.NO_THINGS`). `wasserrohr` verliert den Alias
  „leitung“ („Echos in der Leitung“ stellte im Telefon-Plan zweimal ein Wasserrohr ins Bild). Selbsttest: `_ausbau2211`.
  Noch offen (vorläufige Zeichnungen der Text-KI): erdloch (Alias „loch“ zu weit), kunststoffbecken (Alias „becken“ zu weit), ohr (Körperteil
  allein im Bild). Offene Wünsche ohne Zeichnung: raum, polyp, knie, anwaltstitel, toplitzsee, miete, algorithmus, statistik, musik, knall,
  friteuse, dach, hand, handfläche, steuererklärung (greifbar davon: polyp, friteuse, dach, steuererklärung).

- Prüfung 16.11.2026 (Gänsehaut-Video): `writer.polish` streicht am Schlusssatz einen angefangenen Nebensatz („… jedes Mal wieder, sobald.“ –
  Liste `_DANGLING`). `stage.direct`: Siegertreppchen (`podium`) bleibt nur, wenn mindestens zwei der drei Plätze im Satz oder in den Nachbarsätzen
  genannt werden; Plakette ohne Fragezeichen, wenn der Satz nichts fragt; folgt eine Plakette direkt auf eine andere Vollbild-Grafik, weicht sie
  dem Bild der Szene; stand ein Ding eben als Einschub groß allein im Bild, schneidet der nächste Satz nicht noch einmal darauf (`_no_insert`).
  Nach dem 1. Neubau: `_time_weather` stellt ein Video, das die Text-KI ohne Grund fast ganz in die Nacht legt (kein Wort von Nacht, Schlaf,
  Dunkelheit – `NIGHT_WHY_RE`), auf Tag. `_music`: „winzige Muskeln“ im Gänsehaut-Video sind das Schaubild `goosebumps`, kein Oberarm.
  `ANCESTOR_RE` („behaarte Vorfahren“, „aufgestelltes Fell“): ein Affe im Wald statt der Hauptfigur. „blitzschnell“ ist kein Blitz.
  Zitat-Karte (`overlays.quote`): lange Aussage in kleinerer Schrift auf vier Zeilen, nie mit Artikel am abgeschnittenen Ende.
  Nach dem 2. Neubau: Steht das Schaubild `goosebumps` neben einer Figur, steht sie links davon und zeigt darauf (kein Laufen durch die Tafel,
  kein `event`). `poster_hero`: Ein Wesen, das nur in ein, zwei Szenen eines langen Videos vorkommt, kommt nicht aufs Titelbild.
  Nach Video 120: „gesteuert“ ist nicht „teuer“ (kein Geldstapel), „der Spiegel im Kopf steigt“ ist kein Badezimmer; für Körperteile
  (Haar, Haut, Kopf …) wird nichts gelernt (`main.NO_THINGS`), der gelernte Haarschopf ist aus `shapes.json` entfernt.

- Prüfung 16.11.2026, 18-Uhr-Termin (Schlaf-Video „5 Dinge, die dein Gehirn tut, während du schläfst“, Video 121 verworfen):
  Regie-Wörter der Drehbuch-Anleitung als Einblendung („CLIFFHANGER“, „REHOOK“, „HOOK“, „FINTE“ … – `stage.META_LABEL_RE`) entfallen, wenn der Satz
  das Wort nicht selbst sagt; englische Listentitel („NIGHT SHIFT“, `ENGLISH_TITLE_RE`) werden zu „CHECKLISTE“. `writer`: Einblendungen nur deutsch,
  aus dem Satz, ohne ungesagte Zahl. Schlussdurchgang `stage._sleep_story` (Kern des Themas nennt Schlaf/Traum/nachts – `SLEEP_TOPIC_RE`): eine
  nebenbei genannte Tageszeit („was du mittags gegessen hast“) macht aus der Nacht keinen Tag, nur Aufwachen/Wecker (`WAKE_RE`); nachts laufen
  keine Passanten durch Büro/Labor, wenn der Satz nicht von Leuten spricht – stattdessen zeigt die Figur des Videos auf das Ding.
  Schlafende im Bett (`stage._frame`, `places.bedroom`): Das Bett ist länger (`places.BED_END`), die Figur liegt auf Kissen und Matratze und ist
  zugedeckt (Decke hebt sich mit dem Atem) – vorher lag sie steif obenauf, die Beine ragten übers Bettende. Die Kamera nimmt das ganze Bett
  (`BED_SPAN`), kein Gegenschnitt (er schnitt die Liegende am Rand ab). `poster_hero`: Nennt das Thema das Gehirn und spielt die Gehirn-Figur
  in mindestens drei Szenen mit, steht sie auf dem Titelbild. Selbsttest: `_sleep`.
  Nach dem 1. Neubau (Video 122 verworfen): `stage._sleep_story` verlegt Wohnzimmer-Szenen eines Schlaf-Videos ins Schlafzimmer (die Schlafende lag
  vor dem Sofa auf dem Boden); steht dort nachts nur die Gehirn-Figur, liegt die Hauptfigur schlafend im Bett und das Gehirn steht rechts daneben
  (das Gehirn wird in `_frame` nach seinem sichtbaren Umriss begrenzt, nicht nach der breiten Zeichenfläche). `extras._r`: ein winziges Rechteck
  (Glühbirnen-Sockel, während das Zeichen ins Bild springt) wirft keinen Fehler mehr – zwei Szenen fielen deshalb auf die Ersatzfassung mit der
  falschen Figur zurück. `writer.given_meta`: „Titel: …“ und „Titelbild-Text: …“ im Thema gelten wörtlich (die Text-KI machte aus dem Thema den
  Titel „5 Dinge, die dein Gehirn schläft“; das Lektorat war wegen überlasteter Text-KI ausgefallen). Titelbild (`stage.poster`): Bei zwei oder
  drei Textzeilen rückt das Motiv tiefer und wird kleiner – der Text lag über dem Kopf des Gehirns.
  Nach dem 2. Neubau (Video 123 verworfen): Der Orts-Hinweis „ernte“ gilt nur am Wortanfang – „Gelernte Vokabeln“ spielte auf dem Bauernhof, und
  als Vorgriff begann das Video dort. Nennt das Drehbuch einen Raum und dazu einen Landschafts-Baukasten, von dem kein Satz spricht, gilt der Raum
  (`stage.ROOMS`, `OUTSIDE_RE`, Anfang von `direct`). `stage._indoor_sense`: Bibliotheks-Dinge ab 4 m echter Höhe (Schloss, Wasserturm, Gebäude)
  stehen in keinem Zimmer – zu „schaltet die Muskeln ab“ stand sechs Sekunden ein Märchenschloss neben dem Bett (gemeint war ein Vorhängeschloss).
  Im leeren Schlafzimmer eines Schlaf-Videos liegt nachts die Hauptfigur im Bett. `render.build_ass`: Eine Ecken-Zeile, die nur aus einer Uhrzeit
  besteht und sich nie ändert („03:14 UHR“), entfällt.
  Nach Video 124 (veröffentlicht): `writer.polish` streicht einen Schlusssatz, der auf einem Artikel endet („Und das sind genau die“).

- Prüfung 16.11.2026, 21-Uhr-Termin (Schreck-Video „Was in deinem Körper passiert, wenn du dich erschrickst“, Video 126 verworfen):
  Körper-Reaktionen als Haltung (`rig.pose_at`): `cower` (zuckt zusammen, Kopf eingezogen, Arme vor der Brust), `freeze` (Schreckstarre), `tremble`
  (zitternde Hände), `blink` (blinzelt), `pupils` (Pupillen weiten sich – `rig._eye(pupil=…)`), `pant` (atmet schnell, Hand an der Brust).
  Schlussdurchgang `stage._body_story` (`BODY_ACTS`): Beschreibt der Satz Zusammenzucken, Kopf einziehen, Erstarren, Zittern, Blinzeln, weite Pupillen,
  schnelles Atmen oder Herzklopfen, macht die Figur genau das vor (Blinzeln und Pupillen als Großaufnahme, Erstarren in der Totale) – vorher zeigten
  vierzehn von neunzehn Szenen dieselbe Schreck-Pose. Spricht der Satz vom Gehirn, Hirnstamm oder Mandelkern (`BODY_BRAIN_RE`) und steht nur ein Mensch
  im Bild, steht das Gehirn als Figur daneben; ein solcher Satz spielt nicht als Straßenbild mit Passanten. Ein Satz über Beine/Füße ist keine
  Großaufnahme des Gesichts. Der „Blick nach draußen“ der Abwechslungs-Regie (Straße mit Passanten) entfällt bei Sätzen mit du/dein/ich, Körper oder Gehirn.
  „Welle“ allein ist kein Strand (`HINTS`: nur Meer, Küste, Brandung, „Wellen schlagen“), „von oben nach unten“ keine Stadt-Grafik (`auto_graphic`).
  Ein Oberarm (`muskel`) aus der Bibliothek liegt nicht neben der Figur im Zimmer (`BODY_PROPS`). `writer.polish`: mitgesprochene Regie-Wörter am Satzanfang
  („Dann die Finte: …“) entfallen; Hashtags und Suchbegriffe bekommen echte Umlaute (`_UML`: „#koerper“ → „#körper“). Selbsttest: `_body`.
  Nach dem 1. Neubau (Video 128 verworfen): Der „Blick nach draußen“ entfällt bei jedem Satz über den Körper (`BODY_PARTS_RE`: Beine, Hände, Herz,
  Muskeln, Verdauung, Reflex, Adrenalin …) – zu „Die Beine reagieren zuletzt“ standen besorgte Passanten auf der Straße. `ai.match_words`: Die
  Spracherkennung dehnt das letzte Wort vor einer überhörten Stelle bis an deren Ende; die Dauer eines gehörten Worts ist jetzt begrenzt
  (0,45 s + 0,09 s je Buchstabe), damit der überhörte Satz seine Zeit behält – vorher vier Sekunden ohne Untertitel und mit dem Bild des Satzes davor.

- Ausbau 18.11.2026 (13-Uhr-Termin „Drei geheime Orte in Videospielen“: audiolog; dazu das Insekten-Video und die Pommes-Wünsche):
  Bibliothek von Hand gezeichnet: `audiolog` (Aufnahmegerät mit leuchtender Tonspur, Antenne, Lautsprecher – pulsiert; auch „Audiologs“,
  „Audio Log“, Tonaufnahme, Sprachaufnahme, Diktiergerät), `schmetterling` (Falter auf einer Blüte – als Himmels-Ding wäre er haushoch
  über der Straße geflogen, deshalb steht er am Boden; Falter, Tagfalter); neu gezeichnet statt der vorläufigen Fassung: `raupe` (kriecht
  nach rechts, auch „Larve“), `suppe` (Schüssel mit Löffel und Dampf), `kartoffel`, `krone`, `pommesbude` (Bude mit Markise und
  Pommestüten-Schild ohne Schrift; der falsche Alias „frittöse“ ist weg). Die vorläufige Spielzeug-`puppe` ist entfernt: der Wunsch kam aus
  dem Insekten-Video und meinte die Puppe eines Schmetterlings – jetzt `kokon` (grüne Puppe am Zweig; Wörter Kokon, Puppe, Puppen,
  Verpuppung, Schmetterlings-/Insektenpuppe). Ein Satz über eine Spielzeugpuppe zeigt damit ebenfalls den Kokon.
  Noch offen (vorläufige Zeichnungen der Text-KI): kaffeebohne, tarantel, insekt, erdloch, keule, radar, kunststoffbecken, knoblauch, kessel,
  kamin, pinzette, nachricht, zigarette, notenschluessel, schwamm, ohr, jacke. Offene Wünsche ohne Zeichnung: staub, raum, polyp, knie,
  anwaltstitel, toplitzsee, miete, algorithmus, statistik, musik, kompass, knall, friteuse, eiweiß, dach (greifbar davon: polyp, knie,
  kompass, friteuse, dach).

- Prüfung 18.11.2026 (Video 144 „Nachbarn“): Requisite `drill` (Akku-Bohrmaschine, rattert; `TEXT_PROPS` bei bohrt/Bohrmaschine/Akkuschrauber).
  `stage._last_look` läuft als allerletzter Durchgang der Regie: derselbe Zähler-Wert in zwei Sätzen hintereinander → der zweite entfällt;
  Abhak-Liste, von deren Punkten weder der Satz noch seine Nachbarsätze einen nennen, entfällt; Schild (`tag`), dessen Wörter weder im Satz, in den
  Nachbarsätzen noch im Thema vorkommen, entfällt; eine Tür ist keine Großaufnahme (fällt aus dem Einschub, allein → normale Szene mit Figur).
  `library.FALSE_FRIENDS` um club/clubs/bald erweitert („wie im Club“ zeigte eine Keule). `writer.list_trouble` meldet jetzt auch einen Einstieg
  „Vier Nachbarn, die …“, dem keine Aufzählung folgt (kein „Nummer eins“, keine Ordnungszahl) – das Drehbuch wird neu geschrieben.
  `rig`: Haltung `cower` setzt den Mund ernst (vorher Sorgenbrauen mit Lächeln in der Großaufnahme).

- Prüfung 18.11.2026, Termin 21:00 (Video 148 „Weihnachten mit der Familie eskaliert“, verworfen): Neuer Ort `diningroom` (`places.diningroom`: gedeckte
  Festtafel mit Braten, Klößen, Kerzen, Stühlen, Anrichte; Wörter Esszimmer, Esstisch, Festtafel, Festessen, „am Tisch“ – `HINTS`). „Nach dem ersten Gang“
  ist kein Flur mehr (`\bgang\b` gilt nur noch mit „im/durch den/auf dem Gang“). Weihnachts-Videos (`stage._feast_story`, `XMAS_RE` in Thema oder Text):
  `scene["_xmas"]` → `places.XMAS` – Wohn- und Esszimmer mit Girlande und geschmücktem Baum samt Geschenken (`places.xmas_tree`, eigener Cache-Schlüssel);
  Sätze vom Essen (`FEAST_TABLE_RE`) spielen an der Tafel, Sätze von Baum/Geschenken im Wohnzimmer; ein Fest hat eine Tageszeit (wie die erste Szene).
  Verwandte im Bild (`stage._relatives`, `RELATIVES`, in jedem Video): Nennt der Satz Oma, Opa, Onkel, Tante, Mama, Papa, Cousin, Cousine, Schwester,
  Bruder, steht die Person mit eigenem Aussehen da – allein, wenn der Satz kein du/ich enthält, sonst rechts neben der Hauptfigur; Tier-Szenen und
  Redewendungen (`RELATIVE_IDIOM_RE`) bleiben. `_prepare`: Eine Figuren-Kennung, die nicht in der Besetzung steht, aber ein Tier meint („vogel“, Besetzung
  „truthahn“ mit `kind: bird`), ist das Tier – kein Mensch im Pulli. `TEXT_PROPS`: „greifen“ ist kein Reifen. Selbsttest: `_feast`.
  Noch offen: Truthahn/Gans als eigenes Wesen (der Vogel ist ein Rotkehlchen), Figuren sitzen nicht am Tisch, sondern stehen davor.
  Nach dem 1. Neubau (Video 149 verworfen): Im Fest-Video spielen Essens-Sätze nie auf der Deutschlandkarte oder der Straße („In Deutschland liegt
  Kartoffelsalat vorn“, „noch vor der Gans“) – Hauptfigur am Esstisch, keine lebende Gans daneben; am Esstisch und in Szenen mit Verwandten kein Schnitt auf
  ein einzelnes Ding (`_no_insert` – drei Sekunden ein Kloß vor leerem Grund). Gruppen-Füllfiguren (`_team…`) werden zu den Verwandten des Videos.
  `writer.hook_drops`: Kündigt Satz 2 den ersten Listenpunkt an („Nummer eins, …“) und steht das sonst nirgends, bleibt er beim Schärfen des Einstiegs.
  Nach dem 2. Neubau (Video 150): Das Festzimmer ist hell erleuchtet – „Heiligabend“ als Nacht legte das ganze Video ins Halbdunkel (nur Stromausfall,
  Kerzenschein, Dunkelheit im Text lassen es dunkel). Nennt der Satz einen Verwandten, gibt es keinen Einschub auf ein Ding („Der Onkel sitzt auf dem Sofa“
  zeigte sechs Sekunden ein Sofa vor leerem Grund); ein Sofa als Requisite im Wohnzimmer entfällt (`PLACE_HAS`). `_last_look`: Auswahl-Einblendung über
  mehreren Sätzen ohne „oder“ entfällt („NACHSCHLAG KOMMT / VIERTER TYP“ zehn Sekunden über dem Schluss).
  Nach dem 3. Neubau (Video 151, veröffentlicht): `writer.loop_pass` übernimmt eine Umformulierung nicht, wenn ein Zahlwort des alten Satzes fehlt (die
  Pointe „… aber Oma legt den vierten drauf“ wurde zur offenen Frage „… weißt du, was Oma danach macht?“) oder wenn sie eine neue Frage direkt vor den
  nächsten Listenpunkt („Nummer zwei, …“) setzt, die niemand mehr beantwortet.

- Ausbau 19.11.2026 (13-Uhr-Termin „Was wäre, wenn du ein Super-Tier aus vier Arten baust?“: blauwal; dazu die Wünsche aus den Nachbarn-, Spiele- und
  Weihnachts-Videos): Neues Wesen `whale` (`extras.creature`: Blauwal – langer blaugrauer Körper, helle Kehle mit Furchen, kleine Finne weit hinten,
  breite Fluke, gleitet). Steht in `stage.SEA_CREATURES`/`SEA_KINDS`: Nennt der Satz Blauwal, Buckelwal, Pottwal oder „Wal/Wale“, ist er groß und allein
  die Figur der Szene unter Wasser, Folgesätze bleiben bei ihm (nicht bei Schweinswal/Delfin im selben Satz – das bleibt `dolphin`; „Wahl“ und „Walnuss“
  zählen nicht). Größen in `HERO_SIZE`/`CREATURE_SIZE`, `LONG_KINDS`; die Text-KI darf ihn besetzen (`writer`: "kind": whale). Selbsttest: `_sea`.
  Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `konsole` (flache Spielkonsole mit Gamepad, kein Vorbild-Modell), `mauer`
  (Ziegelmauer mit Abdeckplatte – der Alias „wand“ ist weg: „Die Wand vibriert“ stellte eine Ziegelmauer ins Wohnzimmer), `post-it` (gelbe Haftnotiz
  mit Kritzeln statt Schrift), `mischpult` (Regler und Pegelanzeige, pulsiert), `trillerpfeife` (ohne den Alias „pfeife“), `praline` (im
  Papierförmchen; ohne die Aliasse „schokolade“ und „trüffel“), `kloß` (drei Klöße in Soße auf dem Teller; auch Knödel).
  Noch offen (vorläufige Zeichnungen der Text-KI): kaffeebohne, tarantel, insekt, erdloch, keule, radar, kunststoffbecken, knoblauch, kessel, kamin,
  pinzette, nachricht, zigarette, notenschluessel, schwamm, ohr, jacke, ohrstöpsel, neonreklame, sofa. Offene Wünsche ohne Zeichnung: staub, raum,
  polyp, knie, anwaltstitel, toplitzsee, miete, algorithmus, statistik, musik, kompass, knall, friteuse, dach (greifbar davon: polyp, knie,
  kompass, friteuse, dach). „Wand“ und „Punkt“ stehen jetzt in `main.NO_THINGS` (jedes Zimmer hat Wände, ein Punkt ist kein Ding) – dafür wird
  nichts mehr gelernt; die Wünsche wand, punkt, tönnchen, eiweiß sind damit erledigt.

- Prüfung 19.11.2026 (13-Uhr-Termin, Video 152 „Was wäre, wenn du ein Super-Tier aus vier Arten baust?“ verworfen): Das gebaute Wesen war nie zu
  sehen – im ersten Bild („im Labor“) und in fünf weiteren Szenen schwamm ein Blauwal unter Wasser, zum „Haufen Zellen auf dem Tisch“ standen Passanten
  auf der Straße, zur „Weltherrschaft“ drei Waagen, in der Küche ein fremder Junge neben einem Eisberg (Regie-Figur `_tier` ohne Art).
  Neues Wesen `chimera` (`extras.creature`, im Gepard-Zweig): Gepard-Körper mit Adlerflügeln, großen gelb umrandeten Adleraugen und einem schlagenden
  roten Herzen in der Brust; `action` „run“ (Galopp) und „down“ (zusammengesackt, Herz grau, Augen zu). Größen in `HERO_SIZE`/`CREATURE_SIZE`, `LONG_KINDS`.
  Regie `stage._hybrid_story` (Schlussdurchgang, greift nur, wenn Thema/Titel ein Misch-Wesen nennen – `HYBRID_RE`: Super-Tier, Mischwesen, „Wesen aus …
  Tierarten“): Sätze über das Wesen (`HYBRID_BEING_RE`) und Sätze ohne Tiernamen spielen im Labor – Hauptfigur und Misch-Wesen nebeneinander, Seiten
  wechseln; „rennt/sprintet“ → Wesen im Galopp in der Savanne; „bricht zusammen/versagt“ (`HYBRID_FAIL_RE`) und „Haufen Zellen“ → Wesen liegt, Figur
  erschrocken. Nennt ein Satz ein Tier beim Namen, bleibt dieses Tier in seinem Lebensraum (höchstens ein Folgesatz mit „Es/Dieses …“). Keine Passanten,
  keine Requisiten aus Vorsätzen. Allgemein (jedes Video): Regie-Figuren (`_tier`, `_meer`) ohne Art werden gestrichen; Zahl-Grafik „KM“ wird „KM/H“,
  wenn der Satz „Kilometer pro Stunde“ sagt; Zähler „… GRAD“ bekommt die Überzeile „MINUS“, wenn der Satz „minus“ sagt (nur im Misch-Wesen-Durchgang).
  Untertitel (`render.build_ass`): kein Häppchen über einen Szenenwechsel hinweg – bei Sätzen ohne Punkt stand das erste Wort des nächsten Satzes noch
  im alten Bild („ANGREIFT DESHALB“). `writer.polish`: „mehrerenhundert“ → „mehreren hundert“; abgeschnittene Hashtags („#fakte“ → „#fakten“).
  Nach dem 1. Neubau (Video 153, verworfen: Bärtierchen im Bild zum Satz „Das Herz wiegt 180 Kilogramm“, Adler und Bärtierchen im Labor, Hauptfigur am
  Bildrand angeschnitten, Misch-Wesen statt Bärtierchen beim Weltraum-Satz): genannte Tiere stehen in ihrem Lebensraum (`HYBRID_HOME`; Schnee, Wüste,
  Weltraum aus Satz oder Drehbuch bleiben), bis zu zwei Folgesätze („Es …“, „Seine …“, „Im Jahr …“) bleiben beim Tier – auch über eine Zahl-Grafik
  hinweg –, ein Herz-Satz ohne Wal zeigt das Wesen; im Labor stehen Figur und Wesen weiter innen, ohne Schwenk und Gegenschnitt (`_no_cut`,
  `cam_move`); nach dem Zusammenbruch bleibt das Wesen bis zur Schlussfrage liegen.
  Nach dem 2. Neubau (Video 154, verworfen: Sprecher sagt „neunzig und drei Kilometer“, Zähler „3 KM“; „minus 271“ statt 272; Herz auf dem Titelbild):
  `writer.polish` dreht „neunzig und drei“ zu „dreiundneunzig“; Zähler-Einheit „KM“ wird „KM/H“ bei „Kilometer pro Stunde“; der Satz direkt nach
  einem Tier-Satz („In freier Wildbahn wurden … gemessen“) bleibt beim Tier, solange er keinen neuen Gedanken beginnt (Aber/Doch/Zutat/Superkraft …);
  Titelbild eines Misch-Wesen-Videos zeigt das Wesen (`poster_hero`, `poster`). Für Neubauten: Zahlen im Thema zusätzlich als Wort ausschreiben.
  Nach dem 3. Neubau (Video 155, veröffentlicht): Zähler aus „wenige/mehrere/einige hundert …“ entfällt („100 METER“ lag über dem Kopf des Gepards);
  im Misch-Wesen-Video steht das Bärtierchen im Wald klein am Moospolster statt baumhoch; `writer`: Umlaute für baertier/kaefer/loewe/voegel in
  Hashtags und Suchbegriffen. Selbsttest: `_hybrid`.
  Noch offen: In anderen Mehr-Tier-Videos steht das Bärtierchen weiter groß im Wald. Die Text-KI lässt die verlangte Schlussfrage weg; Zahlen im
  Thema werden nur verlässlich gesprochen, wenn sie zusätzlich als Wort dastehen („gesprochen: dreiundneunzig“). Die Aktion `upload` und der Weg über
  Zernio laden auf YouTube die volle Fassung hoch – die Kurzfassung aus `ytcut` entsteht nur beim direkten Bau mit Upload ohne Zernio.

- Sprechende Geräte (Prüfung 19.11.2026, „Wenn Technik die Kontrolle verliert“ / „Was wäre, wenn deine Geräte die Wahrheit sagen?“, Videos 156/157 –
  `stage._devices`, Schlussdurchgang in `direct`): Tut der Kühlschrank im Satz selbst etwas (`DEVICE_TALK_RE`: meldet, fragt, übernimmt, wirft …), steht er
  als Figur `fridge` neben dem Menschen (`_fridge_in`) – nicht als Großaufnahme ohne Gesicht mit Dosen vor blauem Grund. Folgesätze „Er sagt …“, „Und er
  fragt …“ bleiben bis zu zwei Sätze beim Gerät von eben (`DEVICES`: Kühlschrank-Figur, Fernseher, Router, Wecker). Wecker im Satz: Bibliotheks-`wecker`
  statt Wanduhr `clock`; „um drei Uhr nachts“ (`CLOCK_TIME_RE`) ist eine Uhrzeit und stellt keine Wanduhr auf den Boden. „Dein Router“ steht nicht im
  Rechenzentrum; „Im Auto behauptet das Navi“ spielt auf der Straße, nicht in der Werkstatt (Navi → `car` in `TEXT_PROPS`). Zähler-Einheit ohne Wörter,
  die niemand sagt („7 HEUTE“).
  Neuer Ort `transit` (`places.transit`: Innenraum von Bus/Straßenbahn/Bahn – Fensterband mit Stadt, Haltestangen mit Schlaufen, Sitzreihe): „im Bus“,
  „in der (vollen) Bahn“, „Fahrgäste“ (`HINTS`, `places.ALIASES`); ein Bahnsteig (`station`) mit Fahrgästen im Satz oder direkt nach einer Fahrzeug-Szene
  wird zum Innenraum. Dort läuft niemand durchs Bild, die Fahrgäste stehen und schauen her (`crowd: watch`). Die Text-KI darf `transit` wählen.
  Verneinung (`stage.denied`, `DENY_RE`): „nur ohne Burgen“, „weil er keinen Chip besitzt“ – wovon der Satz sagt, dass es fehlt, steht nicht im Bild
  (weder aus dem Drehbuch noch aus der Bibliothek, auch nicht als Großaufnahme). Der Fernseher im Wohnzimmer wird gezeichnet (`PLACE_HAS` behauptete, er
  stehe schon da – im Bild gab es nie einen). „fassungslos“ ist kein Fass. Kurve aus dem Drehbuch: Richtung nach dem Satz („stürzen ab“ → rot abwärts),
  Überschrift/Unterzeile nur mit Wörtern aus dem Satz (kein „DAX“). Vorgriff im ersten Bild (`_cold_open`) nimmt kein Alltagsbild mehr, das nur aus einem
  Ding und einer Geste besteht (Auto auf der Straße zum Satz „Deine Geräte packen aus“). Hook-Titel: `main` las `script["thumb"]`, das Drehbuch führt den
  Text aber unter `thumbnail.text` – der große Titel im ersten Bild fehlte deshalb in jedem Video. Bibliothek: die automatisch gelernte Zeichnung
  `gameboy` (Nachbild eines Markengeräts) ist entfernt, das Wort zeigt die neutrale `konsole`; für Marken-Geräte wird nichts mehr gelernt (`main.NO_THINGS`).
  `writer.polish`: „hineinschaußt“ → „hineinschaust“. Selbsttest: `_devices`.
  Nach Video 160 (veröffentlicht): ein einzelnes Auge aus der Bibliothek steht nirgends mehr neben Menschen („mustern dich mit großen Augen“ in der Bahn);
  beim Navi-/„im Auto“-Satz draußen sitzt die Figur nicht auf einer Kiste am Gehweg; `writer.polish`: „Es war nämlich nur du“ → „Es warst nämlich nur du“,
  Hashtag „#fy“ → „#fyp“, Umlaute für geraet/kuehlschrank in Hashtags und Suchbegriffen.
  Noch offen: Gäste und Freunde („zeigt allen Gästen“, „deine Freunde grinsen“) kommen nicht ins Bild; Großaufnahmen von Fernseher, Router, Auto stehen
  allein vor Farbgrund; Kaffeemaschine und Joghurt haben keine Zeichnung; die Wanduhr `clock` steht weiter am Boden statt an der Wand.

- Niedliche Gifttiere (Prüfung 19.11.2026, Termin 21 Uhr, Plan „Tödlich niedlich: Diese 3 Tiere …“, Video 161): Die Engine kannte weder Pfeilgiftfrosch
  noch Schnabeltier noch Kugelfisch – im Video standen ein grüner, automatisch gelernter Frosch-Klecks, ein Dampfer auf dem Fluss und ein Goldfisch.
  Neue gezeichnete Wesen (`extras.creature`): `frog` (knallgelber Pfeilgiftfrosch, `hop` = hüpft), `platypus` (Schnabeltier mit Entenschnabel und
  Biberschwanz, `spur` = hebt das Hinterbein und zeigt den Giftsporn mit Warn-Ring), `puffer` (Kugelfisch, `puff` = bläst sich zur Stachelkugel auf).
  Regie `stage._cute_animals` (Schlussdurchgang, `CUTE_ANIMALS`): Nennt der Satz eines der Tiere, steht es groß und allein in seinem Lebensraum (Frosch im
  Wald, Schnabeltier am sandigen Flussufer, Kugelfisch unter Wasser); bis zu zwei Folgesätze, die sichtbar weiter von ihm handeln (`CUTE_NEXT_RE`: „Sein
  Hautgift …“, „Er bläst sich auf …“), bleiben bei ihm – gespiegelt und mit Handlung. Geht es ums Anfassen (`CUTE_TOUCH_RE`), weicht der Mensch erschrocken
  zurück und das Tier sitzt klein daneben. Sätze über Essen und Köche (`CUTE_SKIP_RE`) und Redewendungen („Frosch im Hals“) bleiben, wie sie sind.
  Köche (`stage._cooks`, `COOK_RE`): Nennt der Satz einen Koch, steht eine Figur mit Kochmütze (`rig`, Hut `chef`) und weißer Jacke in der Küche –
  vorher lief die Hauptfigur durch die Küche. Die automatisch gelernten Notbehelfe `schnabeltier` und `pfeilgiftfrosch` sind aus `shapes.json` entfernt;
  die Wörter gelten als bekannt (`main.known_thing`). Die Text-KI darf `frog`, `platypus`, `puffer` besetzen. Selbsttest: `_cute`.
  Nach dem 1. Neubau (Video 162): „Er passt auf deine Handfläche“ (`CUTE_PALM_RE`) und „Es sitzt in seiner Haut …“ nach einer Zahl-Grafik bleiben
  beim Tier (vorher Großaufnahme des Menschen – Szenen ohne `actors` wurden übersprungen, die Grafik zählte nicht mit). Das erste Bild eines solchen
  Videos zeigt Frosch und Schnabeltier nebeneinander am Ufer statt eines Menschen am Fluss. Folgesätze wechseln die Blickrichtung. Kochmütze niedriger
  (füllte in der Großaufnahme das halbe Bild), der Koch redet statt mit Fragezeichen zu grübeln. Auswahl-Einblendung mit zwei Antworten zur Frage
  „Welches der drei …?“ entfällt. Kugelfisch ohne Zorn-Zeichen. Giftsporn größer gezeichnet.
  Nach dem 2. Neubau (Video 163): Das Titelbild zeigte einen grünen Außerirdischen – „Australien“ enthält „alien“ (`TOPIC_CREATURES`, Weltraum-Hinweis).
  Das Muster verlangt jetzt den Wortanfang.
  Nach dem 3. Neubau (Video 164, verworfen; veröffentlicht wurde 163): Besetzt die Text-KI in einem Kugelfisch-Video den Ersatz-Goldfisch (`fish`), wird er
  zum Kugelfisch. Folgesätze über Farbe, Fressfeinde, Nahrung bleiben beim Tier.
  Noch offen: Der geschärfte Einstieg der Text-KI macht aus „alle drei sind giftig“ ein „tödlich giftig“ samt Stempel, obwohl das Schnabeltier für
  Menschen nicht tödlich ist; „landet in Japan auf dem Teller“ spielt in einem Schnellrestaurant mit Passanten; Jäger mit Blasrohr haben kein Bild; eine
  Hand, auf der der Frosch sitzt, gibt es nicht; die verlangte Schlussfrage fehlt je nach Neubau.

- Ausbau 20.11.2026 (keine offenen `needs` in den Plänen; Wünsche aus den Mittelalter-, Weihnachts-, Gänsehaut- und Geräte-Videos):
  Bibliothek von Hand gezeichnet: `kompass` (Taschenkompass aus Messing mit rot-weißer Nadel; neu). Neu gezeichnet statt der vorläufigen Fassung:
  `knoblauch` (Knolle mit einzelner Zehe), `kessel` (gusseiserner Kochkessel auf drei Füßen mit Eintopf, Henkel und Dampf – ohne den Alias „topf“),
  `kamin` (gemauerter Kamin mit Holzsims und brennenden Scheiten – ohne den Alias „ofen“: „Backofen“/„Ofen“ ist kein Kamin), `kalender`
  (Abreißkalender zum Aufstellen, ein Tag rot markiert, keine Ziffern), `sofa` (blaues Zweisitzer-Sofa mit Kissen), `neonreklame` (Schild am Mast
  mit Neonröhren-Rahmen, Pfeil und Zickzack, ohne Schrift – pulsiert; als Bild 2,4 m hoch), `jacke` (orange Steppjacke am Kleiderbügel).
  Der Wunsch `navi` ist erledigt (seit der Prüfung vom 19.11. zeigt ein Navi-Satz das Auto auf der Straße).
  Noch offen (vorläufige Zeichnungen der Text-KI): kaffeebohne, tarantel, insekt, erdloch, keule, radar, kunststoffbecken, pinzette, nachricht,
  zigarette, notenschluessel, schwamm, ohr, ohrstöpsel. Offene Wünsche ohne Zeichnung: staub, raum, polyp, knie, anwaltstitel, toplitzsee, miete,
  algorithmus, statistik, musik, knall, friteuse, dach, hand, handfläche (greifbar davon: polyp, knie, friteuse, dach, hand/handfläche – eine
  Hand, auf der ein Tier sitzt, wäre eine eigene Haltung der Figur, kein Bibliotheks-Gegenstand).

- Prüfung 20.11.2026, Termin 18 Uhr (Plan „Unpassend lachen: Warum das Gehirn bei Beerdigungen ausrastet“):
  Neuer Ort `chapel` (`places.chapel`): Kirche von innen – Steinwand, drei Spitzbogenfenster mit buntem Glas, Altar mit Kerzen und Blumen,
  Bankreihen, roter Läufer. `church` bleibt die Kirche von außen. Neuer Schlussdurchgang `stage._funeral_story` (greift bei Beerdigung,
  Trauerfeier, Beisetzung, Sarg … in Thema oder Text): Szenen mit Ort `church` und Sätze „in der Kirche“, „Trauergäste“, „Pfarrer“ spielen im
  Kirchenraum (außer „vor der Kirche“, „Friedhof“, „draußen“); Kirchenraum und Friedhof bekommen `_mourn` – alle Menschen tragen Schwarz,
  niemand trägt Kappe oder bunte Mütze (`stage.MOURN`, auch die Menge aus `_crowd`), Trauergäste stehen auch am Grab (`crowd_ok`), niemand
  schlendert, jubelt, tanzt oder rennt, kein Auto und kein Wetter im Kirchenraum.
  Neue Requisiten `vacuum` (Bodenstaubsauger mit Schlauch und Düse) und `vacuum_broken` (Deckel aufgesprungen, Knall-Zacken, Staubwolke, Flusen
  am Boden). „Staubsauger“ im Satz stellt ihn ins Bild (`TEXT_PROPS`); sagt der Satz „explodiert / Knall / kaputt / raucht“, steht er ab da
  kaputt da und ersetzt Qualm und Feuer-Explosion (`stage._household`). Selbsttest-Fall `_funeral`.
  Nach Video 167/168 (erster Neubau): Der Vorgriff im ersten Bild (`_cold_open`) entfällt, wenn der erste Satz seinen Ort nennt und dort
  spielt („Ich stand auf einer Beerdigung …“ lief im Wohnzimmer); „Beerdigung“, „Begräbnis“, „Beisetzung“ sind Orts-Namen für `graveyard`,
  „Trauerfeier“ für `chapel`. Ein Staubsauger, an den nur gedacht wird, steht nicht im Kirchenraum; nie zwei Staubsauger ineinander.
  Neue Haltung `laugh` (`rig.pose_at`: Kopf im Nacken, Augen zugekniffen, Mund weit offen, Schultern beben) – „pruste los“, „loslachen“,
  „Lachkrampf“, „vor Lachen“ setzen sie (`BODY_ACTS`), mit fröhlichem Gesicht statt Schreck. Herzschlag-Grafik (`pulse`) nur zu einem Satz
  über Puls, Herz oder Adrenalin. Die Ecken-Zeile des Drehbuchs verliert eine Uhrzeit, die kein Satz nennt, auch wenn Szenen eigene Zeilen
  haben (`render.build_ass`). Satz ohne Figur im Kirchenraum oder am Grab: die Hauptfigur grübelt dort. Für „Teppich“, „Staub“,
  „Beerdigung“ wird nichts gelernt (der gelernte „Teppich“ war ein Tisch mit Muster und ist entfernt).

- Prüfung 20.11.2026, Termin 21 Uhr (Plan „Tattoo-Studio gegen Nagelstudio: Wer verdient wirklich mehr?“):
  Neue Orte `tattoostudio` (dunkle Wand mit gerahmten Motiv-Bögen, Leucht-Herz ohne Schrift, schwarze Liege, Rollwagen mit Farbfläschchen,
  Ringlicht) und `nailstudio` (rosa Wand, Regal voller Nagellack, runder Spiegel, Arbeitstisch mit Bogenlampe, Härtelampe, Hocker).
  Namen wie „tattoo_shop“, „Tattoo-Studio“, „nail_salon“, „Nagelstudio“, „Maniküre“ führen dorthin (`places.ALIASES`).
  Neue Requisiten `tattoomachine`, `nailfile`, `nailpolish` – klein, gedacht für die Hand der Figur (`hold`).
  Neuer Schlussdurchgang `stage._studio_story` (greift bei Tattoo/Tätowieren oder Nagelstudio/Nägel/Maniküre in Thema oder Text): Ein Satz
  übers Tätowieren bzw. über Nägel spielt im passenden Studio, die Figur hält Maschine bzw. Feile, kein Schnitt auf ein Ding allein
  (`_no_insert`). Jede Figur merkt sich ihr Studio: Folgesätze ohne eigenen Ort spielen wieder dort; stehen beide zusammen im Bild und der
  Satz nennt kein Studio, ist der Ort neutral. Drinnen kein Wetter, kein Auto, keine Passanten. Selbsttest-Fall `_studios`.
  Nach Video 171 (erster Neubau): `stage._unpaid` – sagt der Satz „unbezahlt“, „bezahlt … niemand“, „kostenlos“, liegt und hält niemand Geld
  (Tobi hielt bei „bezahlt ihm niemand“ einen Stapel Scheine). Fläschchen, Feile und Maschine liegen im Studio nie am Boden: in die Hand
  der Figur oder weg. Plan-Figuren unter `who` werden zu `actors` (`writer`).
  Nach Video 172 (zweiter Neubau, verworfen): `_studio_story` tauscht die Figur, wenn der Satz vom anderen handelt („nimmt Tobi dreimal so
  viel ein“ – im Bild war Nina; „Tätowierer verdienen …“ – Nina stand im Tattoo-Studio): die genannte Person bzw. die Besitzerin des
  Studios steht in ihrem Studio. `stage._score_labels`: der Punktestand trägt die Namen des Duell-Bilds (statt „PUNKT NÄGEL“).

- Ausbau 21.11.2026 (keine offenen `needs` in den Plänen; aufgeräumt wurden die ältesten vorläufigen Zeichnungen und das Studio-Video):
  Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `kaffeebohne` (zwei geröstete Bohnen mit Kerbe; auch „Bohne/Bohnen“), `keule`
  (Holzkeule mit Astknoten und Griffwicklung), `radar` (Radarstation: Häuschen, Gittermast, schräge Schüssel mit Funkwellen – pulsiert; als Bild 8 m,
  steht damit in keinem Zimmer), `pinzette` (offene Stahlpinzette; der Alias „zange“ ist weg), `notenschluessel` (Notenblatt mit Violinschlüssel und
  zwei Noten; auch „Notenschlüssel“, „Notenblatt“, „Notenlinien“), `schwamm` (gelber Küchenschwamm mit grüner Scheuerseite und Schaum), `ohrstöpsel`
  (zwei orange Schaumstoff-Stöpsel am Band, kein Markenname als Alias), `gelnagel` (Fächer bunter Kunstnägel auf einem Ständer statt eines einzelnen
  abgeschnittenen Fingers; ohne den Alias „fingernagel“).
  Entfernt: die vorläufigen Zeichnungen `tattoomaschine`, `nagelfeile`, `tätowiernadel` – dafür gibt es seit dem 20.11. die gezeichneten Requisiten
  `tattoomachine` und `nailfile`, die die Figur im Studio in der Hand hält; die Bibliotheks-Fassungen lagen zusätzlich am Boden. „Gel“ ist ein Stoff,
  kein Ding (`main.NO_THINGS`); „Nagelgel“, „UV-Gel“, „Aufbaugel“ zeigen das Fläschchen `nailpolish`.
  Noch offen (vorläufige Zeichnungen der Text-KI): tarantel (Alias „spinne“ – gehört als Wesen gezeichnet), insekt, erdloch (Alias „loch“ zu weit),
  kunststoffbecken (Alias „becken“ zu weit), nachricht (Briefumschlag bei jedem „Nachricht“), zigarette, ohr (Körperteil allein im Bild).
  Offene Wünsche ohne Zeichnung: raum, polyp, knie, anwaltstitel, toplitzsee, miete, algorithmus, statistik, musik, knall, friteuse, dach, hand,
  handfläche, steuererklärung (greifbar davon: polyp, friteuse, dach, steuererklärung).

- Ausbau 23.11.2026 (13-Uhr-Termin „3 Zeichen, dass deine Situationship in dich verliebt ist“: raum; dazu die vorläufigen Zeichnungen aus dem
  Smartphone-1800- und dem Telefon-Video): „Raum“ ist kein Ding (`main.NO_THINGS`: raum, räume) – jede Szene spielt in einem Raum, „Die Augen
  suchen dich im Raum“ braucht keine Zeichnung; der Plan ist damit nicht mehr blockiert.
  Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `kutsche` (rote Reisekutsche mit Speichenrädern, Kutschbock, Laterne und einem
  braunen Pferd an der Deichsel; auch Pferdekutsche, Postkutsche, Droschke – der Alias „wagen“ ist weg: „der Wagen bremst“ meint ein Auto),
  `funkmast` (rot-weißer Gittermast mit drei Sektor-Antennen, Richtfunk-Schüssel und Funkwellen; als Bild 15 m, damit die Spitze im Bild bleibt;
  auch Mobilfunkmast, Sendemast, Antennenmast), `steckdose` (weiße Wandsteckdose von vorn), `mikrofon` (Studiomikrofon mit Korb und Bügel auf
  Tischfuß; ohne den englischen Alias „mic“), `schädel` (Schädel von vorn; Totenkopf, Totenschädel – „Schädelknochen“ bleibt beim Schaubild
  `voice`), `fotoapparat` (Kamera von vorn mit großem Objektiv, ohne Vorbild-Modell; auch Kamera, Spiegelreflexkamera), `erdloch` (Loch im Boden
  mit Aushub-Hügel und Spaten; Grube – der Alias „loch“ ist weg). Selbsttest: `_ausbau2311`.
  Noch offen (vorläufige Zeichnungen der Text-KI): kunststoffbecken (Alias „becken“ zu weit; für den Krebs gibt es das Becken `tank`), ohr
  (Körperteil allein im Bild). Offene Wünsche ohne Zeichnung: polyp, knie, anwaltstitel, toplitzsee, miete, algorithmus, statistik, musik, knall,
  friteuse, dach, hand, handfläche, steuererklärung (greifbar davon: polyp, friteuse, dach, steuererklärung). Aus dem 1800-Video fehlen weiter
  Kerker, Marktstände und eine Kirche der Zeit; das Pferd gibt es bisher nur an der Kutsche, nicht als eigenes Wesen.
- Ausbau 25.11.2026 (13-Uhr-Termin „Was wäre, wenn du die Karte eines Open-World-Spiels in der echten Welt erkunden müsstest?“: minimap, markierung,
  symbol, rucksack, socke; dazu stift und eiskristall aus den Plänen vom 24.11. und die vorläufigen Zeichnungen geschenk, pizza):
  Neue Requisiten (`extras.py`, beide schweben frei im Bild – `extras.SKY` – und leuchten auch im Halbdunkel, `stage.GLOWS`): `markers`
  (`p_markers`: sechs bunte Karten-Stecknadeln mit schlichten Zeichen – Ausrufezeichen, Stern, Fragezeichen, Haus, Raute, Punkt – ploppen nacheinander
  über den Köpfen auf; Wörter Markierung, Kartensymbol, Questmarker, Wegpunkt) und `minimap` (`p_minimap`: runde Mini-Karte mit Straßen, Wasser,
  Richtungspfeil und pulsierendem Ziel; Wörter Minimap, Mini-Karte, Mini-Radar). Beides frei erfunden – keine Karte, kein Zeichen eines echten Spiels.
  `TEXT_PROPS`: „Symbole … im Sichtfeld/in der Luft/auf der Karte“, „zu denselben Symbolen“ → `markers`; ein bloßes „Symbol“ zeigt nichts
  (`main.NO_THINGS`: symbol, zahl – dafür wird nichts gelernt). `stage._map_hud` (nach `_last_look`): stehen beide in einer Szene, bleibt die
  Mini-Karte nur, wenn der Satz sie nennt, sonst die Markierungen (zusammen verdeckten sie einander). Die Text-KI darf beide setzen (`writer`).
  Bibliothek von Hand gezeichnet: `rucksack` (blauer Rucksack mit Klappe, Riemen, Vortasche; auch Ranzen), `socke` (ein Paar Ringelsocken, eine mit
  Flicken; auch Strumpf), `eiskristall` (sechsarmiger Kristall, pulsiert; auch Schneeflocke). Neu gezeichnet statt der vorläufigen Fassung: `stift`
  (gelber Bleistift schräg mit Radiergummi – ohne die englischen Aliasse „pen“/„pencil“), `geschenk` (rote Schachtel mit gelber Schleife – ohne
  „present“ und „pakete“; bleibt das Päckchen in der Hand bei `SURPRISE_RE`), `pizza` (Salamipizza auf dem Brett, ein Stück fehlt). Selbsttest: `_ausbau2511`.
  Hinweis: Titel und Hashtags des 13-Uhr-Plans nennen eine echte Spielwelt und ein Marken-Spiel beim Namen – gezeichnet wurde nichts davon.
  Noch offen (vorläufige Zeichnungen der Text-KI): kunststoffbecken (Alias „becken“ zu weit; für den Krebs gibt es `tank`), ohr (Körperteil allein
  im Bild). Offene Wünsche ohne Zeichnung: polyp, knie, anwaltstitel, toplitzsee, kunststoffbecken, miete, algorithmus, statistik, musik, ohr, knall,
  friteuse, dach, hand, handfläche, steuererklärung, countdown, blick, blut, primzahl, nase (greifbar davon: polyp, friteuse, dach, steuererklärung;
  für `primzahl` gibt es die Grafik `primes`, für `countdown` den Zähler – beide Wörter kennt `main.known_thing` noch nicht).
- Ausbau 26.11.2026 (13-Uhr-Termin „Motivation: Fang einfach an, bevor du bereit bist“: hantel; dazu die vorläufigen Zeichnungen aus dem
  Spätkauf-, Phantom-Vibrations- und Krebs-Video und der Wunsch friteuse): Bibliothek von Hand gezeichnet: `hantel` (Kurzhantel quer, zwei Scheiben
  je Seite; auch Kurzhantel, Langhantel – die Figur hält sie über `hold: hantel` in der Hand). Neu gezeichnet statt der vorläufigen Fassung: `kasse`
  (Registrierkasse mit Tasten, Anzeige, Bon und Schublade – nicht bei „Krankenkasse“), `lieferwagen` (heller Kastenwagen mit Paket-Zeichen, ohne
  Schriftzug und ohne Farben eines Paketdienstes; auch Transporter, Kastenwagen), `spätkauf` (Ladenfront mit Markise, Regal im Schaufenster,
  Getränkekisten, Leuchtschild mit Mond ohne Schrift; auch Späti, Kiosk – ohne „tante-emma-laden“), `tabellendokument` (Blatt mit Tabelle; auch
  Tabelle, Tabellenblatt – ohne den Markennamen „excel“ und ohne das zu weite „dokument“), `hose` (Jeans – ohne die englischen Aliasse; am Leib
  getragen bleibt sie über `stage.WORN_THINGS` aus dem Bild), `kunststoffbecken` (offene blaue Plastikwanne mit Wasser – ohne das zu weite „becken“).
  Neu: `friteuse` (Tischgerät mit Korb voller Pommes; auch Fritteuse). `stage.HINTS`: „vor/nach/während der Arbeit“ ist eine Zeitangabe und kein
  Büro mehr (die Hantel-Szene des 13-Uhr-Plans spielte im Büro). Selbsttest: `_ausbau2611`.
  Noch offen (vorläufige Zeichnung der Text-KI): ohr (Körperteil allein im Bild). Offene Wünsche ohne Zeichnung: polyp, knie, anwaltstitel,
  toplitzsee, miete, algorithmus, statistik, musik, knall, dach, hand, handfläche, steuererklärung, countdown, blick, blut, primzahl, nase, nerv,
  oberschenkel (greifbar davon: polyp, dach, steuererklärung; Körperteile und Abstraktes gehören eher in `main.NO_THINGS`).
- Ausbau 27.11.2026 (13-Uhr-Termin „Mein Wecker terrorisiert mich jeden Tag“: haferbrei, sirene; dazu die letzten vorläufigen Zeichnungen und die
  greifbaren Wünsche): Bibliothek von Hand gezeichnet: `haferbrei` (Schüssel mit Brei, Blaubeeren, Bananenscheiben, Holzlöffel, Dampf; auch Porridge,
  Haferschleim), `sirene` (rote Rundumleuchte auf dunklem Sockel mit Lichtkegeln – pulsiert; auch Alarmsirene, Warnleuchte, Rundumleuchte), `dach`
  (rotes Ziegeldach mit Gaube, Schornstein und Regenrinne über einem Streifen Hauswand; als Bild 4,5 m, steht damit in keinem Zimmer; auch Dächer,
  Hausdach, Dachziegel – „dachte“ und „Dachboden“ zählen nicht), `polyp` (Polyp auf einem Stein mit acht Fangarmen und einer Knospe – pulsiert; auch
  Korallenpolyp, Hydra), `steuererklärung` (grünes Formular mit Feldern, Büroklammer und Stift, ohne Schrift; auch Steuerformular, Steuerbescheid).
  Neu gezeichnet statt der vorläufigen Fassung: `zahnprothese` (obere und untere Prothese, leicht geöffnet; „Gebiss“ allein bleibt in `main.NO_THINGS`).
  Entfernt: die vorläufige Zeichnung `ohr` – Körperteile allein im Bild gibt es nicht. `main.NO_THINGS` kennt jetzt Ohr, Nase, Knie, Hand, Handfläche,
  Oberschenkel, Nerv, Blut, Blick sowie Miete, Algorithmus, Statistik, Knall, Anwaltstitel, Toplitzsee, Countdown, Primzahl – dafür wird nichts mehr
  gelernt, die Wünsche sind damit erledigt (für Countdown/Primzahl gibt es Zähler und die Grafik `primes`, für den Toplitzsee `_lake_story`).
  Regie (`stage.direct`): Im Schlafzimmer darf die Sirene als zweites Ding neben dem Wecker stehen („Der Wecker spielte Sirenen ab“ – sonst ist dort
  nur Platz für ein Ding); nennt der Satz Haferbrei, fliegt die Suppenschüssel raus, die das Drehbuch als Notbehelf gesetzt hat. Selbsttest: `_ausbau2711`.
  Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Der Polyp ist ein Bibliotheks-Gegenstand, kein Wesen – unter Wasser neben einem
  groß gezeichneten Tier erscheint er nur, wenn `SEA_TARGETS` ihn zulässt.
- Prüfung 23.11.2026, 18-Uhr-Termin (Video 192 „Das Rätsel der verschlossenen Tür auf dem Dachboden“, Kategorie `nachricht`):
  - Ort aus einem zusammengesetzten Ding-Wort („Countdown zu deiner Dachbodentür“, `COMPOUND_THING_RE`) gilt nicht, wenn die Bildbeschreibung
    (`see`) ausdrücklich einen anderen Ort nennt – die Figur schlief auf dem Dachboden-Fußboden. „Zimmer“ mit schlafender Figur oder
    Nachttisch/Bett im Satz ist das Schlafzimmer (`bedroom`), nicht das Wohnzimmer.
  - Nachrichten im Bild werden nie abgeschnitten: `graphics.msg_lines` bricht lange Zeilen um (bis sieben Zeilen), Handy-Chat bis fünf, Sperrbildschirm
    bis vier Zeilen, Text bis 96 Zeichen am Wortende gekürzt (`_short_msg`). In Geschichten (`stage.STORY_STYLES`) ist der Wortlaut einer
    Handy-Nachricht Handlung – Zahlen darin gelten nicht als „erfunden“, die Uhr des Sperrbildschirms auch nicht.
  - Herzschlag-Kurve zu „Der Countdown erreicht null“: wird zur großen Zahl (Kategorie `nachricht`: Kapitelkarte), wenn Zahl und Wort im Satz fallen.
  - `news` mit `tv: true` (setzt die Regie, wenn der Satz vom Fernsehen spricht): Fernseher mit Sendebild und Laufband statt Zeitungsseite (`_news_tv`).
  - Tür steht offen, wenn sie laut Satz aufspringt/aufgeht (`stage._door_story`, `extras.DOOR_OPEN`) – auch in den Folgesätzen am selben Ort, bis sie
    jemand schließt; Verneinung und Frage zählen nicht.
  - Die Uhr zeigt die Uhrzeit, die der Satz nennt (`stage.clock_time`, `extras.CLOCK_AT`).
  - Was laut Satz irgendwo liegt/steht („im Kühlschrank liegt … ein Regenschirm“, „Handy vibriert auf dem Nachttisch“), hält niemand in der Hand.
  - Aktion `fall` ohne Sturz im Satz oder in der Bildbeschreibung (`FALL_SAID_RE`) wird `shocked` – die Figur lag sonst reglos am Boden.
  - Selbsttest: `_msg192`.

## Sprechender Wecker, Leute an der Tür (Prüfung 27.11.2026, Video 225)
- Wesen `wecker` (`extras.creature`): Wecker mit Gesicht auf dem Zifferblatt, Glocken, Armen und Beinen. Zustände: freundlich (`emotion happy`),
  klingelt/brüllt (`action ring` oder `emotion angry`: roter Schein, Schall-Bögen, Glocken schlagen), lacht (`action laugh`), sanft-unheimlich
  (`action soft`). Größe `CREATURE_SIZE["wecker"]`. Heißt eine Figur der Besetzung „wecker“ (kind robot/agent), wird sie dieses Wesen.
- Regie `stage._wecker_story` (nur wenn `wecker_story`: Thema nennt den Wecker und er tut in mindestens zwei Sätzen selbst etwas): Jeder Satz, der
  vom Wecker spricht („Wecker“, „er/ihm/ihn“, „Gerät“, „Snooze“), zeigt die Figur neben dem Menschen im Zustand des Satzes – kein loser kleiner
  Wecker, keine Großaufnahme eines stummen Weckers. „Roboterlachen“: der Wecker allein und groß. „drückte auf Snooze“: die Hand liegt auf dem Wecker.
  „koche ich ihm Haferbrei“: Schüssel in der Hand. Jedes dritte Bild gespiegelt.
- Regie `stage._door_people`: „Die Nachbarn klopften … an meine Tür“ (`KNOCK_RE`) zeigt zwei verärgerte Nachbarn im Hausflur statt der Hauptfigur;
  „verriegelte … die Tür“ (`LOCKED_RE`) zeigt die Requisite `door_locked` (Riegel, Vorhängeschloss, rotes Lämpchen) statt Tür + losem Schloss;
  „hat meine Mutter blockiert“ (`BLOCKED_RE`): die Blockierte steht nicht im Zimmer.
- Drehbuch (`writer.polish(js, topic)`): Ein Schlusssatz, der nur das Thema abschreibt, entfällt; beginnt die Beschreibung mit dem Titel, entfällt die
  doppelte Zeile. `main.make`: Ein vorbereitetes Drehbuch gilt schon als zu kurz, wenn es mehr als 2 s (vorher 5 s) unter der Mindestlänge liegt –
  sonst endet das Video mit Sekunden stummem Standbild.
- Selbsttest: `_pruef2711`.

## Exoskelett wird getragen (Prüfung 27.11.2026, Video 227)
- `rig.Look.outfit`: `exo` (Metallschienen an Armen und Beinen, Gelenkmotoren, Brustgurt mit Leuchtkern, Akku-Tornister mit drei Ladebalken über der
  Alltagskleidung) und `exo_off` (Akku leer: nichts leuchtet, ein roter Restbalken). Die Regie setzt es je Figur über `_outfit`.
- Regie `stage._exo_story` (wenn `exo_story`: Kern des Themas nennt das Exoskelett oder drei Sätze tun es): Die Hauptfigur trägt das Exoskelett in
  jeder Szene. Akku leer / ohne Strom (`EXO_OFF_RE`) → `exo_off`, gebeugt und erschöpft; „drückt dich zu Boden“ (`EXO_HEAVY_RE`) ebenso gebeugt;
  „hebst/stemmst … Kilo“ (`EXO_LIFT_RE`) → Langhantel über dem Kopf (`_lift: barbell`, `stage._barbell`, gestreckte Arme über `pose.extra["reach"]`);
  „Schritttempo“/verneintes Rennen → gehen statt rennen. Lose Dinge daneben entfallen (`EXO_JUNK`: gelernter Roboter, Automotor, Bizeps, Wippe),
  ebenso der harte Schnitt auf sie. Titelbild (`stage.poster`): Figur im Exoskelett.
- `main.NO_THINGS`: Für „Exoskelett“ wird nichts gelernt (gelernt wurde ein blauer Roboter, der neben der Figur stand); die vorläufige Zeichnung ist
  aus `shapes.json` entfernt.
- Selbsttest: `_pruef2711b`.

## Tetris-Effekt: Bausteine fallen durchs Bild (Prüfung 27.11.2026, Video 231)
- `extras.fallblocks(img, t)`: halb durchsichtige Bausteine aus zwei bis vier Quadraten fallen ruckweise von oben durchs Bild und lösen sich über dem
  Boden auf. Frei erfundene Formen und Farben – kein Spielfeld, keine Punkteanzeige, kein Schriftzug des echten Spiels. Gezeichnet wird hinter den Figuren
  (`stage._frame`, Schalter `fx["blocks"]` aus dem Szenen-Feld `_blocks`).
- Regie `stage._tetris_story` (wenn `tetris_story`: Kern des Themas nennt Tetris/Blockspiel oder zwei Sätze tun es): Sätze über fallende Blöcke, Steine,
  Bausteine, Formen, das innere Auge, Einschlafen und Träumen (`TETRIS_BLOCK_RE`) bekommen `_blocks`; eine Großaufnahme eines Gegenstands entfällt dort.
  „Tetris spielen / zocken“ (`TETRIS_PLAY_RE`) mit Mensch im Bild: keine Großaufnahme des leeren Bildschirms; steht kein Rechner im Bild
  (Notaufnahme), hält die Figur das Handy.
- Schwerelosigkeit: „Symbole/Anzeigen/Pfeile/Bausteine schweben in der Luft“ (`HUD_AIR_RE`) hebt weder Figur noch Autos an – vorher flogen Figur und
  Autos durch die Luft, sobald im Satz Symbole „schwebten“.
- Selbsttest: `_pruef2711c`.
- Nachtrag Video 232: Für „Tetris-Block/-Stein“ wird nichts mehr gelernt (`main.NO_THINGS`; der gelernte lila Klotz stand in fünf Szenen am Boden und
  füllte vier Sekunden allein das Bild), die Zeichnung ist aus `shapes.json` entfernt, die Regie wirft solche Requisiten heraus. „Tetris spielen“ setzt
  `_no_insert`. Wer in einer Baustein-Szene schläft, schläft nachts, ohne Handy und Musiknoten. `stage._plates_apart`: Das Gehirn wird unter einem
  Notizzettel klein gezeichnet, damit der Zettel nicht auf seinem Kopf klebt.

## Barbershop und Friseursalon (Ausbau 28.11.2026, Plan „Barbershop gegen Friseursalon – wer verdient mehr?“)
- Orte `barbershop` (`places.barbershop`: dunkelgrüne Wand, Spiegel mit Glühbirnen-Leiste, Ablage mit Fläschchen und Rasierpinsel, roter Barbierstuhl,
  gestreifte Barbier-Säule – kein Schriftzug) und `hairsalon` (`places.hairsalon`: heller Raum, Bogenspiegel mit Leuchtrand, Pflegeflaschen, Föhn im Halter,
  Trockenhaube, Waschplatz). Alias: Friseur, Friseursalon, Frisör, Haarsalon → `hairsalon`; Barber, Barbier, Herrenfriseur → `barbershop`. Ein bloßes „Salon“
  ist absichtlich kein Alias (Nagelsalon, Beauty-Salon).
- Requisiten (`extras.py`, klein, für die Hand): `scissors` (Friseurschere, schnippt; Wunsch „Haarschnitt“), `clippers` (Haarschneidemaschine, surrt),
  `razor` (Rasiermesser mit Pinsel; Wunsch „Bartpflege“), `hairdryer` (Föhn mit Luft-Strichen). Text-Hinweise in `stage.TEXT_PROPS`
  („die Schere zwischen Arm und Reich“ zählt nicht).
- Regie: `stage._studio_story` arbeitet jetzt mit der Tabelle `stage.STUDIOS` (Ort → Wörter für den Ort, Wörter für die Arbeit, Werkzeug) für Tattoo-Studio,
  Nagelstudio, Barbershop und Friseursalon. Nennt der Satz den Barbershop bzw. Friseursalon, spielt er dort – auch wenn das Drehbuch mangels Ort
  `tattoostudio`/`nailstudio` angibt (so steht es im vorbereiteten Plan). Beschreibt der Satz die Arbeit, hält die Figur das Werkzeug (Bart → Rasiermesser,
  Föhnen/Styling → Föhn). Weitere Läden dieser Art: Ort zeichnen, Zeile in `STUDIOS`, Werkzeug in `STUDIO_TOOLS`.
- Bibliothek: `akku` (Akkupack mit Ladebalken und Blitz) und `magazin` (Zeitschrift ohne Schrift) von Hand neu gezeichnet, `auto` entfernt.
- Selbsttest: `_ausbau2811`. Offen: Kundschaft sitzt nicht im Stuhl (keine Sitz-Haltung im Barbierstuhl), Umhang und Haare-Schneiden als Bewegung fehlen.

## Rubrik „Wer verdient mehr?“: Thema nicht mehr als doppelt verworfen, Geld im Laden (Prüfung 28.11.2026, Video 234)
- `main._stems`: Das Gerüst der Rubrik („gegen“, „verdient“, „Duell“, „Vergleich“, „erfolgreicher“) trägt kein Thema. Vorher galt „Barbershop gegen
  Friseursalon – wer verdient mehr?“ als dasselbe wie das veröffentlichte „Spätkauf gegen Supermarkt: Wer verdient mehr?“ – das vorbereitete Drehbuch
  wurde verworfen und stattdessen ein neues Thema geschrieben (Personal Trainer gegen Fahrlehrer, komplett auf der Straße).
- `stage._studio_money` (läuft am Ende von `stage.direct`): Im Barbershop und Friseursalon stehen die festen Möbel rechts. Der Tisch mit dem Geldstapel
  steht deshalb links vor der Ablage (`pos` 230), die Figur rechts – vorher steckte der Tisch im Barbierstuhl bzw. Waschplatz, bei einem Folgesatz mit
  großer Zahl („Davon gehen Miete … ab“, `_carry_thing`) dreimal nebeneinander. Hält die Figur ihr Werkzeug, entfällt der Geldtisch (der Preis steht auf der Karte).
- Selbsttest: `_pruef2811`.
- Nachtrag Video 235: Abgang einer Figur (`"to": "offright"`/`"offleft"` von einer Stelle im Bild): Sie winkt und geht erst am Ende der Szene hinaus
  (`stage._frame`, `t_mv`) – vorher war sie nach einer halben Sekunde weg und der Laden drei Sekunden leer; die Kamera bleibt bei der Figur statt beim
  Ziel außerhalb des Bildes. Kamerasprung in der Halbnahen (`_camera`, `PUNCH_FACE_Y`): zoomt um das Gesicht, das auf seiner Höhe stehen bleibt – mit
  dem Fixpunkt oben rutschten Mund und Kinn in die Untertitel-Zeile. Nahaufnahme einer Figur, die mit einem Werkzeug in der Hand zeigt: Bildausschnitt
  rückt zur Hand (`c_off`), Rasiermesser und Haarschneider waren am Rand abgeschnitten.

## Motivationsrede: Spiegel-Blick, Schreibtisch statt Meeresgrund, Redewendungen ohne Ding (Prüfung 28.11.2026, Video 237)
- Auslöser: Der Plan „Dein größter Gegner schaut dich jeden Morgen im Spiegel an“ hatte nur `see` und deutsche Ortsnamen, überall dieselbe redende
  Figur, keine Requisiten. Ergebnis: fünf Schreibtisch-Sätze unter Wasser neben einem Goldfisch (der Ort davor war ein „gekappter Anker“), fünf
  Sekunden leere Armbanduhr zu „drei Uhr nachts“, Lichtschalter und Motorblock allein im Bild („leg den Schalter um“, „läuft der Motor“), die
  Fünf-Minuten-Grafik unter dem großen Wort, niemand sah in den Spiegel.
- `writer.has_storyboard`: `see` allein ist kein Bildplan – mindestens jede dritte Szene braucht Requisite, Landschaft, Grafik, eigene Einstellung
  oder eine Figur, die mehr tut als reden/stehen. Sonst wird der Bildplan eigens ausgearbeitet (`writer.storyboard`).
- `places.ALIASES`: „schreibtisch“, „arbeitsplatz“, „desk“ → `office`.
- `stage._speech_places` (nur Rubrik `motivation`, vor `_speech`): unbekannter Ortsname → `place_desc` bzw. Ort aus dem Bildplan-Satz, sonst der Ort
  davor; ferne Orte (`SPEECH_FAR`: unter Wasser, All, Höhle, Karte …), von denen der Satz nicht spricht, werden zum Ort davor, Tiere dort entfallen.
- `stage._speech`: „liegst … im Bett“ + Handy zählt in Motivationsreden auch aus dem Bildplan-Satz; war die Szene ein Insert (Armbanduhr), wird sie zur Figur im Bett.
- `stage._speech_final` (letzter Schritt von `direct`): keine Einstellung `insert`/`graphic` in Motivationsreden (das große Wort läge darauf) – die
  Hauptfigur steht im Bild; Redewendungen (`SPEECH_IDIOM_RE`) bringen keinen Schalter/Motor/Anker mit. Sätze mit „Spiegel“ im Bad zeigen den Blick in
  den Spiegel (`shot: mirror`, höchstens drei, nie zwei hintereinander): neuer Zustand `day` (helles Bad am Morgen, ernster Blick, keine Kerze),
  `clear` wenn Bildplan oder Stimmung ein Lächeln nennen, `stare` nur nachts.
- Nachtrag Video 238: Im Spiegel-Bild lag das große Wort auf Stirn und Haaren („MORGEN“). `_speech_final` setzt `_mirror_low`: `mirror_glass(low=True)`
  zeichnet das Spiegelbild kleiner und tiefer – der Kopf bleibt ganz unter dem Wort. Das Gehirn als Figur neben EINEM Menschen (Motivationsrede) stand
  größer als der Mensch mitten im Bild und verdeckte ihn halb: jetzt Mensch links (`pos` 250), Gehirn rechts (`pos` 790) und kleiner (`_ksz` 0.8), kein Zwischenschnitt.
- Selbsttest: `_speech237`.
- Noch offen: Die Figur „sitzt“ am Schreibtisch auf einem Hocker VOR dem Tisch (kein Stuhl am Tisch, kein Schreiben); eine Wanduhr als Requisite
  steht im Zimmer auf dem Boden.

## Prüfung 28.11.2026, 21-Uhr-Termin (Video 240 „Unbekannte Nummer schickt Countdown und Smart-Home spinnt“, Kategorie `nachricht`)
Gefunden: Das erste Bild zeigte nicht die Nachricht, sondern die Figur, die schon in die Küche rennt (Vorgriff) – die Nachricht der unbekannten
Nummer war im ganzen Video nie zu sehen. „Alle Displays gehen von alleine an“ zeigte ein Handy mit Anrufbild, das wieder ausging; „jeder Bildschirm
zeigt ein Gesicht“ und „dein eigenes Gesicht aus der Zukunft“ zeigten nur die Figur im Wohnzimmer. „Der Router blinkt rot“: gelernter Router mit
blauen Funkwellen. Uhr in der Ecke sprang 3:12 → 3:00 → 3:12; Titelbild-Text „SCHALTER UMLEGEN“ und Beschreibung („Technik schaltet sich aus“)
passten nicht zur Geschichte; Timer, Eilmeldungs-Karte und Puls-Grafik des Plans fielen weg (Zahlen, die niemand spricht).
- `stage._cold_open`: Ist das erste Bild die Nachricht selbst (`shot: graphic`, Grafik `message`), gibt es keinen Vorgriff.
- Neue Zustände der Einstellung `mirror`: `screen_on` | `screen_face` | `screen_smile` (`stage._screen_frame`, `_screen_glass`): Blick über die
  Schulter auf Fernseher, Laptop und Tablet im dunklen Wohnzimmer. `screen_on`: die Schirme springen nacheinander an (blaues Rauschen);
  `screen_face`: auf jedem flackert das Gesicht der Hauptfigur; `screen_smile`: das Gesicht lächelt mit grauen Haaren (Ich aus der Zukunft).
  Die Regie `stage._screen_msg` (nur erzählte Geschichten, nach `_mirror_msg`) setzt sie aus dem Satz (`SCREEN_ON_RE`, `SCREEN_FACE_RE`,
  `SCREEN_SMILE_RE`), höchstens drei Mal, nie zweimal derselbe Zustand hintereinander, nicht bei Verneinung.
- Neue Requisite `router_red` (`extras.p_router_red`): Router mit groß blinkender roter Leuchte; `_screen_msg` setzt ihn als Einschub, wenn der
  Satz Router + rot + blinken/leuchten nennt.
- Selbsttest: `_msg240`.
- Plan `2026-11-28 21:00` von Hand überarbeitet (Bildplan aller Szenen, Nachrichten als Handy-Grafik, „reißt den Kühlschrank auf“, Countdown
  „fünfzehn Minuten“ gesprochen, Schluss mit dem Router, Beschreibung, Titelbild-Text).
- Noch offen: Die Uhr in der Ecke (`script.hud`) wird nicht gegen Uhrzeiten in den Sätzen geprüft; „Display“ im Satz stellt weiter ein übergroßes
  Handy auf den Boden; „Stecker ziehen“ gibt es nicht als Handlung (die Figur zeigt nur auf das Gerät).

## Ausbau 29.11.2026 (Plan „Unbekannte Nummer schickt Countdown und Smart-Home spinnt“: stecker; dazu die vorläufigen Zeichnungen lenkrad, armbanduhr, schalter)
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `stecker` (weißer Schutzkontakt-Stecker schräg mit zwei Stiften, Knickschutz und Kabel am
  Boden; auch Netzstecker, Stromstecker – ohne den englischen Alias „plug“), `lenkrad` (dunkler Kranz mit offener Mitte, drei Speichen, Nabe, Griffleder und
  Mittelmarke, ohne Emblem; auch Lenkräder, Steuerrad), `armbanduhr` (Uhr mit Lederband, Schließe, Krone und Zeigern – ohne die Aliasse „uhr“ und „uhrzeit“:
  „Es ist drei Uhr nachts“ stellte fünf Sekunden eine Armbanduhr ins Bild, Video 237; eine bloße „Uhr“ bleibt die eingebaute Wanduhr), `schalter`
  (Lichtschalter: Wandplatte mit Wippe und Kontroll-Lämpchen; auch Lichtschalter, Kippschalter – ohne „switch“, das ist auch der Name einer Spielkonsole).
- Regie (`stage.direct`, `UNPLUG_RE`): „Du ziehst die Stecker … heraus“, „zieh den Stecker“ → die Figur hält den gezogenen Stecker in der Hand (vorher zeigte
  sie nur auf das Gerät; neben Fernseher und Lautsprecher war für den Stecker am Boden kein Platz). „… den Stecker nicht rechtzeitig gezogen“ zählt nicht.
- Selbsttest: `_ausbau2911`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. „Leg den Schalter um“ als Redewendung zeigt außerhalb der Motivationsreden
  (`SPEECH_IDIOM_RE`) weiter den Lichtschalter; „am Schalter“ (Bank, Post) ebenso. Das Lenkrad liegt als Ding im Bild – eine Figur am Steuer gibt es nicht.

## Prüfung 29.11.2026, 13-Uhr-Termin (Video 242 „Die besten Ausreden für Hausarbeit, die wirklich funktionieren“, Kategorie `comedy`)
Der Staubsauger ist die zweite Hauptfigur der Geschichte („leidet an Existenzangst“, „braucht eine Therapie“, „drohte mit Kündigung“, „fing an, Latein zu
sprechen“, „verlangte die Weltherrschaft“) – im Bild stand er als stummes Gerät viereinhalb Sekunden allein vor braunem Grund, und in den „Er …“-Sätzen
war er gar nicht zu sehen (nur die Hauptfigur im Wohnzimmer). Dazu: Sitzen „auf dem Sofa“ zeigte die Figur auf einem Hocker vor dem Sofa; ein einzelner
Schuh lag auf einem Tischchen im Flur; „die Tassen standen alle in der Spüle“ zeigte eine einzige Tasse.
- Wesen `vacuum` (`extras.creature`): der rote Bodenstaubsauger mit Gesicht – Saugrohr hängt (besorgt, Schweißtropfen), liegt am Boden (ruhig) oder ist
  wie eine Faust erhoben (wütend, zeigt); Mund bewegt sich beim Sprechen. Besetzungs-Namen mit „staubsauger“ werden dieses Wesen statt eines Roboters.
- Regie `stage._vacuum_story` (nach `_wecker_story`): greift, wenn der Staubsauger in mindestens zwei Sätzen selbst etwas tut (`VAC_REF_RE` + `VAC_ACT_RE`).
  Sätze mit „Staubsauger“ und direkte Folgesätze mit „Er …“ zeigen die Figur – neben der Hauptfigur (Seiten wechseln ab) oder allein und groß
  (`_ksz` 1,5) bei „Er …“/Wut, nie zweimal hintereinander allein. Gefühl aus dem Satz (`VAC_ANGRY_RE`, `VAC_LOW_RE`, `VAC_SPEAK_RE`); das Gerät als
  Requisite und in der Hand entfällt, kein Einschub. Ein gewöhnlicher Staubsauger (ein Satz, keine Handlung) bleibt ein Gerät; `vacuum_broken` bleibt.
- Sitzen im Wohnzimmer (Schluss von `direct`, `stage.SOFA_SEAT`): eine einzelne sitzende Figur sitzt auf dem Sofa der Kulisse, ohne Hocker –
  außer der Satz nennt Boden, Teppich, Tisch, Stuhl, Hocker oder Sessel.
- Ein Schuh als Requisite neben einem Menschen entfällt, wenn der Satz keinen Schuh nennt. Einschub mit einem Bibliotheks-Ding und „alle/viele/lauter“
  im Satz zeigt das Ding zweimal nebeneinander.
- Drehbuch: Der Einstieg kündigte „drei Ausreden“ an, gezählt wurde nie, und der Schlusssatz („archäologischer Fundort“) hing in der Luft. Bei der
  Prüfung von Hand geändert (Plan, Neubau mit `plan:<Termin>`): „Ausrede Nummer eins/zwei/drei“, doppelte Frage „wer bezahlt“ gestrichen, neuer Schluss
  mit Frage an die Zuschauer.
- Selbsttest: `_pruef2911`.

## Prüfung 29.11.2026, 18-Uhr-Termin (Video 245 „Unsterbliche Qualle: Wie dieses Tier niemals stirbt“, Kategorie `tiere`)
Gefunden: Das Video zählt drei Tiere auf (Waldfrosch, Bärtierchen, Qualle). Weil ein Satz den Waldfrosch nennt, hat `stage._frost_frog` das ganze
Video übernommen – 70 von 80 Sekunden stand der gefrorene Frosch im Schneewald, während der Sprecher von Weltall, Meeresboden und Polypen erzählte.
- `stage.frog_scope(scenes, topic)`: Der Frosch gehört dem ganzen Video nur, wenn der Kern des Themas ihn nennt (oder mehr als die Hälfte der Sätze
  bei ihm bleibt). Sonst gilt die Frosch-Regie nur im Satz, der ihn nennt, und in direkten Folgesätzen mit „er/sein“ – bis ein neuer Punkt
  („Nummer zwei“), ein anderes Tier (`FF_OTHER_RE`) oder „du“ kommt. In der Aufzählung zeigt ein Satz mit Einfrieren und Auftauen den Frosch im Eis;
  „Herz stoppt“ zählt als kalt (Schild „KEIN HERZSCHLAG“). Die Schleife im Schlusssatz gibt es nur im Frosch-Video.
- Unsterbliche Qualle, Regie `stage._jelly_reborn` (nach `_frost_frog`; greift bei `JELLY_IMMORTAL_RE`: Turritopsis, „unsterbliche Qualle“):
  `extras.creature("jelly", action=…)` kennt `sink` (Tentakel eingezogen, liegt müde auf dem Grund), `morph` (dort, frische Zellen kreisen, Funkeln),
  `polyp` (Stiel mit Fangarm-Kranz und Gesicht) und `bud` (am Polypen lösen sich laufend kleine Quallen). Diese vier stehen auf dem Grund
  (`stage.JELLY_GROUND`, kein Schwebe-Abstand). Die Regie wählt den Zustand aus dem Satz (`JELLY_BUD_RE`, „polyp“, `JELLY_MORPH_RE`, `JELLY_SINK_RE`),
  macht die Qualle bei „alt, krank, verletzt“ besorgt, stellt sie in leere Sätze über Tod/Unsterblichkeit (vorher: Passanten auf der Straße) und
  klein und erschrocken neben den Fisch, wenn sie „gefressen“ wird (vorher: Fisch allein). Eine gewöhnliche Qualle bleibt unverändert.
- Selbsttest: `_pruef2911b`.
- Video 246 (erster Neubau): Die Untertitel-Zeile lief quer über die liegende Qualle und den Polypen, der Zettel „FACHBEGRIFF Transdifferenzierung“ war
  links und rechts abgeschnitten. Qualle am Grund und Polyp stehen jetzt oben auf der Kuppe des Meeresgrunds (Abstand 84 px, Schatten wandert mit);
  `overlays.note` verkleinert die Schrift, bis das längste Wort auf den Zettel passt.
- Video 247 (zweiter Neubau, veröffentlicht): Im näheren Gegenschnitt lag die Untertitel-Zeile noch rund drei Sekunden über dem Mund der liegenden
  Qualle. Für die nächsten Videos: Szenen mit Qualle am Grund/Polyp bekommen `_no_cut` (kein Gegenschnitt).

### Prüfung 29.11.2026 (3) – Video 248 „Was wäre wenn VIDEOSPIEL-GELD echt wäre?“
- Grober Fehler: Das Thema nennt „Videospiel“ und „echte Welt“ – die Regie für Spielwelt-Videos (`stage._game_story`) hielt es für ein Video über Orte
  in Spielen. Dreimal lief die Pixel-Spielwelt, alle anderen Szenen standen am Rechner im Wohnzimmer: kein Geld, kein Auto, kein Supermarkt, kein
  Stromausfall, kein Tauschhandel. Jetzt: `stage.GAME_REALWORLD_RE` („echte/reale Welt“, „echt wäre“, „Videospiel-Geld“, „im Alltag“) schließt solche
  Themen in `game_story` aus – das Video spielt in der Wirklichkeit, der Bildplan gilt.
- „Nach drei Tagen rennen alle Menschen gleichzeitig in die Läden“ wurde zum Kalenderblatt „3 TAGE“. Rennt im Satz eine Menge (`CROWD_RUSH_RE`) und
  hat die Szene eine rennende Menge, bleibt sie Szene (keine Zahlen-Grafik); „rennen … in die Läden“ zählt als Panik (`PANIC_RE`).
- „Tauschhandel“ auf der Straße: Einkaufswagen/Regal des Bildplans entfallen (sie zogen die Szene in einen vollen Supermarkt, der im Satz davor
  geschlossen war), dafür Kiste und Dosen; die Figur hält eine Flasche.
- Ort `supermarkt_empty` (deutsch geschrieben) ist der leere Supermarkt (vorher: volle Regale).
- Nach Video 249 (erster Neubau): Beim Tauschhandel liefen nur Passanten an einer Kiste vorbei. Jetzt stehen sich zwei Figuren gegenüber und reichen
  sich Flasche und Tüte. Preis-Grafik: Sagt der Satz „ein einziges Brot kostet …“, steht über der Zahl „1 BROT KOSTET“ (vorher nur „1 MIO. EURO“).
- Selbsttest: `_pruef2911c`.

## Ausbau 30.11.2026 (Plan „Das passiert nachts vor dem Spiegel im Dunkeln“: fratze, raubtier; dazu die vorläufige Zeichnung brot)
- Wesen `sabertooth` (`extras.creature`): Säbelzahnkatze – gedrungene Raubkatze der Eiszeit mit hohen Schultern, Stummelschwanz, Backenbart, Rückenstreifen und
  zwei langen Säbelzähnen; `action` „stalk“ (schleicht geduckt), „roar“ (Maul aufgerissen), „walk“/„run“. Größen in `HERO_SIZE`/`CREATURE_SIZE`, `LONG_KINDS`.
  Kein Vorbild aus Film oder Spiel. Die Text-KI darf sie besetzen (`writer`: "kind": sabertooth).
- Regie `stage._predator` (nach `_mirror_story`): Nennt der Satz die Säbelzahnkatze (`SABER_RE`) oder ein Raubtier zusammen mit Steinzeit, Urzeit, Eiszeit,
  Vorfahren (`PREDATOR_RE` + `STONEAGE_RE`), steht sie groß und allein draußen (Zimmer und Straßen werden zur Savanne, die Tageszeit bleibt) – kein Mensch
  von heute daneben, kein Schnitt. Im Plan zeigte „ein alter Überlebens-Instinkt aus der Steinzeit gegen wilde Raubtiere“ die schlafende Figur im Bett.
  Ein Raubtier ohne Urzeit im Satz („Der Hai ist ein Raubtier“) und Szenen, die schon ihr Tier haben, bleiben. „Säbelzahnkatze“ ist keine Hauskatze mehr
  (`NAMED_ANIMALS`, `TOPIC_CREATURES`).
- „Fratze“ ist kein Gegenstand: Es gibt sie als Spiegel-Zustand `monster` (`stage._mirror_story`, Video 204). `main.known_thing` kennt Fratze, Grimasse,
  Raubtier und Säbelzahnkatze – der Plan ist damit nicht mehr blockiert. Im Spiegel-Video gilt die Fratze im zweiten Satz als Ankündigung („… wird die
  schlimmste Fratze deines Lebens werden“): sie steht im Bild, danach beginnt die Geschichte beim unveränderten Spiegelbild (vorher zeigte schon
  „dein Blick wird müde“ wieder die Fratze).
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `brot` (angeschnittener Laib mit Mehl und Einschnitten auf dem Holzbrett, eine Scheibe
  lehnt daneben; auch Brote, Brotlaib, Bauernbrot, Graubrot, Brotscheibe – ohne den englischen Alias „bread“).
- Selbsttest: `_ausbau3011`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Im Spiegel-Plan spielen die Erklär-Sätze dazwischen weiter im Schlafzimmer (die Figur
  schläft neben dem Gehirn), und der Schatten „hinter dir im dunklen Flur“ hat kein eigenes Bild. Andere Urzeit-Tiere (Mammut, Höhlenbär) gibt es nicht.
  Hinweis: Beschreibung und Hashtags des Plans „Videospiel-Geld“ nennen ein Marken-Spiel beim Namen – gezeichnet wurde nichts davon.

## Prüfung 30.11.2026, 13-Uhr-Termin (Video 251 „Das passiert nachts vor dem Spiegel im Dunkeln“, Kategorie `grusel`)
- Auslöser: Die Spiegel-Blicke stimmten, aber alles dazwischen spielte im Schlafzimmer: Die Figur schlief im Bett, während das Gehirn „die fehlenden
  Stellen ausfüllt“; in der Großaufnahme stand das Gehirn vor der Figur und verdeckte sie (dreimal); bei „Dein Herz schlägt rasend schnell“ lag ein Herz
  auf einem Tisch; „verblassen“ und „verträgt keine Lücken“ zeigten achteinhalb Sekunden dasselbe Spiegelbild; das Blinzeln stand winzig im Raum; bei
  „was nachts hinter dir im dunklen Flur steht“ stand niemand hinter der Figur.
- `stage._mirror_between` (in `_mirror_story`, vor der Spiegel-Entscheidung jedes Satzes): Nennt der Satz keinen anderen Ort (`MIRROR_ELSEWHERE_RE`: Bett,
  Schlaf, Labor, draußen …), wird aus Schlafzimmer/Wohnzimmer/allgemeinem Zimmer das dunkle Bad; die Figur schläft/liegt/sitzt dort nicht. Steht das
  Gehirn mit der Figur im Bild und spricht der Satz nicht von ihrem Gesicht, erklärt das Gehirn allein (mittig, volle Größe, kein `_beside_bed`).
  „Herz schlägt/rast/klopft/pocht“ mit Mensch im Bild: kein Herz als Gegenstand. Blinzeln/Pupillen einer einzelnen Figur: Großaufnahme.
  „hinter dir/mir … steht/lauert“ (`MIRROR_BEHIND_RE`): Großaufnahme, dicht hinter der Figur steht das Wesen `shade`.
- Wesen `shade` (`extras.creature`): hohe dunkle Schattengestalt ohne Gesicht mit zwei fahlen Augen; um 150 Einheiten nach vorn versetzt gezeichnet, damit
  sie in der Großaufnahme hinter der Figur steht und nicht am Bildrand abgeschnitten wird. Die Text-KI besetzt sie nicht (steht nicht in `writer`).
- Spiegel-Zustand: Nach „fade“ zeigen Lücken/Löcher/fehlende Stellen (`MIRROR_GAP_RE`, ohne Gehirn im Bild) die schwarzen Augenhöhlen („void“).
- Nachtrag Video 252 (erster Neubau): Der Notizzettel („GEHIRN-TRICK“) lag auf dem Kopf des allein stehenden Gehirns. Steht das Gehirn allein unter einer
  hohen Einblendung (`TALL_OV`), ist es kleiner (`_ksz` 1,22 – `small` geht bei der Bereinigung der Figuren verloren) und redet statt zu grübeln.
- Selbsttest: `_pruef3011`.
- Noch offen: Im Spiegel-Bild liegen die Untertitel auf der Ablage (Becher und Kerze ragen an den Text). Das Gehirn steht in drei Erklär-Bildern gleich da
  (reden/denken) – eine Handlung wie „löscht mit dem Radiergummi“ gibt es nicht.

## Prüfung 30.11.2026, 18-Uhr-Termin (Video 254 „Der Honigdachs: Warum das furchtloseste Tier der Welt unsterblich wirkt“, Kategorie `fakten`)
Gezeigt wurde 75 Sekunden lang ein Schimpanse (Besetzung der Text-KI: `dachs` = chimp, `kobra` = spider), die Kobra war eine Spinne, bei jedem „Dachs“ standen
Hausdächer in der Savanne (Bibliothek: „dach“ + Beugungs-s), bei „sechs Löwen“ ein Löwe neben dem Affen vor einem Haus, bei „keinerlei Angstgefühl“ ein Mensch
neben einem Gehirn, das Auto fuhr durch eine Stadtstraße, auf dem Titelbild stand nur die Zuschauer-Figur.
- Wesen `badger` (`extras.creature`; Honigdachs: flach und lang, schwarz mit grauweißem Rückenmantel und hellem Saum, Grabkrallen). action `walk`/`run`, `roar`
  (faucht), `twist` (Kopf nach hinten gedreht, Drehfalten – „dreht sich in seiner Haut um“), `eat` (Schlange hängt aus dem Maul), `out` (ohnmächtig, Sternchen),
  `sleep` (Zzz). Wesen `cobra` (aufgerichtet mit Nackenschild, züngelt; `strike` = stößt mit Giftzähnen vor, `limp` = liegt schlaff) und `snake` (ohne Schild,
  braun – Puffotter). Größen in `HERO_SIZE`/`CREATURE_SIZE`, alle drei in `LONG_KINDS`.
- Regie `stage._badger_story` (ganz am Schluss von `direct`, greift, wenn Thema oder ein Satz „Honigdachs“ nennt – `stage.badger_story`): jeder Satz ohne Schaubild
  spielt in der Savanne und zeigt den Dachs so, wie der Satz ihn beschreibt. Schlange/Gift/Biss → Kobra rechts, Dachs links (Biss: `strike`); „frisst/jagt …
  Schlange“ → `eat`; ohnmächtig/bricht zusammen → `out`; schläft/verschläft → `sleep`; Löwe → großer Löwe und kleiner Dachs, bei vertreiben/verjagen laufen zwei
  Löwen davon; „dreht sich in seiner Haut um“ kurz nach einem Löwen-Satz → Löwe hinter ihm, Dachs `twist`; Bienen → zorniger Schwarm; Auto → Auto in der Savanne;
  Satz nur an die Zuschauer („Würdest du …?“) → Mensch links, Dachs klein rechts. Sonst der Dachs allein, wechselnd Mitte/seitlich/gespiegelt. Alle übrigen
  Figuren und Requisiten des Drehbuchs entfallen. Wortlisten `BG_*_RE`. Titelbild: der fauchende Dachs (`TOPIC_CREATURES`, `poster`).
- Bibliothek: `library.NOT_FORMS` – Beugungsformen, die ein anderes Wort sind („Dachs“ ist kein „Dach“, „Busen“ kein „Bus“). Die automatisch gelernte Zeichnung
  `königskobra` (Alias „schlage“) ist aus `shapes.json` entfernt, das Wesen `cobra` ersetzt sie.
- Drehbuch-Anleitung (`writer`): badger, cobra, snake eingetragen. Selftest: `_badger`.
- Offen: andere Gegner des Dachses (Hyäne, Leopard, Schakal), der Bienenstock und Werkzeuge haben kein eigenes Bild; der Löwe „beißt“ nicht sichtbar zu.
- Nach Video 255 (erster Neubau): Die Bienen saßen auf dem Dachs und trugen rote Wut-Kreuze (`_prepare` rückt Figuren mit weniger als 200 px Abstand um 300 px
  weiter und setzt bei „angry“ das Zeichen) – jetzt zwei Bienen mit Abstand rechts von ihm, ohne Zeichen. Nach „bricht ohnmächtig zusammen“ stand er im
  nächsten Satz wieder munter da – die Regie merkt sich, dass er liegt (`down`), bis ein Satz ihn aufstehen lässt (`BG_WAKE_RE`) oder etwas anderes zeigt.
  Ein bloßes Text-Schild als Schaubild (`badge`, sieben Sekunden „REZEPTOREN BLOCKEN“) wird zur Karte über dem Tier. Nach dem Schlaf ist Abend (Himmel `sunset`).
  „Angreifer/Raubtier/Gegner“ kurz nach einem Löwen-Satz meint den Löwen (`BG_FOE_RE`); fliehende Löwen laufen wirklich aus dem Bild (`to`); „stellt sich …
  entgegen“ bleibt das Gegenüber. Der Dachs allein ist etwas kleiner (der gespiegelte Gegenschnitt schnitt Schwanz oder Kopf an) und trabt jedes zweite Mal ins Bild.
- Nach Video 256 (zweiter Neubau, veröffentlicht): „Wird er gebissen“ nach dem Puffotter-Satz zeigte eine Kobra – die Regie merkt sich die zuletzt genannte
  Schlange (`last_snake`). Beim ohnmächtigen Dachs lag der Kopf auf der Schlange, die zwei Bienen überdeckten sich – mehr Abstand, Bienen kleiner.
  Offen: Hashtags ohne #honigdachs und schiefe Sätze der Text-KI („Die Hunderte Stiche der Bienen ignorieren seine dicken Haare“) prüft niemand.

## Prüfung 30.11.2026, 21-Uhr-Termin (Video 257 „Fahrlehrer gegen Pilot – wer verdient mehr?“, Kategorie `vergleich`)
Der Pilot stand im Kapuzenpulli in der Raumfahrt-Leitstelle (`controlroom`, Flugbahn um die Erde), der Fahrlehrer 88 Sekunden lang neben einem roten Auto.
„Im Schulungsauto“, „in die Eisen gehen“ (rennende Passanten in Panik), „trinkt Kaffee“ (Wasserflasche, auf einem Hocker), „transportiert Passagiere“ (fünf
Flugzeuge übereinander vor einem Bürohaus) waren nicht zu sehen; zweimal fünf bis zehn Sekunden reine Texttafeln („RUNDE 2 GEHALT“, dann „10.000“).
Im Drehbuch: 50 Euro je Doppelstunde, „zahlt für seinen Schein fast gar nichts“ (die Fahrlehrerausbildung kostet mehrere tausend Euro), „Bruttoumsatz“ eines Piloten.
- Ort `cockpit` (`places.cockpit`): Schalterfeld oben, vier Frontscheiben mit Himmel und Wolken (nachts Sterne), Instrumentenbrett (künstlicher Horizont,
  Kompassrose, Triebwerksbalken), Pilotensitz in der Mitte (`COCKPIT_SEAT` – `stage._frame` stellt dort keinen Hocker unter die sitzende Figur),
  Mittelkonsole mit Schubhebeln. Alias: Flugdeck, Pilotenkanzel, Kanzel. Keine Schrift, kein Abzeichen.
- Figur: Kleidung `pilot` (`rig`, `_outfit` der Regie): dunkelblaue Uniformjacke, weißes Hemd, Krawatte, Goldknöpfe, Schulterklappen und Ärmelstreifen;
  Mütze `pilot` (Schirmmütze mit Goldband). Farbe `marine`. In der Hand: `cup` (Kaffeebecher mit Dampf; „kaffee“, „becher“, „tasse“).
- Requisiten (`extras`): `schoolcar` (Fahrschulwagen groß von der Beifahrerseite, Dachschild FAHRSCHULE, durchsichtige Scheiben; liegt als eigener Layer vor
  den Figuren), `schoolcar_brake` (Vollbremsung: Bremsspuren, Wagen nickt ein), `schoolcar_parked` (derselbe Wagen in echter Größe, leer). Figuren mit
  `_incar` (Abstand zur Wagenmitte, `extras.CAR_SEATS`) zeichnet `stage._frame` als Kopf und Schultern hinter der Scheibe.
- Regie `stage._job_story` (am Schluss von `direct`; greift, wenn Thema oder Text Pilot/Cockpit bzw. Fahrlehrer/Fahrschule nennt – `stage.job_story`):
  „Pilot Max“ / „Fahrlehrer Ben“ im Text legen fest, wer welchen Beruf hat (sonst die Figur, die im ersten Satz über den Beruf allein im Bild steht).
  Pilot: überall Uniform; allein im Bild → sitzt im Cockpit (Kaffee → Becher), bei Passagieren/Maschinen/„fliegt“ höchstens jede dritte Szene ein
  einzelnes Flugzeug am hohen Himmel (`highsky`). Fahrlehrer: Arbeit (`DRIVE_DO_RE`: Schulungsauto, Fahrschüler, Doppelstunde, Fahrten, bremsen) → er
  sitzt neben dem Fahrschüler `_schueler` im Wagen, bei `DRIVE_BRAKE_RE` Vollbremsung mit erschrockenen Gesichtern, keine Passanten; sonst steht er
  links neben dem geparkten Wagen. Ein Runden-Banner über einem langen Satz, der die Person nennt, wird zur Karte über der Szene.
  Sätze mit ausdrücklich anderem Ort (Bett, zu Hause) bleiben. Weitere Berufe: Zeile in `JOBS` und ein Zweig in `_job_story`.
- Drehbuch-Anleitung (`writer`): Ort `cockpit`, `cup`; Absatz „Berufe im Vergleich“ (übliche Größenordnungen mit „rund“, Gehalt statt Umsatz, jede
  Ausbildung kostet, Endstand nennen). Selbsttest: `_jobs`.
- Offen: Die Sitzhaltung der Figur ist seitlich (sieht im Sitz eher gehockt aus). Der Fahrlehrer trägt die Alltagskleidung der Besetzung. Flughafen,
  Kabine und Fluggäste haben kein eigenes Bild. Die Zahlen der Text-KI prüft weiter niemand – für den Neubau wurden sie im Thema vorgegeben.
- Nach Video 258 (erster Neubau): Im Cockpit lag die Untertitel-Zeile quer über dem Gesicht des sitzenden Piloten (Halbnahe mit Fixpunkt oben) – Fixpunkt
  der Kamera jetzt unten (`cam["ay"]` in `render_scene`). Die Kamera schnitt Front und Heck des Fahrschulwagens und den Fahrlehrer neben dem geparkten Wagen ab –
  der Wagen zählt jetzt zur Bildbreite, kein Sprung ins Bild. Fünf Sekunden reine Zahlentafel „10.000“ über einem Satz, der die Person nennt: Die Zahl zählt
  als Zähler über der Szene hoch (`_job_story`).
- Nach Video 259 (zweiter Neubau): „… geht der Punkt an den Piloten“ zeigte drei Fremde im Büro neben einer Wippe, die Schlussfrage eine dritte Figur im Büro,
  Runden-Banner standen fünf Sekunden über langen Sätzen ohne Namen, „ein erfahrener Kapitän verdient …“ war eine reine Zahlentafel, die Ausbildungskosten ein
  Geldstapel vor braunem Grund, „schläft im Hotel“ und „zum Fliegerarzt“ spielten im Cockpit (15 Sekunden dasselbe Bild). `_job_story` erkennt die Person jetzt
  auch am Beruf im Satz (`JOB_WORDS`: Pilot, Kapitän, Cockpit / Fahrlehrer, Fahrschule): Szenen ohne die beiden bekommen die genannte Person an ihrem Arbeitsplatz;
  nennt der Satz beide oder ist er Runden-Ankündigung bzw. Frage (`JOB_BOTH_RE`), stehen beide nebeneinander auf der Straße (`both`), die Runde als Karte darüber.
  Pilot: Hotel → Hotelzimmer bei Nacht, er schläft; Fliegerarzt/Tauglichkeit → beim Arzt (`hospital`) in Uniform. Geldstapel-Einschub mit genannter Person → Szene.
  Der schnelle Zoom mit einem unscharfen Zwischenbild zwischen zwei Szenen ist der gewollte Übergang `zoomin` (`render.TOON_TRANSITIONS`), kein Fehler.
- Nach Video 260 (dritter Neubau, veröffentlicht): „Zudem muss Max jedes Jahr zum Fliegerarzt“ zeigte 4,5 Sekunden ein Flugzeug vor braunem Grund (Einschub des
  Drehbuchs mit `plane`). Ein Einschub auf ein Ding, von dem der Satz nicht spricht, wird in `_job_story` zur Szene mit der genannten Person (hier: beim Arzt).
  Offen: Karten der Text-KI über dem Fahrschulwagen können das Dachschild berühren; eine Karte („12 MONATE“) bleibt den ganzen Satz stehen, auch wenn er
  danach die Kosten nennt.

## Prüfung 1.12.2026, 13-Uhr-Termin (Video 261 „Niemand gewinnt in diesem Spiel“, Kategorie `comedy`)
Geschichte über eine Aufbau-Simulation, deren KI-Einwohner streiken, das Menü löschen und mit Außerirdischen eine Firma gründen. Im Video war davon
nichts zu sehen: 19 Szenen lang die Hauptfigur im Wohnzimmer (Geldstapel, Karton), zweimal dieselbe Kurve, keine Einwohner, kein Spiel. Die
Handy-Einblendungen fehlten ganz, statt der Kaffeemaschine gab es eine Tasse, der Stecker schwebte neben dem Sofa, der Balkon war eine Straße.
- **Aufbau-Simulation als Pixel-Bild** (`graphics._g_sim`, Grafik `{"type": "game", "sub": "sim", "label": …}`): `village`, `build` (Haus wächst, Einwohner
  hämmern), `strike` (Schilder mit €/!), `menu` (Einwohner tragen die Knöpfe weg, „GELÖSCHT“), `alien` (eigene lila Außerirdische, Raumschiff), `ag`
  (Firmensitz „AG“, Münzen), `rent` (Inserat „FERIENZIMMER“), `chaos` (Einstieg). `value` = Schild oben, `kicker` = gelbes Schild. Boden bei
  `SIM_ROW` (über der Untertitel-Zeile). Eigene Zeichnungen – keine Figuren oder Welten echter Spiele.
- **Regie `stage._sim_story`** (läuft nach `_job_story`): gilt, wenn `SIM_TOPIC_RE` (virtuelle Welt, Simulation, Aufbauspiel, KI-Einwohner) in zwei Sätzen
  steht (oder in einem und im Thema) und es kein `game_story` ist. Der Satz bestimmt das Bild (`SIM_STEP_RES`), jedes höchstens einmal, höchstens drei
  Grafiken am Stück; die Forderung aus Notiz/Zähler wird zum Schild (nur gesprochene Zahlen). Erstes Bild: `chaos`. Kurven ohne Wert weichen dem
  Spielbild. Allgemeine Sätze über Spiel/Einwohner: Spielerin rechts, Rechner links. Sätze über die echte Wohnung (`SIM_REAL_RE`) bleiben Szenen.
- **Handy-Einblendung im Grafik-Format** (`overlay` `phone` mit `mode`/`text` statt `items`) wurde nie gezeichnet: wird jetzt zur Handy-Grafik. Spricht der
  Satz selbst von Handy/Nachricht/Rechnung (`PHONE_SAID_RE`), bleibt die Mitteilung auch außerhalb der Geschichten-Rubriken; ein Betrag, den niemand sagt,
  fällt weg. Rechnung/Mahnung im `alert`-Modus wird zur Sperrbildschirm-Mitteilung (der Alarm zeigt ein Fahndungsbild).
- **Kaffeemaschine als Figur** (`extras.creature("coffeemaker")`, Größe in `CREATURE_SIZE`; wütend: rotes Kreuz statt Tasse, Dampf). `stage._coffee_talk`:
  Kaffeemaschine im Satz, die etwas sagt/verweigert oder „gesteuert“ wird, steht rechts neben dem Menschen in der Küche; der Folgesatz „Das Gerät meinte …“
  bleibt bei ihr.
- **Stecker ziehen** (`stage._plug_pull`, `PLUG_RE`): die Figur hält den Stecker in der Hand.
- **Ort `balcony`** (`places.balcony`, Aliase balkon/loggia/dachterrasse, Ortshinweis „auf dem Balkon“): Hauswand mit Balkontür, Geländer, Häuser gegenüber.
  `stage._balcony`: der Ort gilt auch, wenn das Drehbuch daneben eine Baukasten-Landschaft setzt.
- **Wecker als Nebenfigur**: `wecker_story` gilt jetzt auch bei zwei Wecker-Sätzen, wenn er in einem selbst redet („Der Wecker meinte nur …“).
- Drehbuch-Anleitung: Ort `balcony`, Figur `coffeemaker`, Absatz zur Aufbau-Simulation (erster Satz erklärt die Lage), Handy-Mitteilung als Grafik.
- Selbsttest-Fall `_sim`.
- Nachbesserung nach dem ersten Neubau (Video 262): „Pixel-Leute“, „die Kleinen“, „Bürger“ zählen als Einwohner (`SIM_WHO_RE`) – der Haus-Satz spielte
  sonst im Rechenzentrum. Besetzt das Drehbuch eine Figur „kaffeemaschine“ oder „wecker“ ohne `kind`, ist sie das Gerät selbst: `_coffee_talk` und
  `_wecker_story` stellen genau ein Gerät neben die Hauptfigur (vorher zwei Maschinen bzw. zwei Wecker und kein Mensch). In Simulations-Geschichten
  steht kein oranges KI-Kästchen (`_thema`) als Ding des Themas im Bild. `_plug_pull` nimmt die Steckdose aus den Requisiten und sperrt den
  Zwischenschnitt (zwei Sekunden Steckdose in Großaufnahme). Vermieter-Figuren im Inserat stehen tiefer, frei von der Untertitel-Zeile.
- Nach dem Upload (Video 263, veröffentlicht): Auf dem Ort `balcony` steht kein Bibliotheks-Gegenstand „balkon“ mehr im Bild (`_balcony`). Die zur
  Sperrbildschirm-Mitteilung umgebaute Rechnung schreibt Text und Knopf als „TEXT: KNOPF“ (vorher „… – miete für pixel!“). `_coffee_talk` greift auch bei
  „Trotzdem lief … die Kaffeemaschine“ und beim Folgesatz „Sie meinte …“ – in 263 stand die Maschine allein in der Küche, ohne die Hauptfigur.
  Offen: Der Ausklang nach dem letzten Satz (bis zu 8 s, wenn das Drehbuch kurz ist) zeigt ein stehendes Bild; die Schlussfrage spielte auf der Straße
  statt auf dem Balkon.

## Prüfung 1.12.2026, 18-Uhr-Termin (Video 264 „Disziplin ist die einzige Form von echter Selbstliebe“, Kategorie `motivation`)
- Auslöser: Das vorbereitete Drehbuch war zu kurz (149 Wörter), die Text-KI war überlastet (HTTP 503/429, Ersatzmodelle) und schrieb neu; der Bildplan
  wurde eigens nachgeholt. Er beschrieb in `see`, was zu sehen sein soll, die Figuren-Angaben passten aber nicht dazu: „sitzt am Schreibtisch und
  starrt aufs Handy“ war ein erschrockener Sprung mit dem Handy am ausgestreckten Arm, „sitzt auf dem Sofa“ stand mitten im Raum, „Das Gehirn leuchtet
  auf“ waren fünf Sekunden leeres Labor, die Wanduhr lag auf dem Wohnzimmerboden und die Figur stand in ihr, ebenso in der Waage; „Räum dein Zimmer
  auf“ ging am Karton vorbei; „formt dein neues Ich aus purem Stahl“ sah besorgt aus; „Geh den schweren Weg“ blieb nach zwei Schritten stehen.
- `stage._speech_see` (nur Rubrik `motivation`, vor `_speech_final`): Der Bildplan-Satz bestimmt die Haltung – „sitzt“ in Büro/Wohnzimmer → `sit`
  (im Wohnzimmer auf der Sofa-Sitzfläche `SOFA_SEAT`), „starrt/scrollt … Handy“ → Handy in der Hand statt `shocked`; „räum … auf“ + Karton → die Figur
  trägt ihn; `see` nennt das Gehirn und der Satz Kopf/Funke/Gedanke → Gehirn als Figur rechts neben dem Menschen (höchstens zweimal, nie
  hintereinander), ein Labor ohne Labor-Wort im Satz wird zum Raum davor; starke Sätze (`SPEECH_STRONG_RE`) sind nicht besorgt.
- `stage._prepare`, Ereignis-Einstellung: Die Zuschauer-Figur bleibt mindestens 300 px links vom Ding stehen (vorher lief sie mit `to: center` hinein).
- `stage._wall_clock`: Eine Wanduhr hängt in Zimmern (`WALL_CLOCK_ROOMS`) an der Wand (Mitte y = `WALL_CLOCK_Y`), sie steht nicht mehr auf dem Boden.
- `stage._jogging`: „den schweren Weg“ (Hauptwort) zählt nicht mehr als „weg“-Laufen – die Figur läuft durchs ganze Bild.
- Selbsttest: `_speech264`.
- Noch offen: kein ansteigender Weg am Berg („steilen Bergpfad nach oben“ läuft auf ebenem Boden); „ballst die Faust“ wird als Zeigen gezeigt; die
  Balkenwaage steht im Büro unter dem Schreibtisch am Boden; eine Sanduhr gibt es nicht (wird zur Wanduhr).
- Nachtrag nach dem Upload (Video 266, veröffentlicht; 265 verworfen: Text-KI überlastet, nur 45 s Text): Wer in einer Motivationsrede einen Karton
  trägt, läuft nicht mehr bis an den Bildrand (`to` 760 bzw. 320 – Figur und Karton waren drei Sekunden angeschnitten). „reckst die Arme hoch“
  (`SPEECH_ARMS_RE`) → `cheer` mit beiden Armen statt Winken. Selbsttest `_speech266`. Für Neubauten: Die Vorgabe „Erster Satz genau so: …“ ins Thema
  schreiben – ohne sie ersetzt „Einstieg geschärft“ den ersten Satz (266 begann mit dem Titel-Satz statt „Du bist nicht faul“). Ist die Text-KI
  überlastet (HTTP 503/429), das ganze Drehbuch Satz für Satz ins Thema schreiben („Übernimm ALLE folgenden Sätze …“, rund 210 Wörter).

## Prüfung 1.12.2026, 21-Uhr-Termin (Video 267 „Was wäre, wenn Tiere gigantisch groß würden?“, Kategorie `whatif`)
- Auslöser: In 19 Szenen war kein einziges riesiges Tier zu sehen. Zum Satz „Alle Tiere wachsen gigantisch“ stand ein Marienkäfer auf einer Wippe
  mit Gewichten, die Katze, die „einen Kleinwagen frisst“, war katzengroß, der „Zwanzig-Meter-Adler“ kleiner als das Flugzeug über ihm; dazu eine
  leere Straße („riesige Rudel wandern“), ein leerer Berg im Regen („Sauerstoffgehalt“), die Figur auf dem Mond („Natur hat sich den Planeten
  zurückgeholt“), achtmal die Figur allein mit Fragezeichen und erfundene Schlagwörter („LUFTMEER“). Grund: `GIANT_RE` setzte nur `giant` – das
  hebt die echte Tiergröße auf Menschengröße an, mehr nicht, und stellt kein Tier ins Bild.
- `stage._giant_story` (letzter Schritt von `direct`, greift nur, wenn der Kern des Themas `GIANT_RE` UND `GIANT_ANIMAL_RE` trifft): In jeder
  Außen-Szene steht ein Tier, das den Menschen überragt (`_ksz` aus `GIANT_KSZ`, Obergrenze in `_prepare` von 2 auf 4 gehoben), der Mensch klein am
  Rand, Tier und Mensch wechseln von Szene zu Szene die Seite. Das Tier nennt der Satz (`GIANT_KINDS`, auch „Riesenkatze“); ein Fürwort
  („Seine Flügel …“) bleibt beim Tier davor; sonst reihum (`GIANT_ROTA`). `_grow` („wachsen“, nur in den ersten drei Tier-Szenen): wächst im Bild von
  echter Größe zum Riesen. `_down` (`GIANT_DOWN_RE`: bricht zusammen, knickt ein, erstickt): liegt auf dem Rücken. `_ground` (`GIANT_NOFLY_RE`):
  der Flieger steht am Boden. Rudel/Schwarm: zwei Tiere, „verlassen/menschenleer“ und Meerestiere: kein Mensch. Wal/Meer → `underwater`. Mond und
  Weltall ohne Weltall-Wort → Wald/Straße. Drinnen (Klassenzimmer, Labor) kein Tier. Waage, Flugzeug und andere Verlegenheits-Dinge, Passanten,
  Wetter ohne Wetter-Wort und Schlagwort-Karten, die nicht im Satz stehen, entfallen. Kein Gegenschnitt und kein Kamerasprung (`_no_cut`,
  `_no_punch`): näher dran wäre der Mensch am Rand abgeschnitten.
- `stage._frame` / `render_scene`: Riesentiere werden nach ihrem sichtbaren Umriss ins Bild gestellt (die Zeichenfläche ist breiter als das Bild –
  das Tier stand sonst immer in der Mitte auf dem Menschen); Riesen-Flieger bleiben unter der Titelzeile und über dem Boden.
- `\bhund` traf „Hundertfache“ – Tiernamen in `GIANT_KINDS` deshalb mit Wortgrenze am Ende.
- Selbsttest `_giant267`. Für Neubauten solcher Themen: geprüfte Physik vorgeben (zehnmal so groß = tausendmal so schwer, Knochen nur
  hundertmal so stark; Insekten atmen durch Röhren; Riesenvögel können nicht abheben) – die Text-KI erfand sonst „Vögel übernehmen den Luftraum“.
- Nachtrag nach dem ersten Neubau (Video 268): Stand das Tier rechts mit Blick nach links, hing sein Kopf über dem Menschen – `render_scene` stellte
  es nach der größeren Hälfte seines Umrisses mittig ein. Jetzt nach Blickrichtung (Kopf ragt weiter vor als der Schwanz zurück) an den Rand;
  `GIANT_KSZ` so gewählt, dass das Tier höchstens rund 760 Pixel breit ist. Titelbild: zeigte einen Lieferwagen („so groß wie ein Lieferwagen“)
  und hätte als Tier die Spinne aus den Vorgaben genommen – `poster_hero` nimmt bei Riesentier-Themen das Tier, das am häufigsten riesig im Bild
  steht, `poster` zeichnet dann keinen Gegenstand aus dem Text.

## Ausbau 2.12.2026 (Plan „Der allerletzte Tag der Mammuts auf Erden“: mammut, pyramide, stoßzahn, knochen; dazu tastatur und die vorläufigen Zeichnungen bremspedal, sicherungskasten, balkon)
- Wesen `mammoth` (`extras.creature`): Wollhaarmammut – hoher Kopf mit Haarschopf, Buckel, zottiges Fell mit Bauchfransen, Rüssel, zwei geschwungene Stoßzähne.
  `action`: „walk“ (schreitet), „graze“ (Kopf gesenkt, Rüssel tastet am Boden), „pant“ (atmet schwer, eigene Atemwolken), „trumpet“ (Rüssel hoch), „down“/„sleep“
  (liegt, Augen zu). Größen in `HERO_SIZE`/`CREATURE_SIZE` (1,6), `LONG_KINDS`; `TOPIC_CREATURES`, `NAMED_ANIMALS` („Mammutaufgabe“ zählt nicht). Eine Figur mit
  Kennung „mammut“ ist dieses Wesen, auch wenn die Besetzung `dino` sagt (`_prepare`). Die Kälte-Atemwolke sitzt beim Mammut am Maul (`stage._frame`), nicht auf dem Auge.
- Regie `stage._mammoth_story` (nach `_badger_story`; greift, wenn der Kern des Themas das Mammut nennt oder zwei Sätze es tun – `stage.mammoth_story`): Der Plan
  hatte in keiner Szene eine Figur. Jeder Satz ohne Schaubild zeigt das Mammut im Schnee, wie der Satz es beschreibt: Herde (`MM_HERD_RE`: zwei Tiere und ein Kalb),
  allein und klein in der Weite (`MM_ALONE_RE`), schwer atmend (`MM_PANT_RE`), suchend mit gesenktem Kopf (`MM_LOW_RE`), liegend (`MM_DOWN_RE` – bleibt liegen bis
  `MM_UP_RE`). Steppe/Europa/Klima → trockene Steppe vor Bergen (`MM_STEPPE`, keine Windräder des Orts `fields`), Insel → Schnee-Insel am Meer (`MM_ISLAND`),
  „Pyramiden“ → die Pyramiden in der Wüste ohne Tier. Ein Einschub des Drehbuchs (`shot: insert`) auf Stoßzähne/Knochen/Eis bleibt, nie zwei hintereinander.
  Kein Halbdunkel, kein Gegenschnitt, Einblendungen ganz oben (`_ov_low` 3). Titelbild: das Mammut.
- Bibliothek von Hand gezeichnet: `pyramide` (große und kleine Stufen-Pyramide aus Sandstein mit Eingang; als Bild 8,5 m, steht damit in keinem Zimmer), `stoßzahn`
  (ein Paar geschwungener Stoßzähne; auch Elfenbein), `knochen` (einzelner Knochen schräg; auch Gebein), `tastatur` (dunkle Tastatur mit hellen Tasten und Kabel).
  Neu gezeichnet statt der vorläufigen Fassung: `bremspedal` (breites Bremspedal am Hebel, daneben das schmale Gaspedal – ohne die Aliasse „bremse“ und „pedal“),
  `sicherungskasten` (offener Kasten mit zwei Reihen Sicherungen, eine rot ausgelöst, Warnzeichen an der Tür; ohne den englischen Alias).
  Entfernt: die vorläufige Zeichnung `balkon` – der Balkon ist der Ort `balcony`.
- „Wohnung“ ist kein Ding (`main.NO_THINGS`), als Ortsname führt sie ins Wohnzimmer (`places.ALIASES`: wohnung, mietwohnung, apartment). Der Wunsch `königskobra`
  ist erledigt (Wesen `cobra` seit dem 30.11.).
- Drehbuch-Anleitung (`writer`): mammoth. Selbsttest: `_ausbau0212`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Jäger der Steinzeit („der Mensch machte Jagd auf sie“) haben kein Bild; das Mammut hebt beim
  Gehen die Füße nur wenig; eine Tundra ohne Hochgebirge gibt es nicht (Ort `snow` zeigt Berge und Gletscher).

## Prüfung 2.12.2026, 13-Uhr-Termin (Video 270 „Der allerletzte Tag der Mammuts auf Erden“, Kategorie `tiere`)
- Auslöser: Über der wandernden Herde lag eine Abhak-Liste „LISTE: Europa, Asien, Amerika“ (`_auto_explain`) und deckte die Köpfe zu. Das einzelne schreitende Mammut
  („Klima erwärmte sich“) lief rückwärts ins Bild, drehte sich mitten im Satz um und war an Rücken und Stoßzahn abgeschnitten. „Gegen den Sturm“ war Regen mit Blitz
  bei Sonnenschein, die Atemwolken deckten den Rüssel zu. Auf der Wrangelinsel wehten Herbstblätter. Ägypten hatte Kakteen, die Spitze der Pyramide war abgeschnitten.
  Knochen und Stoßzähne standen als Einschub vor Nachtblau – abgesägte Stoßzähne zu „schleifen fast über den gefrorenen Boden“.
- `stage._mammoth_story`: Einblendungen außer Karte/Schild/Stempel entfallen. Wetter „storm“/„wind“ oder „Sturm“ im Satz → `blizzard` mit grauem Himmel (`sky: storm`).
  Schreitet ein einzelnes Tier, kommt es von der Seite, in die es blickt (`pos` 460 → von links, Blick rechts; 620 → von rechts), mit `_ksz` 1,25. Pyramiden: Kulisse
  `MM_EGYPT` (Dünen, Palmen), `_cam_flat` (weite Kamera, `render_scene`: `flat`, kein Sprung). Einschub auf Knochen: heller Eis-Grund (`_ins_bg: "ice"`, `INSERT_BG["ice"]`).
  Einschub auf Stoßzähne: kein Einschub mehr, sondern das Tier groß mit gesenktem Kopf (`_headshot`, `_ksz` 2,0 – `render_scene` stellt die Stirnseite mit Abstand an den Rand).
- `extras.draw_weather`: neues Wetter `blizzard`/`schneesturm` (schräge Flocken, weiße Windfahnen, leichter Schleier – kein Regen, kein Blitz, keine Blätter).
  Mammut „pant“: Atemwolken klein vor der Rüsselspitze mit blassblauem Rand statt weiß über dem Rüssel.
- Selbsttest: `_ausbau0212` um diese Fälle ergänzt.
- Neubau: Sätze im Thema vorgegeben (Jagd durch Menschen gestrichen – dafür gibt es kein Bild; „brüchige Knochen“ gestrichen – nicht belegt; Schlussfrage ergänzt;
  Beschreibung behauptete „länger lebten als die Pyramiden“).
- Nachtrag nach dem ersten Neubau (Video 271): „doch alles liegt unter Eis begraben“ traf `MM_DOWN_RE` (`\bliegt\b`) – das Tier lag ab der Mitte 25 Sekunden lang, auch zu
  „Seine Schritte werden langsamer“. „liegt“ zählt jetzt nur noch mit dem Tier als Subjekt oder mit „im Schnee / am Boden / regungslos“. Eine Zahlen-Grafik („6 TONNEN“
  vor Nachtblau) wird in Mammut-Geschichten zur Karte über dem Tier.
- Nachtrag nach dem zweiten Neubau (Video 272, veröffentlicht): Das Schlussbild war eine Schlagwort-Tafel „WARUM“ vor violettem Sternenhimmel. Tafeln der Art `badge` und
  `question` werden in Mammut-Geschichten zum Tier im Schnee (erst für künftige Videos wirksam).
- Noch offen: Steinzeit-Jäger haben weiterhin kein Bild. Die Atemwolken des schwer atmenden Mammuts sind auf Schnee nur schwach zu sehen (die Zeichenfläche des Wesens
  lässt vor dem Rüssel kaum Platz). Viele Szenen hintereinander zeigen ein einzelnes Mammut mittig im Schnee – Abwechslung kommt nur aus Größe, Seite und Haltung.

## Prüfung 2.12.2026, 18-Uhr-Termin (Video 273 „Unbekannte Nachricht im Keller: Der Countdown läuft“, Kategorie `nachricht`)
- Befund: Die Falltür unter dem Teppich – das Ding der Geschichte – gab es nicht: „Falltür“ endet auf „tür“ und brachte eine Zimmertür an die Kellerwand, auf die die
  Figur zeigte; ein Teppich lag nirgends. „In deinem Kühlschrank liegen eine halbe Pizza und ein kaputter Regenschirm“ zeigte die geschlossene Küchenzeile mit einem
  Zettel „BEWEIS“. Neben der Figur mit Handy stand ein hüfthohes Ständer-Display (`display`), auch als „zweites Handy am Boden“ neben der Katze. Die Katze reichte der
  Figur bis zur Brust (`hero`). Zum ausgegangenen Futter kein Napf. Der Nachbar trug den blauen Pulli der Hauptfigur und stand halb abgeschnitten am Rand
  („klopft an deine Haustür“ traf `KNOCK_RE` nicht). Oben rechts „TAGE ÜBRIG 10005:35“ (Minuten:Sekunden), oben links „TAG 3“ zum vorletzten Tag und am Schluss
  wieder „3:12 UHR“ über der Küche bei Tag. Im Wohnzimmer stand eine lose Tür vor dem Sofa.
- `extras.py`: neue Zeichnungen `trapdoor`, `trapdoor_rug` (Falltür im Boden, Teppich davor aufgerollt), `rug_old`, `napf`, `phone_floor`,
  `fridge_open_pizza`, `fridge_open_schirm`. Was in `FLOOR_FLAT` steht, liegt flach am Boden und wird ohne Größen-Umrechnung gezeichnet (wie `icehole`).
- `stage.py`: Schlussdurchgang `_cellar_story` (Falltür statt Tür, bleibt am selben Ort stehen; Teppich bei „Hebe den Teppich hoch“; kein `display` neben einem Menschen,
  der das Handy hält; Handy am Boden; Katze/Hund neben Menschen ohne `hero`; Napf; „vorletzter Tag“ → TAG 2; keine lose Tür in Wohn-/Schlaf-/Badezimmer/Küche ohne Tür im Satz).
  `_fridge_open` öffnet den Kühlschrank auch bei „In deinem Kühlschrank liegen …“ (`FRIDGE_IN_RE`), zeigt Pizza/Schirm und lässt ihn im Folgesatz „Es stimmt tatsächlich“ offen.
  `KNOCK_RE` kennt „Haustür“. `name_cast`: Nebenrollen (Nachbar, Freund, Chef …) nie im Pulli der Hauptfigur.
- `render.py`: Countdown ab einem Tag als „6 T 23:59“ und läuft bis zum Schluss auf null; ab einer Stunde „H:MM:SS“. Eine reine Uhrzeit als Grundzeile kehrt nach
  eigenen Szenen-Zeilen („TAG 7 … TAG 1“) nicht zurück.
- Selbsttest: `_msg273`.
- Nachtrag nach dem ersten Neubau (Video 274, verworfen): Die Halbnahe (Zoom um einen Punkt oben) schnitt die Falltür am unteren Bildrand ab – mit einem Ding aus
  `extras.FLOOR_WIDE` im Bild zoomt die Kamera höchstens 1,14 und springt nicht. Die Falltür bleibt nur, bis ein Tier ins Bild kommt oder der Satz „hinter dir“ sagt
  (die Figur stand sonst darauf). Das Handy am Boden ging neben der Falltür verloren. „In den dreihundert Dosen ist Katzenfutter“ brachte drei Katzen – jetzt bleibt die eine.
  Der geöffnete Kühlschrank zeigt Pizza und Schirm auch, wenn sie im Satz davor (Nachricht) genannt wurden; die Figur steht nicht mehr am Bildrand. Napf-Szene ohne Kamerasprung.

## Prüfung 2.12.2026, 21-Uhr-Termin: Videos 276/277 „GTA 6“ (Trend-Thema mit veraltetem Stand)
- Video 276 ließ die Fans noch auf Grand Theft Auto VI „warten“ – das Spiel war seit dem 19.11.2026 erschienen. Ursache: Das Drehbuch zu einem Trend bekam weder das
  heutige Datum noch den Hinweis, dass das Wissen der Text-KI alt sein kann; der Wikipedia-Auszug war nach 280 Zeichen abgeschnitten.
  `writer.write_script` (Trend-Kontext) nennt jetzt das Datum und verbietet „steht noch bevor / Fans warten“, wenn Schlagzeilen oder Hintergrund das nicht für heute sagen;
  `writer.trend_topic` ebenso für die Themenwahl. `trends.wikipedia_mostread` hebt 700 Zeichen Auszug auf (die Themenliste kürzt weiter auf 160).
- `stage._never_empty` (ganz am Ende von `direct`): Bleibt in einem Zimmer oder auf dem Balkon weder Figur noch Ding, Menge, Wetter oder Einblendung (eine späte Regel hatte
  die Uhr auf dem Balkon gestrichen), kommt die Hauptfigur ins Bild.
- `stage._frame`: Drinnen weicht die Menge den Dingen aus (`avoid` enthält auch die Requisiten) – Waage, Geldstapel und Kasse standen hinter drei Leuten.
- `stage.direct` (Schluss): Der „Trailer“ eines Spiels oder Films ist kein Anhänger (`TRAILER_VEHICLE_RE` entscheidet; gelernt worden war ein Wohnanhänger, `main.NO_THINGS`
  kennt jetzt „trailer“, „teaser“, „gameplay“). Am Palmenstrand entfällt ein Laubbaum als Requisite; bleibt der Strand leer, gehen Urlauber vorbei.
- `CHART_KICKERS`: „Aufrufe/Klicks/Views“ → Überschrift „AUFRUFE“ statt „KURS“.
- `writer.write_script`: Eine feste Ecken-Zeile mit Jahreszahl („DEZEMBER 2026“) entfällt, wenn die Sätze noch andere Jahre nennen.
- Selbsttest: `_gta277`.
- Nachtrag nach dem zweiten Neubau (Video 278, verworfen): `stage.find_figure` liest „drei Komma sieben neun Milliarden“ als 3,79 (vorher Zähler „9 MRD. DOLLAR“),
  `_fmt_num` zeigt zwei Nachkommastellen. Nennt nur der Bildsatz (`see`) einen Kalender, kommt er als Requisite dazu (Anfang von `direct`) – viermal liefen sonst
  Passanten durchs Büro; nach einer Szene ohne Dinge am selben Ort wird er von einer späteren Regel noch gestrichen (offen). „fast viermal so viel … in drei Tagen“:
  der Zähler „3 TAGE“ wird zur Karte „FAST 4-MAL SO VIEL“. `writer`: „zweieinhalbunddreißig“ → „zweiunddreißig Komma fünf“.

## Ausbau 3.12.2026 (Plan „Die Kunst, im Bus komplett durchzudrehen“: bonbon; dazu die vorläufige Zeichnung trailer und der Wunsch passant)
- Bibliothek von Hand gezeichnet: `bonbon` (eingewickeltes rot-weißes Bonbon, davor zwei unverpackte Drops; auch Bonbons, Lutschbonbon, Hustenbonbon,
  Karamellbonbon). Neu gezeichnet statt der vorläufigen Fassung `trailer`: `wohnwagen` (heller Wohnwagen mit türkisem Sockel, Fenster mit Vorhang, Tür,
  Dachluke, Deichsel mit Stützrad – ohne Schriftzug; auch Wohnanhänger, Campingwagen, Caravan). Die Aliasse „trailer“ (ist meist das Video zu Spiel oder Film,
  `main.NO_THINGS`) und „anhänger“ (auch Schmuck, Fan) sind weg; `stage.direct` nimmt den Wohnwagen weiter aus Trailer-Sätzen ohne Fahren/Camping (`TRAILER_VEHICLE_RE`).
- Requisite `candyspill` (`extras.p_candyspill`, in `FLOOR_FLAT`/`FLOOR_WIDE`): vierzehn bunte unverpackte Bonbons kullern aus der Mitte über den Boden, hüpfen kurz
  und bleiben liegen. Regie `stage._candy_spill` (vor `_never_empty`): Sagt der Satz, dass Bonbons sich verteilen, herausfallen, fliegen, kullern oder am Boden liegen
  (`CANDY_RE` + `CANDY_SPILL_RE`, verneint zählt nicht), ersetzt sie das einzelne Bibliotheks-Bonbon samt Tischchen; kein Schnitt auf ein Ding allein (`_no_insert`),
  eine einzelne Figur in der Mitte rückt leicht nach links. Im Plan-Satz „Meine Tasche flog auf und verteilte exakt vierzig unverpackte Bonbons“ lag das Bonbon
  sonst auf einem Tischchen im Bus halb hinter dem Rucksack. Die Text-KI darf `candyspill` setzen (`writer`).
- „Passant“ ist kein Gegenstand: Passanten sind die Menge der Regie (`crowd`). `main.known_thing` kennt Passant, Passanten, Passantin, Fußgänger.
- Selbsttest: `_ausbau0312`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Die Zahl im Satz („vierzig“) bestimmt nicht die Anzahl der Bonbons im Bild (immer vierzehn);
  andere verstreute Dinge (Münzen, Murmeln, Popcorn) haben kein eigenes Bild. Hinweis: Titel, Beschreibung und Hashtags des Plans vom 2.12., 21 Uhr nennen ein
  Marken-Spiel und dessen Hersteller beim Namen – gezeichnet wurde nichts davon.

## Prüfung 3.12.2026, 13-Uhr-Termin (Video 280 „Die Kunst, im Bus komplett durchzudrehen“, Kategorie `comedy`)
- Dinge als Figur: Die Text-KI besetzte Handy, Bus und Fahrkartenautomat als Figuren („phone“, „bus“, „kasse“) – ohne Besetzung standen dafür fremde Menschen im Gang.
  `stage.THING_ID_RE`: Solche Kennungen ohne `kind`/`look`/Besetzung sind keine Figur (`_prepare` lässt sie weg, `_ride_story` rückt die Hauptfigur in die Mitte).
  `writer`: „Dinge sind NIE eine Figur“, Nebenfiguren heißen nach ihrer Rolle.
- Rollen mit Geschlecht im Namen (`ROLE_MALE_RE`, `ROLE_FEM_RE`: mann, opa, sitznachbar, frau, oma …) bekommen in `_prepare` in jeder Szene dasselbe passende Aussehen
  (`MALE_LOOKS`/`FEM_LOOKS` nach Kennung, nie der Pulli der Hauptfigur) – der „Salami-Mann“ war eine rothaarige Frau im grünen Pulli der Hauptfigur.
- „… legte sich über den Gang“ im Bus spielte im Hotelflur: An Orten mit eigenem Gang (`AISLE_PLACES`: transit, supermarket, cinema, chapel, station, hospital, classroom)
  macht das Wort „Gang“ keinen Flur mehr (außer mit Flur/Korridor/Treppenhaus/Hotel im Satz).
- `stage._ride_story` (am Ende von `direct`, nur Ort `transit`): kein „Ereignis“-Bild im Bus (die Figur stand halb so groß neben den Fahrgästen); der Busfahrer steht nicht im
  Gang; der Bus steht nicht als Requisite im Bus; Salami/Wurst im Satz → ein Mann hält sie (`salami`, kommt notfalls selbst ins Bild, keine zeigende Menge); Sitznachbar sitzt;
  Vollbremsung mit „nach vorne“ → die Figur fällt; „Türen“ → `busdoor` statt Zimmertür; Automat/Fahrkarte → `ticketbox`, Figur daneben, keine Großaufnahme.
  Überall: Kopfhörer auf dem Kopf und ein zweites Paar in der Hand → in der Hand das Handy mit Musik (`phonemusic`) oder nichts.
- Neue Requisiten (`extras.py`): `salami` (Salami mit Taschenmesser und Scheiben, auch in der Hand), `ticketbox` (Fahrkartenautomat, Bildschirm blinkt mit rotem Kreuz),
  `busdoor` (geschlossene Bustür mit Türlicht). Sitzen im Bus: blauer Bussitz mit Lehne statt braunem Hocker (`stage._frame`).
- Selbsttest: `_bus280`.
- Nachtrag nach dem ersten Neubau (Video 281, verworfen): Im Bus steht kein Tischchen mehr – kleine Bibliotheks-Dinge (Knoblauch, Bremspedal) entfallen dort, Dampf bleibt nur,
  wenn der Satz von Duft/Geruch/Rauch spricht. Der Mann hält die Salami auch im Folgesatz („Er schneidet sie mit dem Taschenmesser“) und bleibt im Bild. „schnarcht“, „schläft ein“:
  die Figur sitzt mit geschlossenen Augen und „zzz“ auf dem Bussitz (`_doze`, wird in `sanitize` und `_prepare` durchgereicht) – die Oma war hellwach. Neben `busdoor` entfallen
  Türrahmen und andere Türen. Selbsttest: `_bus281`.
- Nachtrag nach dem zweiten Neubau (Video 282, verworfen): Im Gang des Busses stehen keine Möbel, Motoren oder Glasscheiben mehr („eine Scheibe Salami“ brachte eine
  Glasscheibe, „übertönt den Motor“ einen V8-Motor, „setze mich hin“ einen Holzstuhl) – alles ab 0,6 m außer Bustür, Automat und Mitgebrachtem (`RIDE_CARRY_RE`: Koffer,
  Kinderwagen, Fahrrad …) entfällt. Mit der Salami in der Hand winkt und zeigt der Mann nicht (sie lag vor dem Gesicht); „packt eine Salami aus“ ist kein Bild der Wurst
  allein (`insert`), sondern der Mann mit der Salami. Oma/Opa ohne Besetzung haben graue Haare. Selbsttest: `_bus282`.
  Der dritte Neubau rendert dasselbe Drehbuch noch einmal (`make` mit Thema `plan:2026-12-03 13:00`; der Plan enthält dafür das Drehbuch von 282 mit fester Besetzung).
- Nachtrag nach dem dritten Neubau (Video 283, verworfen – kein Upload für den 13-Uhr-Termin): `make` mit `plan:…` hat das Drehbuch NICHT übernommen
  („Vorbereitetes Drehbuch ist zu kurz (155 Wörter ≈ 59 s) – schreibe es zum selben Thema neu“, `main.make`) und ein ganz neues geschrieben; dessen Bildplan setzte für
  alle Szenen den Ort `park`. `_ride_story` bekommt jetzt das Thema: Handelt es von einer Busfahrt (`RIDE_TOPIC_RE`) und nennt der Bildplan nirgends `transit`, spielen
  Szenen an Allerwelts-Orten (park, street, livingroom …) im Bus – außer der Satz nennt einen anderen Ort oder Haltestelle/Aussteigen/Polizei (`RIDE_OUT_RE`).
  Selbsttest: `_bus283`. Für `plan:`-Neubauten gilt: Das Drehbuch muss mindestens `min_seconds` − 2 lang sein (Wörter ÷ `voice_wps`), sonst wird es neu geschrieben.
- Noch offen: Der „schnarchende Bus“ und das „lebendige Handy“ haben kein eigenes Bild (Figur mit Schreck, Karte „ZZZ…“); Fahrgäste fallen bei der Vollbremsung nicht mit
  (nur die Hauptfigur); die Bustür ist nicht höher als die Figur; atmen/schnarchen des Sitznachbarn sieht man nicht.

## Prüfung 3.12.2026, 18-Uhr-Termin (Videos 284–286 „Streamer gegen Kino: Wer verdient wirklich mehr?“, Kategorie `vergleich`)
- Video 284 (aus `review_make`, verworfen): Das Drehbuch besetzte `streamer` und `kinochef`, schrieb in `actors` aber überall `du` – derselbe blonde Junge spielte beide.
  Der Hook versprach „eine einzige überraschende Einnahmequelle“, die nie kam. Die Einheit „EUROPÄISCHE WÄHRUNG“ einer Einblendung ergab über `auto_graphic` eine
  Europakarte mit Warnzeichen zu „fünfzigtausend Euro Umsatz“. `weather: storm` im Büro: es regnete im Zimmer. „Rund um die Uhr“: Wanduhr über dem Kinoboden.
- Behoben: `writer.role_actors` (beim Einlesen des Drehbuchs: Ersatzfigur `du` wird zur Rolle aus `who` bzw. zur Rolle, die der Satz nennt; nennt `who` zwei, stehen beide
  im Bild) – nur wenn `du` selbst nicht besetzt ist. `auto_graphic`: „europäische Währung“ heißt Euro. `_time_weather`: Regen/Sturm/Schnee/Wind nur draußen, in Zimmern,
  Kino und Supermarkt entfällt das Wetter. „Rund um die Uhr“ entfernt die Requisite `clock`. `_hint`: „zerstört die Existenz/Karriere/…“ (`FIG_RUIN_RE`) ist keine
  Trümmerlandschaft. Ortlose Wohnzimmer-Szenen wandern nicht mehr an den Themen-Ort, wenn das Thema ein Duell ist („gegen“, „oder“) oder der Satz Homeoffice/zu Hause nennt.
  Drehbuch-Vorgabe: Bei zwei Rollen stehen beide in `cast`, `actors` nennt die Rolle des Satzes; eine versprochene Überraschung wird aufgelöst.
- Video 285 (1. Neubau mit vorgegebenen Punkten, verworfen): Streamer stand an der Kinokasse (Satz ohne Rollennamen nach „Der Kinobetreiber: …“), lag zu „sitzt oft acht
  Stunden vor der Kamera“ schlafend im Bett, im Hook nur der Kinobetreiber, sechs Sekunden nur ein Geldstapel.
- Behoben: `writer.duel_roles(scenes, cast)` – bei genau zwei besetzten Rollen ohne `du` gilt die im Satz genannte Rolle, sonst die zuletzt genannte; nennt der erste Satz
  (oder ein Satz mit „gegen“) beide, stehen beide im Bild. `main.make` ruft es vor UND nach `stage.direct` auf (die Füll-Regeln der Regie setzen sonst `main_id`, also die
  erste Rolle, in Szenen des Gegners). `direct`: `sleep` wird `sit`/`idle`, wenn der Satz ausdrücklich vom Sitzen oder Arbeiten spricht (`AWAKE_SIT_RE`) und kein Schlaf-Wort enthält (`SLEEP_OK_RE`), das Schlafzimmer zum Wohnzimmer. Einzelbild eines
  Gegenstands (`insert`) nur bei Szenen bis fünf Sekunden. Selbsttest: `_duell284`.
- Video 286 (2. Neubau, veröffentlicht): dasselbe Drehbuch über `plan:2026-12-03 18:00`. Der Plan wurde aus `docs/data/scripts/285.json` (Szenen nach der Regie), Titel/Beschreibung
  aus `videos.json` und einer festen Besetzung zusammengesetzt – das geht, die Regie verträgt ihren eigenen Bildplan ein zweites Mal. Lokal nachstellen: vorher
  `library.load_all(json.load(open("docs/data/shapes.json")))` aufrufen, sonst fehlen alle `lib_…`-Gegenstände im Bild.
- Noch offen: „Konto gesperrt“ zeigt den Streamer ohne Schreck (die Regie überschreibt `shocked` mit `talk`); der Projektor ist in der Hand so klein wie eine Schachtel;
  „Abo bei Twitch“ hat kein eigenes Bild (Figur zeigt auf den Rechner); die Zahl 5.000 Euro steht nicht groß im Bild (nur „ABONNENTEN 2000“ und der Geldstapel).

## Prüfung 3.12.2026, 21-Uhr-Termin (Video 287 „Siebzig Jahre im Gletscher eingefroren“, Kategorie `whatif`)
- Befund 287: Die Figur stand nie im Eis (bei „komplett konserviert“ lächelnd neben einem Eisbrocken, am Schluss ebenso), bei „Nadeln zerstören jede Zelle“ und
  „schiebt den Körper weiter“ war das Bild bis auf eine winzige Flocke bzw. Steine leer, bei „Stiefel schauen aus dem Schmelzwasser“ füllte ein roter Turnschuh vor Braun
  das Bild, zu „Wanderer entdecken den Körper“ kam eine Funk-Tafel mit abgeschnittenem Text („EINSATZ AM GLETS“) vor Party-Lichtern, die Eingefrorene stand nach 70 Jahren
  ratlos am Fluss, der „goldene Ring“ war ein Edelstein-Ring mit weiß ausgemaltem Loch, ein loses Herz lag neben der Frierenden auf dem Eis, die düstere Vignette machte
  den Gletscher am hellen Tag grau.
- Behoben: `stage._ice_human` (nach `_mammoth_story`) – erkennt ein Thema „Mensch im Gletscher/Eis eingefroren“ (`ice_human`, nicht bei zugefrorenem Meer, Frosch, Mammut)
  und führt Buch: vor dem Einfrieren bleibt das Drehbuch (ohne loses Herz, mit Schild „PULS SINKT“ / „KÖRPER KÜHLT AUS“), danach steht die Figur in jedem Gletscher-Bild
  im Eisblock (Figur-Schalter `_iced`: „block“ oder „melt“; `extras.draw_ice_block`, `extras.ice_tint` – Augen zu, blass-blau, Reif-Sterne, keine Atemwolke, kein Zeichen
  über dem Kopf), beim Schmelzen im halb weggetauten Block mit Pfütze; „Stiefel ragen heraus“ zeigt die neue Requisite `boots_ice` groß, der Finder ist ein Wanderer
  (`_wanderer`) neben den Stiefeln. Kalenderblatt-Grafiken der Regie („10 JAHRE“) werden zur Karte über dem Körper im Eis. Stadt und Labor bleiben, wie sie sind.
- Funk-Tafel (`graphics._g_radio`): Text bis 24 Zeichen, am Wortende gekürzt, die Schrift passt sich an. Zähler, dessen Überschrift die Zahl wiederholt: ohne Überschrift.
- Bibliothek: `ring` neu als schlichter Goldring gezeichnet (Linienzug, damit das Loch durchsichtig bleibt; Linien sind höchstens 40 breit, höchstens 40 Punkte).
- Selbsttest: `_eis287`.
- Video 288 (1. Neubau, veröffentlicht): dasselbe Drehbuch über `plan:2026-12-03 21:00`. Der volle Selbsttest lief hier rund 37 Minuten (21.000 Prüfungen, 0 Fehler).
- Noch offen: bei „bis der Puls fast komplett stoppt“ lächelt die Figur in der Nahaufnahme (`freeze` mit Gefühl `worried`); die Stiefel im Eis sind neben dem Wanderer
  übergroß und er steht knapp am Bildrand; drei Eisblock-Bilder hintereinander (Szenen 8–10) sehen sich sehr ähnlich; zu „Experten bergen den Fund“ ist nur der Ring zu sehen.
  Drehbuch: kein Schlusssatz mit Frage, „nach zehn Tagen komplett konserviert“ ist nicht belegt, der Hook „plötzlich wieder da“ verspricht mehr als die Auflösung hält.

## Ausbau 4.12.2026 (vorläufige Zeichnungen popcorn, projektor, halteknopf, haltestelle aus den Bus- und Kino-Videos; Wunsch ring)
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `popcorn` (rot-weiß gestreifte Tüte mit umgeschlagenem Rand, oben quillt Popcorn heraus, drei Stück
  liegen davor; auch Popcorntüte, Popcorneimer, Popcornbecher, Puffmais – als Bild 0,4 m), `projektor` (Kino-Filmprojektor auf Standfuß: zwei Spulen, Filmstreifen,
  Gehäuse mit Drehknopf und Lüftungsschlitzen, Objektiv mit Lichtkegel, ohne Schriftzug; auch Filmprojektor, Kinoprojektor, Beamer, Videoprojektor – 1,6 m hoch, liegt
  damit niemandem mehr „so klein wie eine Schachtel“ in der Hand), `haltestelle` (Wartehäuschen mit Glasrückwand, Bank und Fahrplan ohne Schrift, daneben das
  Haltestellen-Schild am Mast – das allgemeine Verkehrszeichen, kein Zeichen eines Verkehrsbetriebs; auch Bushaltestelle, Wartehäuschen, Bushäuschen, Tramhaltestelle –
  als Bild 3,4 m, steht damit weder im Bus noch im Zimmer).
- Requisite `stopbutton` (`extras.p_stopbutton`): gelbe Haltestange vom Boden bis zur Decke, auf Handhöhe ein dunkles Gehäuse mit großem rotem Knopf; der Knopf wird
  im Takt gedrückt (sinkt ein, Lämpchen leuchtet orange, Signal-Bögen) – ohne Schrift. Ersetzt die vorläufige Zeichnung `halteknopf` (handtellergroßer roter Kreis mit
  weißem Kreuz, im Bus als Kleinkram entfallen; aus `shapes.json` entfernt). Wörter Halteknopf, Haltetaste, Stoppknopf, Haltewunsch, Haltestange (`PROP_ALIASES`,
  `TEXT_PROPS`). Regie `stage._ride_story` (`RIDE_STOP_RE`, nach Tür und Automat): „Ich drücke den Halteknopf zwanzig Mal“ → Stange rechts (`pos` 720), die Hauptfigur
  links daneben (`pos` 420) mit ausgestrecktem Arm am Knopf (`point`), keine Großaufnahme der Figur, kein Bild des Knopfs allein (ein `insert` des Drehbuchs wird zur
  Szene, `_no_insert`); „keinen Halteknopf“ zählt nicht. Die Text-KI darf `stopbutton` setzen (`writer`).
- Der Wunsch `ring` ist erledigt (schlichter Goldring seit der Prüfung vom 3.12.).
- Selbsttest: `_ausbau0412`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Die Zahl im Satz („zwanzig Mal“) bestimmt nicht, wie oft der Knopf gedrückt wird; „Niemand hatte den
  Halteknopf gedrückt“ zeigt den Knopf trotzdem blinkend. Die Haltestelle ist ein Bibliotheks-Gegenstand, kein Ort – „an der Haltestelle“ spielt auf der Straße mit dem
  Wartehäuschen im Bild, wartende Fahrgäste sitzen nicht auf der Bank. Popcorn steht im Kino auf einem Tischchen; eine Figur, die Popcorn isst, gibt es nicht.
  Hinweis: Das Drehbuch des Plans vom 3.12., 18 Uhr nennt eine Streaming-Plattform beim Namen – gezeichnet wurde nichts davon.

## Prüfung 4.12.2026, 13-Uhr-Termin (Video 289 „Vier unheimliche Regeln für das verlassene Nachbarhaus“, Kategorie `grusel`)
- Auslöser: Das „verlassene Haus“ war das freundliche helle Einfamilienhaus mit grünen Büschen, davor besorgte Passanten, dann ein Schnitt auf ein Häuschen
  vor blauem Grund. Danach 60 Sekunden fast nur die Figur allein im Flur: bei „im Dunkeln lauert etwas“, „Schatten bewegen sich in jeder Ecke“ und „Gestalten
  kichern“ war nichts zu sehen, die Wände hatten keine Augen, bei „nach hinten schauen“ und „Schritte hinter dir“ war hinter der Figur nichts, die Kerze
  brannte vor orangem Grund weiter, bei „Türklinke“ leuchtete die Tür wie offen, zur „eiskalten Hand von hinten“ fielen Eiskristalle im Flur.
- Regie `stage._spook_house` (am Ende von `direct`, vor `_never_empty`; erkannt von `spook_house`: verlassenes Haus/Spukhaus/Geisterhaus in Thema oder Sätzen
  und mindestens drei Innen-Szenen bei Nacht). Je Satz:
  - draußen „verlassenes/altes Haus“ → Requisite `spukhaus` allein auf dunklem Grund, die Figur klein davor, keine Passanten, kein Einschub;
  - „lauert etwas / Schatten / Gestalten“ → Wesen `shade`: mit Lampe links die Figur, rechts im Dunkeln die Gestalt; „in jeder Ecke“ zwei am Bildrand;
    „kichern/lachen/grinsen“ zwei grinsende Gestalten (`action` „laugh“);
  - „Die Wände hören mit“ → `wall_eyes` (Augen öffnen sich in der Wand); „nach hinten schauen / umdrehen“ → Gestalt dicht hinter der Figur;
  - „Schritte hinter dir“ → `footprints` (fahle Abdrücke kommen von links, unter der Untertitel-Zeile), im letzten Satz zusätzlich die Gestalt;
  - „Teil des Hauses / zieht nie wieder aus“ → Figur fahl und halb durchsichtig (`_ghost`, `extras.ghost_tint`);
  - „Kerze … aus“ → `candle_out` groß vor dunklem Grund (Flamme legt sich, erlischt nach 1,1 s, Rauch);
  - „Türklinke“ → `door_old` (dunkle Tür mit Eisenklinke), die Figur streckt den Arm danach aus;
  - „Hand … von hinten / packt dich“ → `shade` mit `action` „grab“ (Arm und fahle Hand auf der Figur), kein Kälte-Wetter drinnen.
  Im Flur steht nie ein Haus als Requisite; Wetter (Kälte, Schnee) entfällt in allen Innen-Szenen des Spukhauses.
- `_frame`: die Schattengestalt wird nach ihrem sichtbaren Umriss am Bildrand begrenzt (wie das Gehirn) – vorher rückte die breite Zeichenfläche sie in die Bildmitte.
- Nachtrag Video 290 (erster Neubau, verworfen): Im fertigen Video standen die Gestalten mitten auf der Figur statt in den Ecken – `render_scene` begrenzte sie
  nach der Breite der Zeichenfläche (jetzt nach dem sichtbaren Umriss, wie bei Riesentieren). Im ersten Bild und bei den Schritten schnitt die Halbnahe die
  Figur am Bildrand ab: Haus, Schritte, Lauern, Ecken und Kichern bleiben weit (`_cam_flat`). `selftest.frame` zeigt beides nicht – solche Bilder mit
  `stage.render_scene` nachstellen.
- Nachtrag Video 291 (zweiter Neubau, verworfen): Bild in Ordnung, aber die Spracherkennung stauchte „Die Wände hören mit und plappern jedes“ in 0,4 s vor
  „Wort sofort nach“ – drei Sekunden Sprache ohne Untertitel, die Augen in der Wand waren nur eine halbe Sekunde zu sehen. `ai.match_words`: Steht neben
  einem Loch von über einer Sekunde eine Folge von mindestens drei Wörtern im Abstand unter 0,14 s, gelten sie als nicht gehört und werden über das Loch
  verteilt (Selbsttest `_crammed_words`). Veröffentlicht wurde der dritte Neubau (292), bei dem der Abgleich 98 % erkannte.
- Selbsttest „Video 242“ (Sitzen auf dem Sofa): Der Messpunkt am Boden traf im vollen Lauf den Schlagschatten der Figur auf dem Holzboden, der fast die
  Farbe des Hockers hat (Fehlalarm, das Bild war richtig – einzeln lief der Test durch). Gemessen wird jetzt auf Höhe des Hockers gegen eine Gegenprobe
  ohne Sofa-Ausnahme.
- Die neuen Requisiten setzt nur die Regie (`extras.SPOOK_FLAT`, ohne Größen-Umrechnung). Kein Vorbild aus Film oder Spiel.
- Selbsttest: `_spuk289`.
- Noch offen: Flüstern hat keine eigene Geste (die Figur redet), die Kerzen-Großaufnahme steht vor blauem Verlauf statt im Flur, Geräusche (Schritte, Kichern)
  gibt es nicht als eigenen Klang. Das Drehbuch endet ohne Frage; die Frage steht nur in der Beschreibung.

## Prüfung 4.12.2026, 18-Uhr-Termin (Video 293 „Du hast Angst vor deinem Potenzial! Die Wahrheit“, Kategorie `motivation`)
- Auslöser: Der Bildplan der Text-KI stand in der dritten Person („Ein junger Mann liegt nachts im dunklen Bett und starrt aufs Handy“, „Der Mann sitzt
  verzweifelt am Schreibtisch“, „tippt fokussiert am Laptop und ignoriert das Handy“) – die Regeln aus `_speech_see` suchten „du/Figur“. Ergebnis: 66 Sekunden
  fast nur dieselbe stehende Figur im Wohnzimmer; im Bett lag niemand, am Schreibtisch saß niemand, zu „ignoriert das Handy“ hielt die Figur das Handy hoch,
  der „riesige Schatten an der Wand“ und das Gehirn fehlten, der Kalender stand daumennagelgroß auf einem Tisch, der Stift balancierte auf der Spitze, zu
  „Ausreden entstehen durch Zögern“ zeigte die Figur ins Leere, im zweiten Bild war das Handy am Bildrand abgeschnitten.
- `stage._speech_see` (nur Rubrik `motivation`):
  - `SPEECH_WHO`: „Mann/Frau/Junge/Mädchen/Typ/Person/er/sie“ zählen wie „du“ (`SPEECH_SIT_RE`); „tippt/arbeitet … am Laptop/Computer“ im Büro → `sit` (`SPEECH_DESK_RE`).
  - `SPEECH_BED_RE` im Bildplan-Satz + Handy, Ort Wohn-/Schlafzimmer → Schlafzimmer, Figur liegt wach im Bett am Handy (`_awake`, Einstellung weit – die
    Nahaufnahme trifft im Bett den Kopf nicht). Scrollt der Satz danach nachts weiter: dasselbe Schlafzimmer, Gesicht groß im Handy-Licht, Figur in der Mitte.
  - `SPEECH_NOPHONE_RE` („ignoriert das Handy“, „Handy liegt weg“): kein Handy in der Hand und keins als Requisite (die Figur griff sonst danach).
  - `SPEECH_SHADOW_RE` („riesiger Schatten … Wand“): Figur klein links (`pos` 330), `_wallshadow` → `stage._wall_shadow` zeichnet ihren eigenen Umriss
    zweieinhalbfach (`WALL_SHADOW_F`) dunkel an die Wand, höchstens einmal je Video, nur drinnen.
  - Gehirn als Figur auch, wenn der Satz nur „Kopf“ sagt; schlägt es laut Bildplan Alarm, springt es erschrocken.
  - `point` ohne Requisite und ohne Zeige-Wort im Satz → `talk`; „Schreib …“ + Stift als Requisite → Stift in der Hand.
  - Nennt der Bildplan-Satz den Kalender, hängt er groß an der Wand (`_wall_cal` → `_wall_clock(…, 250)`).
- Selbsttest: `_speech293`.
- Noch offen: „Kalenderblatt wird abgerissen“ und „hakt vier grüne Tage ab“ zeigen nur den Wandkalender (kein Abreißen, keine Haken); „hebt eine Hantel“ hält
  sie vor dem Bauch; für Liegestütz und Schreiben am Tisch gibt es keine Haltung; am Schreibtisch sitzt die Figur auf einem Hocker vor dem Tisch. Grafiken
  des Bildplans (Sperrbildschirm, Fragezeichen, Balken, Zähler) entfallen in Motivationsreden weiterhin (das große Wort läge darauf).

## Prüfung 4.12.2026, 21-Uhr-Termin (Video 295 „KI-Staubsauger führt Krieg gegen Katze“, Kategorie `comedy`)
- Auslöser: Die Besetzung nannte den Saugroboter „sauger“ (`kind: robot`). Im Bild stand 78 Sekunden lang ein Blechroboter auf zwei Beinen neben einem roten
  Bodenstaubsauger (Requisite `vacuum`), dazu in neun Szenen das orange KI-Kästchen als „Ding des Themas“ („KI“ im Titel); die Katze fuhr nie auf dem Sauger
  („nutzt den Sauger als Taxi“), Plüschmaus und Ladestation fehlten, zu „Felix startete die Gegenoffensive“ stand nur der Bodenstaubsauger vor braunem Grund.
  Der Zähler zeigte „200 ZWEIHUNDERT“ (Einheit „ZWEIHUNDERT GRAMM“), die Ecken-Zeile sprang nach „TAG 7“ auf „TAG 1“ zurück, das Titelbild zeigte das KI-Kästchen.
- Neue Figur `extras.creature("robovac")`: flache runde Scheibe schräg von vorn, helle Seitenwand mit Gesicht, dunkler Deckel mit Laser-Turm (Licht: türkis,
  rot = wütend, gelb = kleinlaut, aus = schläft), drehende Seitenbürste. `run/walk` = Fahrstreifen und Staub (kein Hüpfen), `sleep` = Augen zu und Schlaf-Zeichen,
  `shake` + traurig = blinkender leerer Akku. `robovac_cat`: dieselbe Scheibe mit der Katze obenauf. Beide in `CREATURES`, `LONG_KINDS` (keine Großaufnahme).
- Regie `stage._robovac_story` (vor `_vacuum_story`, greift bei `ROBOVAC_RE` in Thema/Titel oder einem Satz): jede Roboter-/Agent-/Staubsauger-Figur und jede
  Kennung nach `ROBOVAC_ID_RE` wird `robovac`; `vacuum` als Requisite entfällt; `_topic_creature` stellt kein KI-Kästchen dazu; `vacuum_story` greift nicht.
  Nennt der Satz den Sauger (oder stand er als Requisite im Plan) und fehlt die Figur, kommt sie dazu (neben einem Menschen abwechselnd rechts/links, zwischen zweien
  in der Mitte) – nicht, wenn der Satz ihn nicht nennt („Ich wohne auf dem Balkon“). Kein Einschub (`insert`), kein Schnitt auf ein Gerät.
  „als Taxi / lässt sich … fahren / fährt auf dem Sauger“ + Katze → eine Figur `robovac_cat` fährt durchs Bild, abwechselnd nach rechts und links.
  „Ladestation/Ladekontakte/Station“ → Sauger schläft an der `robodock`, bei „Plüschmaus“ liegt `toymouse` davor. Verfolgung: Katze voraus, Sauger hinterher.
  Die Katze ist in allen Szenen gleich groß (`_ksz` 0,55), der Sauger 0,74 neben anderen und 1,0 allein.
- `direct(..., cast=None)`: `main.py` reicht die Besetzung durch (die Art einer Figur steht nur dort).
- Neue Requisiten `robodock` (Ladestation) und `toymouse` (Plüschmaus), beide in `SPOOK_FLAT` (an ihrer Stelle gezeichnet, ohne Größen-Umrechnung).
- Zähler: beginnt die Einheit mit einem Zahlwort („ZWEIHUNDERT GRAMM“), entfällt es. Ecken-Zeile (`render.py`): ein Tages-Zähler vom Anfang kehrt nach späteren
  Angaben nicht zurück. Titelbild: `poster_hero` → `robovac`, kein Gegenstand aus dem Text.
- Drehbuch-Vorgabe (`writer.py`): `kind: robovac` für Saugroboter.
- Selftest: `_robovac295`.
- Nach dem ersten Neubau (296): Schuhe stehen nie auf einem Tisch (`_on_table`) – der „überfahrene Hausschuh“ lag auf einem Tischchen; steht der Sauger allein
  im Bild, liegt der Schuh sichtbar rechts neben ihm. Kamera: Sauger mit Katze/Hund zählen wie „nur Tiere am Boden“ (`cam["ay"]` 1450) – im näheren Gegenschnitt
  lag die Untertitel-Zeile quer über Sauger und Katze.
- Noch offen: Die Katze sitzt nicht auf Stuhl oder Theke („springt auf einen Stuhl“, „wirft mein Essen von der Theke“ – sie steht am Boden); „packt aus“ ist
  Winken neben dem Karton.

## Ausbau 5.12.2026 (Plan „Hyänen-Geburt: Warum das erste Baby fast immer tödlich ist“: hyäne, baby, testosteron, pseudopenis, geburtskanal; dazu die vorläufige Zeichnung leckerli)
- Wesen `hyena` (`extras.creature`): Fleckenhyäne – hohe Schultern, stark abfallender Rücken, dicker Hals mit kurzem Mähnenkamm, große runde Ohren, dunkle stumpfe
  Schnauze, sandfarbenes Fell mit dunklen Flecken, dunkle Läufe, kurzer Schwanz mit schwarzer Spitze. `action`: „walk“/„run“ (trabt), „roar“ (fletscht die Zähne),
  „laugh“ (Kopf im Nacken, Schall-Bögen); traurig/besorgt senkt sie den Kopf. Wesen `hyena_cub`: das Junge – dunkelbraun, großer runder Kopf, kurze Beine; „roar“
  zeigt die spitzen Zähne. Größen in `HERO_SIZE`/`CREATURE_SIZE` (Hyäne 0,9 – Schulter etwa auf Hüfthöhe des Menschen; Junges 0,42), beide in `LONG_KINDS`;
  `NAMED_ANIMALS`, `TOPIC_CREATURES` (Titelbild: die Hyäne). Eine Figur mit Kennung „hyena/hyäne“ ist dieses Wesen, auch wenn die Besetzung `dog` sagt (`_prepare`).
  Kein Vorbild aus Film oder Spiel.
- Regie `stage._hyena_story` (nach `_mammoth_story`; greift, wenn Thema oder ein Satz „Hyäne“ nennt – `stage.hyena_story`): Jede Hunde-Figur des Videos wird zur Hyäne
  (die „Welpen“ des Satzes brachten über `NAMED_ANIMALS` sonst einen Haushund). Sätze über den Nachwuchs (`HY_CUB_RE`: Baby, Welpe, geboren, Nachwuchs, Zwillinge,
  Geschwister, Mutter) spielen ohne Menschen in der Savanne: Mutter und Junges nebeneinander (Seiten wechseln); „kämpfen“ → zwei Welpen mit gefletschten Zähnen
  gegenüber; „Zähne“ → ein Welpe groß mit offenem Maul; „schwächer/stärker/verhungert“ → ein kräftiges und ein kleines trauriges Junges; „ersticken/sterben“ ohne
  Mutter im Satz → die Mutter allein mit gesenktem Kopf (kein totes Tier im Bild). „Rechne das auf den Menschen um … Baby“ bleibt beim Menschen. Nennt ein Satz die
  Hyäne oder das Rudel und fehlt sie, kommt sie dazu; Mensch und Hyäne stehen sich mit Abstand gegenüber (als große Hauptfigur hing ihr Kopf über dem Menschen);
  „Die Hyäne meinte nur …“ → sie redet. Die Hyäne als „Ding des Themas“ steht nicht doppelt neben der Hyäne des Drehbuchs und nicht im Labor. Schaubilder bleiben.
- `main.NO_THINGS`: Testosteron, Hormon(e), Hormonspiegel, Östrogen (Stoffe im Blut) sowie Pseudopenis, Geburtskanal, Muttermund, Gebärmutter, Organ(e) (Körperteile und
  Geschlechtsorgane – nie als loses Ding im Bild; dafür stehen im Plan die Schaubilder des Drehbuchs). `main.known_thing` kennt Hyäne, Fleckenhyäne, Baby, Neugeborenes,
  Welpe, Jungtier – der Plan ist damit nicht mehr blockiert.
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `leckerli` (Hundekeks in Knochenform mit Backlöchern, davor drei kleine Happen; auch Leckerlis,
  Leckerchen, Hunde-/Katzenleckerli, Hundekeks – ohne die Aliasse „knochen“ (das ist der gezeichnete Knochen) und das englische „treat“).
- Drehbuch-Anleitung (`writer`): hyena, hyena_cub. Selbsttest: `_ausbau0512`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Ein Menschen-Baby gibt es nicht als eigene Figur (nur das Kind aus `_family`); Tierbabys anderer Arten
  (Löwenjunges, Kalb …) haben kein eigenes Bild. Im Hyänen-Plan zeigen vier Sätze Mutter und Junges (Abwechslung nur durch die Seite); der Bau („im Bau“) und das Säugen
  haben kein Bild; wütende Welpen tragen das rote Wut-Zeichen der Regie. Das Drehbuch des Plans prüft niemand auf Zahlen („über ein Kilogramm“ gesprochen, die Grafik
  des Plans sagt „2 KG“ – solche ungesagten Zahlen streicht die Regie beim Bau).

## Prüfung 5.12.2026, 13-Uhr-Termin (Videos 298–300 „Hyänen-Geburt“, Kategorie `tiere`)
Gefunden in 298 (Drehbuch des Plans): falsche Zahlen – das Neugeborene sollte „zehn Prozent des Körpergewichts der Mutter“ wiegen (richtig: rund 1,5 kg bei
55–70 kg, also 2–3 %), daraus der Vergleich „sechs Kilo schweres Menschenbaby“; Tafel „2 KG“ zu gesprochen „über ein Kilogramm“; Titel „fast immer tödlich“
(belegt: rund 60 % der Welpen des ersten Wurfs); Beschreibung fragte nach dem Känguru. Dazu: Testosteron-Kurve mit der Überschrift „KURS“, Balkenwaage allein
vor braunem Grund. Neubau 299 mit vorgegebenen, geprüften Punkten: Hyäne vor Alpengipfeln und im grünen Park (die Text-KI setzte neben `place: savannah` eine
Baukasten-Landschaft `backdrop`), „Kämpfe um die Rangordnung“ zeigte eine ausgewachsene Hyäne allein (Figur `hyena_cub` galt als `hyena`), beim „Daumen“ zeigte
die Figur ins Leere, Wortschöpfung „Nachwuchsbaby“.
- `stage.CHART_KICKERS`: Hormone, Temperatur, Puls, Bevölkerung, Preis; der Rückfall „KURS“ gilt nur noch bei Geld-Wörtern im Satz (`CHART_MONEY_RE`), sonst bleibt
  die Überschrift leer. Der Eintrag `\bkurs` war durch einen doppelten Rückstrich wirkungslos – berichtigt.
- `stage._hyena_story`: keine Balkenwaage (`scale`) im Hyänen-Video; draußen gilt immer die Savanne (ein `backdrop` der Text-KI wird verworfen); eine Figur mit
  „cub/welpe/baby/jung“ in der Kennung ist das Junge (`hyena_cub`); Kampf-Sätze mit Rangordnung/Lebensstunden/„im Bau“ und jede Szene mit einem Jungen als
  Figur zeigen die Jungen (zwei kämpfende Welpen), nicht eine ausgewachsene Hyäne.
- Neue Aktion `thumb` (`rig.pose_at`): Faust mit Daumen neben dem Kopf hochgehalten. Die Regie setzt sie, wenn der Satz vom Daumen spricht („kaum breiter als
  dein eigener Daumen“) und die Figur sonst nur zeigt, redet oder nachdenkt.
- Selbsttest: `_hyena298`. Das berichtigte Drehbuch steht als Plan unter dem Termin (`plan:2026-12-05 13:00`).
- Noch offen: Die Zahlen eines vorbereiteten Plans prüft weiterhin niemand vor dem Bau – die Prüf-Sitzung muss sie gegen Quellen gegenlesen. Mutter und Junges
  stehen in vier Sätzen gleich da; „Plätze am Futter“ zeigt kein Futter.

## Prüfung 5.12.2026, 21-Uhr-Termin (Videos 303–304 „Foodtruck gegen Imbissbude: Wer verdient mehr?“, Kategorie `vergleich`)
- Befund 303 (aus `review_make`, verworfen): erfundene Zahlen (400 Kunden täglich, 1.000 Euro Reingewinn am Tag, „über 24.000 Euro Profit“ im Monat, Endstand „3k : 8k“
  passte nicht zu 7.000 gegen 24.000), nirgends als Beispiel gekennzeichnet; der letzte Satz wiederholte den Einstieg. Bild: Einstieg mit erschrockenem Tom an der
  Tankstelle neben einem Motor, kein Foodtruck (weißer Lieferwagen), nie ein Burger oder eine Currywurst, jubelnde Menge zu „bleiben ihm nur drei Euro Gewinn“
  (`MOOD_HINTS`: „gewinn“ galt als Jubel), „Großeinkauf“ im Supermarkt, Zwischenstand im Büro, Sieg im Restaurant mit der Bude im Gastraum, Tom auf einer Kiste an der Ampel.
- Requisiten (`extras`): `foodtruck` (Verkaufsseite: offene Klappe, gestreifte Markise, Theke mit Burger, Tafel ohne Schrift, Fahrerhaus rechts), `foodtruck_closed`
  (Klappe zu), `burger`, `currywurst` (Pappschale mit Wurst in Soße, Pommes, Gabel) – die beiden letzten auch in der Hand (`held_key` → `prop:…`) und als `insert`.
  Alias: Food Truck, Imbisswagen, Verkaufswagen, Hamburger, Cheeseburger. „Pommes“ allein ist bewusst kein Alias der Currywurst.
- Regie `stage._stall_story` (nach `_job_story`; greift nur, wenn Thema oder Text einen Foodtruck nennt – `stage.stall_story`): „Foodtruck-Chef Tom“ /
  „Imbiss-Besitzerin Lisa“ legen fest, wem welcher Stand gehört (sonst: wer zuerst allein neben dem Stand steht). Satz über eine Person (Name, „Foodtruck“,
  „Bude/Imbiss“ oder nur der Stand in `props`): Straße bei Tag, ihr Stand rechts, sie links daneben; nennt der Satz Burger bzw. Currywurst/Pommes/Portion, hält sie
  es in der Hand; `crowd: queue` oder Kunden/Gäste/Schlange/„über die Theke“ stellt zwei Kunden (`_kunde1/2`) an den Stand; bleiben die Gäste weg oder ist der Wagen
  zu, steht niemand an und die Person schaut besorgt (im Regen traurig). Ein Geldstapel aus `props` bleibt links liegen. Satz über beide (beide Namen/Stände, erster
  Satz, Frage an die Zuschauer): beide nebeneinander mit Burger und Currywurst in der Hand, ohne Stände (zwei Stände passen nicht nebeneinander ins Hochformat).
  `insert` mit Burger/Currywurst bleibt, wenn der Satz das Essen nennt.
- `MOOD_HINTS`: nur „gewinnt/gewinnen/gewonnen/Gewinner“ sind Jubel, „Gewinn“ (Geld) nicht. `graphics._g_compare`: die Überschrift steht als Schild oben (Höhe 104);
  die dünne Zeile auf Höhe 330 lag hinter Krone und Zahl des höchsten Balkens.
- Drehbuch-Anleitung (`writer`): Absatz „Geschäfte im Vergleich“ (Beispielrechnung ansagen, Zahlen bauen aufeinander auf, kleine Gewinne, jede Person an ihrem Stand,
  Schlussfrage statt Wiederholung). Selbsttest: `_stall303`.
- Drehbuch 304: von der Prüf-Sitzung neu geschrieben und als Plan `2026-12-05 21:00` gespeichert. Belegt ist nur: Umfrage unter 142 Foodtruck-Betreibern (Frühjahr 2026,
  Selbstauskünfte): 63 % haben 5–15 Einsatztage im Monat, Catering ist das Modell mit den höchsten Gewinnklassen, 58 % machen unter 40.000 Euro Gewinn im Jahr.
  Preise, Stückzahlen und „ein Viertel bleibt“ sind angenommene Werte und im Text so benannt.
- Video 304 (1. Neubau, verworfen): Die Halbnahe schnitt Tom am linken Bildrand halb ab und das Fahrerhaus des Foodtrucks weg. `render_scene`: `foodtruck`/`foodtruck_closed`
  zählen mit voller Bildbreite (kein Zoom, kein Sprung ins Bild); Wagen bei 620, Figur bei 190 (mit Geldstapel 260). Lokal mit `stage.render_scene` prüfen – `selftest.frame`
  zeigt die Kamera nicht.
- Offen: Die Kunden stehen vor der Verkaufsklappe und sehen zur Person neben dem Stand – niemand steht IM Wagen oder hinter der Theke. Fahrt, Stau und Anfahrt des
  Foodtrucks haben kein eigenes Bild. Andere Stände (Eiswagen, Dönerbude, Marktstand) kennt die Regie nicht.

## Ausbau 6.12.2026 (Plan „Erde durchbohren: Was passiert, wenn du durch die Erde fällst?“: schutzkleidung, vakuum, erdmantel, erdmittelpunkt, tunnel; dazu die vorläufige Zeichnung pokal und der Wunsch daumen)
- Auslöser: Der Plan spielte 13 von 19 Sätzen im Ort `cave` – die Figur stand zwischen Kristallen am Höhlenboden, während der Sprecher vom freien Fall, vom Vakuum, vom
  Erdmittelpunkt und vom Pendeln sprach; zu „schwerelos“ trieben Stuhl und Kaffeetasse durch die Höhle, vier Schaubilder fielen weg (ungesagte Zahlen).
- Orte (`places.py`, gemeinsamer Baustein `_shaft`, Innenkanten `SHAFT_X`): `earthtunnel` (senkrechter Schacht durch die Kruste: Felswände im Anschnitt mit Gesteinsschichten, Glut
  aus der Tiefe), `earthmantle` (derselbe Schacht im glühenden Gestein mit hellen Adern), `earthcore` (weißgelber Schein mit Strahlen am Erdmittelpunkt). Alias: Erdtunnel,
  Erdschacht, „Tunnel durch die Erde“ / Erdmantel / Erdmittelpunkt, Erdkern, „Zentrum der Erde“. Ein bloßes „Tunnel“ ist absichtlich kein Alias (U-Bahn-, Straßentunnel).
  `stage.SHAFTS`: dort gibt es keinen Boden und keinen Bodenschatten. Bewegung (`extras._shaft_motion`, Schalter `extras.SHAFT` aus dem Szenen-Feld `_shaft`): Marken an der
  Wand rasen vorbei – `fall` (freier Fall), `fast` (im Vakuum, doppelt so schnell), `air` (langsamer, weiße Bögen stauen sich unter der Figur), `up` (die Wand läuft nach
  unten), `still` (nur treibende Funken); im Mantel und am Kern steigen Glutfunken auf.
- Schaubild `earth` (`graphics._g_earth`, `EARTH_SUBS`): Schnitt durch die Erde mit Kruste, Erdmantel, äußerem und innerem Kern (Radien maßstäblich). `sub`: `mantle` / `core`
  (Schicht leuchtet, Rest tritt zurück, Schild „ERDMANTEL“ / „ERDKERN“), `tunnel` (Schacht von Pol zu Pol), `fall` (ein Punkt fällt hindurch, in der Mitte am schnellsten,
  drüben Stillstand), `center` (bis zum Mittelpunkt, Schild „ERDMITTELPUNKT“), `swing` (pendelt endlos). `text` = Zeile darunter. Keine eigenen Zahlen im Bild.
- Requisite `airpump` (`extras.p_airpump`): Vakuumpumpe – blauer Motor, Stahlzylinder, Manometer (Zeiger fällt in zwei Sekunden auf null), gerippter Saugschlauch zum Boden,
  Auspuff-Wölkchen; ohne Schrift, als Bild 1,5 m. Wörter Vakuumpumpe, „Luft … abgesaugt/abgepumpt“ (`TEXT_PROPS`); ein bloßes „Vakuum“ zeigt nichts (Zustand, kein Ding).
- Kleidung `heatsuit` (`rig.Look.outfit`, über `_outfit` der Regie; `_prepare` setzt den Helm dazu): silberner Hitzeschutzanzug mit Stehkragen, Reißverschluss, zwei gelben
  Reflexstreifen, dunklen Handschuhen und Stiefeln.
- Regie `stage._earth_story` (nach `_ice_human`; greift bei `EARTH_HOLE_RE` – Loch/Tunnel durch die Erde, Erde durchbohren, „durch die Erde fallen“ – im Thema oder in zwei
  Sätzen; `stage.earth_story`): Szenen an der Oberfläche (Baukasten-Landschaft) und alles vor dem Sprung bleiben („dein Bohrer scheitert“ spielt in der Höhle). Ab dem Sprung
  (`EH_IN_RE`) schwebt die Figur im Schacht: Ort aus dem Satz (Erdmantel/heiß → `earthmantle`, Erdmittelpunkt/schwerelos → `earthcore`, sonst `earthtunnel`, nie dreimal
  dieselbe Wand), `_shaft` aus dem Satz (`EH_UP_RE`, `EH_STILL_RE`, `EH_AIR_RE`, nach dem Vakuum `fast`). „Schutzkleidung/Schutzanzug“ in Satz, Bildsatz oder Requisiten →
  Hitzeschutzanzug und Schweißtropfen. „evakuieren / Luft absaugen“ (`EH_PUMP_RE`, „ohne Evakuierung“ zählt nicht) → an der Oberfläche: Erdloch, Vakuumpumpe, die Figur zeigt
  darauf. „gegen die Wände krachen“ → Figur dicht an der Schachtwand. Schaubilder: eine Zahl-Grafik zu Kern/Mantel wird zum Erd-Schnitt mit der Zahl darunter; Sätze, deren
  Schaubild wegfiel, bekommen den Erd-Schnitt – Satz 2/3 mit „Physik“ → `tunnel`, „erreicht … Erdmittelpunkt“ → `center` (Karte als Zeile darunter), „Gravitation bremst“ →
  `fall`, „hin und her“ → `swing`; jede Fassung einmal, nie zwei hintereinander. Kein Gegenschnitt, kein Kamerasprung, kein Wetter, keine losen Dinge im Schacht.
  `stage._shaft_sense` gilt in jedem Video: Wer an einem Schacht-Ort steht, schwebt (kein Laufen, Sitzen, keine Dinge am „Boden“).
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `pokal` (goldener Pokal mit zwei Henkeln, Stern, Holzsockel mit leerem Schildchen; auch Pokale, Trophäe,
  Siegerpokal – ohne die englischen Aliasse „cup“ (das ist der Kaffeebecher in der Hand) und „trophy“).
- `main.NO_THINGS`: Daumen, Finger, Faust (Körperteile der Figur – den Daumen hält sie seit dem 5.12. selbst hoch, Haltung `thumb`). `main.known_thing` kennt Schutzkleidung,
  Schutzanzug, Vakuum, Erdmantel, Erdmittelpunkt, Erdkern, Tunnel – der Plan ist nicht mehr blockiert.
- Drehbuch-Anleitung (`writer`): Orte earthtunnel/earthmantle/earthcore, Requisite airpump, Grafik earth. Selbsttest: `_ausbau0612`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Das Titelbild des Plans zeigt nur die Figur vor Strahlen (kein Loch, keine Erde). Einen Straßen-, Bahn-
  oder Bergwerkstunnel gibt es nicht als Ort. Im Schacht ersetzt die Schwebe-Haltung alle anderen (zusammenzucken, zittern sieht man nur in der Nahaufnahme); der Aufprall an
  der Wand ist kein eigenes Bild (Figur dicht an der Wand, Stempel des Drehbuchs). Die Pumpe steht neben dem Loch, der Schlauch endet am Boden davor. Der „Bohrer“ ist die
  Akku-Bohrmaschine in der Höhle – ein Bohrturm oder eine Tunnelbohrmaschine fehlt. Zahlen des Plans (21 und 42 Minuten, rund 28.000 km/h, 6.000 Grad) sind die üblichen
  Lehrbuchwerte für eine gleichmäßig dichte Erde; „über 1.000 Grad im Erdmantel“ ist grob – die Prüf-Sitzung sollte das Drehbuch gegenlesen.

## Prüfung 6.12.2026, 13-Uhr-Termin (Video 306 „Erde durchbohren“)
- Schaubild-Zeile hinter den Untertiteln: `_g_earth` schrieb `text` („6000 GRAD“, „21 MINUTEN“) bei y = 1300 – genau in die Untertitel-Zeile (1310–1440). Neu `graphics.TEXT_Y` = 1196
  (endet bei 1286); mit Zeile rückt die Erde nach oben und wird etwas kleiner (Mitte 748, Radius 380).
- Einblendung im Schacht: Wer schwebt, hängt höher im Bild als eine stehende Figur – der Stempel „SCHUTZSCHILD“ lag quer über Haaren und Ausrufezeichen, die Karten stießen an Kopf
  und Helm. `stage._shaft_sense` setzt bei Karte, Schild und Stempel `_ov_low` = 3 (ganz oben, flach).
  Ein Stempel wird dort zur Karte: flach eingepasst schrumpfte er in Video 307 (1. Neubau) auf Briefmarkengröße, weil sein Aufschlag-Rahmen viel größer ist als das fertige Bild.
- „Ohne Schutzschild niemals lebend ankommen“: die Figur lächelte mit Fragezeichen – bei „niemals lebend / nicht überleben / tödlich / verglühen“ schaut sie erschrocken, ohne Zeichen.
- Zweizeilige Karte („42 MINUTEN GESAMT“) über einer einzelnen Figur in der Halbnahen: kein Kamerasprung auf den Kopf (`stage._card_lines`), die Haare steckten sonst hinter der Karte.
- „Dein Bohrer scheitert an heißen Gesteinsschichten“ mit Wetter `steam`: Die Dampfblasen lagen quer über dem Gesicht – in der Erd-Regie entfällt der Dampf, wenn der Satz ihn nicht nennt.
- Drehbuch des Plans: „ohne Evakuierung“ / „das Loch evakuieren“ (Fachwort fürs Luftleer-Pumpen, im Alltag „Menschen in Sicherheit bringen“) ersetzt durch „die Luft im Tunnel bremst“ und
  „die gesamte Luft aus dem Loch absaugen“ (`EH_PUMP_RE` greift weiter). Beschreibung neu (vorher drei Zeilen ohne Inhalt).
- Selbsttest: `_pruef306`.
- Noch offen: Die Zeilen der Schaubilder `echo` und `voice` stehen weiter bei 1250 und ragen rund 30 Pixel in die Untertitel-Zeile – höher lägen sie auf den Schildern
  „DU / FREUND“ und „KNOCHEN / LUFT“; dafür müssten beide Schaubilder nach oben rücken. Der „Bohrer“ ist weiter die Akku-Bohrmaschine in der Höhle; das „Schutzschild“ ist nur ein Stempel (keine Schutzblase um die Figur); im freien Fall steht die Figur aufrecht.

## Prüfung 6.12.2026, Video 309 „Mein Wecker liest meinen Browserverlauf vor“
- `stage.backdrop`: Baukasten ohne `elements` zu einem Zimmer (`INDOOR_ROOMS`) zählt nicht – das Zimmer wird gezeichnet (vorher: leere Nachtstraße im „Schlafzimmer“).
- `stage._wecker_story`: In Ich-Geschichten spricht in Sätzen mit „du/dir/dein/Guten Morgen“ der Wecker (`WECKER_QUOTE_RE`) – er steht im Bild, die Figur erschrickt;
  „Guten Morgen … gestern … nachts“ bleibt Tag. „steht drinnen/nebenan“ (`WECKER_APART_RE`) zeigt den Wecker allein. Ruft der Wecker die Polizei
  (`WECKER_CALLS_RE`), hält die Figur kein Handy. Kein zweiter kleiner Wecker in der Hand, wenn der Wecker als Figur dasteht.
- `stage._relatives`: Verwandte, die anrufen oder schreiben (`RELATIVE_REMOTE_RE`), stehen nicht im Zimmer; die Hauptfigur hält das Handy ans Ohr (`hold: call`).
- `stage._hand_work`: Schere beim Schneiden und Schüssel/Tasse beim Trinken „aus einer …“ liegen in der Hand; ein Schild, das nur den Ort wiederholt (`PLACE_TAGS`), entfällt.
- `stage.auto_graphic`: Warum-Frage nur bis sieben Wörter als Fragezeichen-Schaubild – längere Fragen zeigen ihre Dinge.
- `stage.render_scene`: Großaufnahme (`insert`) ohne Ding wird zur normalen Einstellung; sitzen alle Figuren, liegt der Kamera-Fixpunkt tiefer (`ay` 1180), damit die
  Untertitel nicht über dem Gesicht liegen.

## Prüfung 6.12.2026, 21-Uhr-Termin (Video 311 „Diese unheimliche Nummer schickt dir einen Countdown“, Kategorie `nachricht`)
- Befund: Der Höhepunkt fehlte – „hebelst du eine Dielenplanke hoch“ zeigte die Figur neben einem Tisch mit Schraubenzieher, „Ein blendend helles Licht bricht von unten hervor“
  einen dunklen, leeren Flur mit der Karte „HELLER ALS SONNE“. „… willst die Zeilen sofort löschen“ spielte nachts auf der Straße (Hinweis „löschen“ → Feuerwehr),
  „… dass der Absender in deiner Wohnung steht“ sprang vom Schlafzimmer ins Wohnzimmer, die Figur lächelte dabei (Angst des Drehbuchs fiel bei neutraler Stimmung weg).
  „Schraube jede Lampe heraus“: Figur zeigt auf einen Stuhl. „dreihundert Konservendosen aufstapeln“: sechs Dosen auf dem Tisch, die Zeile „DOSEN 300“ stand danach noch
  über Keller und Flur. Nach der Kapitelkarte „1 TAG ÜBRIG“ lief der Nachbar lächelnd durch den Flur. Neben der Figur mit Handy stand am Schluss wieder das Ständer-Display.
- `extras.py`: neue Zeichnungen `floorgap` (aufgehebelte Diele, Spalt, Schraubenzieher als Hebel), `floorgap_light` (Lichtkegel, Strahlen und Funken aus dem Spalt),
  `lamp_bulb` (Tischlampe auf Kommode, Birne flackert, geht aus und dreht sich heraus; Fassung in Handhöhe der zeigenden Figur), `cans_wall` (hoher Dosenstapel, baut sich auf).
  Alle vier stehen in `extras.PIXEL_TALL` (Pixelmaß, keine Größen-Umrechnung; nicht in `FLOOR_FLAT`, das der Selbsttest als „flach am Boden“ prüft), die Spalte auch in `FLOOR_WIDE` (Kamera bleibt weit).
- `stage._floor_story` (Schlussdurchgang nach `_cellar_story`): `PLANK_RE` → `floorgap`, `LIGHT_BELOW_RE` → `floorgap_light`; Spalt und Licht bleiben, solange die Geschichte
  am selben Ort spielt (auch „Du blickst in den Spalt“). `BULB_OUT_RE` → `lamp_bulb` mit zeigender Figur, `CANS_STACK_RE` → `cans_wall`. Zeile oben rechts entfällt, wenn der
  Zähler der Szene dieselbe Zahl zeigt. Nach einer Tafel kommt die Hauptfigur herein (nicht die Nebenfigur der Szene davor), im Noir-Look besorgt.
  `PHONE_BUZZ_RE` über einer schlafenden Figur: das Handy liegt leuchtend neben dem Bett (`phone_floor`).
- `stage.direct`: Hinweis „löschen“ → Straße nur noch mit Brand/Feuer/Flammen im Satz. „Wohnung“ als genannter Ort wechselt aus Schlafzimmer, Küche, Flur, Bad, Keller nicht
  ins Wohnzimmer (`HOME_ROOMS`). Im Look `noir` bleiben `scared`/`shocked`/`worried` aus dem Drehbuch erhalten. `DISPLAY_ACTS_RE`: „starrst auf den Bildschirm“ ist kein Display, das selbst etwas tut.
- Plan `2026-12-06 21:00` überarbeitet: Einstieg „Drei Uhr zwölf. Dein Handy vibriert. …“ (vorher sagten Satz eins und zwei dasselbe), rote Zeile der Nachricht
  „Schau nicht unter den Boden.“ (vorher „unters Bett“, kam nie wieder vor), „Der letzte Tag. Die Frist läuft ab …“ (vorher „Frist ist abgelaufen“ unter „1 TAG ÜBRIG“),
  Nachbar und Hauptfigur gemeinsam im Flur bei Nacht, Schluss im Flur neben dem leuchtenden Spalt.
- Selbsttest: `_pruef311`.
- Noch offen: Die Figur hebelt nicht sichtbar (sie steht zitternd neben dem Spalt); die Großaufnahme der Kellertür liegt auf blauem Grund statt im Keller; die Birne wird
  aus einer Tischlampe gedreht, nicht aus einer Deckenlampe (Stehen auf dem Stuhl gibt es nicht).
- Nach dem Neubau (Video 312, hochgeladen) gesehen, noch nicht behoben: Die Untertitel-Zeile liegt in der weiten Einstellung quer über dem aufgestellten Brett und dem Spalt
  (wie bei allen Dingen unter der Fußlinie); die Karte „HELLER ALS SONNE“ ist mit `_ov_low` = 3 sehr klein; das vibrierende Handy neben dem Bett liegt auf Höhe der Untertitel;
  die Lampen-Szene ist unter dem Befehls-Zettel klein und dunkel; im Flur tauschen Nachbar und Hauptfigur beim Gegenschnitt die Seiten.

## Ausbau 7.12.2026 (Plan „Perioden-Fakten: Wie Frauen früher blutige Tage überlebten“: holzstäbchen, papyrus, binde; dazu die vorläufigen Zeichnungen müslischüssel, schraubenzieher, glühbirne, dielenbrett)
- Bibliothek neu von Hand gezeichnet (Plan vom 7.12., 13 Uhr): `holzstäbchen` (drei schlichte helle Holzstäbe – einer liegt, zwei lehnen gekreuzt; auch Holzstab, Holzstäbe,
  Holzstöckchen, Holzspieß, Stäbchen), `wollbausch` (heller Bausch roher Wolle mit Locken und losem Faden; auch Wollbüschel, Schafwolle, Rohwolle, Wollflocke, Wollknäuel),
  `papyrus` (Papyrusblatt an einer Rolle mit Holzstab: sandfarben, sichtbare Längs- und Querfasern, ausgefranster unterer Rand, ohne Schrift und ohne Zeichen; auch
  Papyrusrolle, Papyrusblatt, Schriftrolle), `binde` (weiße Damenbinde mit Flügeln und gestepptem Kern, daneben eine eingepackte in Flieder – ohne Schrift, ohne Marke; auch
  Damenbinde, Einwegbinde, Monatsbinde, Slipeinlage).
- „Wolle“ ist absichtlich kein Name und kein Alias (die Bibliothek fände sonst „wir wollen“ und „er wolle“): der Wollbausch erscheint über `stage.TEXT_PROPS` nur bei
  „weiche/rohe Wolle“, „Wolle um/auf/aus …“ und „wickelten/spinnen … Wolle“. Im Plan zeigt „wickelten bereits weiche Wolle um Holzstäbchen“ damit Wollbausch und Stäbchen
  links und rechts neben dem Römer.
- `library.NOT_FORMS["binde"]`: Das Tätigkeitswort zählt nicht („ich binde“, „binden“, „binde dir/sie …“). Folge: die bloße Mehrzahl „Binden“ zeigt nichts – „Damenbinden“
  und „Einwegbinden“ schon.
- Vorläufige Zeichnungen ersetzt: `müslischüssel` (blaue Schale mit hellem Streifen, Milch, Flocken, Beeren, Löffelstiel; auch Müslischale, Müsli, Frühstücksschüssel –
  als Bild 0,16 m), `schraubenzieher` (liegt schräg: roter Griff mit dunklen Mulden, Zwinge, Stahlschaft, flache Klinge am Boden; auch Schraubendreher – ohne das englische
  „screwdriver“), `glühbirne` (Glaskolben mit Glühfaden und Schraubsockel, ohne Strahlen – sie ist herausgedreht; ohne den Alias „birne“, das ist auch das Obst),
  `dielenbrett` (langes Brett schräg in die Tiefe mit Maserung, Astloch, Hirnholz und einem herausstehenden Nagel; ohne den Alias „diele“, das ist auch der Flur).
- Selbsttest: `_ausbau0712`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Der Römer des Plans hält das Stäbchen nicht in der Hand und trägt Kapuzenpulli mit Krone (eine Toga
  gibt es nicht); eine fertig mit Wolle umwickelte Fassung des Stäbchens gibt es nicht. „Im alten Ägypten …“ (Ort `museum` mit leerem Baukasten) spielt auf einem kahlen
  Platz unter freiem Himmel statt im Museum. Das erste Bild des Plans (Vorgriff) zeigt Moos, Marienkäfer und eine Biene ohne die Hauptfigur – „kleine Insekten“ wird zur
  Biene als Figur. Zu „Einwegbinden“ zeigt der Plan das Kalender-Schaubild, die Binde selbst ist dort nicht zu sehen. Das Drehbuch sagt „weichklopftes Papier“ (gemeint:
  „weichgeklopftes“) und „diese drei bizarre Dinge“ („bizarren“) – die Prüf-Sitzung sollte es gegenlesen.

## Prüfung 7.12.2026, 13-Uhr-Termin (Videos 313 → 314 „Periode früher“, Kategorie `fakten`)
- 313 verworfen. Fakten: Plinius schrieb, der Anblick VERTREIBE Hagel, Sturm und Blitze (das Drehbuch: „dadurch entsteht stürmisches Wetter“, „Blitze sollten einschlagen“);
  Tampons aus Papyrus (Ägypten) und Wolle um Holzstäbchen sind unbelegte Legenden; Einwegbinden gab es schon Ende des 19. Jahrhunderts (nicht „erst vor hundert Jahren“);
  „Bakterien und Insekten im Moos führten oft zu Entzündungen“ ist erfunden (Torfmoos wirkt eher keimhemmend). Bilder: Einstieg ohne Hauptfigur (Moos, Marienkäfer, Biene),
  Zeile „1800 · MITTELALTER“ über allem, Römer im Kapuzenpulli mit Krone vor Einfamilienhäusern, Ägypten und „Museum“ auf kahlem grauem Platz, Scheune mit Silo zur Antike,
  Passanten von heute als „damalige Landwirte“, Schluss als wörtliche Schleife („diese drei bizarre Dinge“).
- Neu geschrieben als Plan mit geprüften Punkten (Stoffstreifen mit Blutspuren und Moos aus einer Latrine des 13. Jahrhunderts in Norwegen; Tampon-Legende; Plinius; Zellstoff-Verband
  im Ersten Weltkrieg, fünfmal so saugfähig wie Baumwolle; Kotex). Die Erzählerin steht in der Fachwerk-Altstadt (`altstadt` → `oldtown`), im Wald, in der Wüste mit Pyramide, auf dem Acker.
- `writer.hud_checked` (auch in `polish`, also für Pläne): Eine Jahreszahl in der Ecken-Zeile, die der Sprecher nie nennt, entfällt – wie bisher schon, wenn das Video andere Jahre nennt.
- `stage.spoken_number`: „fünfmal“, „dreifach“, „das Dreifache“ gelten als gesagte Zahl (nicht „einmal“, „manchmal“, „vielfach“). `unspoken_figures`: „1×“ in einem `compare` ist die
  Bezugsgröße und muss nicht gesagt werden. Vorher fiel der Balkenvergleich „1× BAUMWOLLE / 5× ZELLSTOFF“ als erfundene Zahl weg, stattdessen liefen Passanten durchs Krankenhaus.
- `stage.INDOOR_ROOMS` um `royalmuseum`, `throneroom`, `hospital`, `lab`, `chapel`, `cinema`, `restaurant`, `supermarket` erweitert: Ein Baukasten ohne Bausteine zu diesen Räumen zeigt den Raum.
- Bibliothek: `stoffstreifen` (Stapel gefalteter Leinenstreifen, einer hängt herab und hat einen rostbraunen Fleck; auch Stofflappen, Stoffreste, Stoffstück, Leinenreste, Leinenstreifen, Leinentuch).
- Beim Schreiben gemerkt: Steht ein Ding im Titel („… die erste Binde“), liegt es als Ding des Themas in jeder zweiten Szene – auch in der Wüste und im Mittelalter. „wie ein Schwamm“
  zeigt einen Schwamm, „Gewicht“ eine Waage, „Keime“ und „Saat“ einen Keimling, „Forscher“ verlegt die Szene ins Labor (bei `insert` egal). Solche Wörter im Drehbuch vermeiden.
- Selbsttest: `_pruef313`.
- Offen: Die Biene zu „Bienen fallen tot vom Himmel“ fliegt munter; es gibt keine Toga und keine Schwesterntracht (die Krankenschwester trägt einen weißen Kapuzenpulli);
  Spiegel und Messer gibt es nicht als Zeichnung (im Video als Liste).

## Prüfung 7.12.2026, 18-Uhr-Termin (Videos 315 → 316 „Du bist nicht müde, du machst das Falsche“, Kategorie `motivation`)
- Verworfen (315 „Du bist nicht faul, du bist nur abgelenkt“): Der vorbereitete Plan war mit 140 Wörtern zu kurz, die Text-KI schrieb neu – die Figur stand in der zweiten Hälfte nur noch
  im Wohnzimmer und Büro herum (fünf Szenen hintereinander gleich), „Leg das Ding weg“ mit hochgehaltenem Handy, Sitzen auf einem Hocker vor dem Bett, Sätze ohne Sinn („Du denkst, das ist eiserner Wille“).
- Neues Drehbuch als Plan (nur Belegtes: Handy im Bett kostet Schlaf; nach Süßem ist man nach einer Stunde oft müder; zehn Minuten zügiges Gehen machen bis zu zwei Stunden wacher –
  Studie „sugar snack versus moderate exercise“, 1987; Hinweis „dauerhaft erschöpft → ärztlich abklären“). Jede Szene mit eigener Handlung und wechselndem Ort (Schlafzimmer, Wohnzimmer, Büro, Park, Flur).
- `stage.BED_SEAT`: Wer im Schlafzimmer sitzt (eine Figur, `sit`), sitzt auf der Bettkante – kein brauner Hocker mehr vor dem Bett (wie beim Sofa, `SOFA_SEAT`).
- „Die gute/schlechte Nachricht: …“ gibt der Figur kein Handy mehr in die Hand (Redewendung, keine Mitteilung).
- Beim Schreiben gemerkt: Rubrik `motivation` hat `caption_style: word` – Einblendungen und Grafiken entfallen dort mit Absicht (das große Wort ist die Einblendung), eine Grafik- oder
  Insert-Szene wird zur stehenden Figur. Gefühle der Figur bleiben nur, wenn `mood` dazu passt (`sad`, `tense`, `happy`); bei `calm` lächelt sie. Der Sprecher sprach 3,0 Wörter je Sekunde:
  200 Wörter ergaben 67 s.
- Selbsttest: `_pruef315`.
- Offen: Im Büro sitzt die Figur weiter auf einem Hocker vor dem Schreibtisch; bei Sprung und Jubel in der Halbnahen liegt das große Wort auf Stirn und Haaren; der Akku steht klein auf dem Tisch.

## Prüfung 8.12.2026, 13-Uhr-Termin (Videos 318 → 319 „Vier Dinge, die dein Gehirn nachts erfindet“, Kategorie `grusel`)
- Auslöser: 72 Sekunden stand die Figur im Schlafzimmer herum, meist in Großaufnahme. Beim Aufwachen stand sie neben dem Bett (daneben ein mannshohes
  Gehirn), zum „Kleiderschrank, der zur lauernden Gestalt wird“ kam nur ein Schrank vor blauem Grund, bei „Schritte im Flur“ stand sie selbst im Flur unter
  dem Schild „DER FLUR“, bei „jemand beobachtet dich“ war nichts zu sehen, bei „dein Körper gehorcht nicht“ stand sie aufrecht im Zimmer, der Puls-Balken
  fehlte, und nach „Licht einschalten“ blieb das Zimmer dunkel.
- Regie `stage._night_wake` (in `direct` nach `_spook_house`, vor `_never_empty`; erkannt von `night_wake`: „im Dunkeln/nachts/mitten in der Nacht
  aufwachen“ oder „Halbschlaf“ in Thema oder Sätzen und mindestens drei Schlafzimmer-Szenen bei Nacht; Schlaf-Videos, in denen jemand schläft, bleiben bei
  `_sleep_story`). Die Figur liegt wach im Bett (`sleep` + `_awake` + neu `_nophone`: Augen offen, kein Handy) oder sitzt auf der Bettkante. Je Satz:
  - „aufwachen / schreckst hoch“ → sitzt erschrocken im Bett (im ersten Bild steht der Schrank schon da);
  - Schrank/Jacke + Gestalt/jemand/lauert → Schrank rechts, davor die Schattengestalt `shade`, die Figur liegt starr; „nur ein Schrank“ → Schrank ohne Gestalt;
  - Schritte + Flur/Treppe → leerer Flur mit `footprints` (die Figur steht nicht im Flur; „näher / vor der Tür“ zusätzlich die Gestalt); Schritte ohne Flur →
    Abdrücke neben dem Bett;
  - „beobachtet / Augen / starrt dich an“ → `wall_eyes` über dem Bett; „Gestalt neben dem Bett / sitzt auf der Brust“ → Gestalt am Bett;
  - „nicht bewegen / gehorcht nicht / Schlafstarre / gelähmt / Sperre / Muskeln abgeschaltet“ → liegt mit aufgerissenen Augen; beim zweiten Satz in Folge
    steht das Gehirn daneben;
  - „Puls / Herz rast“ → sitzt verängstigt; „atmen / harmlos / vorbei“ → sitzt ruhig;
  - „Gehirn / Verstand / Kopf“ → sitzt links auf der Bettkante, das Gehirn steht klein rechts neben dem Bett und redet (es wird zuletzt gezeichnet –
    als stumme Figur verschwand es hinter der Bettdecke);
  - „Licht an / einschalten“ → `_lit`: das Zimmer ist hell, vor dem Fenster bleibt es Nacht (`places.lit_background`: Tagbild des Raums mit dem Nachtfenster),
    die Figur sitzt erleichtert; das gilt weiter, bis ein Satz „Finsternis“, „heute Nacht“, „Licht aus“ oder das Aufwachen nennt. „Schrank“ im hellen Zimmer:
    die Figur zeigt auf den harmlosen Schrank. Warn-Stempel („GEFAHR“) entfallen im hellen Bild.
  Alle Bilder bleiben weit (`_cam_flat`, kein Schnitt, kein Sprung): Großaufnahmen der Liegenden zeigten nur das Kinn am unteren Rand. Ein Schild, das nur den
  Ort wiederholt („DER FLUR“), entfällt. Über der Liegenden steht kein „!“ (es schwebte auf Stehhöhe über dem Wandbrett).
- `writer.list_trouble`: „Etwa jeder Dreizehnte erlebt das“ galt als dreizehnter Punkt einer Strichliste – der Plan wäre von der Text-KI neu geschrieben
  worden. Ordnungszahlen hinter „jeder/jede/jedes“ zählen nicht mehr.
- Drehbuch: eigenes Drehbuch als Plan (219 Wörter). Geprüfte Angabe: Rund 7,6 % der Allgemeinbevölkerung erleben mindestens einmal im Leben eine
  Schlafstarre (Übersichtsarbeit Sharpless & Barber 2011) – gesprochen als „etwa jeder Dreizehnte“. Der Puls-Wert „140“ der Text-KI war erfunden und ist raus.
- Selbsttest: `_nacht318`.
- Noch offen: Die Sitzhaltung auf der Bettkante ist in jeder Sitz-Szene dieselbe (Arme leicht nach vorn); Lauschen, Hand am Herz oder Griff zum Lichtschalter
  haben keine eigene Geste. Schritte, Herzschlag und Lichtschalter haben keinen eigenen Klang.

## Prüfung 8.12.2026, 18-Uhr-Termin (Videos 320 → 321 „24 Stunden ohne Internet“, Kategorie `whatif`)
- Auslöser: Das erste Bild („Das weltweite Internet fällt aus“) zeigte statt der Weltkugel eine Straße mit Ampel und Passanten; dieselbe Straße kam viermal.
  „Geldautomaten spucken keinen Schein aus“ = Geldstapel auf dem Gehweg, „Umspannwerke“ = Kühltürme, „Flüge bleiben am Boden“ = Ampel, „Notrufe“ = Leute rennen
  durchs Krankenhaus, nach „wieder online“ blieb alles dunkel, und der letzte Satz war der Einstieg („Stell dir vor, eine globale Cyberattacke …“). Dazu falsche
  oder erfundene Angaben (Navis fallen aus, Ampeln spielen verrückt, Stromausfall nach zwölf Stunden, „weit über fünfzig Milliarden Euro“).
- `stage._cold_open`: Steht das erste Bild auf einer Karte und nennt der Satz die Welt/das Land (`MAP_HINTS`), bleibt es dort – kein Vorgriff.
- Karten-Zählung: Eine Szene, die schon auf der Karte steht, wurde doppelt gezählt; Vollbild-Grafiken mit „weltweit“ verbrauchten ein Kartenbild. Beides behoben
  (sonst wurde die Weltkarte zum Schlusssatz zur Straße).
- Karte bei Ausfall: `MAP_OUT_RE` („fällt aus“, „offline“, „lahmgelegt“ …) setzt `_map_out`; `extras.MAP_OUT` (gesetzt in `stage._prepare`) lässt die Lichtpunkte
  in `draw_ambient` nacheinander erlöschen statt aufleuchten.
- Neue Orte (`places.OUTDOOR_SPECS`, Mittelgrund `_mid_airport`, `_mid_substation`): `airport` (Halle, Kontrollturm, abgestelltes Flugzeug auf dem Vorfeld; Boden
  `quay`, damit kein Straßenverkehr durchs Bild fährt; Passanten erlaubt) und `substation` (Transformatoren, Sammelschienen, Zaun, Strommasten). Hinweise in `HINTS`
  („Flughafen“, „Flüge … am Boden“, „Umspannwerk“). Am Flughafen fliegt kein zweites Flugzeug am Himmel, solange niemand startet oder landet.
- `_said_place`: „Am Flughafen geht …“ – ein Ortswort auf -en/-er galt als Eigenschaftswort vor dem nächsten Wort und ging verloren (`SAID_RE` hat jetzt die Gruppe `adj`).
- Neue Dinge (`extras`): `geldautomat` (außer Betrieb: dunkler Bildschirm, rotes Kreuz; `TEXT_PROPS`, der Geldstapel daneben entfällt) und `seekabel` (liegt über dem
  Sandhügel von `underwater`, Lichtpunkte laufen hindurch; `PIXEL_TALL`).
- `_hint`: „GPS kommt vom Satelliten“ / „Navi“ spielt auf der Erde – nicht mehr im All (Auto und Figur standen auf dem Mond).
- `spoken_number`: „eineinhalb/anderthalb/zweieinhalb …“ zählen als gesagte Zahl („1,5 MIO.“ fiel als erfunden weg). `CHART_DOWN_RE`: „Schaden“, „Verlust“, „Pleite“,
  „Kollaps“ lassen die Kurve fallen. Stromausfall endet auch bei „wieder online“, „springen … wieder an“, „läuft wieder“.
- `TEXT_PROPS`: „Nachrichtenquelle … Radio“ stellt keinen Fernseher mehr hin. `writer.polish`: Ein Schlusssatz, der mit „Stell dir vor“ beginnt und nichts fragt, entfällt.
- Drehbuch: eigenes Drehbuch als Plan (224 Wörter, 21 Szenen). Geprüfte Angaben: rund 6 Milliarden Menschen online (ITU, Facts and Figures 2025); bis zu 43 Milliarden
  Dollar Schaden an einem Tag (Atlas VPN auf Basis des NetBlocks-Rechners, 2023); 19. Juli 2024: fehlerhaftes Update, 8,5 Millionen Rechner, 5.078 gestrichene Flüge
  (Cirium); Seekabel: gartenschlauchdick, über 1,5 Millionen Kilometer (TeleGeography 2026).
- Selbsttest: `_internet320`.
- Noch offen: kein eigener Kartenleser an der Kasse; der Satellit hängt in der Halbnahen tief über den Häusern; für Notruf/Leitstelle gibt es kein eigenes Bild.

## Prüfung 8.12.2026, 21-Uhr-Termin (Videos 322 → 323 „Autofahrer-Momente, die jeder hasst“, Kategorie `comedy`)
Gefunden in 322: Die Figur stand in allen 19 Szenen neben einem kleinen roten Auto und saß nie darin. Der Ort `auto_innen` des Plans wurde zum Park (Figur mit Lenkrad in
der Hand auf der Wiese), „an der roten Ampel“ spielte an der Tankstelle ohne Ampel, „starrst auf den Tacho“ zeigte einen Tacho auf einem Ständer am Gehweg, „seitliches
Einparken“ eine Parkwiese (`parkplatz` → `park`), „würgst den Motor ab“ die Figur mit Handy, „die Scheiben beschlagen“ eine Glasscheibe vor braunem Grund. Das Drehbuch
versprach „teuer“ und „Auto erpresst mich“ (Titelbild) und löste beides nicht ein; mehrere Sätze ohne Sinn („welches Desaster blockiert dich gleich?“).
- `extras._schoolcar` nimmt jetzt Farbe (`body`), Stillstand (`still`) und beschlagene Scheiben (`fog`); `extras._drivecar` zeichnet daraus den Privatwagen (rot, ohne
  Dachschild und Zierband) mit den Varianten `drivecar`, `drivecar_brake`, `drivecar_red`/`_green` (Ampel vor der Haube, `_signal`), `drivecar_stall` (Qualm aus der
  Haube, grüne Ampel), `drivecar_park` (Bordstein, P-Schild, Stoßstangen der Nachbarn), `drivecar_fog`. `extras.SEATCARS` nennt alle Wagen, in denen Figuren hinter der
  Scheibe sitzen (eigener Layer, Kamera), `extras.PARKED_CARS` die geparkten (`schoolcar_parked`, `drivecar_parked`, `drivecar_hose`).
- `drivecar_hose`: Zapfsäule rechts, Schlauch quer über dem Dach, Zapfpistole links. `tankanzeige`: Tankanzeige mit blinkendem Pfeil zur Tankdeckel-Seite.
- `stage._driver_story` (nach `_job_story`): greift, wenn `topic_head` oder der erste Satz zu `DRIVER_TOPIC_RE` passt und kein Berufe-Duell läuft. Sätze mit
  `DRIVER_GAS_RE` → Tankstelle, Figur neben dem geparkten Wagen; Sätze mit `DRIVER_IN_RE` → Straße, Figur auf `CAR_SEATS[0]` am Lenkrad (`_incar`), nichts in der Hand,
  keine Passanten; `DRIVER_OUT_RE` („zu Fuß“, „steigst aus“) nimmt den Satz aus. Zwei Sätze hintereinander im Wagen: der zweite bekommt `_car_near` (Kamera auf Haube,
  Lenkrad, Gesicht).
- `draw_landscape_motion`: Hinter einem großen Wagen (`SEATCARS`/`PARKED_CARS`) parken keine zwei weiteren Autos mehr am Straßenrand (auch beim Fahrschulwagen).
- Drehbuch: eigenes Drehbuch als Plan (210 Wörter, 19 Szenen). Geprüft: Der kleine Pfeil neben dem Zapfsäulen-Symbol der Tankanzeige zeigt bei den meisten neueren
  Autos die Seite des Tankdeckels (Autobild, Sixt, Mimikama) – im Text „fast immer“.
- Selbsttest: `_fahrer322`.
- Noch offen: kein zweiter Wagen im Bild (der Fahrer auf der Nachbarspur, die hupende Schlange); das Einparken zeigt den Wagen gerade, nicht schräg; Blick ins Wageninnere
  (Armaturenbrett von innen) gibt es nicht.

## Ausbau 9.12.2026 (vorläufige Zeichnung lupe aus Video 317; Wunsch umspannwerk)
- Bibliothek von Hand neu gezeichnet statt der vorläufigen Fassung: `lupe` (schräg liegende Lupe: Messing-Fassung mit Schattenseite und Glanz, helles Glas mit
  Lichtbogen, Messing-Zwinge, dunkler Holzgriff mit Aufhänge-Loch – vorher stand sie mit lila Stiel senkrecht auf dem Griff; auch Lupen, Vergrößerungsglas,
  Leselupe, Handlupe, Detektivlupe – ohne den englischen Alias „magnifying glass“).
- Der Wunsch `umspannwerk` ist erledigt: Den Ort `substation` gibt es seit der Prüfung vom 8.12. (Video 320); angesehen und für gut befunden. Neu: `substation` und
  `airport` stehen jetzt in der Drehbuch-Anleitung (`writer.py`, Liste der Orte draußen) – die Text-KI kannte beide bisher nicht und konnte sie nur über die
  Text-Hinweise der Regie bekommen.
- Selbsttest: `_ausbau0912`.
- Noch offen: keine vorläufigen Zeichnungen, keine offenen Wünsche. Die Redewendung „unter die Lupe nehmen“ zeigt die Lupe ebenfalls; eine Figur, die durch die Lupe
  schaut (Lupe vor dem Auge, vergrößertes Auge), gibt es nicht.

## Prüfung 9.12.2026, 13 Uhr (Video 324 „Hundefriseur gegen Katzenpension: Wer verdient mehr?“ – verworfen)
Gefunden in 324: Niemand frisierte einen Hund – zu „Mia verlangt für jeden Hunde-Haarschnitt …“ standen drei Hunde allein im Friseursalon für Menschen (die Mehrzahl-Regel
der Tiere ersetzte die Friseurin). Die Katzenpension war ein Wohnzimmer mit drei Katzen ohne Betreuerin. Das Drehbuch besetzte die Rollen `hundef`/`katzen` und ließ
zusätzlich `mia`/`lisa` spielen – vier Personen statt zwei. „Haken“ und „Chaos“ spielten im Büro (zwei Fremde, Riesenkatze, dann ein leerer Schreibtisch), der „Elektro-Roller“
war ein Fahrrad, der Schluss ein Park voller Passanten. Zahlen erfunden: 40 Euro Tagessatz je Katze (üblich 12–30), 70-Stunden-Woche, „nagelneuer Geländewagen“, Punktestand
1:1 ohne Runden.
- Orte (`places`): `petsalon` (Hundesalon: Pfoten-Bild, Shampoo-Regal, Leinen am Haken, erhöhte Hundebadewanne mit Brause; Alias Hundesalon, Hundefriseur, Hundepflege,
  dog groomer …) und `catpension` (Katzenpension: Fenster, drei Kletterbretter, Wollknäuel-Bild, Körbchen, Näpfe; Alias Katzenpension, Tierpension, Katzenhotel …).
- Requisiten (`extras`): `groomtable` (Trimmtisch mit Scherengestell, Galgen und Halteschlaufe, darauf ein Hund, Fellbüschel fallen), `kratzbaum` (zwei Sisal-Stämme, Höhle
  mit Augen, Liegemulde mit Katze, Spielball), `catguests` (ausgebuchte Pension: Katzen auf den oberen Kletterbrettern und der Fensterbank – feste Plätze von
  `catpension`, `PIXEL_TALL`). `_paste_pet` setzt ein Wesen (`creature`) in eine Requisite.
- Regie `stage._pet_story` (ganz am Schluss von `direct`; greift bei `PETSALON_RE`/`CATPENSION_RE` in Thema oder Text – `stage.pet_story`): Der erste Satz, der eine
  Person zusammen mit ihrem Laden nennt, legt den Besitz fest (im Duell gehört der anderen der andere Laden). Sätze über die Person spielen in ihrem Laden:
  Hundesalon → sie allein mit Schere am Trimmtisch (jede zweite Einstellung gespiegelt rechts vom Tisch, jede dritte mit Föhn; „föhnt“ ohne „schneidet“ → Föhn);
  Katzenpension → sie neben Kratzbaum und zwei Katzen, bei `PET_FULL_RE` („ausgebucht“, „voll“) drei Katzen am Boden plus `catguests` und das ganze Zimmer
  (`_cam_flat`), bei `PET_FEW_RE` („Plätze leer“) eine traurige Katze, bei Futter-Wörtern ein Napf. Überzählige Personen (Rollen-Schlüssel neben den Namen) und
  freie Tier-Gruppen fliegen raus, `event` wird zur normalen Einstellung. Sätze ohne Person nimmt das Tier des Satzes („Katzen machen rund um die Uhr Arbeit“ →
  Pension mit Betreuerin). Beide zusammen („bei beiden“, beide Namen) → `plain`, nebeneinander, kein Trimmtisch. `PET_AMT_RE` (Erlaubnis, Veterinäramt, Antrag) →
  Büro, Formular in der Hand. Das Duell-Bild (`versus`) bleibt der Einstieg, auch wenn `_cold_open` ein Bild vorgezogen hatte.
- Kamera (`render_scene`): Trimmtisch und Kratzbaum bleiben ganz im Bild.
- Drehbuch-Anleitung (`writer`): Orte `petsalon`, `catpension`; Vornamen als Schlüssel in `cast`.
- Eigenes Drehbuch als Plan (Beispielrechnung, 210 Wörter, 23 Szenen, drei Runden, Endstand 2:1). Geprüft: Komplettpflege kleiner Hund rund 55–70 Euro (mypos-Ratgeber),
  Katzenpension 12–30 Euro je Nacht, höchstens 10–15 Katzen je Betreuer (zooplus-Magazin), Tierpension braucht die Erlaubnis nach § 11 Tierschutzgesetz vom Veterinäramt
  (Merkblätter der Landkreise), reine Fellpflege in der Regel nicht.
- Selbsttest: `_tier324`.
- Noch offen: Die Friseurin steht nur am Tisch (kein Baden in der Wanne, kein Hund an der Leine, keine verschiedenen Hunderassen); die Katzen der Pension sind alle
  orange getigert; ein Elektro-Roller fehlt als Requisite („Roller“ wird zum Fahrrad). Rollen-Schlüssel neben Vornamen (vier Personen) sind nur in Tier-Videos
  bereinigt – allgemein müsste `writer.role_actors` Namen auf Rollen abbilden.

## Prüfung 9.12.2026, 18 Uhr (Video 326 „GTA und Street Fighter: Zwei legendäre Bugs wurden zu Kult-Features“ – verworfen)
- Gefunden: echter Personenname eines Entwicklers im Sprechertext, erfundenes Zitat („Fehler sind manchmal der beste Code“), drei Füllsätze mit Fragen ohne Antwort
  („Und was macht die KI heute bei modernen Spielfehlern?“), „Patches löschen Glitches in wenigen Stunden“ ohne Beleg. Im Bild: erstes Bild und „rammten … von der Straße“
  = ein einzelner Streifenwagen in der Einkaufsstraße; zu den Schlagkombinationen die Hauptfigur im Wohnzimmer; im Büro zwei jubelnde Fremde und Passanten zwischen den
  Schreibtischen; Passanten auf der Straße zu „Patches“; Schluss auf einem leeren Schreibtisch; kein Spiel und kein Spielautomat im ganzen Video; 97 Sekunden.
- Grafik `game` (`graphics`): neue Bilder `chase` (`_g_chase`: Rennspiel von oben, dreispurige Straße zieht vorbei; `label` 0 = ruhige Fahrt mit bravem Streifenwagen,
  1 = zwei Streifenwagen rammen das gelbe Auto von der Seite und von hinten mit Aufprall-Sternen, 2 = dazu ein dritter Verfolger) und `fight` (`_g_fight`: zwei
  Klötzchen-Kämpfer von der Seite mit Lebensbalken; `label` 0 = belauern sich, 1 = Schlag auf Schlag, Treffer-Zähler „2 TREFFER“ … zählt hoch, Balken des Gegners
  schrumpft). Eigene Zeichnungen (`_game_car`, `_game_fighter`, `_game_burst`), keine nachgemalte Spielszene.
- Requisite `arcade` (`extras.p_arcade`, Spielautomat ohne Schrift), Ort `arcadehall` (`places.arcadehall`, Spielhalle mit Leuchtröhren, Teppich, zwei Automaten hinten).
- Regie `stage._gamebug_story` (ganz am Schluss von `direct`; greift, wenn der Kern des Themas ein Spiele-Thema ist – `GAMEBUG_TOPIC_RE`: Videospiel, GTA, Street Fighter,
  Bug, Programmierfehler … –, es keine `game_story`/`sim_story` ist und mindestens zwei Sätze von Streifenwagen/Rammen oder Schlägen/Combos handeln): Solche Sätze ohne
  Menschen-Wort (`GAMEBUG_REAL_RE`: Entwickler, Team, Tester, Spielhalle, du …) werden zum Spielbild, höchstens zwei hintereinander und nie zweimal dasselbe; ein
  einzelnes Auto ohne Figur wird zur Verfolgungsjagd. Alle anderen Sätze: keine Statisten, kein Auto im Büro, Straße/Park → Büro, Satz ohne Figur bekommt die Hauptfigur.
  „Spielhalle/Spielautomat“ → Ort `arcadehall`, Figur links am Automaten, kein Schnitt auf den Automaten allein (`_no_insert`). Zahl-Grafiken des Drehbuchs bleiben.
- Drehbuch-Anleitung (`writer`): `chase`/`fight`, `arcade`/`arcadehall`; Entwickler ohne Personennamen, keine erfundenen Zitate, keine Ausblick-Fragen am Schluss.
- Eigenes Drehbuch als Plan (212 Wörter, 17 Szenen). Geprüft: Arbeitstitel „Race'n'Chase“ bei DMA Design (Schottland), Planung 1995; das Spiel stürzte ständig ab, die
  Steuerung war schlecht, der Geldgeber wollte es einstellen; durch einen Fehler wollten die Streifenwagen durch den Spieler hindurchfahren und rammten ihn – das blieb
  (Aussagen eines damaligen Entwicklers, Gamasutra/PC Gamer 2011); Grand Theft Auto erschien 1997. Street Fighter II (Capcom, Spielhalle 1991): Eine großzügigere
  Eingabe für Spezialangriffe hatte die Nebenwirkung, dass sich normale Schläge abbrechen und verketten lassen; ein Entwickler bemerkte es bei der Fehlersuche, hielt das
  Timing für zu schwer, es blieb als verstecktes Extra (Entwickler-Aussagen, Game Developer 2013 und Wikipedia-Artikel).
- Selbsttest: `_bug326`.
- Noch offen: `facepalm` kennt die Figur nicht (sie steht traurig da); „Geldgeber“ legt einen Geldstapel auf den Tisch; die Kämpfer bewegen sich nur im Takt
  (kein Tritt, kein Sprung); für andere Spiel-Arten (Hüpfspiel-Fehler, Shooter) gibt es weiter nur die Bilder `world`/`far`/`minus`.
- Video 327 (1. Neubau, verworfen wegen zweier Kleinigkeiten im Bild): Die Schlusskarte „ZWEI FEHLER, ZWEI WELTERFOLGE“ stand als „ZWEI FEHLER, ZWEI“ im Bild
  (`overlays.card` schnitt nach zwei Zeilen ab) – jetzt wird erst die Schrift kleiner (bis 60), dann erst gekürzt. Die Jahreszahl 1997 lief von null hoch
  („1076“ im Bild) – `graphics._count` lässt eine reine Jahreszahl (1000–2099, ohne Einheit) nur die letzten 30 Jahre hochlaufen.
- Video 328 (2. Neubau, veröffentlicht): dasselbe Drehbuch über `plan:2026-12-09 18:00`; jede Szene zeigt ihren Satz, Karte vollständig, 76,5 s, Ton −16,2 LUFS.

## Prüfung 9.12.2026, 21-Uhr-Termin (Videos 329 → 330 „Du hast kein Zeitproblem – du hast ein Fokusproblem“, Kategorie `motivation`)
- Verworfen (329 „Du bist NICHT faul – das ist dein wahres Problem!“, Drehbuch der Text-KI): neun von neunzehn Szenen zeigten dieselbe stehende Figur (Büro, Schlafzimmer, Straße);
  zu „Arbeite exakt fünf Minuten … an deiner wichtigsten Aufgabe“ stand sie lächelnd neben einer Wanduhr, zu „verpufft deine Energie“ lächelte sie auf der Einkaufsstraße, der
  „Scheinwerfer“ war ein kaum sichtbarer Lichtkegel in einer dunklen Berglandschaft. Text: leere Sätze („ein einziger kleiner Unterschied entscheidet ab heute über deinen gesamten
  Erfolg“), der Kernsatz zweimal, der Schluss brach mitten im Satz ab („… denn genau dann vergisst du:“).
- Neues Drehbuch als Plan (190 Wörter, 20 Szenen, nur Belegtes): Beobachtungsstudie an Büroarbeitern (Gloria Mark, UC Irvine) – im Schnitt rund drei Minuten je Tätigkeit, eine
  unterbrochene Aufgabe wurde im Schnitt nach 23 Minuten 15 Sekunden wieder aufgenommen. Der „Brain-Drain“-Befund (Handy im Nebenraum = bessere Leistung, 2017) steht NICHT im Text:
  eine Wiederholungsstudie fand den Effekt nicht. Drei Schritte: Handy ins andere Zimmer, eine Aufgabe aufschreiben, Wecker auf fünf Minuten.
- `extras.p_workdesk` (Requisite `workdesk`, Alias „arbeitstisch“): kleiner Arbeitstisch von der Seite mit aufgeklapptem Laptop und Tasse.
- `stage._speech_see`: Sitzt die Figur laut Bildplan-Satz am Schreibtisch und tippt/arbeitet/lernt am Computer oder Laptop (`SPEECH_DESK_RE`), steht im Büro und im Schlafzimmer der
  Arbeitstisch vor ihr (`WORKDESK_SEAT`, `WORKDESK_DX`), sie sieht nach rechts auf den Bildschirm, kein Kamerasprung (Tisch bliebe sonst draußen). Nicht mit Handy in der Hand, nicht nachts.
  Vorher saß sie auf einem Hocker mitten im Büro, den Rücken zum Schreibtisch (offen seit Video 293).
- `stage._speech_final`: Jubel und Sprung (`cheer`, `jump`) bleiben in Motivationsreden in der Totalen (`_no_cut`, `_no_punch`) – in der Halbnahen lag das große Wort auf Fäusten und Haaren (offen seit Video 316).
- Selbsttest: `_pruef329`.
- Beim Schreiben gemerkt: Stift und Wecker kommen nur über `hold` („stift“, „wecker“) sicher in die Hand – als Requisite verschwand der Stift. „Menschen im Büro“ im Satz holt Kollegen ins Bild.
  Eine gehaltene Sache am ausgestreckten Arm ragt in der Halbnahen über den Bildrand: Figur mit `pos` 430 nach links rücken.
- Offen: Im Wohnzimmer gibt es keinen Arbeitsplatz (Sofa sieht nach links); die Figur sieht beim Tippen zum Zuschauer, nicht auf den Bildschirm; „Scheinwerfer“ als Sinnbild zeigt nur einen Lichtkegel.
- Nachtrag Neubauten (9.12.2026): Video 330 (190 Wörter) – der Sprecher war schneller als gerechnet (3,3 statt 2,7 Wörter je Sekunde), der Text endete nach 58 s, die letzte Szene stand
  sieben Sekunden ohne Wort, bis die Mindestlänge erreicht war → Drehbuch auf 227 Wörter verlängert. Video 331 (82,6 s) – nach „Du brauchst nicht mehr Zeit.“ machte der Sprecher keine
  Pause; `ai.align_words` legte das Satzende auf die falsche Pause: drei Sekunden ohne Wort, der nächste Satz samt Bild in einer Sekunde. Die beiden gleich beginnenden Sätze zu einem
  verbunden → Video 332 (82,1 s, veröffentlicht): jedes Wort und jedes Bild auf seinem Satz.
- Offen daraus: Das Sprechtempo schwankt zwischen zwei Aufnahmen desselben Texts um ein Fünftel – die Längen-Prüfung des Plans (`voice_wps`) kann ein zu kurzes Video nicht sicher
  verhindern (eigenes Drehbuch deshalb mit rund 225 Wörtern schreiben). `ai.align_words` hat keinen Schutz, wenn zwischen zwei kurzen Sätzen die Sprechpause fehlt – kurze Sätze mit
  gleichem Anfang („Du brauchst … Du brauchst …“) im Drehbuch zu einem Satz verbinden und im fertigen Video prüfen, dass kein Bild länger als zwei Sekunden ohne Wort steht.
  `_no_punch`/`_no_cut` lassen sich im Plan direkt an einer Szene setzen (Wecker am ausgestreckten Arm blieb so im Bild).
