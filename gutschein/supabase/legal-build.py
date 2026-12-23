# Erzeugt /agb, /widerruf, /datenschutz für five-rivers.de/gutschein (Impressum: /impressum.html der Website)
import os, re, html
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ADDR = "Albrechtstraße 11, 10117 Berlin"
STAND = "22.12.2026"
FIRM = "Ngo Thi Hoa und Ngo Thi Thao GbR"
ADR_HTML = html.escape(ADDR).replace(", ", "<br>")
MAIL = "info@five-rivers.de"
TEL = "030 42141971"

logo = re.search(r'<svg width="0" height="0"[^\n]*?</svg>', open(f"{R}/index.html").read()).group(0)

def page(slug, title, body):
    nav = " · ".join(['<a href="../../impressum.html">Impressum</a>'] + [f'<a href="../{s}/"{" aria-current=page" if s==slug else ""}>{t}</a>' for s,t in
        [("agb","AGB"),("widerruf","Widerrufsbelehrung"),("datenschutz","Datenschutz")]] + ['<a href="../widerruf/#widerrufen">Vertrag widerrufen</a>'])
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#172017">
<link rel="icon" type="image/png" href="../../img/logo-five-rivers.png">
<title>{title} · Five Rivers Gutschein</title>
<link rel="stylesheet" href="../../fonts/fonts.css">
<style>
:root{{color-scheme:dark;--bg:#101710;--herb:#172017;--ink:#EEF2EA;--muted:#A3B09F;--red:#F19420;--line:#2C3A2C}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 Figtree,system-ui,sans-serif}}
header{{background:var(--herb);border-bottom:1px solid var(--line);padding:14px max(5vw,16px)}}
header a{{display:inline-flex;align-items:center;gap:12px;color:var(--red);text-decoration:none}}
header svg{{width:80px;height:52px}}header small{{font:600 15px Figtree,sans-serif;color:var(--muted)}}
main{{max-width:760px;margin:0 auto;padding:40px 16px 56px}}
h1{{font:400 clamp(30px,5vw,42px)/1.1 "Bagel Fat One",Figtree,sans-serif;margin:0 0 6px}}
h2{{font-size:19px;margin:32px 0 8px}}
p,li{{color:#D5DDD0}}a{{color:#FFB04D}}
.stand{{color:var(--muted);font-size:14px;margin:0 0 24px}}
.box{{background:var(--herb);border:1px solid var(--line);border-radius:14px;padding:16px 20px;margin:16px 0}}
label{{display:block;font-weight:600;margin:14px 0 6px}}
input{{width:100%;font:16px Figtree,sans-serif;padding:12px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--ink)}}
input:focus,button:focus-visible{{outline:2px solid var(--red);outline-offset:2px}}
.go{{min-height:50px;margin-top:18px;border:0;border-radius:12px;background:var(--red);color:#1A1205;font:800 16px Figtree,sans-serif;padding:0 22px;cursor:pointer}}
.back{{margin-left:10px;min-height:50px;border:1px solid var(--line);border-radius:12px;background:none;color:var(--ink);font:600 15px Figtree,sans-serif;padding:0 16px;cursor:pointer}}
[hidden]{{display:none!important}}.err{{color:#FFB04D;margin:12px 0 0}}
footer{{border-top:1px solid var(--line);padding:20px 16px;text-align:center;font-size:14px;color:var(--muted)}}
footer a{{color:var(--muted)}}footer a[aria-current]{{color:var(--ink);text-decoration:none}}
</style>
</head>
<body>
{logo}
<header><a href="../"><svg role="img" aria-label="Five Rivers"><use href="#frLogo"/></svg><small>Berlin‑Mitte · Gutscheine</small></a></header>
<main>
<h1>{title}</h1>
<p class="stand">Stand: {STAND}</p>
{body}
</main>
<footer>{nav}<br><a href="../">Zum Gutschein‑Shop</a></footer>
</body>
</html>
'''

ANBIETER = f'''<p><b>{FIRM}</b><br>{ADR_HTML}</p>
<p>Five Rivers Restaurant, vertreten durch Ngo Thi Hoa und Ngo Thi Thao<br>
Umsatzsteuer-ID: DE344344195</p>
<p>Telefon: <a href="tel:+493042141971">{TEL}</a><br>E‑Mail: <a href="mailto:{MAIL}">{MAIL}</a></p>'''

agb = f'''<p>Diese Bedingungen gelten für den Kauf von Gutscheinen über five-rivers.de/gutschein.</p>
<h2>1. Anbieter</h2>
<p>Vertragspartner ist die {FIRM}, {html.escape(ADDR)} (weitere Angaben im <a href="../../impressum.html">Impressum</a>), Betreiberin des Five Rivers Restaurants.</p>
<h2>2. Vertragsschluss</h2>
<p>Die Darstellung der Gutscheine im Shop ist kein bindendes Angebot. Sie wählen Betrag und Gestaltung, geben Ihre Daten ein und werden zur Bezahlseite unseres Zahlungsdienstleisters Stripe weitergeleitet. Mit Klick auf „Bezahlen“ geben Sie ein verbindliches Angebot ab. Der Vertrag kommt zustande, wenn die Zahlung bestätigt ist und wir Ihnen den Gutschein per E‑Mail senden. Vertragssprache ist Deutsch. Wir speichern die Bestelldaten; die Vertragsdaten erhalten Sie mit der Bestätigungs‑E‑Mail.</p>
<h2>3. Preise und Zahlung</h2>
<p>Der Kaufpreis entspricht dem Gutscheinwert (10 bis 500 €). Es fallen keine Versandkosten an. Bezahlt wird über Stripe, zum Beispiel per Karte, Apple Pay, Google Pay oder Klarna; es gelten zusätzlich die Bedingungen des jeweiligen Zahlungsanbieters. Mit dem Gutschein erhalten Sie einen Kaufbeleg. Er weist keine Umsatzsteuer aus, weil sie erst bei der Einlösung entsteht (Mehrzweck‑Gutschein).</p>
<h2>4. Lieferung</h2>
<p>Der Gutschein wird nach Zahlungseingang als PDF an die angegebene E‑Mail‑Adresse gesendet, auf Wunsch zusätzlich direkt an die beschenkte Person. Bitte prüfen Sie die E‑Mail‑Adressen sorgfältig. Kommt keine E‑Mail an, melden Sie sich bitte unter {MAIL}.</p>
<h2>5. Einlösung</h2>
<ul>
<li>Der Gutschein kann im Five Rivers Restaurant, Albrechtstraße 11, 10117 Berlin, für Speisen und Getränke eingelöst werden. Er gilt nicht in anderen Restaurants und nicht für Lieferdienste von Drittanbietern.</li>
<li>Bitte zeigen Sie den QR‑Code oder den Gutscheincode vor dem Bezahlen vor, ausgedruckt oder auf dem Handy.</li>
<li>Teileinlösung ist möglich. Das Restguthaben bleibt auf dem Gutschein und kann bis zum Ablauf genutzt werden.</li>
<li>Eine Barauszahlung des Gutscheinwerts oder eines Restguthabens ist ausgeschlossen, soweit gesetzlich zulässig.</li>
</ul>
<h2>6. Gültigkeit</h2>
<p>Der Gutschein ist drei Jahre ab Kaufdatum gültig. Das Ablaufdatum steht auf dem Gutschein.</p>
<h2>7. Verlust und Missbrauch</h2>
<p>Wer den Code vorzeigt, kann den Gutschein einlösen. Bitte behandeln Sie den Code wie Bargeld. Bei Verlust können wir den Gutschein mit Nachweis der Bestellung sperren und ein noch vorhandenes Guthaben auf einen neuen Code übertragen, sofern er noch nicht eingelöst wurde.</p>
<h2>8. Widerrufsrecht</h2>
<p>Verbraucherinnen und Verbrauchern steht ein gesetzliches Widerrufsrecht zu. Einzelheiten finden Sie in der <a href="../widerruf/">Widerrufsbelehrung</a>.</p>
<h2>9. Haftung</h2>
<p>Wir haften unbeschränkt bei Vorsatz und grober Fahrlässigkeit sowie bei Verletzung von Leben, Körper oder Gesundheit. Bei leichter Fahrlässigkeit haften wir nur bei Verletzung wesentlicher Vertragspflichten, begrenzt auf den vorhersehbaren, vertragstypischen Schaden.</p>
<h2>10. Schlussbestimmungen</h2>
<p>Es gilt das Recht der Bundesrepublik Deutschland. Gegenüber Verbraucherinnen und Verbrauchern gilt diese Rechtswahl nur, soweit dadurch nicht der Schutz zwingender Vorschriften des Staates ihres gewöhnlichen Aufenthalts entzogen wird. Wir nehmen nicht an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teil.</p>'''

WFORM = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "widerruf-form.html")).read()
widerruf = WFORM + f'''<h2>Widerrufsrecht</h2>
<p>Sie haben das Recht, binnen vierzehn Tagen ohne Angabe von Gründen diesen Vertrag zu widerrufen. Die Widerrufsfrist beträgt vierzehn Tage ab dem Tag des Vertragsabschlusses.</p>
<p>Um Ihr Widerrufsrecht auszuüben, müssen Sie uns ({FIRM}, {html.escape(ADDR)}, Telefon {TEL}, E‑Mail {MAIL}) mittels einer eindeutigen Erklärung (z. B. ein mit der Post versandter Brief oder eine E‑Mail) über Ihren Entschluss, diesen Vertrag zu widerrufen, informieren. Sie können dafür das beigefügte Muster‑Widerrufsformular verwenden, das jedoch nicht vorgeschrieben ist.</p>
<p>Sie können Ihr Widerrufsrecht auch online unter <a href="#widerrufen">five-rivers.de/gutschein/widerruf</a> über die Schaltfläche „Vertrag widerrufen“ ausüben. Wenn Sie diese Online‑Funktion nutzen, übermitteln wir Ihnen unverzüglich auf einem dauerhaften Datenträger (z. B. per E‑Mail) eine Eingangsbestätigung mit Informationen zum Inhalt der Widerrufserklärung sowie dem Datum und der Uhrzeit ihres Eingangs.</p>
<p>Zur Wahrung der Widerrufsfrist reicht es aus, dass Sie die Mitteilung über die Ausübung des Widerrufsrechts vor Ablauf der Widerrufsfrist absenden.</p>
<h2>Folgen des Widerrufs</h2>
<p>Wenn Sie diesen Vertrag widerrufen, haben wir Ihnen alle Zahlungen, die wir von Ihnen erhalten haben, unverzüglich und spätestens binnen vierzehn Tagen ab dem Tag zurückzuzahlen, an dem die Mitteilung über Ihren Widerruf dieses Vertrags bei uns eingegangen ist. Für diese Rückzahlung verwenden wir dasselbe Zahlungsmittel, das Sie bei der ursprünglichen Transaktion eingesetzt haben, es sei denn, mit Ihnen wurde ausdrücklich etwas anderes vereinbart; in keinem Fall werden Ihnen wegen dieser Rückzahlung Entgelte berechnet.</p>
<p>Mit dem Widerruf wird der Gutschein gesperrt. Wurde der Gutschein vor dem Widerruf bereits ganz oder teilweise eingelöst, erstatten wir nur das noch nicht eingelöste Guthaben.</p>
<h2>Muster‑Widerrufsformular</h2>
<div class="box"><p>(Wenn Sie den Vertrag widerrufen wollen, dann füllen Sie bitte dieses Formular aus und senden Sie es zurück.)</p>
<p>An {FIRM}, {html.escape(ADDR)}, E‑Mail: {MAIL}</p>
<p>Hiermit widerrufe(n) ich/wir (*) den von mir/uns (*) abgeschlossenen Vertrag über den Kauf der folgenden Waren (*) / die Erbringung der folgenden Dienstleistung (*)</p>
<p>Bestellt am (*) / erhalten am (*)<br>Name des/der Verbraucher(s)<br>Anschrift des/der Verbraucher(s)<br>Unterschrift des/der Verbraucher(s) (nur bei Mitteilung auf Papier)<br>Datum</p>
<p>(*) Unzutreffendes streichen.</p></div>
'''

datenschutz = f'''<h2>1. Verantwortlicher</h2>
{ANBIETER}
<h2>2. Aufruf der Website</h2>
<p>Die Seiten werden über GitHub Pages (GitHub Inc., USA) ausgeliefert. Dabei verarbeitet GitHub technisch notwendige Daten wie IP‑Adresse, Zeitpunkt und aufgerufene Seite, um die Seite sicher bereitzustellen (Art. 6 Abs. 1 lit. f DSGVO). GitHub ist unter dem EU‑US Data Privacy Framework zertifiziert. Schriften werden zusammen mit der Website geladen, es besteht keine Verbindung zu Google Fonts. Wir setzen keine Cookies zu Werbe- oder Analysezwecken und kein Tracking ein.</p>
<h2>3. Gutscheinkauf</h2>
<p>Für den Kauf verarbeiten wir Ihren Namen, Ihre E‑Mail‑Adresse, den Betrag, Ihren persönlichen Gruß, ein optional hochgeladenes Foto sowie, wenn Sie es angeben, Firma und Rechnungsadresse für den Kaufbeleg und Name und E‑Mail der beschenkten Person. Zweck ist die Erstellung, Zustellung und Einlösung des Gutscheins (Art. 6 Abs. 1 lit. b DSGVO). Wenn Sie den Vertrag online widerrufen, speichern wir Name, E‑Mail, Gutscheincode oder Bestellnummer und den Zeitpunkt (Art. 6 Abs. 1 lit. c DSGVO). Bei der Einlösung speichern wir Datum, Betrag und den Namen der Mitarbeiterin oder des Mitarbeiters.</p>
<p>Die Daten liegen bei Supabase (Supabase Inc.) auf Servern in Frankfurt am Main (EU). Mit Supabase besteht ein Auftragsverarbeitungsvertrag.</p>
<h2>4. Zahlung über Stripe</h2>
<p>Die Zahlung wickelt Stripe Payments Europe, Ltd., 1 Grand Canal Street Lower, Dublin 2, Irland, ab. Die Zahlungsdaten geben Sie direkt auf der Bezahlseite von Stripe ein; wir erhalten keine Kartendaten, nur die Bestätigung der Zahlung. Stripe kann Daten auch in den USA verarbeiten und ist unter dem EU‑US Data Privacy Framework zertifiziert. Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO. Mehr unter <a href="https://stripe.com/de/privacy" rel="noopener">stripe.com/de/privacy</a>.</p>
<h2>5. E‑Mail‑Versand über Brevo</h2>
<p>Den Gutschein versenden wir über Brevo (Sendinblue SAS, 106 boulevard Haussmann, 75008 Paris, Frankreich) im Rahmen eines Auftragsverarbeitungsvertrags. Wir senden nur E‑Mails zur Bestellung, keine Werbung. Allgemeine Hinweise zur Website stehen in der <a href="../../datenschutz.html">Datenschutzerklärung von five-rivers.de</a>.</p>
<h2>6. Speicherdauer</h2>
<p>Bestell- und Zahlungsdaten bewahren wir wegen handels- und steuerrechtlicher Pflichten bis zu zehn Jahre auf (§ 147 AO, § 257 HGB). Das hochgeladene Foto und der Gruß werden nur für den Gutschein genutzt und spätestens sechs Monate nach Ablauf des Gutscheins gelöscht.</p>
<h2>7. Ihre Rechte</h2>
<p>Sie haben das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung, Datenübertragbarkeit und Widerspruch (Art. 15 bis 21 DSGVO). Schreiben Sie uns dazu an {MAIL}. Sie können sich außerdem bei einer Datenschutz‑Aufsichtsbehörde beschweren, etwa bei der Berliner Beauftragten für Datenschutz und Informationsfreiheit, Alt‑Moabit 59–61, 10555 Berlin.</p>
<h2>8. Foto‑Upload</h2>
<p>Bitte laden Sie nur Fotos hoch, an denen Sie die Rechte haben und mit deren Nutzung abgebildete Personen einverstanden sind. Das Foto erscheint nur auf dem Gutschein und ist nicht öffentlich abrufbar.</p>'''

for slug, title, body in [("agb","AGB",agb),("widerruf","Widerrufsbelehrung",widerruf),("datenschutz","Datenschutz",datenschutz)]:
    os.makedirs(f"{R}/{slug}", exist_ok=True)
    open(f"{R}/{slug}/index.html","w").write(page(slug,title,body))
print("ok")
