"""No-Name-Vergleich: Zu jedem Angebot den vergleichbaren GUT&GÜNSTIG-Artikel suchen.

Zwei Wege, in dieser Reihenfolge:
 1. Feste Liste (FEST): Produktart -> bestimmter GUT&GÜNSTIG-Artikel. Von Hand gepflegt, gilt als sicher.
 2. Automatisch: gleiche Abteilung, gleiche Einheit (€/kg oder €/l) und alle Produktwörter des
    GUT&GÜNSTIG-Artikels kommen auch im Angebot vor. Gilt als „ähnlich“.
Verglichen wird immer der Grundpreis (€/kg bzw. €/l), nie der Packungspreis.

Ergebnis: {Index des Angebots: [Index des G&G-Artikels, 1 = feste Liste / 0 = automatisch, 1 = G&G-Preis unsicher]}
Weitere feste Paare unten in FEST ergänzen: (Abteilung enthält, Muster fürs Angebot, Muster für G&G-Artikel).
"""
import re

GG = re.compile(r"^GUT\s*&\s*GÜNSTIG\b|^G&G\b", re.I)

# (Teil der Abteilung, Muster im Angebotsnamen (klein geschrieben), Anfang des G&G-Artikelnamens)
FEST = [
    # Nudeln, Reis, Mehl, Zucker
    ("Nudeln", r"\bspaghetti\b", r"Spaghetti 500"),
    ("Nudeln", r"\bfusilli\b", r"Fusilli 500"),
    ("Nudeln", r"\bpenne\b", r"Penne Rigate 500"),
    ("Nudeln", r"\bmac+h?eroni\b|\bmaccaroni\b", r"Maccheroni 500"),
    ("Nudeln", r"\bbandnudeln\b|\btagliatelle\b", r"Bandnudeln 500"),
    ("Nudeln", r"\beierspätzle\b|\bspätzle\b", r"Eierspätzle 500"),
    ("Reis", r"\bbasmati", r"Basmati-Reis 1000"),
    ("Reis", r"\bjasmin", r"Jasmin-Reis 1000"),
    ("Reis", r"\bparboiled\b", r"Parboiled-Reis 1000"),
    ("Reis", r"\bmilchreis\b", r"Milchreis 500"),
    ("Mehl", r"\bweizenmehl\b.*\b405\b", r"Weizenmehl Type 405"),
    ("Mehl", r"\bspeisestärke\b", r"Speisestärke 400"),
    ("Mehl", r"\bpaniermehl\b", r"Paniermehl 1000"),
    ("Zucker", r"^(?!.*bio).*\b(feiner )?zucker 1000|\bzucker 1 ?kg", r"Feiner Zucker"),
    ("Sossenbinder", r"\bsaucenbinder dunkel|\bsoßenbinder\b(?!.*hell)", r"Saucenbinder dunkel"),
    ("Sossenbinder", r"\bsaucenbinder hell|\bsoßenbinder hell", r"Saucenbinder hell"),
    # Milch, Butter, Sahne, Quark, Joghurt
    ("Milch", r"^(?!.*(bio|laktosefrei)).*\bh-vollmilch\b|^(?!.*(bio|laktosefrei)).*\bhaltbare vollmilch\b", r"H-Vollmilch 1"),
    ("Milch", r"^(?!.*(bio|laktosefrei|h-)).*\bfrische vollmilch\b", r"Frische Vollmilch 1"),
    ("Butter", r"\bbutter\b(?!.*(streich|mischstreich|schmalz))", r"Deutsche Markenbutter 250"),
    ("Butter", r"\bbutterschmalz\b", r"Butterschmalz"),
    ("Sahne", r"\bschlagsahne\b(?!.*laktosefrei)", r"Haltbare Schlagsahne 200"),
    ("Sahne", r"\bcr[eè]me fra[iî]che\b(?!.*leicht)", r"Crème Fraîche 200"),
    ("Sahne", r"\bschmand\b", r"Haltbarer Schmand"),
    ("Sahne", r"\bsaure sahne\b", r"Saure Sahne"),
    ("Sahne", r"\bkochsahne\b|\bcuisine\b|\bzum kochen\b", r"Kochsahne 12"),
    ("Quark", r"\bspeisequark\b.*\bmager", r"Speisequark Magerstufe 500"),
    ("Quark", r"\bkräuterquark\b", r"Kräuterquark 40"),
    ("Quark", r"\bzaziki\b|\btzatziki\b", r"Zaziki 500"),
    ("Naturjoghurt", r"\bjoghurt\b.*\bmild\b|\bnaturjoghurt\b", r"Joghurt mild 500"),
    ("Naturjoghurt", r"\bgriechische[rn]? art\b|\bgriechischer joghurt\b", r"Joghurt nach griechischer Art 1"),
    # Käse
    ("Kaese", r"\bgouda\b.*\bgerieben\b|\bgerieben\b.*\bgouda\b", r"Gouda gerieben 48"),
    ("Kaese", r"\bemmentaler\b.*\bgerieben\b|\bgerieben\b.*\bemmentaler\b", r"Emmentaler gerieben"),
    ("Kaese", r"\bmozzarella\b.*\bgerieben\b", r"Mozzarella gerieben 40"),
    ("Kaese", r"\b(pizzakäse|pizza-käse)\b", r"Pizzakäse gerieben"),
    ("Kaese", r"\bgratin|überbacken", r"Gratinkäse mild"),
    ("Kaese", r"^(?!.*(gerieben|mini|sticks|laktosefrei|stange|burrata|büffel)).*\bmozzarella\b", r"Mozzarella 45% Fett i. Tr. 125"),
    ("Kaese", r"\bfeta\b", r"Feta"),
    ("Kaese", r"\bhirtenkäse\b|\bschafskäse\b|\bsalakis\b", r"Hirtenkäse 45"),
    ("Kaese", r"\bcamembert\b(?!.*back)", r"Camembert 45"),
    ("Kaese", r"\bbrie\b", r"Französischer Brie"),
    ("Kaese", r"\bfrischkäse\b.*\bkräuter\b", r"Frischkäse Kräuter"),
    ("Kaese", r"\bfrischkäse\b.*\b(natur|pur|doppelrahm|klassisch|original)\b", r"Frischkäse Pur"),
    ("Kaese", r"\bkörnige[rn]? frischkäse\b|\bhüttenkäse\b", r"Körniger Frischkäse 20"),
    ("Kaese", r"\bbutterkäse\b", r"Butterkäse in Scheiben"),
    ("Kaese", r"\bgouda\b.*\bscheiben\b|\bscheiben\b.*\bgouda\b", r"Junger Gouda in Scheiben"),
    ("Kaese", r"\bgouda\b.*\b(stück|am stück)\b", r"Junger Gouda Holland am Stück"),
    ("Kaese", r"\bemmentaler\b.*\bscheiben\b", r"Emmentaler in Scheiben"),
    ("Kaese", r"\bmaasdamer\b|\bleerdammer\b.*\b(original|scheiben)\b", r"Maasdamer in Scheiben"),
    ("Kaese", r"\btilsiter\b", r"Tilsiter in Scheiben"),
    ("Kaese", r"\bcheddar\b.*\bscheiben\b", r"Sandwichscheiben Cheddar"),
    ("Kaese", r"\bharzer\b", r"Harzer Käse 200"),
    # Wurst, Fleisch, Fisch
    ("Salami-Schinken", r"\bkochschinken\b|\bhinterschinken\b", r"Hinterkochschinken 200"),
    ("Salami-Schinken", r"\bschinkenwürfel\b", r"Schinkenwürfel 250"),
    ("Salami-Schinken", r"\bbacon\b|\bfrühstücksspeck\b", r"Baconstreifen 250"),
    ("Salami-Schinken", r"\bputenbrust\b", r"Putenbrust classic"),
    ("Salami-Schinken", r"\bgeflügel-?salami\b|\bputen-?salami\b", r"Geflügel-Salami"),
    ("Salami-Schinken", r"\blachsschinken\b", r"Lachsschinken"),
    ("Salami-Schinken", r"\bkatenschinken\b|\bschwarzwälder schinken\b", r"Schwarzwälder Schinken"),
    ("Wurst", r"^(?!.*geflügel).*\bwiener\b", r"Wiener Würstchen 400"),
    ("Wurst", r"\bgeflügel[- ]?wiener\b", r"Geflügel Wiener 400"),
    ("Wurst", r"\bgeflügel-?fleischwurst\b", r"Geflügel-Fleischwurst"),
    ("Wurst", r"^(?!.*geflügel).*\bfleischwurst\b", r"Schinken-Fleischwurst"),
    ("Wurst", r"\bleberwurst\b", r"Leberwurst fein 175"),
    ("Wurst", r"\bteewurst\b", r"Teewurst fein"),
    ("Wurst", r"\bbockwurst\b|\bbockwürstchen\b", r"Schinken-Bockwurst 400"),
    ("Wurst", r"\bthüringer\b", r"Thüringer Rostbratwurst"),
    ("Wurst", r"\bnürnberger\b", r"Nürnberger Rostbratwürste"),
    ("Wurst", r"\bleberkäse\b", r"Bayerischer Leberkäse"),
    ("Wurst", r"^(?!.*geflügel).*\bmortadella\b", r"Mortadella 200"),
    ("Wurst", r"^(?!.*geflügel).*\bjagdwurst\b", r"Jagdwurst 200"),
    ("Wurst", r"\bcabanossi\b", r"Cabanossi 300"),
    ("Fleisch", r"\brinderhack|\brinder-hack", r"Rinderhackfleisch 500"),
    ("Fleisch", r"\bputenhack|\bputen hack", r"Puten Hackfleisch"),
    ("Fleisch", r"\bhähnchen.?geschnetzeltes\b", r"Hähnchen Geschnetzeltes"),
    ("Fleisch", r"\bhähnchen.?minutenschnitzel\b|\bhähnchen.?schnitzel\b", r"Hähnchen Minutenschnitzel"),
    ("Fleisch", r"\bhähnchenbrustfilet\b|\bhähnchenbrust\b", r"Hähnchenbrustfilet Teilstück"),
    ("Fleisch", r"\bputenschnitzel\b", r"Putenschnitzel 500"),
    ("Fleisch", r"\bputen.?geschnetzeltes\b", r"Puten Geschnetzeltes"),
    ("Fleisch", r"\bhähnchenschenkel\b", r"Hähnchenschenkel 1100"),
    ("Fisch", r"\bräucherlachs\b", r"Räucherlachs 200"),
    ("Fisch", r"\bmatjes", r"Edle Matjesfilets"),
    ("Fisch", r"\bbismarck", r"Bismarck Hering"),
    ("Fisch", r"\brollmops\b", r"Rollmops"),
    ("Fisch", r"\bbrathering", r"Bratheringsfilets 500"),
    ("Fisch-TK", r"\bfischstäbchen\b", r"30 Fischstäbchen"),
    ("Fisch-TK", r"\bseelachs.*\bnatur\b|\bseelachsfilet\b(?!.*(paniert|schlemmer))", r"Alaska-Seelachsfilets natur"),
    ("Fisch-TK", r"\bschlemmerfilet\b", r"Schlemmerfilet à la Bordelaise"),
    ("Fisch-TK", r"\blachsfilet", r"Norwegische Lachsfilets"),
    ("Fisch-TK", r"\bgarnelen\b|\bshrimps\b", r"White Tiger Garnelen natur"),
    ("Fisch-TK", r"\bpangasius", r"Pangasiusfilets"),
    ("Gefluegel-TK", r"\bchicken nuggets\b|\bhähnchen.?nuggets\b", r"Chicken Nuggets 500"),
    ("Gefluegel-TK", r"\bchicken wings\b|\bhähnchen.?flügel\b", r"Chicken Wings Classic"),
    ("Gefluegel-TK", r"\bhähnchenbrustfilet", r"Hähnchenbrustfilets 500"),
    ("Fleisch-Wild-TK", r"\bcevapcici\b", r"Cevapcici"),
    ("Fleisch-Wild-TK", r"\bcordon.?bleu\b", r"Schweine-Cordon-Bleu"),
    ("Fleisch-Wild-TK", r"\bschnitzel\b", r"Schweine-Schnitzel Wiener Art"),
    # Tiefkühl-Beilagen und Gemüse
    ("Kartoffelprodukte-TK", r"\bpommes\b|\bfrites\b(?!.*(wellen|curly))", r"Backofen Frites Feinschnitt 1000"),
    ("Kartoffelprodukte-TK", r"\bkroketten\b", r"Backofen Kroketten"),
    ("Kartoffelprodukte-TK", r"\bwedges\b|\bkartoffelspalten\b", r"Potato-Wedges"),
    ("Kartoffelprodukte-TK", r"\brösti\b", r"Backofen Rösti-Ecken"),
    ("Gemuese-TK", r"\bblattspinat\b", r"Blattspinat 1000"),
    ("Gemuese-TK", r"^(?!.*rahm).*\bbrokkoli\b|^(?!.*rahm).*\bbroccoli\b", r"Broccoli 1000"),
    ("Gemuese-TK", r"^(?!.*rahm).*\bblumenkohl\b", r"Blumenkohl 1000"),
    ("Gemuese-TK", r"^(?!.*rahm).*\b(junge )?erbsen\b(?!.*möhr|.*karott)", r"Junge Erbsen 1000"),
    ("Gemuese-TK", r"\bprinzessbohnen\b|\bgrüne bohnen\b", r"Prinzessbohnen 1000"),
    ("Gemuese-TK", r"^(?!.*rahm).*\brosenkohl\b", r"Rosenkohl 1000"),
    ("Gemuese-TK", r"\bsuppengemüse\b", r"Suppengemüse 1000"),
    ("Gemuese-TK", r"\bkaisergemüse\b(?!.*rahm)", r"Kaisergemüse 1000"),
    # Konserven, Soßen, Öle
    ("Pastasaucen", r"\bpassiert|\bpassata\b", r"Tomaten, passiert"),
    ("Pastasaucen", r"\bgehackt|\bstückig|\bin stücken\b|\bpolpa\b", r"Tomaten, gehackt 400"),
    ("Pastasaucen", r"\bgeschält", r"Tomaten ganz, geschält 400"),
    ("Pastasaucen", r"\btomatenmark\b", r"Tomatenmark"),
    ("Pastasaucen", r"\bpesto\b.*\bgenovese\b|\bpesto verde\b", r"Pesto alla Genovese"),
    ("Pastasaucen", r"\bpesto\b.*\brosso\b", r"Pesto Rosso"),
    ("Pastasaucen", r"\b(nudel|pasta)sauce\b.*\bbasilikum\b|\bsugo\b.*\bbasilikum\b|\btomate[n]?.?basilikum\b", r"Nudelsauce Basilikum"),
    ("Pastasaucen", r"\bbolognese\b", r"Nudelsauce Bolognese"),
    ("Gemuesekonserven", r"\bkidney", r"Kidneybohnen 400"),
    ("Gemuesekonserven", r"\bkichererbsen\b", r"Kichererbsen 400"),
    ("Gemuesekonserven", r"\bmais\b", r"Sonnenmais 330"),
    ("Gemuesekonserven", r"\bchampignons\b", r"Champignons in Scheiben"),
    ("Gemuesekonserven", r"\berbsen\b.*\b(möhr|karott)", r"Junge Erbsen mit Möhrchen sehr fein"),
    ("Gemuesekonserven", r"\bbrechbohnen\b", r"Junge Brechbohnen"),
    ("Sauerkonserven", r"\brotkohl\b|\brotkraut\b", r"Delikatess-Rotkohl"),
    ("Sauerkonserven", r"\bsauerkraut\b", r"Wein-Sauerkraut"),
    ("Sauerkonserven", r"\bgewürzgurken\b", r"Delikatess-Gewürzgurken"),
    ("Sauerkonserven", r"\bcornichons\b(?!.*(chili|honig|kräuter))", r"Cornichons 670"),
    ("Sauerkonserven", r"\brote bete\b", r"Rote Bete Scheiben"),
    ("Obstkonserven", r"\bapfelmus\b", r"Apfelmus"),
    ("Obstkonserven", r"\bpfirsich", r"Pfirsiche halbe Frucht"),
    ("Obstkonserven", r"\bmandarin", r"Mandarin-Orangen"),
    ("Obstkonserven", r"\bananas", r"Ananasstücke"),
    ("Fischkonserven", r"\bthunfisch\b.*\bsonnenblumenöl\b", r"Thunfischfilets in Sonnenblumenöl 195"),
    ("Fischkonserven", r"\bthunfisch\b.*\b(eigenen saft|naturale|wasser)\b", r"Thunfischfilets in eigenem Saft"),
    ("Oele", r"\brapsöl\b|\bpflanzenöl\b", r"Pflanzenöl aus Raps 1"),
    ("Oele", r"\bsonnenblumenöl\b", r"Sonnenblumenöl 1"),
    ("Oele", r"\bolivenöl\b", r"Natives Olivenöl extra"),
    ("Oele", r"\bfrittier", r"Frittier- und Bratöl"),
    ("Essig", r"\bbranntweinessig\b|\btafelessig\b", r"Tafelessig"),
    ("Mayonnaise", r"\bmayonnaise\b|\bmayo\b", r"Salatmayonnaise"),
    ("Mayonnaise", r"\bremoulade\b", r"Delikatess-Remoulade"),
    ("Ketchup", r"^(?!.*curry).*\bketchup\b", r"Tomatenketchup"),
    ("Senf", r"\bsenf\b.*\bmittelscharf\b", r"Delikatess-Senf mittelscharf 250"),
    ("Wuerzsossen", r"\bkokosmilch\b|\bkokosnussmilch\b", r"Kokosnussmilch 400"),
    ("Wuerzsossen", r"\bhollandaise\b", r"Hollandaise 340"),
    ("Wuerzsossen", r"\bsojasauce\b|\bsojasoße\b", r"Sojasauce dunkel"),
    ("Bruehen", r"\bgemüsebrühe\b", r"Klare Gemüsenbrühe"),
    ("Bruehen", r"\bfleischbrühe\b|\brinderbrühe\b", r"Klare Fleischbrühe"),
    ("Gewuerze", r"\bröstzwiebeln\b", r"Röstzwiebeln"),
    ("Gewuerze", r"\bjodsalz\b", r"Jodsalz"),
    # Frühstück, Brot, Getränke
    ("Konfitueren", r"\berdbeer\b.*\b(konfitüre|fruchtaufstrich)\b", r"Erdbeer Konfitüre extra"),
    ("Honig", r"\bhonig\b.*\bcremig\b|\bcremiger\b.*\bhonig\b", r"Blütenhonig cremig"),
    ("Honig", r"\bhonig\b.*\bflüssig\b|\bflüssiger\b.*\bhonig\b", r"Blütenhonig flüssig"),
    ("Getreideflocken", r"\bhaferflocken\b", r"Haferflocken kernig"),
    ("Getreideflocken", r"\bcornflakes\b", r"Cornflakes"),
    ("Brot-Gebaeck", r"\bbuttertoast\b", r"Buttertoast 500"),
    ("Brot-Gebaeck", r"\bvollkorntoast\b", r"Vollkorntoast 500"),
    ("Brot-Gebaeck", r"\bwraps\b|\btortilla", r"Tortilla-Weizen-Wraps"),
    ("Brot-Gebaeck", r"\bknäckebrot\b", r"Knäckebrot Vollkorn"),
    ("Kaffee-ganze-Bohnen", r"\bcrema\b|\bganze bohne", r"Crema Gustoso, ganze Bohne 1000"),
    ("Kaffee-ganze-Bohnen", r"\bespresso\b", r"Espresso Cremoso, ganze Bohne"),
    ("Kaffee-gemahlen", r".", r"Kaffee Classic 500"),
    ("Saefte", r"^(?!.*(direktsaft|nektar|fruchtfleisch)).*\borangensaft\b", r"Orangensaft 1 l"),
    ("Saefte", r"^(?!.*(direktsaft|nektar|schorle)).*\bapfelsaft\b", r"Apfelsaft 1 l"),
    ("Saefte", r"\bmultivitamin", r"Multivitaminsaft 1 l"),
    ("Saefte", r"\bapfelschorle\b", r"Apfelschorle 1,5"),
    ("Wasser", r"\bmineralwasser\b|\bwasser\b.*\b(classic|spritzig|sprudel)\b", r"Mineralwasser classic 6x1,5"),
    ("Wasser", r"\bmedium\b", r"Mineralwasser medium"),
    ("Wasser", r"\bstill\b|\bnaturell\b", r"Mineralwasser still"),
]

