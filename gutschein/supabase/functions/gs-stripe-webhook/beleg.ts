// Kaufbeleg (A4) für den Käufer. Mehrzweck-Gutschein: beim Verkauf fällt keine Umsatzsteuer an, darum hier nie einen Steuersatz oder Steuerbetrag drucken.
import { PDFDocument, rgb, StandardFonts } from "npm:pdf-lib@1.17.1";
import fontkit from "npm:@pdf-lib/fontkit@1.1.1";
import { euro, fontBytes } from "./pdf.ts";
import { LOGO_PATHS } from "./logo.ts";

export type Beleg = {
  orderNo: string; date: string; quantity: number; value: number; codes: string[];
  name: string; company?: string | null; address?: string | null; test: boolean;
};

const SELLER = ["Ngo Thi Hoa und Ngo Thi Thao GbR", "Five Rivers Restaurant", "Albrechtstraße 11", "10117 Berlin", "USt-IdNr. DE344344195"];
const NOTE = "Mehrzweck-Gutschein (§ 3 Abs. 15 UStG): Die Umsatzsteuer entsteht erst bei der Einlösung. Dieser Beleg weist deshalb keine Umsatzsteuer aus. Den Beleg mit Umsatzsteuer gibt es beim Einlösen im Restaurant.";
const dmy = (iso: string) => { const [y, m, d] = iso.slice(0, 10).split("-"); return `${d}.${m}.${y}`; };

export async function buildBelegPdf(b: Beleg): Promise<Uint8Array> {
  const doc = await PDFDocument.create();
  doc.registerFontkit(fontkit);
  doc.setTitle(`Kaufbeleg ${b.orderNo}`); doc.setAuthor("Five Rivers Restaurant");
  const emb = async (k: "display" | "regular" | "semibold", fb: StandardFonts) => {
    const f = await fontBytes(k); return f ? await doc.embedFont(f, { subset: k !== "display" }) : await doc.embedFont(fb);
  };
  const display = await emb("display", StandardFonts.HelveticaBold), reg = await emb("regular", StandardFonts.Helvetica), semi = await emb("semibold", StandardFonts.HelveticaBold);
  const dark = rgb(0.09, 0.125, 0.09), grey = rgb(0.36, 0.4, 0.35), rule = rgb(0.86, 0.89, 0.85), orange = rgb(0.945, 0.58, 0.125);
  const W = 595.28, H = 841.89, M = 56, R = W - M;
  const p = doc.addPage([W, H]);
  const text = (s: string, x: number, y: number, size = 10.5, font = reg, color = dark) => p.drawText(s, { x, y, size, font, color });
  const right = (s: string, y: number, size = 10.5, font = reg, color = dark) => text(s, R - font.widthOfTextAtSize(s, size), y, size, font, color);
  const line = (y: number, t = 0.7, color = rule) => p.drawLine({ start: { x: M, y }, end: { x: R, y }, thickness: t, color });
  // Umbruch nach Wörtern; zu lange Wörter werden zerlegt, damit nichts aus der Seite läuft
  const wrap = (s: string, size: number, maxW: number, font = reg) => {
    const out: string[] = []; let l = "";
    for (let w of s.split(/\s+/).filter(Boolean)) {
      while (font.widthOfTextAtSize(w, size) > maxW) {
        let k = w.length - 1; while (k > 1 && font.widthOfTextAtSize(w.slice(0, k), size) > maxW) k--;
        if (l) { out.push(l); l = ""; }
        out.push(w.slice(0, k)); w = w.slice(k);
      }
      const t = l ? l + " " + w : w;
      if (font.widthOfTextAtSize(t, size) <= maxW) l = t; else { out.push(l); l = w; }
    }
    if (l) out.push(l); return out;
  };

  const ls = 96 / 660;
  for (const d of LOGO_PATHS) p.drawSvgPath(d, { x: M - 60 * ls, y: H - 44 + 48 * ls, scale: ls, color: orange });
  right("Kaufbeleg", H - 74, 24, display);

  let y = H - 160;
  text("Käufer", M, y, 9, reg, grey); text("Verkäufer", 330, y, 9, reg, grey);
  const buyer = [b.company, b.name, b.address].filter(Boolean).flatMap((s) => wrap(s!, 10.5, 240));
  buyer.forEach((s, i) => text(s, M, y - 17 - i * 15, 10.5, i ? reg : semi));
  SELLER.forEach((s, i) => text(s, 330, y - 17 - i * 15, 10.5, i ? reg : semi));
  y -= 17 + Math.max(buyer.length, SELLER.length) * 15 + 26;

  for (const [k, v] of [["Belegnummer", b.orderNo], ["Kaufdatum", dmy(b.date)], ["Zahlung", "Online über Stripe, bezahlt"]]) {
    text(k, M, y, 10.5, reg, grey); text(v, M + 100, y); y -= 17;
  }
  y -= 22;
  text("Anzahl", M, y, 9, reg, grey); text("Artikel", M + 60, y, 9, reg, grey);
  text("Einzelpreis", 400 - reg.widthOfTextAtSize("Einzelpreis", 9), y, 9, reg, grey); right("Betrag", y, 9, reg, grey);
  y -= 8; line(y); y -= 20;
  text(String(b.quantity), M, y); text(b.quantity > 1 ? "Gutscheine Five Rivers" : "Gutschein Five Rivers", M + 60, y, 10.5, semi);
  const ep = euro(b.value); text(ep, 400 - reg.widthOfTextAtSize(ep, 10.5), y); right(euro(b.value * b.quantity), y);
  y -= 16;
  for (const s of wrap(b.codes.join(", "), 9, R - M - 60)) { text(s, M + 60, y, 9, reg, grey); y -= 13; }
  y -= 4; line(y); y -= 24;
  text("Gesamtbetrag", M, y, 13, semi); right(euro(b.value * b.quantity), y, 13, semi);
  y -= 38;
  for (const s of wrap(NOTE, 9.5, R - M)) { text(s, M, y, 9.5, reg, grey); y -= 14; }
  if (b.test) text("Testkauf, keine echte Zahlung", M, y - 14, 11, semi, orange);

  line(70);
  text("030 42141971 · info@five-rivers.de · five-rivers.de", M, 52, 8.5, reg, grey);
  return await doc.save();
}
