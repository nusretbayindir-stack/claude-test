# Environment Variables Setup

Bu doküman, projenin çalışması için gerekli environment variable'ların nasıl yapılandırılacağını açıklar.

## Kurulum Adımları

1. Proje kök dizininde `.env.example` dosyasını `.env` olarak kopyalayın:
   ```bash
   cp .env.example .env
   ```

2. `.env` dosyasını açın ve her bir değişken için gerçek değerlerinizi girin.

## Gerekli Secrets ve Açıklamaları

### ANTHROPIC_API_KEY
- **Açıklama**: Anthropic Claude API erişimi için gerekli
- **Nereden Alınır**: [Anthropic Console](https://console.anthropic.com/)
- **Format**: `sk-ant-api03-...`
- **Kullanım Alanı**: AI agent ve LLM entegrasyonları

### AIRTABLE_KEY & AIRTABLE_BASE
- **Açıklama**: Airtable veritabanı entegrasyonu için gerekli
- **Nereden Alınır**:
  - API Key: [Airtable Account](https://airtable.com/account)
  - Base ID: Airtable base URL'inizden alınabilir
- **Format**:
  - Key: `key...`
  - Base: `appXXXX...`
- **Kullanım Alanı**: Veri yönetimi, CRM, proje takibi

### SUPABASE_URL & SUPABASE_KEY
- **Açıklama**: Supabase veritabanı ve backend servisleri
- **Nereden Alınır**: [Supabase Project Settings](https://app.supabase.com/)
- **Format**:
  - URL: `https://your-project.supabase.co`
  - Key: `eyJ...`
- **Kullanım Alanı**: Veritabanı, authentication, storage

### SMTP_USER & SMTP_PASS
- **Açıklama**: Email gönderimi için SMTP yapılandırması
- **Nereden Alınır**: Email servis sağlayıcınız (Gmail, SendGrid, vb.)
- **Format**:
  - User: `email@domain.com`
  - Pass: SMTP şifreniz veya app password
- **Kullanım Alanı**: Bildirimler, email gönderimi

### CALENDLY_TOKEN
- **Açıklama**: Calendly entegrasyonu için API token
- **Nereden Alınır**: [Calendly Integrations](https://calendly.com/integrations/api_webhooks)
- **Format**: Personal access token
- **Kullanım Alanı**: Randevu yönetimi, takvim entegrasyonu

### WABA_360DIALOG_TOKEN
- **Açıklama**: WhatsApp Business API erişimi (360Dialog üzerinden)
- **Nereden Alınır**: [360Dialog Dashboard](https://hub.360dialog.com/)
- **Format**: Bearer token
- **Kullanım Alanı**: WhatsApp mesajlaşma, müşteri iletişimi

### VAPI_TOKEN
- **Açıklama**: Vapi AI voice agent servisi
- **Nereden Alınır**: [Vapi Dashboard](https://vapi.ai/dashboard)
- **Format**: API token
- **Kullanım Alanı**: Sesli AI asistan entegrasyonu

### STRIPE_KEY
- **Açıklama**: Stripe ödeme işlemleri için API key
- **Nereden Alınır**: [Stripe Dashboard](https://dashboard.stripe.com/apikeys)
- **Format**:
  - Test: `sk_test_...`
  - Production: `sk_live_...`
- **Kullanım Alanı**: Ödeme işlemleri, abonelik yönetimi

### DOCUSIGN_KEY
- **Açıklama**: DocuSign elektronik imza entegrasyonu
- **Nereden Alınır**: [DocuSign Admin](https://admindemo.docusign.com/)
- **Format**: Integration key
- **Kullanım Alanı**: Dijital imza, doküman yönetimi

## Güvenlik Notları

⚠️ **ÖNEMLİ GÜVENLİK UYARILARI:**

1. **Asla `.env` dosyasını git'e commit etmeyin!**
   - `.gitignore` dosyası bunu engellemek için yapılandırılmıştır

2. **Production ve development key'leri ayırın**
   - Test ortamı için test key'leri kullanın
   - Production için ayrı key'ler oluşturun

3. **Secret'ları güvenli saklayın**
   - Şifre yöneticisi kullanın
   - Ekip ile paylaşım için güvenli kanallar kullanın (1Password, LastPass, vb.)

4. **Deployment platformlarında secret yönetimi**
   - Vercel: Environment Variables bölümünden ekleyin
   - GitHub Actions: Repository Secrets kullanın
   - Docker: Secret management araçları kullanın

5. **Key rotation**
   - Düzenli olarak API key'leri yenileyin
   - Şüpheli aktivite durumunda hemen yenileyin

## Deployment Platformlarında Yapılandırma

### Vercel
```bash
vercel env add ANTHROPIC_API_KEY
# Her bir değişken için tekrarlayın
```

### GitHub Actions (Secrets)
1. Repository Settings > Secrets and variables > Actions
2. "New repository secret" butonuna tıklayın
3. Her bir değişkeni ekleyin

### Docker
```yaml
# docker-compose.yml
services:
  app:
    env_file:
      - .env
```

## Doğrulama

Environment variable'ların doğru yüklendiğini kontrol etmek için:

```bash
# Node.js/TypeScript
console.log(process.env.ANTHROPIC_API_KEY ? '✓ Loaded' : '✗ Missing')

# Python
import os
print('✓ Loaded' if os.getenv('ANTHROPIC_API_KEY') else '✗ Missing')
```

## Sorun Giderme

**Değişkenler yüklenmiyor mu?**
- `.env` dosyasının proje kök dizininde olduğundan emin olun
- Dosya adının tam olarak `.env` olduğunu kontrol edin (`.env.txt` değil)
- Satır sonlarında boşluk olmadığından emin olun
- Değerlerde tırnak işareti kullanıyorsanız, bunların doğru olduğundan emin olun

**Yardım ve Destek**
- Her servisin API dokümantasyonunu inceleyin
- Rate limit'ler ve kota kontrollerini yapın
- Test ortamında önce deneme yapın
