"""Application Agent - Draft resumes, cover letters, and send applications."""
from typing import List, Dict, Any, Optional
import logging
import json
from datetime import datetime

from langchain_core.prompts import ChatPromptTemplate

from backend.database.chroma.client import chroma_client
from backend.database.chroma.resume_store import get_llm, add_learning_to_personal
from backend.config.settings import settings

logger = logging.getLogger(__name__)


# Cover Letter Generation Prompt
COVER_LETTER_PROMPT = """You are an expert career coach writing a compelling cover letter.

**Candidate Profile:**
{personal_context}

**Job Details:**
Company: {company}
Position: {position}
Location: {location}
Job Description:
{job_description}

Write a professional, compelling cover letter that:
1. Shows genuine interest in the role and company
2. Highlights relevant skills and experiences from candidate's profile
3. Demonstrates how candidate can add value
4. Maintains professional but enthusiastic tone
5. Is concise (3-4 paragraphs, ~300 words)

Format as plain text (not JSON), with proper paragraphs.

Cover Letter:"""


# Resume Optimizer Prompt
RESUME_OPTIMIZER_PROMPT = """You are an ATS (Applicant Tracking System) expert and resume writer.

**Current Resume:**
{current_resume}

**Target Job Description:**
{job_description}

**Company:** {company}
**Position:** {position}

Rewrite the resume to be ATS-optimized for this specific job:

REQUIREMENTS:
1. Include keywords from the job description naturally
2. Quantify achievements with numbers/metrics where possible
3. Tailor experience descriptions to match job requirements
4. Keep the same factual information (don't fabricate)
5. Use action verbs (Led, Developed, Implemented, etc.)
6. Format in clean Markdown
7. Maintain professional structure

Return ONLY the optimized resume in Markdown format, starting with the name:"""


# Email Draft Prompt  
EMAIL_DRAFT_PROMPT = """Draft a professional job application email.

**To:** {recipient_email}
**Subject:** Application for {position} - {candidate_name}

**Job Details:**
Company: {company}
Position: {position}

**Attachments:** Resume, Cover Letter

Write a brief, professional email (3-4 sentences) that:
1. States purpose clearly
2. Mentions position applying for
3. References attachments
4. Expresses enthusiasm
5. Maintains professional tone

Return plain text email body only:"""


def generate_cover_letter(
    job: Dict[str, Any],
    user_id: str = "default_user"
) -> str:
    """Generate personalized cover letter for a job."""
    logger.info(f"✍️ Generating cover letter for: {job.get('title')} at {job.get('company')}")
    
    query = f"my skills and experience relevant to {job.get('title')}"
    personal_results = chroma_client.query_personal(query, n_results=5)
    personal_context = "\n".join(personal_results['documents'][0]) if personal_results['documents'][0] else "No profile data"
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(COVER_LETTER_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "personal_context": personal_context[:1500],
        "company": job.get('company', 'Unknown Company'),
        "position": job.get('title', 'Unknown Position'),
        "location": job.get('location', ''),
        "job_description": job.get('description', '')[:1000]
    })
    
    cover_letter = response.content.strip()
    logger.info(f"✅ Generated cover letter ({len(cover_letter)} chars)")
    
    return cover_letter


def optimize_resume_for_job(
    job: Dict[str, Any],
    user_id: str = "default_user"
) -> str:
    """Optimize resume for specific job (ATS-friendly)."""
    logger.info(f"📝 Optimizing resume for: {job.get('title')} at {job.get('company')}")
    
    resume_results = chroma_client.query_personal("resume full text", n_results=1)
    current_resume = resume_results['documents'][0][0] if resume_results['documents'][0] else "No resume found"
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(RESUME_OPTIMIZER_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "current_resume": current_resume[:3000],
        "job_description": job.get('description', '')[:1000],
        "company": job.get('company', ''),
        "position": job.get('title', '')
    })
    
    optimized_resume = response.content.strip()
    
    if "```markdown" in optimized_resume:
        optimized_resume = optimized_resume.split("```markdown")[1].split("```")[0].strip()
    elif "```" in optimized_resume:
        optimized_resume = optimized_resume.split("```")[1].split("```")[0].strip()
    
    logger.info(f"✅ Optimized resume ({len(optimized_resume)} chars)")
    
    return optimized_resume


