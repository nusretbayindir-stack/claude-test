/**
 * PSL (Point-Story-Lesson) Types and Utilities
 *
 * This module provides types, validation, and linting for PSL content structure.
 */

export interface Psl {
  point: string;
  story: string;
  lesson: string;
  tone: "email" | "social" | "professional" | "casual";
  lang: "TR" | "EN";
  maxTokens: number;
}

export type PslInput = Partial<Psl> & { context?: string };

/**
 * Validates and normalizes PSL parameters
 * @param input - Partial PSL configuration
 * @returns Complete PSL configuration with defaults
 */
export function validatePSL(input: Partial<Psl>): Psl {
  return {
    point: input.point ?? "Tek cümle outcome odaklı çıkarım",
    story: input.story ?? "Kısa vaka/kanıt—sektör ve şehirle uyumlu",
    lesson: input.lesson ?? "Net CTA ile uygulanabilir ders",
    tone: input.tone ?? "email",
    lang: input.lang ?? "TR",
    maxTokens: input.maxTokens ?? 140
  };
}

/**
 * Lints PSL parameters for common issues
 * @param psl - PSL configuration to lint
 * @returns Array of warning messages
 */
export function lintPSL(psl: Psl): string[] {
  const warnings: string[] = [];

  // Check token limits
  if (psl.maxTokens < 50) {
    warnings.push("maxTokens çok düşük: Kaliteli PSL için min. 80 kelime önerilir");
  }
  if (psl.maxTokens > 300) {
    warnings.push("maxTokens çok yüksek: PSL kısa ve öz olmalı (maks. 200 kelime ideal)");
  }

  // Check point length
  if (psl.point.length > 200) {
    warnings.push("Point çok uzun: 1-2 cümle ile sınırlandırın");
  }
  if (psl.point.length < 10) {
    warnings.push("Point çok kısa: Daha açıklayıcı olmalı");
  }

  // Check story guidance
  if (psl.story.length < 15) {
    warnings.push("Story yönergesi çok kısa: Bağlam/örnek ekleyin");
  }

  // Check lesson CTA
  if (!psl.lesson.toLowerCase().includes("cta") && psl.lesson.length < 20) {
    warnings.push("Lesson: CTA (call-to-action) içerdiğinden emin olun");
  }

  // Check tone validity
  const validTones = ["email", "social", "professional", "casual"];
  if (!validTones.includes(psl.tone)) {
    warnings.push(`Geçersiz ton: ${psl.tone}. Geçerli değerler: ${validTones.join(", ")}`);
  }

  // Check language validity
  const validLangs = ["TR", "EN"];
  if (!validLangs.includes(psl.lang)) {
    warnings.push(`Geçersiz dil: ${psl.lang}. Geçerli değerler: ${validLangs.join(", ")}`);
  }

  return warnings;
}

/**
 * Analyzes generated PSL text for structural compliance
 * @param text - Generated PSL text
 * @returns Analysis with suggestions
 */
export function analyzePSL(text: string): {
  hasThreeParagraphs: boolean;
  wordCount: number;
  suggestions: string[];
} {
  const paragraphs = text.split(/\n\n+/).filter(p => p.trim().length > 0);
  const wordCount = text.split(/\s+/).length;
  const suggestions: string[] = [];

  if (paragraphs.length !== 3) {
    suggestions.push(`3 paragraf bekleniyor, ${paragraphs.length} bulundu`);
  }

  if (wordCount > 200) {
    suggestions.push("Metin çok uzun: Daha kısa ve öz olmalı");
  }

  if (wordCount < 50) {
    suggestions.push("Metin çok kısa: Daha fazla detay ekleyin");
  }

  // Check for Point structure (should be 1 sentence)
  if (paragraphs.length > 0) {
    const pointSentences = paragraphs[0].split(/[.!?]+/).filter(s => s.trim().length > 0);
    if (pointSentences.length > 2) {
      suggestions.push("Point çok uzun: 1-2 cümle olmalı");
    }
  }

  return {
    hasThreeParagraphs: paragraphs.length === 3,
    wordCount,
    suggestions
  };
}

/**
 * Extracts PSL components from generated text
 * @param text - Generated PSL text
 * @returns Extracted Point, Story, and Lesson paragraphs
 */
export function extractPSLComponents(text: string): {
  point?: string;
  story?: string;
  lesson?: string;
} {
  const paragraphs = text.split(/\n\n+/).filter(p => p.trim().length > 0);

  return {
    point: paragraphs[0] || undefined,
    story: paragraphs[1] || undefined,
    lesson: paragraphs[2] || undefined
  };
}
