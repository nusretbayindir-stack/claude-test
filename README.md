# PSL Generator - Claude Wrapper

LLM tabanlı PSL (Point-Story-Lesson) içerik üretici. Claude API kullanarak outcome-first, kısa ve etkili PSL formatında metin üretir.

## Özellikler

- **LLM Wrapper**: Claude API için tip-güvenli sarmalayıcı
- **PSL Validasyon**: Parametreleri doğrulama ve linting
- **Çoklu Varyasyon**: Tek seferde birden fazla PSL üretimi
- **İyileştirme**: Mevcut PSL içeriğini feedback ile geliştirme
- **Analiz**: Üretilen içeriğin yapısal analizi
- **TypeScript**: Tam tip desteği

## Kurulum

### 1. Bağımlılıkları Yükleyin

```bash
npm install
```

### 2. API Anahtarını Ayarlayın

`.env.example` dosyasını `.env` olarak kopyalayın ve API anahtarınızı ekleyin:

```bash
cp .env.example .env
```

`.env` dosyasını düzenleyin:

```env
ANTHROPIC_API_KEY=your_actual_api_key_here
```

### 3. TypeScript Derleyin (Opsiyonel)

```bash
npm run build
```

## Kullanım

### Temel Kullanım

```typescript
import pslGenerator from "./tools/psl_generator.tool";

const result = await pslGenerator.methods.generate({
  context: "Yazılım şirketleri için müşteri kazanma stratejisi",
  tone: "professional",
  lang: "TR",
  maxTokens: 150
});

console.log(result.text);
console.log("Uyarılar:", result.warnings);
console.log("Analiz:", result.analysis);
```

### Varyasyon Üretimi

```typescript
const variations = await pslGenerator.methods.generateVariations(
  {
    context: "E-ticaret için sosyal medya stratejisi",
    tone: "social",
    maxTokens: 120
  },
  3 // 3 farklı varyasyon
);

variations.forEach((v, i) => {
  console.log(`\n--- Varyasyon ${i + 1} ---`);
  console.log(v.text);
});
```

### İçerik İyileştirme

```typescript
const refined = await pslGenerator.methods.refine(
  originalPSLText,
  "Daha fazla veri odaklı örnek ekle ve CTA'yı güçlendir",
  { tone: "professional", lang: "TR" }
);

console.log("İyileştirilmiş PSL:", refined.text);
```

## PSL Formatı

PSL üç bölümden oluşur:

### Point (Çıkarım)
- 1 cümle
- Outcome odaklı
- Net ve somut

### Story (Kanıt)
- 2-3 cümle
- Gerçek vaka veya örnek
- Sektör/şehir bağlamı

### Lesson (Ders + CTA)
- 1-2 cümle
- Uygulanabilir ders
- Net call-to-action (CTA)

## Modül Yapısı

### `tools/psl.ts`
PSL tip tanımları, validasyon ve linting:
- `Psl`: PSL parametreleri için tip
- `validatePSL()`: Parametreleri doğrulama
- `lintPSL()`: Kalite kontrolleri
- `analyzePSL()`: Üretilen içerik analizi
- `extractPSLComponents()`: Bileşen çıkarma

### `tools/llm.tool.ts`
Claude API wrapper:
- `generate()`: Tekli üretim
- `generateStream()`: Streaming destek
- `updateConfig()`: Konfigürasyon güncelleme
- `getConfig()`: Mevcut ayarları görme

### `tools/psl_generator.tool.ts`
Ana PSL üretici:
- `generate()`: PSL üretimi
- `generateVariations()`: Çoklu varyasyon
- `refine()`: İyileştirme

## Konfigürasyon Seçenekleri

### PSL Parametreleri

| Parametre | Tip | Varsayılan | Açıklama |
|-----------|-----|------------|----------|
| `point` | string | "Tek cümle outcome odaklı çıkarım" | Point bölümü için talimat |
| `story` | string | "Kısa vaka/kanıt—sektör ve şehirle uyumlu" | Story bölümü için talimat |
| `lesson` | string | "Net CTA ile uygulanabilir ders" | Lesson bölümü için talimat |
| `tone` | "email" \| "social" \| "professional" \| "casual" | "email" | İçerik tonu |
| `lang` | "TR" \| "EN" | "TR" | İçerik dili |
| `maxTokens` | number | 140 | Maksimum kelime sayısı |
| `context` | string | undefined | Bağlamsal bilgi |

### LLM Konfigürasyonu

```typescript
import { LLMTool } from "./tools/llm.tool";

const customLLM = new LLMTool({
  model: "claude-sonnet-4-5-20250929",
  maxTokens: 2048,
  temperature: 0.7
});
```

## Örnek Çıktı

```typescript
{
  text: "Sosyal medya algoritmaları organik erişimi %70 düşürdü.\n\n2024'te İstanbul'daki bir e-ticaret sitesi, ücretli reklamlara geçiş yaparak trafik kayıplarını 3 ayda telafi etti. Organik erişim beklemek yerine, kontrollü reklam bütçesiyle hedef kitleye ulaştı.\n\nŞimdi reklam bütçenizin %20'sini test kampanyalarına ayırın. Beklemeyin, kontrol edin.",

  params: {
    point: "Tek cümle outcome odaklı çıkarım",
    story: "Kısa vaka/kanıt—sektör ve şehirle uyumlu",
    lesson: "Net CTA ile uygulanabilir ders",
    tone: "professional",
    lang: "TR",
    maxTokens: 150
  },

  warnings: [],

  analysis: {
    hasThreeParagraphs: true,
    wordCount: 87,
    suggestions: []
  },

  components: {
    point: "Sosyal medya algoritmaları organik erişimi %70 düşürdü.",
    story: "2024'te İstanbul'daki bir e-ticaret sitesi, ücretli reklamlara geçiş yaparak trafik kayıplarını 3 ayda telafi etti. Organik erişim beklemek yerine, kontrollü reklam bütçesiyle hedef kitleye ulaştı.",
    lesson: "Şimdi reklam bütçenizin %20'sini test kampanyalarına ayırın. Beklemeyin, kontrol edin."
  },

  usage: {
    inputTokens: 245,
    outputTokens: 128
  }
}
```

## Hata Ayıklama

### API Key Hatası
```
Error: ANTHROPIC_API_KEY gerekli...
```
**Çözüm**: `.env` dosyasında `ANTHROPIC_API_KEY` değişkenini ayarlayın.

### Linting Uyarıları
```typescript
warnings: [
  "maxTokens çok yüksek: PSL kısa ve öz olmalı (maks. 200 kelime ideal)",
  "Point çok uzun: 1-2 cümle ile sınırlandırın"
]
```
**Çözüm**: Parametreleri ayarlayın veya uyarıları dikkate alın.

## Geliştirme

### Test Çalıştırma

```bash
# Örnek scripti çalıştır
npm run dev
```

### Build

```bash
npm run build
```

## Lisans

ISC

## Katkıda Bulunma

Pull request'ler kabul edilir. Büyük değişiklikler için önce bir issue açın.

## Destek

Sorunlar için GitHub Issues kullanın.
