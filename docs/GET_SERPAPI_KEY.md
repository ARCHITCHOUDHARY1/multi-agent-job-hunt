# 🔑 Get SerpAPI Key (FREE) - Step by Step

## Why SerpAPI?

✅ **No web scraping** - uses official Google Jobs API  
✅ **Never gets blocked** - reliable data every time  
✅ **50+ job platforms** - Indeed, LinkedIn, Naukri, etc.  
✅ **Free tier**: 100 searches/month  
✅ **Fast**: Results in < 1 second  

## 🚀 Get Your Free API Key

### Step 1: Sign Up

1. Go to: **https://serpapi.com/**
2. Click **"Get Started Free"** or **"Sign Up"**
3. Sign up with:
   - Email & password, OR
   - Google account, OR
   - GitHub account

### Step 2: Get API Key

1. After signing up, go to: **https://serpapi.com/dashboard**
2. Your API key is shown at the top
3. Copy the API key (looks like: `abc123def456...`)

### Step 3: Add to Project

1. Open your `.env` file
2. Add the line:
   ```
   SERPAPI_KEY=your_api_key_here
   ```
3. Replace `your_api_key_here` with your actual key
4. Save the file

### Step 4: Test It

```bash
.venv\Scripts\python.exe test_phase2.py "Python Developer" "Bangalore"
```

Should see:
```
✅ Job Search Complete!
   Total jobs found: 25-50
   Platform: Google Jobs (via SerpAPI)
```

## 📊 Free Tier Limits

| Feature | Free Tier |
|---------|-----------|
| Searches/month | **100** |
| Results per search | Up to 100 |
| Platforms | All 50+ |
| Speed | < 1 second |
| Support | Community |

**100 searches = 100 job queries per month - plenty for personal use!**

## 💡 Optimize Your Usage

### Each Search Counts as 1 API Call

```python
# This uses 1 API call and gets 50 jobs from all platforms
scrape_jobs("Python Developer", "Bangalore", 
            platforms=["google_jobs"], 
            max_results_per_platform=50)
```

### Google Jobs Aggregates Everything

- Google Jobs includes: Indeed, LinkedIn, Naukri, Glassdoor, etc.
- **Use `platforms=["google_jobs"]` to search all at once**
- Don't need to search each platform separately!

### Save API Calls

```python
# DON'T DO THIS (uses 3 API calls):
scrape_jobs("Python", platforms=["indeed"])
scrape_jobs("Python", platforms=["linkedin"]) 
scrape_jobs("Python", platforms=["naukri"])

# DO THIS INSTEAD (uses 1 API call):
scrape_jobs("Python", platforms=["google_jobs"])  # Gets all!
```

## 🔍 Monitor Usage

Track your API usage at: **https://serpapi.com/dashboard**

You'll see:
- Searches used this month
- Searches remaining
- Reset date (1st of each month)

## ⚠️ Troubleshooting

### "SerpAPI key not configured"
**Fix:** Add `SERPAPI_KEY=your_key` to `.env` file

### "API limit exceeded"
**Fix:** You've used 100 searches this month
- Wait for monthly reset, OR
- Upgrade to paid plan ($50/month for 5000 searches)

### "Invalid API key"
**Fix:** 
1. Check key at https://serpapi.com/dashboard
2. Copy it exactly (no spaces)
3. Paste in `.env` file

### "No results found"
**Fix:** Try different query or check:
- Query is valid (e.g., "Python Developer" not "asdfgh")
- Location exists (e.g., "Bangalore" not "XYZ City")

## 🆓 Keep It Free

### Tips to Stay Under 100/month:

1. **Test wisely**: Don't run test repeatedly
2. **Use broad queries**: "Python Developer" better than "Senior Python Django Developer"
3. **Cache results**: Save jobs to database, query database instead of API
4. **Batch queries**: Get 50 jobs at once, not 10 jobs 5 times

### For Production:

If you need more:
- **Paid plan**: $50/month for 5,000 searches
- **Or**: Run Phase 2 once/day = 30 searches/month (well under limit!)

## ✅ Verification

After setup, verify it works:

```bash
# Run test
.venv\Scripts\python.exe test_phase2.py "Software Engineer" "Bangalore"
```

Expected:
```
🔍 Searching jobs via SerpAPI...
✅ Job Search Complete!
   Total jobs found: 25-50
   Platform: Google Jobs (via SerpAPI)
```

## 📚 Resources

- Dashboard: https://serpapi.com/dashboard
- Docs: https://serpapi.com/google-jobs-api
- Pricing: https://serpapi.com/pricing
- Support: https://serpapi.com/support

---

**That's it! Now you have reliable job data with zero blocking! 🎉**
