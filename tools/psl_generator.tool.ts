/**
 * PSL Generator Tool
 * Generates Point-Story-Lesson formatted content for outreach
 */

import { z } from "zod";

// Input schema with validation
const PSLGenerateSchema = z.object({
  point: z.string().min(10, "Point must be at least 10 characters"),
  story: z.string().min(20, "Story must be at least 20 characters"),
  lesson: z.string().min(10, "Lesson must be at least 10 characters"),
  tone: z.enum(["email", "linkedin", "casual", "formal"]).default("email"),
  lang: z.string().length(2, "Language code must be 2 characters (e.g., TR, EN)").default("EN"),
  maxTokens: z.number().min(50).max(500).default(150),
  context: z.string().optional(),
});

type PSLGenerateInput = z.infer<typeof PSLGenerateSchema>;

interface PSLGenerateOutput {
  text: string;
  warnings: string[];
  metadata: {
    estimatedTokens: number;
    tone: string;
    language: string;
  };
}

/**
 * PSL Generator Class
 */
class PSLGenerator {
  /**
   * Generate PSL formatted content
   */
  async generate(input: PSLGenerateInput): Promise<PSLGenerateOutput> {
    const warnings: string[] = [];

    // Validate input
    let validated: z.infer<typeof PSLGenerateSchema>;
    try {
      validated = PSLGenerateSchema.parse(input);
    } catch (error) {
      if (error instanceof z.ZodError) {
        const validationErrors = error.errors.map(e => `${e.path.join('.')}: ${e.message}`);
        throw new Error(`Validation failed: ${validationErrors.join(', ')}`);
      }
      throw error;
    }

    const { point, story, lesson, tone, lang, maxTokens, context } = validated;

    // Check for potential issues
    if (point.length > 150) {
      warnings.push("Point is quite long. Consider making it more concise.");
    }

    if (story.length < 50) {
      warnings.push("Story might be too brief to be compelling.");
    }

    if (!context) {
      warnings.push("No context provided. Adding context can improve relevance.");
    }

    // Format the PSL text based on tone
    const pslText = this.formatPSL({
      point,
      story,
      lesson,
      tone,
      lang,
      context,
    });

    // Estimate tokens (rough approximation: 1 token ≈ 4 characters)
    const estimatedTokens = Math.ceil(pslText.length / 4);

    if (estimatedTokens > maxTokens) {
      warnings.push(
        `Generated text (~${estimatedTokens} tokens) exceeds maxTokens limit (${maxTokens}). Consider shortening inputs.`
      );
    }

    return {
      text: pslText,
      warnings,
      metadata: {
        estimatedTokens,
        tone,
        language: lang,
      },
    };
  }

  /**
   * Format PSL content based on tone and language
   */
  private formatPSL(params: {
    point: string;
    story: string;
    lesson: string;
    tone: string;
    lang: string;
    context?: string;
  }): string {
    const { point, story, lesson, tone, lang, context } = params;

    // Headers based on language
    const headers = this.getHeaders(lang);

    // Format based on tone
    switch (tone) {
      case "email":
        return this.formatEmail(headers, point, story, lesson, context);

      case "linkedin":
        return this.formatLinkedIn(headers, point, story, lesson, context);

      case "casual":
        return this.formatCasual(headers, point, story, lesson, context);

      case "formal":
        return this.formatFormal(headers, point, story, lesson, context);

      default:
        return this.formatEmail(headers, point, story, lesson, context);
    }
  }

  /**
   * Get localized headers
   */
  private getHeaders(lang: string): { point: string; story: string; lesson: string } {
    const headerMap: Record<string, { point: string; story: string; lesson: string }> = {
      TR: {
        point: "NOKTA",
        story: "HİKAYE",
        lesson: "DERS",
      },
      EN: {
        point: "POINT",
        story: "STORY",
        lesson: "LESSON",
      },
      FR: {
        point: "POINT",
        story: "HISTOIRE",
        lesson: "LEÇON",
      },
      ES: {
        point: "PUNTO",
        story: "HISTORIA",
        lesson: "LECCIÓN",
      },
    };

    return headerMap[lang.toUpperCase()] || headerMap.EN;
  }

  /**
   * Format as email
   */
  private formatEmail(
    headers: { point: string; story: string; lesson: string },
    point: string,
    story: string,
    lesson: string,
    context?: string
  ): string {
    let text = `${headers.point}: ${point}\n\n`;
    text += `${headers.story}: ${story}\n\n`;
    text += `${headers.lesson}: ${lesson}`;

    if (context) {
      text += `\n\n[Context: ${context}]`;
    }

    return text;
  }

  /**
   * Format as LinkedIn post
   */
  private formatLinkedIn(
    headers: { point: string; story: string; lesson: string },
    point: string,
    story: string,
    lesson: string,
    context?: string
  ): string {
    let text = `💡 ${point}\n\n`;
    text += `📖 ${story}\n\n`;
    text += `✅ ${lesson}`;

    if (context) {
      text += `\n\n#outreach #${context.split('=')[0].toLowerCase()}`;
    }

    return text;
  }

  /**
   * Format as casual message
   */
  private formatCasual(
    headers: { point: string; story: string; lesson: string },
    point: string,
    story: string,
    lesson: string,
    context?: string
  ): string {
    let text = `Hey! ${point}\n\n`;
    text += `We saw this with ${story}\n\n`;
    text += `${lesson}`;

    return text;
  }

  /**
   * Format as formal document
   */
  private formatFormal(
    headers: { point: string; story: string; lesson: string },
    point: string,
    story: string,
    lesson: string,
    context?: string
  ): string {
    let text = `${headers.point}:\n${point}\n\n`;
    text += `${headers.story}:\n${story}\n\n`;
    text += `${headers.lesson}:\n${lesson}`;

    if (context) {
      text += `\n\nContext: ${context}`;
    }

    return text;
  }
}

// Export singleton instance with methods
const pslGen = {
  methods: new PSLGenerator(),
};

export default pslGen;
