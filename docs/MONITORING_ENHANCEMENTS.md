# 🔍 Monitoring & Auto-Healing Enhancements

## ✅ Status: COMPLETE & TESTED

All requested monitoring enhancements have been implemented and thoroughly tested.

---

## 🎯 Features Implemented

### 1. **Agent Decision Logging** ✅
Every agent decision is now logged with comprehensive metadata:

```python
from src.monitoring import log_agent_decision

log_agent_decision(
    agent_name="JobMatcher",
    workflow="job_matching",
    decision="Matched 5 jobs with confidence > 80%",
    confidence=0.85,
    inputs={"query": "Python Developer"},
    outputs={"matched_jobs": 5},
    success=True,
    duration_ms=1250.5
)
```

**Logged Data:**
- ✅ Agent name and workflow
- ✅ Decision description
- ✅ Confidence score (0.0-1.0)
- ✅ Input parameters
- ✅ Output results
- ✅ Success/failure status
- ✅ Execution duration
- ✅ Error details (if failed)
- ✅ Retry attempts
- ✅ ISO timestamp

**Storage:** `data/agent_decisions.json`

---

### 2. **Failure Counter Per Workflow** ✅
Comprehensive failure tracking per workflow, agent, and error type:

```python
from src.monitoring import increment_failure_counter

increment_failure_counter(
    workflow="job_matching",
    agent_name="JobMatcher",
    error_type="timeout"
)
```

**Tracked Metrics:**
- ✅ Total failures per workflow
- ✅ Failures by agent
- ✅ Failures by error type (timeout, connection, api_error, llm_error, validation, permission)
- ✅ First and last failure timestamps
- ✅ Failure trends over time

**Storage:** `data/failure_counters.json`

---

### 3. **Auto-Retry with Confidence Threshold** ✅
Automatic retry when LLM confidence is below threshold or on failure:

**Configuration:**
```python
RETRY_CONFIG = {
    "max_retries": 1,              # Auto retry once
    "confidence_threshold": 0.7,   # Retry if confidence < 70%
    "backoff_seconds": 2,          # Wait 2s before retry
    "retry_enabled": True
}
```

**Retry Logic:**
- ✅ Retries if confidence < 70%
- ✅ Retries on exception
- ✅ Maximum 1 retry per execution
- ✅ 2-second backoff between retries
- ✅ Logs retry attempts

**Usage:**
```python
from src.monitoring import execute_with_monitoring

result = execute_with_monitoring(
    func=my_llm_function,
    agent_name="JobMatcher",
    workflow="job_matching",
    inputs={"query": "Python"},
    confidence_calculator=lambda r: r.get("confidence", 0)
)
# Automatically retries if confidence < 70% or on failure
```

---

### 4. **Incident Recording with Severity** ✅
Track and manage incidents with severity levels:

```python
from src.monitoring import record_incident

record_incident(
    workflow="job_matching",
    agent_name="JobMatcher",
    severity="critical",  # low, medium, high, critical
    title="ChromaDB connection lost",
    description="Lost connection to vector database during search",
    error="ConnectionError: ChromaDB unreachable",
    context={"retry_attempts": 3},
    resolution="Restarted ChromaDB service and reconnected"
)
```

**Severity Levels:**
- 🟢 **Low:** Warnings, non-critical issues
- 🟡 **Medium:** Issues that may impact performance
- 🟠 **High:** Significant issues requiring attention
- 🔴 **Critical:** System-critical failures

**Tracked Data:**
- ✅ Incident ID (auto-generated)
- ✅ Workflow and agent
- ✅ Severity level
- ✅ Title and description
- ✅ Error details
- ✅ Contextual data
- ✅ Resolution notes
- ✅ Status (open/resolved)
- ✅ Creation and resolution timestamps
- ✅ Failure count

**Storage:** `data/incidents.json` + `monitoring_solutions.json`

---

## 📊 Health Reporting

### Comprehensive System Health
```python
from src.monitoring import monitoring_agent

health = monitoring_agent.get_health_report()
```

**Health Report Includes:**

1. **API Metrics:**
   - Total API calls
   - Success rate
   - Error rate

2. **Agent Metrics:**
   - Total decisions logged
   - Success rate
   - Average confidence
   - Low confidence count

3. **Retry Statistics:**
   - Total retries
   - Retry enabled status
   - Confidence threshold
   - Max retries allowed

4. **Incident Summary:**
   - Total incidents
   - Open incidents
   - Critical incidents
   - Recent incidents (last 24h)

5. **Workflow Metrics:**
   - Failures per workflow
   - Last failure timestamp

6. **Overall System Status:**
   - ✅ `healthy` (no issues)
   - ⚠️ `degraded` (some issues)
   - 🔴 `critical` (critical issues)

---

## 🧪 Testing Results

All features tested successfully with `test_monitoring.py`:

