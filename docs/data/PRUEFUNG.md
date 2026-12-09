# Prüfung vor dem Upload (Anleitung für die tägliche Prüf-Sitzung)

Ziel: Kein Video geht ungeprüft online. Die Sitzung baut das Video für den nächsten Termin, sieht es sich Szene für Szene an,
behebt Fehler in der Engine, lässt es neu bauen und lädt es erst hoch, wenn es stimmt. Der Kanalinhaber hat diesen Ablauf
ausdrücklich so beauftragt (öffentlicher Upload auf YouTube und TikTok nach bestandener Prüfung ist erlaubt).

Repo: `QuatratKopf/autoshorts`, Branch `main`. Antworten und Berichte auf Deutsch.

## Ablauf
1. `git pull --rebase`. Video bauen lassen (ohne Upload):
   `gh api -X POST repos/QuatratKopf/autoshorts/actions/workflows/autoshorts.yml/dispatches -f ref=main -f 'inputs[action]=review_make'`
   Auf das Ende des Laufs warten (`gh api 'repos/QuatratKopf/autoshorts/actions/runs?event=workflow_dispatch&per_page=5'`, Lauf mit Titel
   `review_make`, alle 30 s `status` prüfen; dauert 6–10 Minuten). Danach `git pull --rebase`.
   Meldet das Protokoll „kein Termin in den nächsten Stunden offen“ oder gibt es kein Video mit `"status": "review"` in
   `docs/data/videos.json`: nichts weiter tun, kurz berichten.
2. Material holen: Video `<id>.mp4` aus den Release-Assets
   (`gh api repos/QuatratKopf/autoshorts/releases --paginate -q '.[].assets[] | select(.name=="<id>.mp4") | .id'`, dann
   `gh api -H "Accept: application/octet-stream" repos/QuatratKopf/autoshorts/releases/assets/<asset>` in eine Datei),
   Bildplan `docs/data/scripts/<id>.json` (Satz, Ort, Dinge, Figuren je Szene) und den Eintrag in `videos.json` (Titel, Beschreibung, Hashtags).
3. Ansehen: mit ffmpeg Bildübersichten bauen – mindestens 2 Bilder pro Szene (z. B. `fps=48/<dauer>,scale=300:-2,tile=8x6`, bei Bedarf
   einzelne Szenen größer) – und jede Szene mit eigenen Augen gegen ihren Satz prüfen.
4. Prüfliste – jede Szene und das Ganze:
   - Zeigt das Bild genau das, wovon der Satz spricht (Ort, Dinge, Handlung)? Kein Verlegenheitsbild, kein falscher Gegenstand.
   - Beschreibt der Satz eine Handlung, tut eine Figur genau das (nicht bloß ein Gegenstand im Bild).
   - Größenverhältnisse stimmen (Tiere, Autos, Dinge neben Menschen). Nichts schwebt, nichts steckt ineinander, nichts ist abgeschnitten.
   - Körperhaltung stimmt: Sitzen, Liegen, Fallen, Schweben sehen anatomisch richtig aus (Beine unten, nichts verdreht). Dafür jede
     Einstellung mit Figur mindestens einmal groß ansehen (Einzelbild in halber Auflösung) – in der kleinen Übersicht fällt das nicht auf.
   - Stimmung passt: Panik/Rennen nur bei Panik im Satz; Gefühle und Zeichen über den Köpfen passen.
   - Menschen nur dort, wo sie hingehören (keine Passanten im Keller, auf dem Feld, im Wald). Kein leeres Bild, in dem nichts passiert.
   - Einblendungen lesbar, nicht abgeschnitten, überdecken sich nicht und nicht die Untertitel; Zahlen stimmen mit dem Sprechertext überein.
   - Nicht dieselbe Einstellung mehrmals hintereinander; Szenenwechsel passen zum Satzwechsel.
   - Tag/Nacht, Wetter, innen/außen stimmen (keine Sonne im Zimmer, kein Feuer im Haus ohne Grund).
   - Titel, Beschreibung und Hashtags handeln vom Thema des Videos; echte Umlaute; keine echten Personen.
   - Geht es um Videospiele, werden die Spiele beim echten Namen genannt (Sprechertext, Titel, Beschreibung) – Wunsch des Inhabers
     (18.11.2026, nach „Drei geheime Orte in Videospielen“: „nächstes Mal bitte die Spielnamen mit erzählen“). Beim Neubau also NIE
     „Keine Spielenamen“ ins Thema schreiben, sondern die Namen vorgeben (z. B. „Adventure“, „Super Mario Bros.“, „Minecraft“).
     Gezeichnet werden die Spiele weiterhin nicht (keine Spielfiguren, Logos oder nachgemalten Spielszenen). Ebenso Firmen-, Marken- und
     App-Namen: beim echten Namen nennen (Wunsch des Inhabers 18.11.2026: „Firmen Namen auch“), nur belegbare Fakten, nie ein Logo oder
     Markenschriftzug im Bild. Personennamen bleiben wie bisher draußen.
   - Fakten stimmen: Zahlen und Behauptungen des Sprechertexts vor dem Upload gegen eine Quelle gegenlesen (Websuche) – auch Titel und Tafeln.
     Falsche oder übertriebene Angaben („zehn Prozent des Körpergewichts“, „fast immer tödlich“; 5.12.2026, Video 298) → Neubau mit vorgegebenen, geprüften Punkten.
   - Länge über 60 Sekunden; Untertitel laufen bis zum Schluss mit.
   - Fesselnd? Alle drei bis vier Sekunden ein neues Bild, Kamera springt auf das Schlüsselwort, keine zwei Szenen hintereinander mit
     demselben Aufbau, kein Satz ohne neuen Inhalt. Der Fortschrittsbalken oben läuft bis zum Ende durch.
