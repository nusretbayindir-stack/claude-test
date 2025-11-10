/**
 * Advanced PSL Generator Usage Examples
 *
 * Bu dosya ileri seviye kullanım senaryolarını gösterir.
 * Çalıştırmak için: ts-node examples/advanced_usage.ts
 */

import pslGenerator from "../tools/psl_generator.tool";
import { analyzePSL, lintPSL } from "../tools/psl";
import * as dotenv from "dotenv";

dotenv.config();

/**
 * Batch PSL üretimi - birden fazla bağlam için PSL oluşturur
 */
async function batchGeneration() {
  console.log("=== Batch PSL Üretimi ===\n");

  const contexts = [
    {
      name: "SaaS Marketing",
      context: "B2B SaaS şirketleri için inbound marketing stratejisi",
      tone: "professional" as const
    },
    {
      name: "E-commerce Growth",
      context: "E-ticaret siteleri için büyüme hackları",
      tone: "social" as const
    },
    {
      name: "Freelance Productivity",
      context: "Freelancer'lar için verimlilik ipuçları",
      tone: "casual" as const
    }
  ];

  const results = [];

  for (const ctx of contexts) {
    console.log(`\n📝 ${ctx.name}`);
    console.log("-".repeat(50));

    const result = await pslGenerator.methods.generate({
      context: ctx.context,
      tone: ctx.tone,
      lang: "TR",
      maxTokens: 140
    });

    results.push({ ...ctx, result });

    console.log(result.text);
    console.log(`\n✓ ${result.analysis.wordCount} kelime | ${result.warnings.length} uyarı`);
  }

  return results;
}

/**
 * A/B test için varyasyon karşılaştırması
 */
async function abTestComparison() {
  console.log("\n\n=== A/B Test Varyasyon Karşılaştırması ===\n");

  const baseContext = {
    context: "Startup'lar için investor pitch stratejisi. Teknoloji sektörü.",
    lang: "TR" as const,
    maxTokens: 130
  };

  // 3 farklı ton varyasyonu üret
  const tones: Array<"email" | "professional" | "casual"> = ["email", "professional", "casual"];
  const variations = [];

  for (const tone of tones) {
    const result = await pslGenerator.methods.generate({
      ...baseContext,
      tone
    });

    variations.push({ tone, result });

    console.log(`\n📊 Ton: ${tone.toUpperCase()}`);
    console.log("-".repeat(50));
    console.log(result.text);
    console.log(`\n  Kelime: ${result.analysis.wordCount} | 3 paragraf: ${result.analysis.hasThreeParagraphs ? "✓" : "✗"}`);
  }

  // Karşılaştırma tablosu
  console.log("\n\n📈 Karşılaştırma:");
  console.log("Ton          | Kelime | Paragraf | Uyarı");
  console.log("-".repeat(50));
  variations.forEach(v => {
    console.log(
      `${v.tone.padEnd(12)} | ${String(v.result.analysis.wordCount).padEnd(6)} | ${v.result.analysis.hasThreeParagraphs ? "✓".padEnd(8) : "✗".padEnd(8)} | ${v.result.warnings.length}`
    );
  });

  return variations;
}

/**
 * İteratif iyileştirme - geri bildirimle adım adım geliştirme
 */
async function iterativeRefinement() {
  console.log("\n\n=== İteratif İyileştirme ===\n");

  // İlk taslak
  console.log("1️⃣ İlk Taslak");
  console.log("-".repeat(50));

  let current = await pslGenerator.methods.generate({
    context: "Dijital ajanslar için müşteri elde tutma stratejileri",
    tone: "professional",
    lang: "TR",
    maxTokens: 120
  });

  console.log(current.text);
  console.log(`\n📊 ${current.analysis.wordCount} kelime`);

  // İyileştirme 1: Daha spesifik ver
  console.log("\n\n2️⃣ İyileştirme 1: Spesifik veriler ekle");
  console.log("-".repeat(50));

  current = await pslGenerator.methods.refine(
    current.text,
    "Somut sayılar ve İstanbul'dan gerçek bir ajans örneği ekle",
    { tone: "professional", lang: "TR", maxTokens: 140 }
  );

  console.log(current.text);
  console.log(`\n📊 ${current.analysis.wordCount} kelime`);

  // İyileştirme 2: CTA'yı güçlendir
  console.log("\n\n3️⃣ İyileştirme 2: CTA'yı güçlendir");
  console.log("-".repeat(50));

  current = await pslGenerator.methods.refine(
    current.text,
    "Lesson kısmındaki CTA'yı daha aksiyonel ve acil yap. 'Şimdi' vurgusu ekle.",
    { tone: "professional", lang: "TR", maxTokens: 150 }
  );

  console.log(current.text);
  console.log(`\n📊 ${current.analysis.wordCount} kelime`);

  return current;
}

/**
 * Kalite kontrol pipeline
 */
async function qualityControl() {
  console.log("\n\n=== Kalite Kontrol Pipeline ===\n");

  const testCases = [
    {
      name: "Çok kısa token limiti",
      config: { context: "Test", maxTokens: 30, lang: "TR" as const }
    },
    {
      name: "Çok uzun token limiti",
      config: { context: "Test", maxTokens: 500, lang: "TR" as const }
    },
    {
      name: "Normal kullanım",
      config: { context: "Yazılım geliştirme süreç optimizasyonu", maxTokens: 150, lang: "TR" as const }
    }
  ];

  for (const test of testCases) {
    console.log(`\n🧪 ${test.name}`);
    console.log("-".repeat(50));

    const result = await pslGenerator.methods.generate(test.config);

    // Lint kontrolleri
    const lintWarnings = lintPSL(result.params);
    const analysis = analyzePSL(result.text);

    console.log(`Parametre uyarıları: ${lintWarnings.length}`);
    lintWarnings.forEach(w => console.log(`  ⚠️  ${w}`));

    console.log(`\nÇıktı analizi:`);
    console.log(`  - Kelime: ${analysis.wordCount}`);
    console.log(`  - 3 paragraf: ${analysis.hasThreeParagraphs ? "✓" : "✗"}`);
    console.log(`  - Öneriler: ${analysis.suggestions.length}`);
    analysis.suggestions.forEach(s => console.log(`    💡 ${s}`));

    // Geçti/Kaldı
    const passed =
      lintWarnings.length === 0 &&
      analysis.hasThreeParagraphs &&
      analysis.suggestions.length === 0;

    console.log(`\n${passed ? "✅ GEÇTI" : "❌ KALDI"}`);
  }
}

/**
 * Ana çalıştırma fonksiyonu
 */
async function main() {
  try {
    await batchGeneration();
    await abTestComparison();
    await iterativeRefinement();
    await qualityControl();

    console.log("\n\n✅ Tüm örnekler tamamlandı!\n");
  } catch (error) {
    console.error("\n❌ Hata:", error instanceof Error ? error.message : error);
    throw error;
  }
}

main().catch(error => {
  console.error("\n❌ Kritik Hata:", error);
  process.exit(1);
});