### Test Results:
✅ **Test 1:** Agent Decision Logging (4 decisions logged)  
✅ **Test 2:** Incident Recording (4 incidents with all severity levels)  
✅ **Test 3:** Workflow Health Metrics (3 workflows tracked)  
✅ **Test 4:** Failure Statistics (comprehensive stats)  
✅ **Test 5:** Auto-Retry on Exception (successful retry)  
✅ **Test 6:** Auto-Retry on Low Confidence (successful retry)  
✅ **Test 7:** Comprehensive Health Report (full system health)

### Generated Files:
- ✅ `data/agent_decisions.json` - 8 decisions logged
- ✅ `data/incidents.json` - 4 incidents recorded
- ✅ `data/failure_counters.json` - 2 workflows tracked
- ✅ `monitoring_solutions.json` - Solutions database

---

## 🚀 Usage Examples

### Example 1: Log Agent Decision
```python
from src.monitoring import log_agent_decision

log_agent_decision(
    agent_name="ResumeAnalyzer",
    workflow="resume_analysis",
    decision="Extracted skills and experience",
    confidence=0.92,
    inputs={"resume_text": "Sample resume..."},
    outputs={"skills": ["Python", "FastAPI"], "experience_years": 5},
    success=True,
    duration_ms=850.3
)
```

### Example 2: Execute with Auto-Retry
```python
from src.monitoring import execute_with_monitoring

def scrape_jobs(query: str, platform: str):
    # Your scraping logic
    return {"jobs": [...], "confidence": 0.85}

result = execute_with_monitoring(
    func=scrape_jobs,
    agent_name="JobScraper",
    workflow="job_scraping",
    inputs={"query": "Python", "platform": "LinkedIn"},
    confidence_calculator=lambda r: r.get("confidence", 0)
)
# Automatically retries if confidence < 70% or on exception
```

### Example 3: Record Critical Incident
```python
from src.monitoring import record_incident

record_incident(
    workflow="job_matching",
    agent_name="JobMatcher",
    severity="critical",
    title="Vector database unreachable",
    description="ChromaDB connection failed during job matching",
    error="ConnectionError: Connection refused on port 8000",
    context={"retry_attempts": 3, "timeout_ms": 5000},
    resolution="Restarted ChromaDB container"
)
```

### Example 4: Get Workflow Health
```python
from src.monitoring import get_workflow_health

health = get_workflow_health("job_matching")
print(f"Total failures: {health['total_failures']}")
print(f"Success rate: {health['success_rate']}%")
print(f"Avg confidence: {health['avg_confidence']}")
```

### Example 5: Track Failures
```python
from src.monitoring import increment_failure_counter

increment_failure_counter(
    workflow="application_generation",
    agent_name="CoverLetterWriter",
    error_type="llm_error"
)
```

---

## 📈 Monitoring Dashboard Integration

### Future Integration with Flower Dashboard:
When Redis is installed and Celery workers are running, you can view:
- Real-time task execution
- Worker performance
- Queue depths
- Task success/failure rates

**Access Flower:** http://localhost:5555  
**Startup:** `.\start_celery_workers.ps1`

---

## 🔧 Configuration

### Retry Policy Configuration
Edit `src/monitoring.py`:

```python
RETRY_CONFIG = {
    "max_retries": 1,              # Number of retries
    "confidence_threshold": 0.7,   # Confidence threshold
    "backoff_seconds": 2,          # Delay between retries
    "retry_enabled": True          # Enable/disable retries
}
```

### Data Storage Paths
```python
DECISIONS_LOG = "data/agent_decisions.json"
INCIDENTS_DB = "data/incidents.json"
FAILURE_COUNTERS_DB = "data/failure_counters.json"
```

---

## 📝 Next Steps

1. **Optional:** Install Redis for full Celery integration
   - See `docs/REDIS_SETUP.md`
   - Start workers: `.\start_celery_workers.ps1`
   - Access Flower: http://localhost:5555

2. **Integration Testing:**
   - Combine monitoring with background tasks
   - Test WebSocket progress + decision logging
   - Verify auto-retry in production scenarios

3. **Production Deployment:**
   - Configure alerting based on incident severity
   - Set up automated incident resolution
   - Monitor confidence trends over time
   - Adjust retry thresholds based on metrics

---

## 🎉 Summary

All requested monitoring enhancements are **COMPLETE** and **TESTED**:

✅ Log every agent decision (with confidence tracking)  
✅ Maintain failure counter per workflow  
✅ Auto retry once if LLM confidence < threshold  
✅ Save incident data to monitoring_solutions.json  
✅ Comprehensive health reporting  
✅ Auto-retry wrapper for easy integration  
✅ Full test coverage

**Test Command:** `python test_monitoring.py`  
**All Tests:** ✅ PASSING

---

*Generated: 2025-11-21*  
*Multi-Agent Job Hunt System v2.5*