5. Etwas passt nicht → Ursache in der Engine beheben (meist `engine/toon/stage.py` Regie-Regeln, `engine/writer.py` Drehbuch-Vorgaben,
   `extras.py`/`places.py`/`graphics.py` Zeichnung), nicht nur dieses eine Video flicken. Den Bildplan mit
   `stage.direct(...)` und `engine.toon.selftest.frame(...)` lokal nachstellen und das Ergebnis ansehen.
   `FONTS_DIR=/usr/share/fonts/truetype/google-fonts python3 -m engine.toon.selftest` muss mit 0 Fehlern enden (dauert seit dem
   Umbau der Animation rund 15 Minuten – im Hintergrund starten und inzwischen weiterarbeiten). Committen
   (`Prüfung: …`), `git pull --rebase`, pushen.
   Dann die alte Fassung verwerfen (`-f 'inputs[action]=discard' -f 'inputs[video_id]=<id>' -f 'inputs[topic]=<Grund>'`) und mit demselben
   Thema und derselben Kategorie neu bauen: `-f 'inputs[action]=make' -f 'inputs[category]=<slug>' -f 'inputs[upload]=0' -f 'inputs[topic]=<Thema>'`.
   Neue Fassung wieder komplett prüfen. Höchstens 3 Neubauten.
   Dasselbe Drehbuch noch einmal rendern (nach einer Engine-Korrektur, ohne neues Drehbuch der Text-KI): `-f 'inputs[topic]=plan:<Termin>'` nimmt das Drehbuch aus
   `docs/data/plans.json` – aber nur, wenn es lang genug ist (Wörter ÷ `voice_wps` ≥ `min_seconds` − 2); sonst schreibt die Text-KI ein ganz neues
   (3.12.2026, Video 283: 155 Wörter galten als zu kurz, das neue Drehbuch spielte im Park). Vorher im Protokoll des Plans nachrechnen.
   Ein Drehbuch, das erst der Neubau geschrieben hat, lässt sich als Plan eintragen: Szenen aus `docs/data/scripts/<id>.json`, Titel/Beschreibung/Hashtags aus
   `videos.json`, dazu `cast` und `thumbnail` – unter dem Termin in `plans.json` speichern, committen, dann `plan:<Termin>` (3.12.2026, Videos 285 → 286).
   Bei zwei Rollen im Duell („streamer“ gegen „kinochef“) im Thema ausdrücklich vorgeben: beide in `cast`, in `actors` nie `du`.
   Thema für den Neubau: zuerst der Kern in einem kurzen Satz, dann nach einem Gedankenstrich die Vorgaben (welche Punkte, geprüfte Zahlen,
   verbotene Wörter, Titelbild-Text). Nur der Kern vor dem Gedankenstrich bestimmt das „Ding des Themas“ (`stage.topic_head`).
   Geprüfte Jahreszahlen als Ziffern nennen und „Keine anderen Jahreszahlen“ dazuschreiben – dann berichtigt `writer.fix_years` Schreibfehler der
   Text-KI (1981 statt 1987). Genug Stoff vorgeben (acht bis zehn Punkte): Bei zu wenig Stoff füllt die Text-KI mit leeren Sätzen auf die Länge auf.
