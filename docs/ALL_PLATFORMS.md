# 🌐 ALL Job Platforms Supported via SerpAPI

## ✅ **50+ Platforms, 1 API Call!**

SerpAPI's Google Jobs aggregates data from **50+ job platforms** worldwide. You get jobs from ALL of them in a single search!

## 🎯 **Major Platforms Included**

### 🇮🇳 **India-Focused**
- ✅ **Naukri.com** - #1 in India
- ✅ **TimesJobs**
- ✅ **Shine.com**
- ✅ **Foundit (Monster India)**
- ✅ **Internshala**
- ✅ **Freshersworld**

### 🌍 **Global Platforms**
- ✅ **Indeed** - World's largest job site
- ✅ **LinkedIn Jobs** - Professional network
- ✅ **Glassdoor** - Jobs + company reviews
- ✅ **Monster** - Global job board
- ✅ **ZipRecruiter** - AI-powered matching
- ✅ **CareerBuilder** - Large US job board
- ✅ **SimplyHired** - Job aggregator
- ✅ **Dice** - Tech jobs
- ✅ **AngelList** - Startup jobs
- ✅ **Stack Overflow Jobs** - Developer jobs

### 🏢 **Company Career Pages**
- ✅ **Google Careers**
- ✅ **Microsoft Careers**
- ✅ **Amazon Jobs**
- ✅ **Meta Careers**
- ✅ **Apple Jobs**
- ✅ And 1000s more company sites!

### 📱 **Specialty Platforms**
- ✅ **Remote.co** - Remote jobs
- ✅ **We Work Remotely**
- ✅ **FlexJobs** - Flexible jobs
- ✅ **Upwork** - Freelance
- ✅ **Freelancer**
- ✅ **Toptal** - Top 3% talent

## 🚀 **Usage Examples**

### Get Jobs from ALL Platforms (Recommended!)
```python
from src.agents.scraper_agent import scrape_jobs

# Single API call gets jobs from 50+ platforms!
result = scrape_jobs(
    query="Python Developer",
    location="Bangalore, India",
    platforms=["all"],  # or ["google_jobs"]
    max_results_per_platform=50
)

print(f"Found {result['total_jobs_scraped']} jobs")
print(f"Platform breakdown: {result['platform_breakdown']}")
```

**Output Example:**
```
Found 48 jobs
Platform breakdown:
  - Indeed: 15 jobs
  - LinkedIn: 12 jobs
  - Naukri: 10 jobs
  - Glassdoor: 6 jobs
  - Monster: 3 jobs
  - ZipRecruiter: 2 jobs
```

### Search Specific Platform Only
```python
# If you need ONLY Indeed jobs (uses 1 API call)
result = scrape_jobs(
    query="Machine Learning",
    location="Remote",
    platforms=["indeed"],
    max_results_per_platform=30
)
```

### Search Multiple Specific Platforms
```python
# Search 3 platforms (uses 3 API calls - less efficient)
result = scrape_jobs(
    query="Data Scientist",
    location="Hyderabad, India",
    platforms=["indeed", "linkedin", "naukri"],
    max_results_per_platform=20
)
```

## 📊 **What Data You Get**

Each job includes:

```python
{
    "title": "Senior Python Developer",
    "company": "Tech Solutions Pvt Ltd",
    "location": "Bangalore, Karnataka, India",
    "description": "Full job description with requirements...",
    "url": "https://apply-link.com/job/123",
    "salary": "15-25 LPA",
    "job_type": "Full-time",
    "posted_date": "3 days ago",
    "platform": "Naukri",  # Auto-detected!
    "via": "via Naukri.com",
    
    # Enhanced fields:
    "requirements": [
        "5+ years Python experience",
        "Strong understanding of Django/Flask",
        "Experience with AWS/Azure"
    ],
    "qualifications": [
        "Bachelor's degree in CS",
        "Experience with microservices"
    ],
    "responsibilities": [
        "Design and develop scalable applications",
        "Collaborate with cross-functional teams"
    ],
    "scraped_at": "2025-11-20T22:45:00"
}
```

## 🎯 **Platform Detection**

The system automatically detects which platform each job came from:

| Platform | Detection |
|----------|-----------|
| Indeed | ✅ Automatic |
| LinkedIn | ✅ Automatic |
| Naukri | ✅ Automatic |
| Glassdoor | ✅ Automatic |
| Monster | ✅ Automatic |
| ZipRecruiter | ✅ Automatic |
| Others | ✅ Via field shows source |

## 💡 **Best Practices**

