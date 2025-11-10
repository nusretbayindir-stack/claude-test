import { z } from "zod";

export const PslSchema = z.object({
  point: z.string().min(5).max(200),   // "tek cümle sonuç/çıkarım"
  story: z.string().min(20).max(800),  // "kısa vaka/kanıt/örnek"
  lesson: z.string().min(10).max(300), // "uygulanabilir ders/CTA"
  tone: z.enum(["email","linkedin","cold_call"]).default("email"),
  lang: z.enum(["TR","EN","FR","NL"]).default("TR"),
  maxTokens: z.number().min(80).max(300).default(140)
});

export type Psl = z.infer<typeof PslSchema>;

export function validatePSL(input: unknown): Psl {
  return PslSchema.parse(input);
}

// Basit kural denetimleri
export function lintPSL(psl: Psl): string[] {
  const errs: string[] = [];
  if (!/^[A-ZİIĞÜŞÇÖ].+[\.\!\?]$/.test(psl.point.trim()))
    errs.push("Point cümlesi büyük harfle başlayıp nokta/ünlem/soru ile bitmeli.");
  if (psl.point.length > 160) errs.push("Point çok uzun (>160).");
  if (!/(sonuç|outcome|randevu|gelir|zaman|maliyet|risk)/i.test(psl.point))
    errs.push("Point sonuç odaklı değil (outcome kelimesi/çağrışımı yok).");
  if (!/(örnek|case|müşteri|test|pilot|kanıt|data|veri)/i.test(psl.story))
    errs.push("Story bölümünde örnek/kanıt ifadesi zayıf.");
  if (!/(hemen|bugün|şimdi|başla|tıkla|cevapla|randevu)/i.test(psl.lesson))
    errs.push("Lesson güçlü bir CTA içermiyor.");
  return errs;
}
