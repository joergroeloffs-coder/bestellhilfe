"""Baut bestellhilfe.html aus vorlage.html und einer Artikelliste (JSON).

Aufruf:  python -I bauen.py "<Artikelliste.json>" [Stand JJJJ-MM-TT]
Die Artikelliste stammt aus dem Shop-Lauf (secondbrain/raw/EDEKA Lück Artikelliste ...json).
"""
import json, re, sys, os

hier = os.path.dirname(os.path.abspath(__file__))
quelle = sys.argv[1]
stand = sys.argv[2] if len(sys.argv) > 2 else re.search(r"\d{4}-\d\d-\d\d", quelle).group(0)
sortiment = sys.argv[3] if len(sys.argv) > 3 else stand  # Tag, an dem das ganze Sortiment gelesen wurde

roh = json.load(open(quelle, encoding="utf-8"))

def sauber(s):
    return re.sub(r"\s+", " ", s).strip()

def bis_iso(s):
    m = re.match(r"(\d\d)\.(\d\d)\.(\d{4})", s or "")
    return f"{m.group(1)}.{m.group(2)}.{m.group(3)}" if m else ""

def zahl(s):
    return float(s.replace(".", "").replace(",", "."))

items = []
for x in roh:
    p = zahl(x["p"])
    g = x["g"].strip()
    gk = 0
    m = re.match(r"([\d.,]+)\s*€\s*/\s*(kg|l)", g)
    if m:
        gk = zahl(m.group(1))
    # Preis pro 100 g (Theke/Gewichtsware): Preis*10 entspricht dem Kilopreis
    # Theke/Gewichtsware: Preis steht pro 100 g (Preis*10 = Kilopreis). Packung mit genau 100 g ist ein Stückpreis.
    wm = re.search(r"(\d+(?:,\d+)?)\s*(kg|g)\b", x["t"])
    w_kg = (zahl(wm.group(1)) / (1000 if wm.group(2) == "g" else 1)) if wm else None
    per100 = bool(m and m.group(2) == "kg" and gk and abs(p * 10 - gk) < 0.2 and p < 4.0
                  and not (w_kg is not None and abs(w_kg - 0.1) < 0.001))
    fl = (1 if per100 else 0) | (2 if x["bio"] else 0) | (4 if x["pf"] else 0)
    it = [sauber(x["t"]), x["c"], p, g, bis_iso(x["bis"]), fl, x["u"]]
    if x.get("b"):
        it.append(x["b"])  # Produktbild (Dateiname auf dem Bildserver des Shops)
    items.append(it)

