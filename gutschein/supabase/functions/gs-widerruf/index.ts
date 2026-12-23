// Widerrufsfunktion (§ 356a BGB): Erklärung speichern, Eingang per E-Mail bestätigen, Restaurant informieren.
// Body: { name, email, reference }. Sperrt oder erstattet nichts automatisch, das macht das Restaurant
// (Stripe-Erstattung, danach Gutschein auf /mitarbeiter sperren).
// Secrets: BREVO_API_KEY, optional GS_MAIL_FROM (sonst MAIL_FROM), GS_OWNER_COPY.
import { createClient } from "npm:@supabase/supabase-js@2";

const db = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, {
  auth: { persistSession: false },
});
const RID = "51153047-a5aa-49b8-91d2-41fc0c115a34"; // Five Rivers
const ORIGINS = ["https://five-rivers.de", "https://www.five-rivers.de"];
const NAME = "Five Rivers Restaurant";
const CONTACT = "info@five-rivers.de";
const FROM = Deno.env.get("GS_MAIL_FROM") ?? Deno.env.get("MAIL_FROM") ?? "reservierung@five-rivers.de";
const COPY = Deno.env.get("GS_OWNER_COPY") ?? CONTACT;
const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
const clean = (s: unknown, n: number) => String(s ?? "").replace(/[\u0000-\u001f]/g, " ").trim().slice(0, n);
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));

async function mail(to: string, subject: string, htmlContent: string, replyTo: string) {
  const r = await fetch("https://api.brevo.com/v3/smtp/email", {
    method: "POST",
    headers: { "api-key": Deno.env.get("BREVO_API_KEY") ?? "", "content-type": "application/json" },
    body: JSON.stringify({ sender: { name: NAME, email: FROM }, to: [{ email: to }], replyTo: { email: replyTo }, subject, htmlContent }),
  });
  if (!r.ok) throw new Error(`brevo ${r.status}`);
}

// Bestellung über Gutscheincode oder Bestellnummer (erste 8 Zeichen der ID), nur bei passender E-Mail
async function findOrder(reference: string, email: string): Promise<string | null> {
  const code = reference.toUpperCase().match(/FRV-[A-Z0-9]{4}-[A-Z0-9]{4}/)?.[0];
  if (code) {
    const { data } = await db.from("gs_vouchers").select("order_id, buyer_email").eq("code", code).maybeSingle();
    return data && data.buyer_email === email ? data.order_id : null;
  }
  const no = reference.toLowerCase().match(/\b[0-9a-f]{8}\b/)?.[0];
  if (!no) return null;
  const { data } = await db.from("gs_orders").select("id").eq("buyer_email", email).eq("status", "paid").limit(200);
  return data?.find((o) => o.id.startsWith(no))?.id ?? null;
}

Deno.serve(async (req) => {
  const o = req.headers.get("origin") ?? "";
  const h = {
    "Access-Control-Allow-Origin": ORIGINS.includes(o) ? o : ORIGINS[0],
    "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Vary": "Origin",
  };
  const json = (body: unknown, status = 200) =>
    new Response(JSON.stringify(body), { status, headers: { ...h, "Content-Type": "application/json" } });
  if (req.method === "OPTIONS") return new Response(null, { headers: h });
  if (req.method !== "POST") return json({ error: "method" }, 405);
  let b: Record<string, unknown>;
  try { b = await req.json(); } catch { return json({ error: "body" }, 400); }
  const name = clean(b.name, 80), email = clean(b.email, 120).toLowerCase(), reference = clean(b.reference, 80);
  if (!name) return json({ error: "name" }, 400);
  if (!EMAIL.test(email)) return json({ error: "email" }, 400);
  if (!reference) return json({ error: "reference" }, 400);

  // Schutz vor Missbrauch als Mailversender: höchstens 5 Erklärungen pro E-Mail und Tag
  const since = new Date(Date.now() - 864e5).toISOString();
  const { count } = await db.from("gs_withdrawals").select("id", { count: "exact", head: true }).eq("email", email).gte("created_at", since);
  if ((count ?? 0) >= 5) return json({ error: "limit" }, 429);

  const order_id = await findOrder(reference, email);
  const { data: w, error } = await db.from("gs_withdrawals")
    .insert({ restaurant_id: RID, name, email, reference, order_id }).select("id, created_at").single();
  if (error) return json({ error: "server" }, 500);

  const at = new Date(w.created_at).toLocaleString("de-DE", { timeZone: "Europe/Berlin", dateStyle: "long", timeStyle: "medium" }) + " Uhr";
  const what = `<p>Inhalt der Erklärung:<br>„Hiermit widerrufe ich den Vertrag über den Kauf des folgenden Gutscheins.“</p>
<p>Gutscheincode oder Bestellnummer: <b>${esc(reference)}</b><br>Name: ${esc(name)}<br>E-Mail: ${esc(email)}<br>Eingegangen am: <b>${at}</b></p>`;
  let mailed = false;
  try {
    await mail(email, `Eingangsbestätigung deines Widerrufs – ${NAME}`,
      `<p>Hallo ${esc(name)},</p><p>wir haben deinen Widerruf erhalten.</p>${what}
<p>Wir prüfen die Angaben und melden uns bei dir. Diese E-Mail bestätigt den Eingang.</p>
<p>${NAME}<br>Ngo Thi Hoa und Ngo Thi Thao GbR<br>Albrechtstraße 11, 10117 Berlin<br>030 42141971 · ${CONTACT}</p>`, CONTACT);
    mailed = true;
    await db.from("gs_withdrawals").update({ confirmed_mail_at: new Date().toISOString() }).eq("id", w.id);
  } catch { /* Erklärung ist gespeichert; die Seite zeigt den Eingang trotzdem an */ }
  if (COPY !== "off") {
    await mail(COPY, `[Gutschein-Widerruf] ${reference} · ${name}`,
      `${what}<p>${order_id ? `Bestellung gefunden: <b>${order_id.slice(0, 8).toUpperCase()}</b>` : "<b>Keine passende Bestellung gefunden, bitte prüfen.</b>"}</p>
<p>Zu tun: Restguthaben prüfen, Zahlung in Stripe erstatten (spätestens 14 Tage nach Eingang), Gutschein auf <a href="https://five-rivers.de/gutschein/mitarbeiter/">der Mitarbeiterseite</a> sperren.${mailed ? "" : " Die Eingangsbestätigung an den Gast ging nicht raus, bitte von Hand senden."}</p>`, email).catch(() => {});
  }
  return json({ ok: true, at, mailed });
});
