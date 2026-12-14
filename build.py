#!/usr/bin/env python3
"""Static site generator for the Neuro Apps website.

Reads the stylesheet from the first prototype (``index.html``), writes a
shared ``assets/style.css`` and renders every page into ``OUT_DIR``.
"""
import pathlib
import re
import shutil

BRAND = "Neuro Apps"
OWNER = "Dr. Diyar Altinses"
EMAIL = "kontakt@example.com"  # TODO: replace with the real address
ADDRESS = "Musterstraße 1, 12345 Musterstadt"  # TODO: replace
PROTOTYPE = pathlib.Path("/mnt/user-data/outputs/index.html")
HERE = pathlib.Path(__file__).parent
OUT_DIR = pathlib.Path("/mnt/user-data/outputs/neuro-apps")

NAV = [
    ("index.html", "Home"), ("leistungen.html", "Leistungen"),
    ("projekte.html", "Projekte"), ("ueber-mich.html", "Über mich"),
    ("standort.html", "Standort"), ("kontakt.html", "Kontakt"),
]
EXTRA_CSS = """
nav a.on{color:var(--a)}
.card.rv.in{transition:transform .15s,border-color .3s,opacity .8s}
.sub{padding-top:120px}
.list{padding-left:1.1rem;color:var(--mut)}
.list li{margin:.35em 0}
#map{height:380px;border-radius:18px;border:1px solid var(--bd);overflow:hidden;
display:grid;place-items:center;background:var(--card);text-align:center;padding:20px}
a.card{display:block;color:inherit;text-decoration:none}
.avatar{width:150px;height:150px;border-radius:50%;object-fit:cover;
border:3px solid var(--a);float:left;margin:0 24px 10px 0}
"""

PROJECTS = [
    ("AI4Drone", "log", "KI-gestützte Netz-, Tour- und Routenplanung für ein Drohnen-Liefernetz in NRW – mit gemischt-ganzzahliger Optimierung, Verkehr, Wetter und Prioritäten.", "Optimierung · Trajektorien · Scheduling"),
    ("Predictive Urban Energy", "en", "Wärmebedarfsprognose für Stadthaushalte, automatische Kraftwerksplanung und Echtzeit-Plausibilitätsprüfung mit Alarm an Operatoren.", "Forecasting · Anomalien · Steuerung"),
    ("Drone4Parcel5G", "log", "Sichere, autonome Drohnenschwärme über 5G für pharmazeutische und industrielle Lieferungen.", "5G · Schwarmsteuerung · Priorisierung"),
    ("PSAR", "ar", "Adaptives AR-Assistenzsystem auf HoloLens 2: 90 % weniger Aufwand bei der Content-Erstellung, Latenz unter 10 ms.", "Imitation Learning · Vision · AR"),
    ("SIDDA", "log", "Klimaneutrale, intermodale Drohnen-Logistik als „Drohnen-Airline“ inklusive U-Space-Prototyp.", "Sim2Real · Logistik · Simulation"),
    ("SeGuForm", "ind", "100 % Gutteile in der Blechumformung durch Digital Twin, automatische Vermessung und Selbstoptimierung.", "Digital Twin · Anomalien · FEM"),
    ("LiCO-AI", "ind", "Deep-Learning-Optimierung von Prozessparametern im Aluminium-Druckguss inklusive Verschleißmodellierung.", "Deep Learning · KPI · Degradation"),
]
FILTERS = [("all", "Alle"), ("log", "Logistik &amp; Drohnen"), ("ind", "Industrie &amp; Qualität"), ("en", "Energie"), ("ar", "AR &amp; Vision")]


def project_card(item):
    """Render one project card.

    Parameters
    ----------
    item : tuple of str
        ``(name, category, description, tags)``.

    Returns
    -------
    str
        HTML snippet for the card.
    """
    name, cat, text, tags = item
    return (f'<div class="card" data-c="{cat}"><h3>{name}</h3><p>{text}</p>'
            f'<div class="tags">{tags}</div></div>')


def layout(title, body, active, desc=""):
    """Wrap page content in the shared layout.

    Parameters
    ----------
    title : str
        Page title (the brand name is appended).
    body : str
        HTML placed inside ``<main>``.
    active : str
        File name of the current page, used to highlight the nav link.
    desc : str, optional
        Meta description.

    Returns
    -------
    str
        Complete HTML document.
    """
    links = "".join(
        f'<a href="{href}"{" class=on" if href == active else ""}>{label}</a>'
        for href, label in NAV)
    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{title} – {BRAND}</title>
