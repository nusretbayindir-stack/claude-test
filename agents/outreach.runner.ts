/**
 * Outreach Runner Example
 * Demonstrates how to use the PSL Generator tool from within an agent
 */

import pslGen from "../tools/psl_generator.tool";

/**
 * Example 1: Turkish email outreach for syndic companies
 */
async function example1_TurkishEmail() {
  console.log("=== Example 1: Turkish Email ===\n");

  const { text, warnings, metadata } = await pslGen.methods.generate({
    point: "Tek bir telefon yanıtlamadan 30 günde 10 randevu.",
    story: "Brüksel'de 3 syndic firmasında pilotta, cevapsız çağrıları %0'a çekip takvimlerine doğrudan randevu ekledik.",
    lesson: "Tek sayfalık teklifi göndereyim mi? Uyan 3 pilot yer var.",
    tone: "email",
    lang: "TR",
    maxTokens: 120,
    context: "CITY=Brussels, INDUSTRY=syndic, OUTCOME=randevu artışı"
  });

  if (warnings.length) {
    console.warn("⚠️  PSL uyarıları:", warnings);
    console.log();
  }

  console.log("📧 Generated Email:");
  console.log(text);
  console.log();
  console.log("📊 Metadata:", metadata);
  console.log("\n" + "=".repeat(60) + "\n");
}

/**
 * Example 2: English LinkedIn post
 */
async function example2_EnglishLinkedIn() {
  console.log("=== Example 2: English LinkedIn Post ===\n");

  const { text, warnings, metadata } = await pslGen.methods.generate({
    point: "Double your meeting bookings in 30 days without answering a single call.",
    story: "We helped 3 property management firms in Brussels reduce missed calls to 0% and add appointments directly to their calendars.",
    lesson: "Want to see how? DM me for a one-page proposal. Only 3 pilot spots available.",
    tone: "linkedin",
    lang: "EN",
    maxTokens: 200,
    context: "INDUSTRY=property_management"
  });

  if (warnings.length) {
    console.warn("⚠️  Warnings:", warnings);
    console.log();
  }

  console.log("💼 Generated LinkedIn Post:");
  console.log(text);
  console.log();
  console.log("📊 Metadata:", metadata);
  console.log("\n" + "=".repeat(60) + "\n");
}

/**
 * Example 3: Casual outreach with error handling
 */
async function example3_CasualWithErrorHandling() {
  console.log("=== Example 3: Casual Outreach (with error handling) ===\n");

  try {
    const { text, warnings, metadata } = await pslGen.methods.generate({
      point: "Get more qualified leads without cold calling.",
      story: "Our AI assistant books meetings while you sleep - 24/7 coverage, zero phone tag.",
      lesson: "Ready to automate? Let's chat!",
      tone: "casual",
      lang: "EN",
      maxTokens: 150
      // No context - should trigger a warning
    });

    if (warnings.length) {
      console.warn("⚠️  Warnings:");
      warnings.forEach(w => console.warn(`   - ${w}`));
      console.log();
    }

    console.log("💬 Generated Casual Message:");
    console.log(text);
    console.log();
    console.log("📊 Metadata:", metadata);
  } catch (error) {
    console.error("❌ Error generating PSL:", error);
  }

  console.log("\n" + "=".repeat(60) + "\n");
}

/**
 * Example 4: Formal proposal with validation error
 */
async function example4_ValidationError() {
  console.log("=== Example 4: Validation Error Handling ===\n");

  try {
    // This should fail validation (story too short)
    await pslGen.methods.generate({
      point: "Increase sales",
      story: "We help companies.", // Too short!
      lesson: "Contact us",
      tone: "formal",
      lang: "EN",
      maxTokens: 100
    });
  } catch (error) {
    console.error("❌ Expected validation error:");
    console.error(`   ${error}`);
  }

  console.log("\n" + "=".repeat(60) + "\n");
}

/**
 * Example 5: Multi-language support
 */
async function example5_MultiLanguage() {
  console.log("=== Example 5: Multi-Language Support ===\n");

  const languages = [
    {
      lang: "EN",
      point: "Automate your outreach, 10x your meetings.",
      story: "SaaS startups using our AI saw 300% more qualified demos in Q1.",
      lesson: "Ready to scale? Book a 15-min demo.",
    },
    {
      lang: "FR",
      point: "Automatisez votre prospection, multipliez vos rendez-vous par 10.",
      story: "Les startups SaaS utilisant notre IA ont vu 300% de démos qualifiées en plus au T1.",
      lesson: "Prêt à évoluer? Réservez une démo de 15 min.",
    },
    {
      lang: "ES",
      point: "Automatiza tu prospección, 10x tus reuniones.",
      story: "Las startups SaaS que usan nuestra IA vieron 300% más demos calificadas en Q1.",
      lesson: "¿Listo para escalar? Reserva una demo de 15 min.",
    },
  ];

  for (const { lang, point, story, lesson } of languages) {
    const { text, metadata } = await pslGen.methods.generate({
      point,
      story,
      lesson,
      tone: "email",
      lang,
      maxTokens: 200,
      context: `INDUSTRY=SaaS, LANG=${lang}`
    });

    console.log(`📧 ${lang} Version:`);
    console.log(text);
    console.log(`   (${metadata.estimatedTokens} tokens)\n`);
  }

  console.log("=".repeat(60) + "\n");
}

/**
 * Main runner
 */
async function main() {
  console.log("\n🚀 PSL Generator Tool - Usage Examples\n");
  console.log("=".repeat(60) + "\n");

  // Run all examples
  await example1_TurkishEmail();
  await example2_EnglishLinkedIn();
  await example3_CasualWithErrorHandling();
  await example4_ValidationError();
  await example5_MultiLanguage();

  console.log("✅ All examples completed!\n");
}

// Run if executed directly
if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch(console.error);
}

export { main };
