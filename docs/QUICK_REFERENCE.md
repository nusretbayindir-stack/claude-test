# PSL Generator - Quick Reference

## Basic Usage

```typescript
import pslGen from "../tools/psl_generator.tool";

const { text, warnings, metadata } = await pslGen.methods.generate({
  point: "Your value proposition",
  story: "Your social proof or case study",
  lesson: "Your call to action",
  tone: "email",        // or "linkedin", "casual", "formal"
  lang: "EN",           // 2-letter code: TR, EN, FR, ES
  maxTokens: 150,       // 50-500
  context: "Optional context string"
});
```

## Parameters Cheat Sheet

| Parameter | Required | Type | Min | Max | Default |
|-----------|----------|------|-----|-----|---------|
| point | ✅ | string | 10 chars | - | - |
| story | ✅ | string | 20 chars | - | - |
| lesson | ✅ | string | 10 chars | - | - |
| tone | ❌ | string | - | - | "email" |
| lang | ❌ | string | 2 chars | 2 chars | "EN" |
| maxTokens | ❌ | number | 50 | 500 | 150 |
| context | ❌ | string | - | - | undefined |

## Tone Options

### Email (Default)
```
POINT: Value proposition

STORY: Social proof

LESSON: Call to action
```

### LinkedIn
```
💡 Value proposition

📖 Social proof

✅ Call to action

#hashtags
```

### Casual
```
Hey! Value proposition

We saw this with social proof

Call to action
```

### Formal
```
POINT:
Value proposition

STORY:
Social proof

LESSON:
Call to action
```

## Language Codes & Headers

| Language | Code | Point | Story | Lesson |
|----------|------|-------|-------|--------|
| Turkish | TR | NOKTA | HİKAYE | DERS |
| English | EN | POINT | STORY | LESSON |
| French | FR | POINT | HISTOIRE | LEÇON |
| Spanish | ES | PUNTO | HISTORIA | LECCIÓN |

## Common Patterns

### Pattern 1: Batch Generation

```typescript
const messages = [
  { point: "...", story: "...", lesson: "..." },
  { point: "...", story: "...", lesson: "..." },
];

for (const msg of messages) {
  const result = await pslGen.methods.generate({
    ...msg,
    tone: "email",
    lang: "EN"
  });
  console.log(result.text);
}
```

### Pattern 2: Error Handling

```typescript
try {
  const result = await pslGen.methods.generate({
    point: "Value prop",
    story: "Case study",
    lesson: "CTA",
    tone: "email",
    lang: "EN"
  });

  if (result.warnings.length) {
    console.warn("Warnings:", result.warnings);
  }

  return result.text;
} catch (error) {
  console.error("Validation failed:", error);
}
```

### Pattern 3: Multi-Language Campaign

```typescript
const languages = ["EN", "FR", "ES", "TR"];
const content = {
  EN: { point: "...", story: "...", lesson: "..." },
  FR: { point: "...", story: "...", lesson: "..." },
  // ... etc
};

const results = await Promise.all(
  languages.map(lang =>
    pslGen.methods.generate({
      ...content[lang],
      tone: "email",
      lang,
      maxTokens: 200
    })
  )
);
```

### Pattern 4: Token-Aware Generation

```typescript
const { text, metadata } = await pslGen.methods.generate({
  point: "...",
  story: "...",
  lesson: "...",
  maxTokens: 100
});

console.log(`Used ${metadata.estimatedTokens}/${100} tokens`);

if (metadata.estimatedTokens > 100) {
  // Regenerate with shorter content
}
```

## Warnings Reference

| Warning | Meaning | Solution |
|---------|---------|----------|
| "Point is quite long..." | Point > 150 chars | Shorten point |
| "Story might be too brief..." | Story < 50 chars | Add more detail |
| "No context provided..." | Missing context | Add context parameter |
| "Generated text ... exceeds..." | Over maxTokens | Reduce input length or increase maxTokens |

## Validation Errors

| Error | Cause | Fix |
|-------|-------|-----|
| "Point must be at least 10 characters" | point.length < 10 | Write longer point |
| "Story must be at least 20 characters" | story.length < 20 | Write longer story |
| "Lesson must be at least 10 characters" | lesson.length < 10 | Write longer lesson |
| "Language code must be 2 characters" | lang.length !== 2 | Use 2-letter code (EN, TR, etc.) |
| Invalid maxTokens | < 50 or > 500 | Use 50-500 range |

## Best Practices

1. **Point**: Keep it under 150 characters for better readability
2. **Story**: Aim for 50-200 characters for compelling social proof
3. **Lesson**: Clear, actionable CTA under 100 characters
4. **Context**: Always provide context for better formatting
5. **Warnings**: Review and address all warnings
6. **Languages**: Use native speakers to verify translations

## Copy Templates

### SaaS Outreach
```typescript
{
  point: "Solve [problem] in [timeframe]",
  story: "[Company] saw [metric] improvement using [solution]",
  lesson: "Ready to [benefit]? [CTA]"
}
```

### B2B Email
```typescript
{
  point: "[Metric] improvement without [pain point]",
  story: "[Number] [industry] companies achieved [result]",
  lesson: "[Question]? [CTA with urgency]"
}
```

### Social Proof
```typescript
{
  point: "[Specific outcome] in [timeframe]",
  story: "[Client] in [location] achieved [specific result]",
  lesson: "[Simple question]? [Low-friction CTA]"
}
```

## Examples Library

### High-Converting Example (Turkish)
```typescript
await pslGen.methods.generate({
  point: "30 günde satışlarınızı 2 katına çıkarın",
  story: "İstanbul'da 5 e-ticaret firması ilk ayda %200 büyüme gördü",
  lesson: "Ücretsiz analiz ister misiniz? Hemen yazın",
  tone: "linkedin",
  lang: "TR"
});
```

### High-Converting Example (English)
```typescript
await pslGen.methods.generate({
  point: "10x your qualified demos without cold calls",
  story: "23 B2B SaaS companies booked 300+ meetings in Q1",
  lesson: "Want the playbook? Book your 15-min call",
  tone: "email",
  lang: "EN",
  context: "VERTICAL=B2B_SaaS, STAGE=Series_A"
});
```

## Performance Tips

- Batch requests when possible (use Promise.all)
- Cache generated content for similar inputs
- Set appropriate maxTokens to avoid over-generation
- Use context wisely (helps formatting but adds tokens)
- Handle warnings proactively to improve quality

## Troubleshooting

**Issue**: TypeScript errors
- **Fix**: Run `npm install` to ensure Zod is installed

**Issue**: Validation errors
- **Fix**: Check minimum character requirements

**Issue**: Token overflow
- **Fix**: Reduce input lengths or increase maxTokens

**Issue**: Wrong language headers
- **Fix**: Verify 2-letter language code is correct

**Issue**: Poor formatting
- **Fix**: Try different tone option or add context

---

For full documentation, see [README.md](../README.md)