<meta name="description" content="{desc}">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<canvas id="bg" aria-hidden="true"></canvas><div id="prog"></div>
<nav><b><a href="index.html" style="color:inherit">◆ {BRAND}</a></b><div>{links}<button id="th" aria-label="Design wechseln">◐</button></div></nav>
<main>{body}</main>
<footer>© 2026 {BRAND} · {OWNER} · <a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a><br>
<a href="https://github.com/Diyarino" target="_blank" rel="noopener">GitHub</a><a href="https://www.linkedin.com/in/diyar-altinses-aa91a5376/" target="_blank" rel="noopener">LinkedIn</a><a href="https://scholar.google.com/citations?user=paBTWJ4AAAAJ" target="_blank" rel="noopener">Google Scholar</a></footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def head(tag, title, lead=""):
    """Return a sub-page header block."""
    return f'<section class="sub"><div class="tag">{tag}</div><h1 style="font-size:clamp(2rem,5vw,3.4rem)">{title}</h1><p class="lead">{lead}</p></section>'


def pages():
    """Build all page bodies.

    Returns
    -------
    dict of str to tuple
        Mapping ``file name -> (title, body, description)``.
    """
    cards = "".join(project_card(p) for p in PROJECTS)
    pills = "".join(f'<button class="pill{" on" if k == "all" else ""}" data-f="{k}">{v}</button>' for k, v in FILTERS)
    cta = '<section style="text-align:center"><h2>Bereit für Ihr KI-Projekt?</h2><a class="btn p" href="kontakt.html">Kostenloses Erstgespräch</a></section>'
    out = {}
    out["index.html"] = ("KI-Beratung, Training &amp; Software", f"""
<section class="hero"><div class="tag">KI-Beratung · Training · Custom-Software</div>
<h1>Wir machen aus Ihren Daten<br><span class="grad" id="tw"></span><span class="cur">&nbsp;</span></h1>
<p class="lead">{BRAND} verbindet zehn Jahre KI-Forschung und Anwendung mit maßgeschneiderter Software – damit KI in Ihrem Unternehmen wirklich ankommt.</p>
<div><a class="btn p" href="kontakt.html">Kostenloses Erstgespräch</a><a class="btn" href="projekte.html">Referenzen ansehen</a></div></section>
<section><div class="grid">
<div class="card"><div class="num" data-n="10" data-s="+">0</div>Jahre Erfahrung in KI</div>
<div class="card"><div class="num" data-n="7" data-s="">0</div>Forschungs- &amp; Industrieprojekte</div>
<div class="card"><div class="num" data-n="90" data-s="%">0</div>weniger Aufwand bei AR-Inhalten</div>
<div class="card"><div class="num" data-n="100" data-s="%">0</div>Qualitätsziel in der Fertigung</div></div></section>
<section><div class="tag">Leistungen</div><h2>Drei Wege zu Ihrer KI-Lösung</h2><div class="grid">
<a class="card" href="leistungen.html#beratung"><div class="ic">🧭</div><h3>KI-Beratung</h3><p>Potenziale erkennen, priorisieren, Roadmap erhalten.</p></a>
<a class="card" href="leistungen.html#training"><div class="ic">🎓</div><h3>Training &amp; Kurse</h3><p>Praxisnahe Workshops für Teams und Führungskräfte.</p></a>
<a class="card" href="leistungen.html#entwicklung"><div class="ic">⚙️</div><h3>Custom-Entwicklung</h3><p>KI- und Automatisierungssoftware nach Maß.</p></a></div></section>
<section><div class="tag">Referenzen</div><h2>Ausgewählte Projekte</h2><div class="grid">{"".join(project_card(p) for p in PROJECTS[:3])}</div>
<p><a class="btn" href="projekte.html">Alle Projekte →</a></p></section>{cta}""", "KI-Beratung, Training und Custom-Software vom promovierten KI-Experten.")
    out["leistungen.html"] = ("Leistungen", head("Leistungen", "Beratung, Training, Entwicklung", "Von der ersten Idee bis zur produktiven Lösung – aus einer Hand.") + """
<section id="beratung"><div class="grid"><div class="card"><div class="ic">🧭</div><h3>KI-Beratung</h3>
<ul class="list"><li>Prozess- und Datenanalyse</li><li>Potenzialcheck mit Aufwand-Nutzen-Bewertung</li><li>Roadmap und Make-or-Buy-Empfehlung</li><li>Machbarkeitsstudien</li></ul></div>
<div class="card" id="training"><div class="ic">🎓</div><h3>Training &amp; Kurse</h3>
<ul class="list"><li>KI-Grundlagen für Führungskräfte</li><li>Hands-on-Workshops für Fachteams</li><li>Datenkompetenz und sicherer Umgang mit KI-Tools</li><li>Individuelle Inhouse-Formate</li></ul></div>
<div class="card" id="entwicklung"><div class="ic">⚙️</div><h3>Custom-Entwicklung</h3>
<ul class="list"><li>Web-Apps und Desktop-Anwendungen</li><li>Automatisierung und Prozessoptimierung</li><li>Prognose-, Anomalie- und Bilderkennungsmodelle</li><li>Integration in bestehende Systeme</li></ul></div></div></section>
<section><h2>So arbeiten wir</h2><div class="steps">
<div class="step"><div><b>Erstgespräch</b><br><span class="lead">Ziel, Daten und Rahmen klären – kostenlos.</span></div></div>
<div class="step"><div><b>Analyse &amp; Potenzialcheck</b><br><span class="lead">Machbarkeit, Nutzen und Aufwand bewerten.</span></div></div>
<div class="step"><div><b>Prototyp</b><br><span class="lead">Schnell sichtbare Ergebnisse vor der großen Investition.</span></div></div>
<div class="step"><div><b>Umsetzung &amp; Übergabe</b><br><span class="lead">Robuste Lösung, Dokumentation, Schulung.</span></div></div></div></section>""" + cta, "Leistungen: KI-Beratung, Training und Custom-Entwicklung.")
    out["projekte.html"] = ("Projekte", head("Referenzen", "Projekte aus Forschung und Industrie", "Ein Auszug realisierter Projekte rund um Logistik, Fertigung, Energie und AR.") + f'<section style="padding-top:0"><div class="pills" id="flt">{pills}</div><div class="grid" id="pj">{cards}</div><p><a class="btn" href="https://diyarino.github.io/publications.html" target="_blank" rel="noopener">Wissenschaftliche Publikationen →</a></p></section>' + cta, "Referenzprojekte in KI, Drohnenlogistik, Fertigung und Energie.")
    out["ueber-mich.html"] = ("Über mich", head("Über mich", "Forschung trifft Praxis") + f"""
<section style="padding-top:0"><img class="avatar" src="https://diyarino.github.io/profile.png" alt="Porträt {OWNER}">
<p class="lead">Ich bin {OWNER}, promovierter KI-Experte mit zehn Jahren Erfahrung – von der Grundlagenforschung bis zur Anwendung in Industrie und Logistik. Mit {BRAND} bringe ich genau diese Verbindung zu Ihnen: wissenschaftlich fundiert, aber konsequent auf Nutzen ausgerichtet.</p></section>
<section><div class="grid">
<div class="card"><div class="ic">🔬</div><h3>Forschung</h3><p>Veröffentlichungen und Forschungsprojekte in KI, Optimierung und Datenanalyse.</p></div>
<div class="card"><div class="ic">🏭</div><h3>Anwendung</h3><p>Lösungen in Fertigung, Logistik und Energie – vom Prototyp in den Betrieb.</p></div>
<div class="card"><div class="ic">🤝</div><h3>Transfer</h3><p>Verständliche Beratung und Schulung, die Teams befähigt.</p></div></div>
<p><a class="btn" href="https://scholar.google.com/citations?user=paBTWJ4AAAAJ" target="_blank" rel="noopener">Google Scholar</a><a class="btn" href="https://orcid.org/0009-0005-7928-5874" target="_blank" rel="noopener">ORCID</a><a class="btn" href="https://diyarino.github.io/cv.html" target="_blank" rel="noopener">Lebenslauf</a></p></section>""" + cta, "Über Dr. Diyar Altinses: promovierter KI-Experte.")
    out["standort.html"] = ("Standort", head("Standort", "So finden Sie uns") + f"""
<section style="padding-top:0"><div class="grid"><div class="card"><h3>Adresse</h3><p>{BRAND}<br>{OWNER}<br>{ADDRESS}</p>
<p><a class="btn" target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&amp;destination={ADDRESS.replace(' ', '+')}">Route planen</a></p></div>
<div class="card"><h3>Erreichbarkeit</h3><p>Termine nach Vereinbarung, vor Ort oder per Videocall – bundesweit.</p><p>{EMAIL}</p></div></div>
<div id="map" style="margin-top:20px"><div><p>Aus Datenschutzgründen wird die Karte erst nach Ihrem Klick von Google geladen.</p>
<button class="btn p" id="mapbtn" data-q="{ADDRESS}">Karte laden</button></div></div></section>""", "Standort und Anfahrt.")
    out["kontakt.html"] = ("Kontakt", head("Kontakt", "Erzählen Sie mir von Ihrem Projekt", "Ich melde mich zeitnah mit einer ersten Einschätzung.") + f"""
<section style="padding-top:0"><form id="cf" data-mail="{EMAIL}">
<input name="name" placeholder="Name" required autocomplete="name"><input name="mail" type="email" placeholder="E-Mail" required autocomplete="email">
<select name="topic"><option>KI-Beratung</option><option>Training / Kurs</option><option>Custom-Entwicklung</option><option>Sonstiges</option></select>
<textarea name="msg" rows="5" placeholder="Worum geht es?" required></textarea>
<label class="chk"><input type="checkbox" required> Ich habe die <a href="datenschutz.html" style="color:var(--a)">Datenschutzerklärung</a> gelesen.</label>
<button class="btn p" type="submit">Nachricht senden</button><small id="fs" style="color:var(--mut)"></small></form></section>""", "Kontaktformular.")
    out["impressum.html"] = ("Impressum", f"""<section class="sub" style="max-width:760px"><h1>Impressum</h1>
<p><b>Angaben gemäß § 5 DDG</b><br>{OWNER} ({BRAND})<br>[Straße und Hausnummer]<br>[PLZ Ort]</p>
<p><b>Kontakt</b><br>E-Mail: {EMAIL}<br>Telefon: [optional]</p><p><b>Umsatzsteuer-ID</b><br>[falls vorhanden, § 27a UStG]</p>
<p><b>Verantwortlich für den Inhalt (§ 18 Abs. 2 MStV)</b><br>{OWNER}, Anschrift wie oben</p>
<p class="lead">Platzhalter ausfüllen und rechtlich prüfen lassen.</p></section>""", "")
    out["datenschutz.html"] = ("Datenschutz", f"""<section class="sub" style="max-width:760px"><h1>Datenschutzerklärung</h1>
<p><b>1. Verantwortlicher</b><br>{OWNER}, [Anschrift], {EMAIL}.</p>
<p><b>2. Hosting</b><br>Die Seite wird über GitHub Pages (GitHub Inc., USA) ausgeliefert; dabei werden technisch notwendige Verbindungsdaten wie die IP-Adresse verarbeitet (Art. 6 Abs. 1 lit. f DSGVO).</p>
<p><b>3. Kontaktaufnahme</b><br>Das Kontaktformular öffnet Ihr E-Mail-Programm; Ihre Angaben dienen nur der Bearbeitung Ihrer Anfrage (Art. 6 Abs. 1 lit. b/f DSGVO).</p>
<p><b>4. Google Maps</b><br>Auf der Seite „Standort“ binden wir Google Maps (Google LLC, USA) ein. Die Karte wird erst nach Ihrem Klick geladen; dabei wird u. a. Ihre IP-Adresse an Google übertragen (Art. 6 Abs. 1 lit. a DSGVO).</p>
<p><b>5. Externe Links und Bilder</b><br>Das Profilbild wird von diyarino.github.io geladen (GitHub Pages).</p>
<p><b>6. Ihre Rechte</b><br>Auskunft, Berichtigung, Löschung, Einschränkung, Widerspruch, Datenübertragbarkeit und Beschwerde bei einer Aufsichtsbehörde.</p>
<p><b>7. Cookies &amp; Tracking</b><br>Es werden keine Tracking-Dienste eingesetzt; lediglich Ihre Design-Auswahl (hell/dunkel) wird lokal im Browser gespeichert.</p>
<p class="lead">Muster-Text: vor Veröffentlichung rechtlich prüfen.</p></section>""", "")
    return out


def main():
    """Write the stylesheet, copy the script and render all pages."""
    css = re.search(r"<style>(.*?)</style>", PROTOTYPE.read_text(encoding="utf-8"), re.S).group(1)
    (OUT_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "assets" / "style.css").write_text(css + EXTRA_CSS, encoding="utf-8")
    shutil.copy(HERE / "assets" / "app.js", OUT_DIR / "assets" / "app.js")
    for name, (title, body, desc) in pages().items():
        (OUT_DIR / name).write_text(layout(title, body, name, desc), encoding="utf-8")
    print(f"Built {len(pages())} pages into {OUT_DIR}")


if __name__ == "__main__":
    main()