6. Passt alles → hochladen: `-f 'inputs[action]=upload' -f 'inputs[video_id]=<id>'`, Lauf abwarten, in `videos.json` prüfen, dass
   `status` = `published` ist.
7. Nach 3 Neubauten immer noch grobe Fehler (falscher Inhalt, Unsinn im Bild): NICHT hochladen, letzte Fassung verwerfen und berichten,
   was nicht zu beheben war. Nur noch Kleinigkeiten offen: die beste Fassung hochladen und die Kleinigkeiten im Bericht nennen.
8. Kurzer Bericht am Ende: Titel, Link (`https://www.youtube.com/watch?v=<yt_id>`), was gefunden und behoben wurde, was offen ist.

   Eigenes Drehbuch als Plan (5.12.2026, Videos 301 → 302): Die Regie behält Stempel und Großaufnahmen nur, wenn ihr Wort im Satz fällt
   (Stempel „KEIN ERSATZ“ braucht „Ersatz“ im Satz, Großaufnahme der Tasse braucht „Tasse“, des Buchs „Buch“); Angst-Gesichter brauchen
   `mood` (`tense`/`scary`) oder ein Schreck-Wort. Vor dem Bau lokal mit `stage.direct` nachstellen und ansehen. Neue Aktionen: `sway`
   (schwankt wie betrunken), `sleep` beim Gehirn (Augen zu), `sleep` außerhalb des Betts mit „im Stehen“/„nickt weg“ = im Stehen eingenickt.

   Kamera vor dem Bau prüfen (5.12.2026, Videos 304 → 305): `selftest.frame` zeigt das ganze Bild ohne Kamera – die Halbnahe schnitt im fertigen Video die Figur
   am Bildrand und das Fahrerhaus des Foodtrucks ab. Breite Requisiten deshalb zusätzlich mit `stage.render_scene(szene, cast, 3.0, Path("x.mp4"))` rendern und ein
   Bild herausziehen. Der Selbsttest braucht inzwischen rund 30 Minuten – früh starten. Rubrik „Wer verdient mehr?“ mit Läden (Foodtruck, Imbiss): Die Text-KI
   erfindet Gewinne (303: „über 24.000 Euro Profit“ im Monat) – als Beispielrechnung mit angenommenen Zahlen neu schreiben, Vergleiche als `compare` (Balken), nicht `score`.

   Lokal nachstellen wie die echte Pipeline (6.12.2026, Videos 306 → 307): vor `stage.direct` erst `library.load_all(load("shapes.json", {}))`, `writer.polish`, `ai._shape`,
   `stage.balance_cast(cast, <neue Video-Nummer>, szenen)` und die echten Szenenzeiten – mit gleich langen Szenen und ohne Bibliothek wurde das erste Bild zur Höhle.
   Zeilen der Beschreibung mit Ziffern, die der Sprecher als Wort sagt („42 Minuten“), streicht `writer.polish` – Zahlen dort ausschreiben. Fachwörter mit anderer
   Alltagsbedeutung („evakuieren“ für luftleer pumpen) im Drehbuch ersetzen.

   Sprechende Dinge und leere Baukästen (6.12.2026, Videos 309 → 310): Die Text-KI gab einer Schlafzimmer-Szene einen Baukasten-Hintergrund ohne Bausteine
   (`backdrop: {sky: night, ground: road}`) – die Figur stand auf einer leeren Nachtstraße. Im Bildplan auf `backdrop` bei Zimmer-Szenen achten. Wörtliche Rede
   eines Geräts („Guten Morgen, du hast gestern …“) nennt das Gerät nicht: prüfen, dass es im Bild spricht. Wer anruft, steht nicht im Zimmer; wer schneidet
   oder trinkt, hält Schere oder Tasse in der Hand; ein Schild, das nur den Ort wiederholt („FLUR“), ist überflüssig.

   Höhepunkt und Orts-Wörter (6.12.2026, Videos 311 → 312): Zuerst prüfen, ob das Ding, auf das die Geschichte zuläuft (Licht unter dem Boden, Falltür, Spalt), im Bild
   wirklich zu sehen ist – in 311 war der Flur beim „blendend hellen Licht“ dunkel und leer. Wörter mit zweiter Bedeutung verschieben den Ort („Zeilen löschen“ → Feuerwehr
   auf der Straße, „in deiner Wohnung“ → Wohnzimmer): im Bildplan `place` jeder Szene gegen den Plan vergleichen. Zeile oben rechts (`status`) gilt bis zur nächsten
   Angabe – eine Zahl, die nur zu einer Szene gehört, als Zähler (`overlay` counter) schreiben, nicht als `status`.

   Geschichts-Themen und Titel-Wörter (7.12.2026, Videos 313 → 314): Beliebte „bizarre Fakten“ der Text-KI zur Geschichte sind oft Legenden oder verdreht (Plinius: der Anblick
   VERTREIBT Stürme; Tampons aus Papyrus: kein Beleg) – jeden Punkt einzeln gegenlesen und lieber als eigenes Drehbuch (Plan) neu schreiben. Ein Ding im Titel („die erste Binde“)
   liegt in jeder zweiten Szene im Bild; Vergleichs- und Nebenwörter zeigen ihr Ding („wie ein Schwamm“, „Gewicht“ → Waage, „Keime“/„Saat“ → Keimling). Die Ecken-Zeile (`hud`) des
   Plans mitlesen: „1800 · MITTELALTER“ stand über dem ganzen Video.

   Motivation (7.12.2026, Videos 315 → 316): Die Rubrik zeigt mit Absicht keine Einblendungen und Grafiken (`caption_style: word`) – umso mehr muss die Figur in jeder Szene etwas
   anderes TUN (sitzen, liegen, gehen, etwas halten) und der Ort wechseln; fünf Szenen Herumstehen im selben Zimmer = Neubau mit eigenem Drehbuch. Gefühle brauchen das passende `mood`
   (`sad`, `tense`, `happy`). Ein vorbereiteter Plan unter rund 155 Wörtern wird von der Text-KI neu geschrieben; eigenes Drehbuch mit etwa 200 Wörtern (ergab 67 s).

   Nachts im Schlafzimmer (8.12.2026, Videos 318 → 319): Steht die Figur in einem Video über Aufwachen, Halbschlaf oder Schlafstarre neben dem Bett oder im Flur,
   greift `stage._night_wake` nicht – das Thema oder ein Satz muss „im Dunkeln/nachts/mitten in der Nacht aufwachen“ oder „Halbschlaf“ nennen. Im eigenen Drehbuch
   die Auslöse-Wörter je Satz setzen (Schrank + Gestalt, Schritte + Flur, beobachtet, gehorcht nicht/Schlafstarre, Gestalt neben dem Bett, Licht an) und Sätze
   über fünf Sekunden teilen. Anteile wie „jeder Dreizehnte“ vor dem Bau mit `writer.list_trouble` gegenprüfen (sonst schreibt die Text-KI den Plan neu).

   „Was wäre, wenn“ mit Technik (8.12.2026, Videos 320 → 321, Internet-Ausfall): Die Text-KI dramatisiert – Navis fallen aus (GPS braucht kein Internet),
   Ampeln spielen verrückt, nach zwölf Stunden Stromausfall, „weit über fünfzig Milliarden Euro“ (belegt: bis zu 43 Milliarden Dollar am Tag, Schätzung auf
   Basis des NetBlocks-Rechners). Jeden Punkt gegenlesen und als eigenes Drehbuch neu schreiben. Im Bildplan prüfen: Steht das erste Bild noch an seinem Ort
   (`_cold_open` holte die Straße mit Ampel vor die Weltkarte)? Steht ein Einstiegs-Satz („Stell dir vor …“) am Schluss? Orte `airport` (Flughafen) und
   `substation` (Umspannwerk), Dinge `geldautomat` und `seekabel` gibt es seitdem; auf der Karte erlöschen die Lichter bei „fällt aus“ (`_map_out`).
   Breite Dinge am Bildrand (Automat) im Plan mit `pos` zur Mitte rücken, Himmelsdinge (Satellit) mit `shot: event` zeigen – sonst schneidet die Halbnahe sie ab.

   Autofahrer-Videos (8.12.2026, Videos 322 → 323): Die Figur stand 67 Sekunden NEBEN einem kleinen roten Auto – rote Ampel an der Tankstelle, Einparken auf
   einer Wiese („parkplatz“ wurde zum Park), Tacho auf einem Ständer am Gehweg, Lenkrad in der Hand. Seitdem setzt `stage._driver_story` die Hauptfigur ans
   Lenkrad des Privatwagens (`drivecar`, Varianten `_red`, `_green`, `_stall`, `_park`, `_fog`, `_brake`), sobald Thema oder erster Satz vom Autofahren handeln
   und der Satz ein Fahr-Wort nennt (`DRIVER_IN_RE`: Ampel, einparken, würgt, hupt, Scheiben, fährst, rollst …); bei Tankstellen-Wörtern steht sie neben dem
   geparkten Wagen (`drivecar_parked`, mit „Schlauch … Dach“ `drivecar_hose`). Im eigenen Drehbuch deshalb in JEDEN Fahr-Satz ein Auslöse-Wort schreiben und
   prüfen: Sitzt die Figur im Wagen (`_incar`)? Stimmt die Variante? Das Wort „Auto“ in einer Großaufnahme stellt ein Spielzeugauto daneben, „Fahrlehrer“ löst
   das Berufe-Duell aus. Jede zweite Einstellung im Wagen rückt von selbst näher (`_car_near`). Zählwörter über der angekündigten Zahl („fünfter Versuch“ bei
   vier Momenten) meldet `writer.list_trouble` als Strichliste – umformulieren.

   Tier-Berufe (9.12.2026, Videos 324 → 325, Hundefriseur gegen Katzenpension): Drei Hunde standen allein im Friseursalon für Menschen, die Pension war ein Wohnzimmer
   ohne Betreuerin, das Drehbuch ließ neben den Rollen `hundef`/`katzen` noch `mia`/`lisa` spielen (vier Personen). Seitdem gibt es die Orte `petsalon` und `catpension`,
   Trimmtisch (`groomtable`), Kratzbaum und die Regel `stage._pet_story`. Im eigenen Drehbuch: Vornamen als Schlüssel in `cast` (mindestens vier Buchstaben, sonst greift
   `writer.duel_roles` nicht), der erste Satz über jede nennt Name UND Laden („Jana schneidet in ihrem Hundesalon …“), jeder weitere Satz nennt den Namen. Auslöse-Wörter:
   „ausgebucht“ (volle Pension), „Plätze leer“ (eine Katze), „Futter“ (Napf), „Erlaubnis/Veterinäramt“ (Büro), beide Namen im Satz (beide nebeneinander). Zahlen-Grafiken
   (`compare`) überleben `writer.polish` nur, wenn BEIDE Werte im Satz gesprochen werden („… mehr als Janas sechstausend“). Übliche Preise gegenlesen: Die Text-KI setzte
   40 Euro je Katze und Tag an (üblich 12–30) und erfand eine 70-Stunden-Woche.

   Spiele-Geschichte (9.12.2026, Videos 326 → 327 → 328, GTA und Street Fighter II): Die Text-KI nannte einen Entwickler beim vollen Namen, erfand ein Zitat und füllte den
   Schluss mit Fragen ohne Antwort; im Bild fuhr zu „rammten den Spieler von der Straße“ ein einzelner Streifenwagen durch die Einkaufsstraße. Seitdem gibt es die
   Spielbilder `{"type": "game", "sub": "chase"|"fight", "label": "0"|"1"|"2"}`, den Spielautomaten `arcade`, die Spielhalle `arcadehall` und die Regie
   `stage._gamebug_story`. Im eigenen Drehbuch die Spielbilder ausdrücklich als `graphic` setzen; Sätze mit „Entwickler/Team/Spielhalle/du“ zeigen Menschen, Sätze mit
   „Streifenwagen/rammten“ oder „Schlag/Combo/Gegner“ das Spiel. Jahreszahl-Grafiken bleiben nur, wenn der Satz das Jahr spricht. Der Titel darf nicht „Videospiel/Game“
   UND „versteckt/geheim/Welt“ enthalten, sonst hält `game_story` das Video für „Orte in Spielen“. Personennamen von Entwicklern gehören nicht ins Video.

   Motivation mit Schreibtisch (9.12.2026, Videos 329 → 330, „Fokusproblem“): Das Drehbuch der Text-KI ließ die Figur in neun von neunzehn Szenen herumstehen und füllte mit leeren
   Sätzen – wieder eigenes Drehbuch als Plan (190 Wörter ergaben gut 70 s). Arbeiten am Schreibtisch: `see` „Du sitzt am Schreibtisch und tippst am Laptop/Computer“ + `sit` in
   `office` oder `bedroom` (tagsüber, ohne Handy) stellt den Arbeitstisch `workdesk` vor die Figur. Stift und Wecker über `hold` geben („stift“, „wecker“). Zahlen aus Studien nur
   mit Quelle (hier: rund drei Minuten je Tätigkeit, 23 Minuten bis zur Wiederaufnahme – Gloria Mark); umstrittene Befunde (Handy im Nebenraum) weglassen.
   Länge und Wort-Zeiten (Videos 330 → 331 → 332): Das Sprechtempo schwankt um ein Fünftel – eigenes Drehbuch mit rund 225 Wörtern schreiben, sonst steht der Schluss sekundenlang
   stumm (330). Im fertigen Video mit `fps=2` prüfen, dass kein Bild länger als zwei Sekunden ohne großes Wort steht: Fehlt dem Sprecher die Pause zwischen zwei kurzen Sätzen mit
   gleichem Anfang, verrutschen Wörter und Bildwechsel (331) – solche Sätze zu einem verbinden.

