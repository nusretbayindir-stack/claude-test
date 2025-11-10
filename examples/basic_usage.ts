/**
 * Basic PSL Generator Usage Examples
 *
 * Bu dosya PSL generator'ın temel kullanımlarını gösterir.
 * Çalıştırmak için: ts-node examples/basic_usage.ts
 */

import pslGenerator from "../tools/psl_generator.tool";
import * as dotenv from "dotenv";

// Load environment variables
dotenv.config();

async function main() {
  console.log("=== PSL Generator Örnekleri ===\n");

  // Örnek 1: Temel PSL Üretimi
  console.log("1. Temel PSL Üretimi");
  console.log("-".repeat(50));

  try {
    const result1 = await pslGenerator.methods.generate({
      context: "Yazılım şirketleri için müşteri kazanma stratejisi. İstanbul merkezli B2B SaaS şirketi.",
      point: "Soğuk satış artık işe yaramıyor, içerik pazarlama gerekli",
      story: "Somut örnek: 2024 İstanbul B2B şirketi vaka çalışması",
      lesson: "Hemen başlamak için aksiyon adımı",
      tone: "professional",
      lang: "TR",
      maxTokens: 150
    });

    console.log("\nÜretilen PSL:\n");
    console.log(result1.text);
    console.log("\n📊 Analiz:");
    console.log(`  - Kelime sayısı: ${result1.analysis.wordCount}`);
    console.log(`  - 3 paragraf: ${result1.analysis.hasThreeParagraphs ? "✓" : "✗"}`);

    if (result1.warnings.length > 0) {
      console.log("\n⚠️  Uyarılar:");
      result1.warnings.forEach(w => console.log(`  - ${w}`));
    }

    if (result1.usage) {
      console.log("\n💰 Token kullanımı:");
      console.log(`  - Input: ${result1.usage.inputTokens}`);
      console.log(`  - Output: ${result1.usage.outputTokens}`);
      console.log(`  - Toplam: ${result1.usage.inputTokens + result1.usage.outputTokens}`);
    }

    console.log("\n" + "=".repeat(50) + "\n");

    // Örnek 2: Sosyal Medya Tonu
    console.log("2. Sosyal Medya Tonu ile PSL");
    console.log("-".repeat(50));

    const result2 = await pslGenerator.methods.generate({
      context: "Instagram için e-ticaret stratejisi. Genç hedef kitle, moda sektörü.",
      tone: "social",
      lang: "TR",
      maxTokens: 120
    });

    console.log("\nÜretilen PSL:\n");
    console.log(result2.text);
    console.log("\n📊 Kelime sayısı:", result2.analysis.wordCount);

    console.log("\n" + "=".repeat(50) + "\n");

    // Örnek 3: Çoklu Varyasyon
    console.log("3. Çoklu Varyasyon Üretimi");
    console.log("-".repeat(50));

    const variations = await pslGenerator.methods.generateVariations(
      {
        context: "Startup'lar için yatırımcı bulma stratejisi. Teknoloji sektörü, erken aşama.",
        tone: "email",
        lang: "TR",
        maxTokens: 130
      },
      2 // 2 farklı varyasyon
    );

    variations.forEach((v, i) => {
      console.log(`\n--- Varyasyon ${i + 1} ---`);
      console.log(v.text);
      console.log(`\n📊 ${v.analysis.wordCount} kelime`);
    });

    console.log("\n" + "=".repeat(50) + "\n");

    // Örnek 4: İçerik İyileştirme
    console.log("4. Mevcut İçeriği İyileştirme");
    console.log("-".repeat(50));

    const originalPSL = `Dijital reklamlar pahalıdır.

Bir şirket reklam bütçesini artırdı ama sonuç alamadı. Çok para harcadı.

Reklam stratejinizi gözden geçirin.`;

    console.log("\nOrijinal PSL:");
    console.log(originalPSL);

    const refined = await pslGenerator.methods.refine(
      originalPSL,
      "Daha spesifik veriler ekle (şehir, sektör, ölçülebilir sonuç). CTA'yı daha aksiyonel yap. Story'yi zenginleştir.",
      { tone: "professional", lang: "TR", maxTokens: 150 }
    );

    console.log("\nİyileştirilmiş PSL:");
    console.log(refined.text);
    console.log("\n📊 İyileştirme analizi:");
    console.log(`  - Orijinal: ${originalPSL.split(/\s+/).length} kelime`);
    console.log(`  - İyileştirilmiş: ${refined.analysis.wordCount} kelime`);

    if (refined.analysis.suggestions.length > 0) {
      console.log("\n💡 Öneriler:");
      refined.analysis.suggestions.forEach(s => console.log(`  - ${s}`));
    }

    console.log("\n" + "=".repeat(50) + "\n");

    // Örnek 5: Bileşen Çıkarma
    console.log("5. PSL Bileşenlerini Çıkarma");
    console.log("-".repeat(50));

    const result5 = await pslGenerator.methods.generate({
      context: "Freelancer'lar için zaman yönetimi",
      tone: "casual",
      lang: "TR"
    });

    console.log("\nTam PSL:");
    console.log(result5.text);

    console.log("\n\n📦 Bileşenler:");
    console.log("\n[POINT]");
    console.log(result5.components.point || "N/A");
    console.log("\n[STORY]");
    console.log(result5.components.story || "N/A");
    console.log("\n[LESSON]");
    console.log(result5.components.lesson || "N/A");

    console.log("\n" + "=".repeat(50) + "\n");

  } catch (error) {
    console.error("\n❌ Hata:", error instanceof Error ? error.message : error);
  }
}

// Hata yönetimi
main().catch(error => {
  console.error("\n❌ Kritik Hata:", error);
  process.exit(1);
});
