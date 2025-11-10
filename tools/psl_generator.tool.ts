/**
 * PSL Generator Tool
 *
 * LLM-based PSL (Point-Story-Lesson) content generator using Claude API
 */

import { validatePSL, lintPSL, Psl, analyzePSL, extractPSLComponents } from "./psl";
import llm from "./llm.tool";

interface PSLGeneratorInput extends Partial<Psl> {
  context?: string;
}

interface PSLGeneratorOutput {
  text: string;
  params: Psl;
  warnings: string[];
  analysis: {
    hasThreeParagraphs: boolean;
    wordCount: number;
    suggestions: string[];
  };
  components: {
    point?: string;
    story?: string;
    lesson?: string;
  };
  usage?: {
    inputTokens: number;
    outputTokens: number;
  };
}

/**
 * Generates PSL content using Claude API
 * @param seed - PSL generation parameters and context
 * @returns Generated PSL content with validation and analysis
 */
async function generate(seed: PSLGeneratorInput): Promise<PSLGeneratorOutput> {
  // Validate and normalize parameters
  const params = validatePSL({
    point: seed.point ?? "Tek cümle outcome odaklı çıkarım",
    story: seed.story ?? "Kısa vaka/kanıt—sektör ve şehirle uyumlu",
    lesson: seed.lesson ?? "Net CTA ile uygulanabilir ders",
    tone: seed.tone ?? "email",
    lang: seed.lang ?? "TR",
    maxTokens: seed.maxTokens ?? 140
  });

  // Build system prompt
  const sys = `Sen PSL (Point-Story-Lesson) kopyası üreten bir yazarsın.
- Outcome-first
- Net, somut, kısa
- Jargon yok, 8. sınıf okunabilirlik
- Dil: ${params.lang}
- Format: 3 paragraf (Point / Story / Lesson). Başlık ekleme.`;

  // Build user prompt
  const user = `Bağlam:
${seed.context ?? "-"}

Gereksinimler:
- Point: ${params.point}
- Story: ${params.story}
- Lesson (CTA): ${params.lesson}
- Ton: ${params.tone}
- Maks. ${params.maxTokens} kelime.

Kurallar:
- Point 1 cümle, sonuç odaklı
- Story 2–3 cümle, kanıt/örnek
- Lesson 1–2 cümle, "şimdi" CTA
- Kıtlık/risk tersine çevirme gerekiyorsa 1 kısa ifade ekle
`;

  // Call LLM
  const out = await llm.generate({ system: sys, prompt: user });
  const text = String(out.text ?? "").trim();

  // Lint parameters (warnings about input)
  const warnings = lintPSL(params);

  // Analyze generated output
  const analysis = analyzePSL(text);

  // Extract PSL components
  const components = extractPSLComponents(text);

  return {
    text,
    params,
    warnings,
    analysis,
    components,
    usage: out.usage
  };
}

/**
 * Generates multiple PSL variations
 * @param seed - Base PSL generation parameters
 * @param count - Number of variations to generate (default: 3)
 * @returns Array of PSL variations
 */
async function generateVariations(
  seed: PSLGeneratorInput,
  count: number = 3
): Promise<PSLGeneratorOutput[]> {
  const variations: PSLGeneratorOutput[] = [];

  for (let i = 0; i < count; i++) {
    const result = await generate(seed);
    variations.push(result);
  }

  return variations;
}

/**
 * Refines existing PSL content based on feedback
 * @param originalText - Original PSL text
 * @param feedback - Refinement instructions
 * @param params - Original PSL parameters
 * @returns Refined PSL content
 */
async function refine(
  originalText: string,
  feedback: string,
  params: Partial<Psl> = {}
): Promise<PSLGeneratorOutput> {
  const validatedParams = validatePSL(params);

  const sys = `Sen PSL (Point-Story-Lesson) kopyası iyileştiren bir editörsün.
- Outcome-first
- Net, somut, kısa
- Jargon yok, 8. sınıf okunabilirlik
- Dil: ${validatedParams.lang}
- Format: 3 paragraf (Point / Story / Lesson). Başlık ekleme.`;

  const user = `Orijinal PSL:
${originalText}

İyileştirme talebi:
${feedback}

Kurallar:
- Point 1 cümle, sonuç odaklı
- Story 2–3 cümle, kanıt/örnek
- Lesson 1–2 cümle, "şimdi" CTA
- Ton: ${validatedParams.tone}
- Maks. ${validatedParams.maxTokens} kelime

İyileştirilmiş PSL'i üret:`;

  const out = await llm.generate({ system: sys, prompt: user });
  const text = String(out.text ?? "").trim();

  const warnings = lintPSL(validatedParams);
  const analysis = analyzePSL(text);
  const components = extractPSLComponents(text);

  return {
    text,
    params: validatedParams,
    warnings,
    analysis,
    components,
    usage: out.usage
  };
}

export default {
  name: "psl_generator",
  methods: {
    generate,
    generateVariations,
    refine
  }
};

export { generate, generateVariations, refine };
export type { PSLGeneratorInput, PSLGeneratorOutput };