## Musik-Kugel (Kategorie `musik`, kein Drehbuch)
Statt Szenen gegen Sätze: Bildübersicht über das ganze Video, Anfang und Schluss groß ansehen. Prüfen: Kugel trifft jede Scheibe und fliegt
durch keine hindurch; nichts ragt in die Überschrift; kein leeres Bild am Schluss (Video endet kurz nachdem die Kugel weg ist, oben steht die
Frage an die Zuschauer); blasse Banden nur bei stillen Zwischen-Aufprallen; Titel und Beschreibung verraten das Lied nicht; Melodie ist
gemeinfrei (`bounce.SONGS`); keine zwei Scheiben berühren oder überdecken sich. Ton messen (Lautheit, Spitze zwischen den Abtastwerten
mit `ebur128=peak=true` und abgeschnittene Abtastwerte im dekodierten Ton, Melodie-Einsätze auf den Aufprall-Zeiten). Die Länge liegt bei 20–40 s – die
60-Sekunden-Regel gilt hier nicht. Neubau derselben Melodie: `make` mit `category=musik`, `upload=0`, `topic=<Melodie-Schlüssel> <Stil>`
(z. B. `saints pop`).

## Auftrag des Inhabers: alles selbst beheben
Alles, was bei der Prüfung auffällt – auch Kleinigkeiten und Dinge, die nicht in der Prüfliste stehen –, wird ohne Rückfrage sofort in der
Engine behoben (Ursache, nicht nur dieses Video), mit Selbsttest geprüft, committet und gepusht. Das gilt auch, wenn das Video schon
hochgeladen ist oder die drei Neubauten verbraucht sind: Dann wird der Fehler für die nächsten Videos behoben und im Bericht genannt.
Meldet der Inhaber selbst einen Fehler, gilt dasselbe – beheben, ansehen, pushen, berichten.

## Grenzen
- Nichts an Zugangsdaten, `tokens/`, Upload-Code (`engine/uploaders.py`), Workflow-Zeitplan oder App-Einstellungen ändern.
- Keine echten Personen, Marken, Logos oder geschützten Figuren zeichnen. Die E-Mail-Adresse des Inhabers nie ins Repo schreiben.
- Nur das eine Video des Termins hochladen; keine weiteren Videos veröffentlichen, nichts löschen.
- Bleibt ein Video unbearbeitet im Zustand `review`, lädt der Autopilot es nach 3 Stunden selbst hoch – verworfene Fassungen deshalb
  immer mit `discard` kennzeichnen.