### 1. Use "all" Platform (Most Efficient)
```python
# ✅ GOOD - 1 API call, 50+ platforms
scrape_jobs("Python", "Bangalore", platforms=["all"])

# ❌ LESS EFFICIENT - 3 API calls, 3 platforms
scrape_jobs("Python", "Bangalore", platforms=["indeed", "linkedin", "naukri"])
```

### 2. Location Matters
```python
# India-specific
scrape_jobs("SDE", "Bangalore, India")
scrape_jobs("Data Analyst", "Hyderabad, India")

# Global remote
scrape_jobs("Frontend Developer", "Remote")

# US locations
scrape_jobs("Software Engineer", "San Francisco, CA, USA")
```

### 3. Query Optimization
```python
# ✅ GOOD - Broad, gets many results
scrape_jobs("Python Developer", "Bangalore")

# ⚠️ TOO SPECIFIC - May get few results  
scrape_jobs("Senior Python Django Developer with 5 years AWS experience", "Bangalore")

# ✅ BETTER - Add specifics in description filter later
scrape_jobs("Python Developer", "Bangalore")
# Then filter results for "Django" and "AWS"
```

## 📈 **Coverage by Region**

| Region | Top Platforms | Coverage |
|--------|--------------|----------|
| **India** | Naukri, LinkedIn, Indeed, TimesJobs | ⭐⭐⭐⭐⭐ Excellent |
| **USA** | Indeed, LinkedIn, Monster, Dice | ⭐⭐⭐⭐⭐ Excellent |
| **Europe** | Indeed, LinkedIn, StepStone | ⭐⭐⭐⭐ Very Good |
| **Remote** | All platforms | ⭐⭐⭐⭐⭐ Excellent |
| **Asia** | LinkedIn, Indeed, JobsDB | ⭐⭐⭐⭐ Very Good |

## 🔢 **API Usage Optimization**

### Free Tier: 100 Searches/Month

**Each search = 1 API call:**

- `platforms=["all"]` → **1 call** → 50+ platforms ✅
- `platforms=["indeed"]` → **1 call** → Indeed only
- `platforms=["indeed", "linkedin", "naukri"]` → **3 calls** ⚠️

**Monthly Plan Example:**
```
Week 1: 10 searches (different queries/locations)
Week 2: 10 searches
Week 3: 10 searches
Week 4: 10 searches
---
Total: 40 searches/month (well under 100 limit!)
```

## 🎯 **Real-World Examples**

### Fresher Jobs (India)
```python
scrape_jobs("Fresher Software Developer", "Bangalore, India")
scrape_jobs("Entry Level Python", "Pune, India") 
scrape_jobs("Graduate Trainee", "Delhi, India")
```

### Experienced (India)
```python
scrape_jobs("Senior SDE", "Bangalore, India")
scrape_jobs("Tech Lead Python", "Hyderabad, India")
scrape_jobs("Staff Engineer", "Mumbai, India")
```

### Remote Jobs
```python
scrape_jobs("Remote Python Developer", "Remote")
scrape_jobs("Full Stack Remote", "Remote")
scrape_jobs("Data Scientist Remote", "Remote")
```

### Specialized Roles
```python
scrape_jobs("Machine Learning Engineer", "Bangalore, India")
scrape_jobs("DevOps Engineer", "Hyderabad, India")
scrape_jobs("Cloud Architect AWS", "Remote")
```

## ✅ **Verification**

After setup, test extraction from all platforms:

```bash
.venv\Scripts\python.exe test_phase2.py "Software Engineer" "Bangalore, India"
```

Expected output:
```
🔍 Searching ALL platforms via Google Jobs...
✅ Found 50 jobs from 8 platforms
   - Indeed: 18 jobs
   - LinkedIn: 15 jobs
   - Naukri: 10 jobs
   - Glassdoor: 4 jobs
   - Monster: 2 jobs
   - ZipRecruiter: 1 job
```

## 📚 **Platform Documentation**

- SerpAPI Google Jobs: https://serpapi.com/google-jobs-api
- Supported Locations: https://serpapi.com/google-jobs-api#api-parameters-location
- All Parameters: https://serpapi.com/google-jobs-api#api-parameters

## 🎉 **Summary**

✅ **50+ platforms** in 1 search  
✅ **Indeed, LinkedIn, Naukri, Glassdoor** and more  
✅ **Global coverage** (India, USA, Europe, Asia)  
✅ **Automatic platform detection**  
✅ **Enhanced job data** (requirements, qualifications)  
✅ **Free tier**: 100 searches/month  
✅ **1 API call** gets ALL platforms!  

**Start extracting from all platforms now:**
```python
from src.agents.scraper_agent import scrape_jobs
result = scrape_jobs("Your Role", "Your Location", platforms=["all"])
```
