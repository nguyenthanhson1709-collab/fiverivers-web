# Gutschein-Shop Five Rivers

- Shop: https://five-rivers.de/gutschein/ (`live: false` in `config.js` schaltet zurück auf Vorschau)
- Mitarbeiter: https://five-rivers.de/gutschein/mitarbeiter/ (PIN aus der Tisch-App; Chef mit App-Login sieht die Übersicht und kann Gutscheine sperren)
- Vorlage: Repo `vietbowlmitte-gutschein`. Daten liegen getrennt im Supabase-Projekt von Five Rivers (`pmidqikpxbrkechtjjgr`).

## Ablauf
1. `gs-checkout` legt die Bestellung an und öffnet Stripe Checkout.
2. `gs-stripe-webhook` erzeugt nach der Zahlung Codes (FRV-XXXX-XXXX) und PDF und sendet sie über Brevo.
   Der Käufer bekommt dazu einen Kaufbeleg (`beleg.ts`), bewusst ohne MwSt.: Mehrzweck-Gutschein, die Steuer entsteht beim Einlösen.
3. `/danke/` fragt `gs-order-status` ab.
4. Mitarbeiter scannen und lösen ein (`gs_lookup`, `gs_redeem`).
5. `gs-widerruf` nimmt Widerrufe an (§ 356a BGB) und bestätigt den Eingang per E-Mail.

## Verkauf starten
1. `001_gs.sql` und `002_gs_beleg.sql` im Supabase-Projekt ausführen.
2. (Am 23.12.2026 erledigt, ebenso Schritt 1. Die Functions laden ihren Code von einem festen Commit dieses Repos.) Alle Functions in `functions/` mit **verify_jwt = false** deployen (der öffentliche Schlüssel `sb_publishable_…` ist kein JWT).
3. Secrets setzen: `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` (Stripe-Konto von Five Rivers). `BREVO_API_KEY` und `MAIL_FROM` nutzt schon die Tisch-App. Optional: `GS_MAIL_FROM`, `GS_OWNER_COPY`.
4. In Stripe einen Webhook auf `https://pmidqikpxbrkechtjjgr.supabase.co/functions/v1/gs-stripe-webhook` anlegen, Events: `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed`, `checkout.session.expired`.
5. Mit Stripe-Testschlüsseln über https://five-rivers.de/gutschein/?testkauf einmal kaufen und einlösen (Testkäufe werden als `source = test` gespeichert).
6. `live: true` in `config.js`, die Zeile `noindex` in `index.html` entfernen, in der Startseite „Gutschein anfragen“ auf `gutschein/` verlinken und die Seite in `sitemap.xml` eintragen.

Offen: automatische Löschung der Kundenfotos sechs Monate nach Ablauf (in der Datenschutzerklärung zugesagt, frühestens 2030 fällig).

Rechtstexte: `legal-build.py` erzeugt `/agb`, `/widerruf`, `/datenschutz`.
