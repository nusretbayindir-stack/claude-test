# PSL Generator Tool

A TypeScript tool for generating Point-Story-Lesson (PSL) formatted content for outreach campaigns. This tool is designed to be used within AI agents for automated, personalized messaging.

## What is PSL?

PSL (Point-Story-Lesson) is a proven copywriting framework for outreach:

- **Point**: The core value proposition or benefit
- **Story**: Social proof or case study that validates the point
- **Lesson**: Clear call-to-action or next step

## Features

- ✅ Multiple tone options (email, LinkedIn, casual, formal)
- ✅ Multi-language support (TR, EN, FR, ES, and more)
- ✅ Input validation with helpful error messages
- ✅ Token estimation for content planning
- ✅ Context-aware formatting
- ✅ Warning system for potential improvements
- ✅ TypeScript with full type safety

## Installation

```bash
npm install
```

## Quick Start

```typescript
import pslGen from "./tools/psl_generator.tool";

const { text, warnings } = await pslGen.methods.generate({
  point: "Tek bir telefon yanıtlamadan 30 günde 10 randevu.",
  story: "Brüksel'de 3 syndic firmasında pilotta, cevapsız çağrıları %0'a çekip takvimlerine doğrudan randevu ekledik.",
  lesson: "Tek sayfalık teklifi göndereyim mi? Uyan 3 pilot yer var.",
  tone: "email",
  lang: "TR",
  maxTokens: 120,
  context: "CITY=Brussels, INDUSTRY=syndic, OUTCOME=randevu artışı"
});

console.log(text);
```

## API Reference

### `pslGen.methods.generate(input)`

Generates PSL formatted content.

#### Input Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `point` | string | Yes | - | Value proposition (min 10 chars) |
| `story` | string | Yes | - | Social proof/case study (min 20 chars) |
| `lesson` | string | Yes | - | Call to action (min 10 chars) |
| `tone` | string | No | "email" | Format style: "email", "linkedin", "casual", "formal" |
| `lang` | string | No | "EN" | 2-letter language code (TR, EN, FR, ES, etc.) |
| `maxTokens` | number | No | 150 | Token limit (50-500) |
| `context` | string | No | - | Additional context for formatting |

#### Output

```typescript
{
  text: string;              // Generated PSL content
  warnings: string[];        // Array of warning messages
  metadata: {
    estimatedTokens: number; // Rough token count
    tone: string;           // Applied tone
    language: string;       // Applied language
  };
}
```

## Usage Examples

### Example 1: Turkish Email

```typescript
const { text, warnings } = await pslGen.methods.generate({
  point: "Tek bir telefon yanıtlamadan 30 günde 10 randevu.",
  story: "Brüksel'de 3 syndic firmasında pilotta, cevapsız çağrıları %0'a çekip takvimlerine doğrudan randevu ekledik.",
  lesson: "Tek sayfalık teklifi göndereyim mi? Uyan 3 pilot yer var.",
  tone: "email",
  lang: "TR",
  maxTokens: 120,
  context: "CITY=Brussels, INDUSTRY=syndic"
});
```

**Output:**
```
NOKTA: Tek bir telefon yanıtlamadan 30 günde 10 randevu.

HİKAYE: Brüksel'de 3 syndic firmasında pilotta, cevapsız çağrıları %0'a çekip takvimlerine doğrudan randevu ekledik.

DERS: Tek sayfalık teklifi göndereyim mi? Uyan 3 pilot yer var.

[Context: CITY=Brussels, INDUSTRY=syndic]
```

### Example 2: LinkedIn Post

```typescript
const { text } = await pslGen.methods.generate({
  point: "Double your meeting bookings in 30 days.",
  story: "3 property management firms reduced missed calls to 0%.",
  lesson: "DM me for a one-page proposal. 3 pilot spots left.",
  tone: "linkedin",
  lang: "EN",
  maxTokens: 200
});
```

**Output:**
```
💡 Double your meeting bookings in 30 days.

📖 3 property management firms reduced missed calls to 0%.

✅ DM me for a one-page proposal. 3 pilot spots left.
```

### Example 3: Casual Message

```typescript
const { text } = await pslGen.methods.generate({
  point: "Get more qualified leads without cold calling.",
  story: "Our AI assistant books meetings while you sleep.",
  lesson: "Ready to automate? Let's chat!",
  tone: "casual",
  lang: "EN"
});
```

### Example 4: Formal Proposal

```typescript
const { text } = await pslGen.methods.generate({
  point: "Increase conversion rates by 300%.",
  story: "Enterprise clients saw immediate ROI in Q1 2024.",
  lesson: "Schedule a consultation to discuss implementation.",
  tone: "formal",
  lang: "EN",
  context: "INDUSTRY=Enterprise SaaS"
});
```

## Running Examples

Run all usage examples:

```bash
npm run dev
```

Or with tsx directly:

```bash
npx tsx agents/outreach.runner.ts
```

## Validation & Warnings

The tool provides helpful validation and warnings:

### Validation Errors (thrown)
- Point too short (< 10 characters)
- Story too short (< 20 characters)
- Lesson too short (< 10 characters)
- Invalid language code (not 2 characters)
- Invalid token range (< 50 or > 500)

### Warnings (returned in output)
- Point is too long (> 150 characters)
- Story might be too brief (< 50 characters)
- No context provided
- Estimated tokens exceed maxTokens limit

## Supported Languages

Currently supported with localized headers:

- 🇹🇷 Turkish (TR)
- 🇬🇧 English (EN)
- 🇫🇷 French (FR)
- 🇪🇸 Spanish (ES)

Additional languages fall back to English headers.

## Project Structure

```
claude-test/
├── agents/
│   └── outreach.runner.ts    # Usage examples
├── tools/
│   └── psl_generator.tool.ts # Main tool implementation
├── docs/
├── graphs/
├── prompts/
├── scripts/
├── state/
├── package.json
├── tsconfig.json
└── README.md
```

## Use Cases

Perfect for:

- 🤖 AI agent outreach automation
- 📧 Email campaign generation
- 💼 LinkedIn prospecting
- 🎯 Personalized sales messaging
- 🌍 Multi-language marketing
- 📱 Social media content
- 🔄 A/B testing copy variations

## TypeScript & Type Safety

Full TypeScript support with Zod validation:

```typescript
import type { z } from "zod";
import { PSLGenerateSchema } from "./tools/psl_generator.tool";

type PSLInput = z.infer<typeof PSLGenerateSchema>;
```

## Development

Build TypeScript:

```bash
npm run build
```

Run examples:

```bash
npm run dev
```

## Contributing

Contributions welcome! Please ensure:

1. TypeScript types are properly defined
2. Validation logic is maintained
3. Tests pass (when added)
4. Examples are updated

## License

MIT

## Credits

Created as an example tool for AI agent development with TypeScript and Zod validation.