def draft_application_email(
    job: Dict[str, Any],
    candidate_name: str,
    recipient_email: str = "hr@company.com"
) -> str:
    """Draft professional application email."""
    logger.info(f"📧 Drafting application email for: {job.get('title')}")
    
    llm = get_llm()
    prompt = ChatPromptTemplate.from_template(EMAIL_DRAFT_PROMPT)
    chain = prompt | llm
    
    response = chain.invoke({
        "recipient_email": recipient_email,
        "position": job.get('title', 'Position'),
        "candidate_name": candidate_name,
        "company": job.get('company', 'Company')
    })
    
    email_body = response.content.strip()
    logger.info(f"✅ Drafted email ({len(email_body)} chars)")
    
    return email_body


def create_application_package(
    job: Dict[str, Any],
    candidate_name: str = "Candidate",
    recipient_email: str = "hr@company.com",
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Create complete application package (resume + cover letter + email)."""
    logger.info(f"📦 Creating application package for: {job.get('title')} at {job.get('company')}")
    
    try:
        cover_letter = generate_cover_letter(job, user_id)
        optimized_resume = optimize_resume_for_job(job, user_id)
        email_body = draft_application_email(job, candidate_name, recipient_email)
        
        package = {
            "status": "draft",
            "job": {
                "title": job.get('title'),
                "company": job.get('company'),
                "location": job.get('location'),
                "url": job.get('url'),
                "platform": job.get('platform')
            },
            "cover_letter": cover_letter,
            "optimized_resume": optimized_resume,
            "email": {
                "to": recipient_email,
                "subject": f"Application for {job.get('title')} - {candidate_name}",
                "body": email_body
            },
            "created_at": datetime.now().isoformat(),
            "user_id": user_id
        }
        
        logger.info(f"✅ Application package created successfully")
        return package
        
    except Exception as e:
        logger.error(f"❌ Failed to create application package: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


def review_and_approve(package: Dict[str, Any]) -> Dict[str, Any]:
    """Human-in-the-loop: Review and approve application."""
    logger.info("👤 Human review required")
    
    print("\n" + "="*70)
    print("📋 APPLICATION REVIEW")
    print("="*70 + "\n")
    
    print(f"Job: {package['job']['title']} at {package['job']['company']}")
    print(f"Location: {package['job']['location']}")
    print(f"Platform: {package['job']['platform']}\n")
    
    print("="*70)
    print("📧 EMAIL DRAFT")
    print("="*70)
    print(f"To: {package['email']['to']}")
    print(f"Subject: {package['email']['subject']}")
    print(f"\n{package['email']['body']}\n")
    
    print("="*70)
    print("📄 COVER LETTER (first 300 chars)")
    print("="*70)
    print(package['cover_letter'][:300] + "...\n")
    
    print("="*70)
    print("📝 OPTIMIZED RESUME (first 500 chars)")
    print("="*70)
    print(package['optimized_resume'][:500] + "...\n")
    
    print("✅ Application package is ready for review")
    print("   In production: User would approve/reject/edit here\n")
    
    package['status'] = 'approved'
    package['approved_at'] = datetime.now().isoformat()
    
    return package


def send_application(
    package: Dict[str, Any],
    user_id: str = "default_user"
) -> Dict[str, Any]:
    """Send application (simulated)."""
    if package.get('status') != 'approved':
        logger.error("❌ Cannot send unapproved application")
        return {"status": "error", "message": "Application not approved"}
    
    logger.info(f"📤 Sending application to: {package['email']['to']}")
    
    application_record = (
        f"Application Sent - {package['job']['title']} at {package['job']['company']}\n"
        f"Date: {datetime.now().strftime('%Y-%m-%d')}\n"
        f"Status: Sent\n"
        f"Platform: {package['job']['platform']}\n"
        f"URL: {package['job'].get('url', 'N/A')}"
    )
    
    add_learning_to_personal(
        application_record,
        category="job_application",
        user_id=user_id
    )
    
    package['status'] = 'sent'
    package['sent_at'] = datetime.now().isoformat()
    
    logger.info(f"✅ Application sent successfully (simulated)")
    
    return {
        "status": "sent",
        "job": package['job']['title'],
        "company": package['job']['company'],
        "sent_at": package['sent_at']
    }


def get_application_history(user_id: str = "default_user") -> List[Dict[str, Any]]:
    """Get history of sent applications."""
    results = chroma_client.query_personal(
        "job application sent",
        n_results=20
    )
    
    applications = []
    if results['documents'][0]:
        for doc, metadata in zip(results['documents'][0], results['metadatas'][0]):
            applications.append({
                "record": doc,
                "category": metadata.get('category'),
                "timestamp": metadata.get('timestamp')
            })
    
    logger.info(f"📊 Found {len(applications)} applications in history")
    return applications