# Stammartikel NUR aus echten Rechnungen (bisher: 15.07., 02.09., 16.09., 18.11., 23.12.2026; siehe Wiki 'Rechnungsvergleich 2026'): Name, Menge, Suchmuster.
# Beispiel-Warenkörbe der KI zählen nicht (Jörg, 2026-11-25). Weitere Rechnungen hier ergänzen.
# Wo ein Artikel im Shop nicht mehr existiert, steht ein Ersatzartikel (Kartoffeln, Skyr).
# Lieferschein 23.12.: Hat EDEKA ersetzt, steht hier der ursprünglich bestellte Artikel, sofern es ihn im Sortiment gibt.
# Menge = zuletzt bestellt, bei Ware nach Gewicht in kg. Nicht im Sortiment (Stand 25.11.) und deshalb nicht in der Liste:
# Wein/Glühwein/Amaretto, nutella 750 g, Entenbrustfilet, Curry-Shrimpssalat, Soft Eis, Sandwich-Eis, zwei Coppenrath-Kuchen.
STAMM = [
    ("Vollmilch (H-Milch 1 l)", 10, r"^GUT&GÜNSTIG H-Vollmilch 1 l$"),
    ("Eier 10 Stück", 8, r"^GUT&GÜNSTIG Eier aus Bodenhaltung 10"),
    ("Butter 250 g", 8, r"^GUT&GÜNSTIG Deutsche Markenbutter 250"),
    ("Speisequark 500 g", 6, r"^GUT&GÜNSTIG Speisequark Magerstufe 500g"),
    ("Skyr Natur 500 g", 4, r"^EDEKA Herzstücke Skyr Natur Laktosefrei 500"),
    ("Joghurt mild", 1, r"^GUT&GÜNSTIG Fettarmer Joghurt mild 500"),
    ("Käseaufschnitt", 5, r"^GUT&GÜNSTIG Käseaufschnitt 250"),
    ("Hinterkochschinken", 4, r"^GUT&GÜNSTIG Hinterkochschinken 200"),
    ("Salami", 3, r"^GUT&GÜNSTIG Salami 200"),
    ("Geflügel-Fleischwurst", 4, r"^GUT&GÜNSTIG Geflügel-Fleischwurst 500"),
    ("Hackfleisch gemischt (kg)", 2, r"^Gutfleisch Gemischtes Hackfleisch 1 kg"),
    ("Hähnchen-Geschnetzeltes", 4, r"^GUT&GÜNSTIG Hähnchen Geschnetzeltes 400"),
    ("Hähnchen-Minutenschnitzel", 3, r"^GUT&GÜNSTIG Hähnchen Minutenschnitzel 400"),
    ("Pangasiusfilet", 4, r"^GUT&GÜNSTIG Pangasiusfilets 475"),
    ("Kartoffeln festkochend 2,5 kg", 6, r"^GUT&GÜNSTIG Kartoffeln vorwiegend festkochend 2,5kg"),
    ("Zwiebeln 2 kg", 2, r"^GUT&GÜNSTIG Zwiebeln Klasse\s*II 2kg"),
    ("Salatgurken", 2, r"^GUT&GÜNSTIG Salatgurken Klasse\s*I$"),
    ("Eisbergsalat", 2, r"^GUT&GÜNSTIG Eisbergsalat"),
    ("Champignons 400 g", 6, r"^GUT&GÜNSTIG Champignons, weiß Klasse I 400"),
    ("Blattspinat 1 kg", 2, r"^GUT&GÜNSTIG Blattspinat 1000"),
    ("Apfelrotkohl", 4, r"^GUT&GÜNSTIG Apfelrotkohl 400"),
    ("Sauerkraut", 5, r"^GUT&GÜNSTIG Wein-Sauerkraut 520"),
    ("Passierte Tomaten", 4, r"^GUT&GÜNSTIG Tomaten, passiert"),
    ("Bananen (Stück; zuletzt 2,6 kg)", 20, r"^EDEKA Bananen$"),
    ("Spaghetti 500 g", 4, r"^EDEKA Herzstücke Spaghetti 500"),
    ("Reis 1 kg", 1, r"^ORYZA Ideal-Reis 1 kg"),
    ("Weizenmischbrot", 2, r"^GUT&GÜNSTIG Weizenmischbrot 500"),
    ("Buttertoast", 2, r"^GUT&GÜNSTIG Buttertoast 500"),
    ("Rapsöl 1 l", 2, r"^GUT&GÜNSTIG Pflanzenöl aus Raps 1 l"),
    ("Zucker", 1, r"^GUT&GÜNSTIG Feiner Zucker"),
    ("Jodsalz", 1, r"^GUT&GÜNSTIG Jodsalz"),
    ("Kaffee Bohnen 1 kg", 2, r"^Tchibo Caff. Crema Vollmundig ganze Bohnen 1"),
    ("Katenschinken 200 g", 2, r"^Abraham Katenschinken geräuchert 200"),
    ("Französischer Weichkäse", 2, r"^GUT&GÜNSTIG Französischer Weichkäse"),
    ("Frischkäse Pur 300 g", 2, r"^GUT&GÜNSTIG Frischkäse Pur"),
    ("Hirtenkäse", 1, r"^GUT&GÜNSTIG Hirtenkäse"),
    ("Geflügelsalat", 2, r"^EDEKA Herzstücke Feinster Geflügelsalat"),
    ("Fruchtjoghurt 1 kg", 2, r"^Weideglück Fruchtjoghurt mild Pfirsich"),
    ("Shrimps Dillsauce", 1, r"^GUT&GÜNSTIG Shrimps in Dillsauce"),
    ("Shrimps Knoblauchsauce", 2, r"^GUT&GÜNSTIG Shrimps in Knoblauchsauce"),
    ("Schinkenwürfel", 1, r"^GUT&GÜNSTIG Schinkenwürfel"),
    ("Wiener Würstchen", 2, r"^GUT&GÜNSTIG Wiener Würstchen"),
    ("Sonnenblumenkernbrot", 2, r"^GUT&GÜNSTIG Sonnenblumenkernbrot"),
    ("Mehrkornbrot", 2, r"^GUT&GÜNSTIG Mehrkornbrot"),
    ("Tortilla-Wraps", 3, r"^GUT&GÜNSTIG Tortilla-Weizen-Wraps"),
    ("Salatmayonnaise", 2, r"^GUT&GÜNSTIG Salatmayonnaise"),
    ("Röstzwiebeln", 1, r"^GUT&GÜNSTIG Röstzwiebeln"),
    ("Paniermehl", 1, r"^Leimer Paniermehl"),
    # neu vom Lieferschein 23.12.2026
    ("Farmland Schinken (kg)", 0.4, r"^Zimmermann Farmland Schinken"),
    ("Würstchen ca. 100 g", 20, r"^Gutfleisch Würstchen ca\. 100g"),
    ("Kasseler Kotelett (kg)", 2.5, r"^NORDISCH Heimat & Geschmack Kasseler Kotelet"),
    ("Rinderhackfleisch (kg)", 2, r"^Gutfleisch Rinder-Hackfleisch 1 kg"),
    ("Hähnchenbrustfilet 500 g", 4, r"^GUT&GÜNSTIG Hähnchenbrustfilets 500"),
    ("Rindergulasch 500 g", 8, r"^G&G Rindergulasch 500"),
    ("Puten-Geschnetzeltes", 4, r"^GUT&GÜNSTIG Puten Geschnetzeltes 400"),
    ("Schwarzwälder Schinken", 3, r"^GUT&GÜNSTIG Schwarzwälder Schinken 200"),
    ("Leberwurst fein", 3, r"^GUT&GÜNSTIG Leberwurst fein 175"),
    ("Aufschnitt Trio", 3, r"^EDEKA Herzstücke Aufschnitt Trio 150"),
    ("Gouda in Scheiben 400 g", 3, r"^GUT&GÜNSTIG Junger Gouda in Scheiben"),
    ("Tilsiter in Scheiben 400 g", 2, r"^GUT&GÜNSTIG Tilsiter in Scheiben"),
    ("Edamer in Scheiben 400 g", 2, r"^GUT&GÜNSTIG Edamer in Scheiben"),
    ("Schmelzkäse Gouda", 3, r"^GUT&GÜNSTIG Schmelzkäsezubereitung Gouda"),
    ("Camembert", 3, r"^Champignon Rahm Camembert"),
    ("Frischkäse Kräuter 300 g", 2, r"^GUT&GÜNSTIG Frischkäse Kräuter"),
    ("Frischkäse Natur 175 g", 2, r"^GUT&GÜNSTIG Frischkäse Natur"),
    ("Mascarpone 500 g", 2, r"^EDEKA Herzstücke Mascarpone .*500 g"),
    ("Schlagsahne 500 g", 3, r"^EDEKA Herzstücke Frische Schlagsahne 500"),
    ("Fleischsalat Gutfleisch 400 g", 2, r"^Gutfleisch Feinster Fleischsalat 400"),
    ("Fleischsalat G&G 400 g", 1, r"^GUT&GÜNSTIG Delikatess-Fleischsalat 400"),
    ("Seelachssalat", 1, r"^MAYO Seelachssalat"),
    ("Aioli-Shrimpssalat", 1, r"^MAYO Aioli Shrimpssalat"),
    ("Drillinge (Kartoffeln) 1 kg", 1, r"^EDEKA Herzstücke Kartoffeln festkochend, Drillinge"),
    ("Möhren 2 kg", 3, r"^GUT&GÜNSTIG Möhren Klasse\s*I 2kg"),
    ("Lauchzwiebeln", 1, r"^Lauchzwiebeln$"),
    ("Paprika rot (Stück)", 10, r"^Paprika Rot Stück"),
    ("Mini-Pflaumentomaten 250 g", 3, r"^EDEKA Herzstücke Mini Pflaumen Tomaten"),
    ("Tomaten-Mix 400 g", 2, r"^Tomaten-Mix Klasse\s*I 400"),
    ("Bio-Salatmix 100 g", 1, r"^EDEKA Bio Salat Mix Eichblatt"),
    ("Bio-Feldsalat 100 g", 1, r"^EDEKA Bio Bio Feldsalat"),
    ("Äpfel Braeburn 2 kg", 1, r"^GUT&GÜNSTIG Äpfel Braeburn"),
    ("Ciabatta", 6, r"^EDEKA Herzstücke Ciabatta 300"),
    ("Löffelbiskuit 400 g", 2, r"^EDEKA Herzstücke Löffelbiskuit 400"),
    ("Choco Cookies", 1, r"^Coppenrath Feingebäck Choco Cookies 200"),
    ("Buttercookies", 1, r"^Coppenrath Feingebäck Butter Cookies 200"),
    ("Backkakao", 1, r"^GUT&GÜNSTIG Backkakao"),
    ("Bourbon-Vanillezucker 48 g", 1, r"^Dr\.Oetker Bourbon Vanille Zucker 48"),
    ("Basmatireis 1 kg", 1, r"^GUT&GÜNSTIG Basmati-Reis 1000"),
    ("Panko", 3, r"^Leimer Panko"),
    ("Kokosmilch 400 ml", 3, r"^GUT&GÜNSTIG Kokosnussmilch 400"),
    ("Gelbe Currypaste", 2, r"^Ming Chu \(EUCO\) Gelbe Currypaste"),
    ("Kräuter-Rahmsauce (Tüte)", 3, r"^Maggi Kräuter Rahmsauce"),
    ("Soße zu Rouladen (Tüte)", 3, r"^Maggi Delikatess Soße zu Rouladen"),
    ("Sauce Hollandaise", 2, r"^Lukull Sauce Hollandaise 250"),
    ("Rinderfond 400 ml", 6, r"^Le Garcon Rinder-Fond 400"),
    ("Tomatenmark 200 g", 2, r"^Cirio Tomatenmark 200"),
    ("Ketchup", 1, r"^HEINZ Tomato Ketchup 220"),
    ("Delikatess-Mayonnaise", 1, r"^Appel Delikatess Mayonnaise"),
    ("Senf mittelscharf 1 l", 1, r"^Bautz'ner Senf mittelscharf 1 l"),
    ("Paprikapulver edelsüß", 1, r"^Hartkorn Paprika Edelsüss 30"),
    ("Paprikapulver scharf", 1, r"^Hartkorn Paprika scharf 30"),
    ("Kapern", 1, r"^GUT&GÜNSTIG Kapern 90"),
    ("Cornichons 670 g", 3, r"^GUT&GÜNSTIG Cornichons 670"),
    ("Rotkohl 680 g", 4, r"^Kühne Rotkohl 680"),
    ("Apfelmus", 1, r"^GUT&GÜNSTIG Apfelmus"),
    ("Apfelsaft 1 l", 1, r"^GUT&GÜNSTIG Apfelsaft 1 l"),
    ("Knoblauch (TK)", 2, r"^FRoSTA Knoblauch"),
    ("Wok-Mix Asia (TK)", 3, r"^iglo Gemüse-Ideen Wok Mix Asia"),
    ("Grüne Bohnen mit Speck (TK)", 4, r"^iglo Gemüse-Ideen Grüne Bohnen mit Speck"),
    ("Suppengemüse 1 kg (TK)", 2, r"^GUT&GÜNSTIG Suppengemüse 1000"),
    ("Junge Erbsen 1 kg (TK)", 1, r"^GUT&GÜNSTIG Junge Erbsen 1000"),
    ("Kroketten 750 g (TK)", 3, r"^GUT&GÜNSTIG Backofen Kroketten"),
    ("Vanilleeis 1,3 l", 1, r"^LANGNESE Bourbon Vanille Eis"),
]
stamm = []
for name, m, mu in STAMM:
    hit = next((i for i, it in enumerate(items) if re.search(mu, it[0], re.I)), None)
    if hit is None:
        print("NICHT GEFUNDEN:", name)
    else:
        stamm.append({"k": name, "i": hit, "m": m})

sys.path.insert(0, hier)  # bei python -I fehlt der Skriptordner im Suchpfad
import vergleich  # No-Name-Vergleich: Angebot -> vergleichbarer GUT&GÜNSTIG-Artikel
vgl = vergleich.vergleiche(items, stand)

daten = {"stand": stand, "sortiment": sortiment, "basis": "https://lueck-niebuell.edeka.shop",
         "bild": "https://olivia3-images.maexware-kundencloud.de/out/pictures/generated/product/1/240_240_75/", "items": items, "stamm": stamm, "vgl": vgl}
vorlage = open(os.path.join(hier, "vorlage.html"), encoding="utf-8").read()
js = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
ziel = os.path.join(hier, "bestellhilfe.html")
open(ziel, "w", encoding="utf-8").write(vorlage.replace("__DATEN__", js))
print(len(items), "Artikel,", len(stamm), "Stammartikel,", sum(1 for i in items if i[5] & 1), "nach Gewicht,",
      sum(1 for i in items if i[4]), "Angebote,", len(vgl), "mit G&G-Vergleich ->", ziel, round(os.path.getsize(ziel) / 1e6, 2), "MB")
