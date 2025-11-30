# 🆓 FREE LLM API Setup Guide

This project uses **100% FREE** LLM APIs. No paid services required!

## 🎯 Best Option: Groq (Recommended)

**Why Groq?**
- ✅ Completely FREE
- ✅ Very fast (optimized hardware)
- ✅ Generous rate limits
- ✅ Supports powerful models (Llama 3, Mixtral, Gemma)

**Get Your Free API Key:**

1. Go to https://console.groq.com/
2. Sign up with Google/GitHub (free, no credit card needed)
3. Click "API Keys" in left sidebar
4. Click "Create API Key"
5. Copy the key (starts with `gsk_...`)
6. Add to your `.env` file:
   ```bash
   GROQ_API_KEY=gsk_your_key_here
   ```

**That's it!** You're ready to use the system.

---

## 🔄 Alternative Free Options

### Option 2: Together AI

**Features:**
- FREE tier with good limits
- Many model choices
- Decent speed

**Setup:**
1. Go to https://api.together.xyz/
2. Sign up (free)
3. Go to Settings → API Keys
4. Create new key
5. Add to `.env`:
   ```bash
   TOGETHER_API_KEY=your_key_here
   ```

---

### Option 3: Hugging Face

**Features:**
- FREE inference API
- Access to 1000s of models
- Community-driven

**Setup:**
1. Go to https://huggingface.co/
2. Sign up (free)
3. Go to Settings → Access Tokens
4. Create "Read" token
5. Add to `.env`:
   ```bash
   HUGGINGFACE_API_KEY=hf_your_token_here
   ```

---

## ⚡ Which One Should I Use?

| Provider | Speed | Reliability | Rate Limits | Recommendation |
|----------|-------|-------------|-------------|----------------|
| **Groq** | ⚡⚡⚡ Very Fast | ✅ Excellent | 🎯 Generous | **✅ USE THIS** |
| Together AI | ⚡⚡ Fast | ✅ Good | 🎯 Good | ⭐ Good alternative |
| Hugging Face | ⚡ Slower | ⚠️ Variable | 🎯 Limited | Backup option |

**Recommendation: Use Groq!** It's the fastest and most reliable free option.

---

## 📋 Quick Setup Checklist

```bash
# 1. Get Groq API key from https://console.groq.com/keys

# 2. Add to .env file
GROQ_API_KEY=gsk_your_actual_key_here

# 3. Test it
python test_phase1.py path/to/resume.pdf
```

---

## 🔧 How the System Chooses LLM

The system tries in this order:
1. **Groq** (if `GROQ_API_KEY` is set) ← Primary
2. **Together AI** (if `TOGETHER_API_KEY` is set) ← Fallback 1
3. **Hugging Face** (if `HUGGINGFACE_API_KEY` is set) ← Fallback 2
4. **Error** if none are configured

You only need to set **ONE** API key!

---

## 💡 Pro Tips

**Rate Limits:**
- Groq free tier: ~30 requests/minute (plenty for this project)
- If you hit limits, add a 2-second delay or use multiple keys

**Best Models:**
- Groq: `mixtral-8x7b-32768` (default, very good)
- Together: `Mixtral-8x7B-Instruct-v0.1`
- HuggingFace: `Mistral-7B-Instruct-v0.2`

**Cost:**
All are **100% FREE** for personal use! No credit card required.

---

## ❓ Troubleshooting

**"No LLM API key configured"**
→ Add one of the API keys to your `.env` file

**"Rate limit exceeded"**
→ Wait 1 minute and try again, or use a different provider

**"API key invalid"**
→ Double-check you copied the full key correctly

**"Import error for langchain_groq"**
→ Run `pip install -r requirements.txt` again

---

## 🎉 Summary

**Just use Groq!**
- Sign up at https://console.groq.com/
- Get free API key
- Add `GROQ_API_KEY=gsk_...` to `.env`
- Done!

No paid services, no credit cards, 100% free forever! 🚀