STOP = {"gut", "günstig", "edeka", "herzstücke", "klasse", "fett", "mit", "und", "für", "der", "die", "das", "aus",
        "von", "art", "original", "stück", "abs", "absolut", "tr", "i", "in", "zum", "zur", "nach", "ca", "pack",
        "er", "x", "g", "kg", "ml", "l", "bio", "frisch", "frische", "frischer", "feine", "feiner", "fein", "delikatess",
        "extra", "classic", "klassisch", "natur", "mild", "zart", "zarte", "leicht", "würzig", "regional", "deutsche"}


def grundpreis(g):
    """'1,18 €/kg' -> (1.18, 'kg'); sonst None."""
    m = re.match(r"([\d.,]+)\s*€\s*/\s*(kg|l)\b", g or "")
    return (float(m.group(1).replace(".", "").replace(",", ".")), m.group(2)) if m else None


def woerter(t):
    t = GG.sub("", t).lower()
    return {w for w in re.findall(r"[a-zäöüß]{3,}", t) if w not in STOP}


def vergleiche(items, stand=""):
    """items: Liste wie in bauen.py ([Name, Abteilung, Preis, Grundpreis, bis TT.MM.JJJJ, Flags, Adresse, ...]).
    stand: Tag des Laufs (JJJJ-MM-TT). Bei G&G-Artikeln mit abgelaufenem Angebot ist der Preis noch der alte
    Angebotspreis (der Normalpreis ist nicht bekannt); solche Vergleiche bekommen eine 1 an dritter Stelle,
    die App zeigt dann „G&G-Preis prüfen“."""
    def gueltig(bis):
        if not bis or not stand:
            return True
        t, m, j = bis.split(".")
        return f"{j}-{m}-{t}" >= stand
    gg = [(j, it) for j, it in enumerate(items) if GG.search(it[0]) and grundpreis(it[3])]
    fest = []
    for kat, muster, gg_muster in FEST:
        ziel = next((j for j, it in gg if re.match(r"(?:GUT\s*&\s*GÜNSTIG|G&G)\s*" + gg_muster, it[0], re.I)), None)
        if ziel is None:
            print("Vergleich: G&G-Artikel nicht gefunden:", gg_muster)
            continue
        fest.append((kat, re.compile(muster, re.I), ziel))
    gg_w = {j: woerter(it[0]) for j, it in gg}

    erg = {}
    for i, it in enumerate(items):
        if not it[4] or GG.search(it[0]):
            continue  # nur Angebote, und keine G&G-Angebote selbst
        gp = grundpreis(it[3])
        if not gp:
            continue
        name = it[0].lower()
        treffer = None
        for kat, muster, ziel in fest:
            if kat in it[1] and muster.search(name) and grundpreis(items[ziel][3])[1] == gp[1]:
                treffer = [ziel, 1]
                break
        if not treffer:
            w = woerter(it[0])
            best = None
            for j, g in gg:
                if g[1] != it[1] or grundpreis(g[3])[1] != gp[1]:
                    continue
                b = gg_w[j]
                # alle Produktwörter des G&G-Artikels müssen im Angebot stehen, und mindestens ein langes Wort
                if not b or not b <= w or max(len(x) for x in b) < 5:
                    continue
                s = len(b)
                if not best or s > best[0]:
                    best = (s, j)
            if best:
                treffer = [best[1], 0]
        if treffer:
            erg[i] = treffer + [0 if gueltig(items[treffer[0]][4]) else 1]
    return erg
