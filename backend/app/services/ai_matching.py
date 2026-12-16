import json
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

# Optional imports - handle gracefully if not installed
try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

try:
    import google.generativeai as genai
except ImportError:
    genai = None

# Use settings for proper .env loading
from app.core.config import settings


class AIMatchingService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if OpenAI and settings.OPENAI_API_KEY else None
        self.anthropic_client = Anthropic(api_key=settings.ANTHROPIC_API_KEY) if Anthropic and settings.ANTHROPIC_API_KEY else None
        if genai and settings.GOOGLE_API_KEY:
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self.gemini_model = genai.GenerativeModel("gemini-1.5-pro")
        else:
            self.gemini_model = None
        
        # NVIDIA Nemotron (OpenAI-compatible API)
        self.nvidia_api_key = settings.NVIDIA_API_KEY
        self.nvidia_base_url = settings.NVIDIA_BASE_URL
        self.nvidia_client = OpenAI(
            api_key=self.nvidia_api_key,
            base_url=self.nvidia_base_url
        ) if OpenAI and self.nvidia_api_key else None
        self.nvidia_model = settings.NVIDIA_MODEL
        
        # OpenRouter (Free models fallback)
        self.openrouter_api_key = settings.OPENROUTER_API_KEY
        self.openrouter_client = OpenAI(
            api_key=self.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1"
        ) if OpenAI and self.openrouter_api_key else None
        self.openrouter_model = os.getenv("OPENROUTER_MODEL", "google/gemma-4-31b-it:free")
    
    async def calculate_match_score(
        self,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any],
        preferences: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        prompt = self._build_matching_prompt(resume_data, job_data, preferences)
        
        try:
            if self.nvidia_client:
                return await self._match_with_nvidia(prompt)
            elif self.openai_client:
                return await self._match_with_openai(prompt)
            elif self.anthropic_client:
                return await self._match_with_anthropic(prompt)
            elif self.gemini_model:
                return await self._match_with_gemini(prompt)
            elif self.openrouter_client:
                return await self._match_with_openrouter(prompt)
            else:
                return self._fallback_matching(resume_data, job_data)
        except Exception as e:
            return self._fallback_matching(resume_data, job_data)
    
    def _build_matching_prompt(
        self,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any],
        preferences: Optional[Dict[str, Any]] = None
    ) -> str:
        resume_summary = f"""
RESUME:
Name: {resume_data.get('name', 'N/A')}
Current Role: {resume_data.get('current_role', 'N/A')}
Experience: {resume_data.get('experience_years', 'N/A')} years
Skills: {', '.join(resume_data.get('skills', [])[:30])}
Experience: {json.dumps(resume_data.get('experience', [])[:3], indent=2)}
Education: {json.dumps(resume_data.get('education', [])[:2], indent=2)}
Projects: {json.dumps(resume_data.get('projects', [])[:2], indent=2)}
"""
        
        job_summary = f"""
JOB POSTING:
Title: {job_data.get('title', 'N/A')}
Company: {job_data.get('company', 'N/A')}
Location: {job_data.get('location', 'N/A')} {'(Remote)' if job_data.get('is_remote') else ''}
Experience Level: {job_data.get('experience_level', 'N/A')}
Job Type: {job_data.get('job_type', 'N/A')}
Salary: {job_data.get('salary_min', 'N/A')} - {job_data.get('salary_max', 'N/A')} {job_data.get('salary_currency', 'USD')}
Description: {job_data.get('description', 'N/A')[:2000]}
Requirements: {job_data.get('requirements', 'N/A')[:1500]}
Skills: {', '.join(job_data.get('skills', [])[:20])}
"""
        
        preferences_text = ""
        if preferences:
            preferences_text = f"""
USER PREFERENCES:
Desired Titles: {preferences.get('desired_titles', [])}
Required Skills: {preferences.get('required_skills', [])}
Preferred Skills: {preferences.get('preferred_skills', [])}
Excluded Skills: {preferences.get('excluded_skills', [])}
Locations: {preferences.get('locations', [])}
Remote Preference: {preferences.get('remote_preference', 'any')}
Min Salary: {preferences.get('min_salary', 'N/A')}
Max Salary: {preferences.get('max_salary', 'N/A')}
Min Match Score: {preferences.get('min_match_score', 0.65)}
"""
        
        return f"""You are an expert technical recruiter and career coach. Analyze the match between this resume and job posting.

{resume_summary}

{job_summary}

{preferences_text}

Provide a detailed match analysis in JSON format:
{{
    "match_score": 0.0-1.0,
    "match_reasons": ["specific reason 1", "specific reason 2", ...],
    "skill_gaps": ["missing skill 1", "missing skill 2", ...],
    "experience_match": true/false,
    "location_match": true/false,
    "salary_match": true/false,
    "recommendation": "strongly_recommend|recommend|consider|not_recommended",
    "detailed_analysis": {{
        "skills_alignment": "detailed analysis of skill match",
        "experience_alignment": "detailed analysis of experience match",
        "culture_fit": "analysis of company/role fit",
        "growth_potential": "analysis of career growth opportunity",
        "red_flags": ["any concerns"]
    }}
}}

Be precise and honest. A score of 0.8+ means strong match, 0.6-0.8 good match, 0.4-0.6 moderate, below 0.4 weak."""
    
    async def _match_with_openai(self, prompt: str) -> Dict[str, Any]:
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are an expert technical recruiter. Provide precise, honest match analysis in valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
            max_tokens=2000
        )
        return json.loads(response.choices[0].message.content)
    
    async def _match_with_anthropic(self, prompt: str) -> Dict[str, Any]:
        response = self.anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            temperature=0.3,
            system="You are an expert technical recruiter. Provide precise, honest match analysis in valid JSON only.",
            messages=[{"role": "user", "content": prompt}]
        )
        return json.loads(response.content[0].text)
    
    async def _match_with_gemini(self, prompt: str) -> Dict[str, Any]:
        response = self.gemini_model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.3,
                response_mime_type="application/json"
            )
        )
        return json.loads(response.text)
    
    async def _match_with_nvidia(self, prompt: str) -> Dict[str, Any]:
        response = self.nvidia_client.chat.completions.create(
            model=self.nvidia_model,
            messages=[
                {"role": "system", "content": "You are an expert technical recruiter. Provide precise, honest match analysis in valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
            max_tokens=2000
        )
        return json.loads(response.choices[0].message.content)
    
    async def _match_with_openrouter(self, prompt: str) -> Dict[str, Any]:
        response = self.openrouter_client.chat.completions.create(
            model=self.openrouter_model,
            messages=[
                {"role": "system", "content": "You are an expert technical recruiter. Provide precise, honest match analysis in valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
            max_tokens=2000
        )
        return json.loads(response.choices[0].message.content)
    
    def _fallback_matching(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        resume_skills = set(s.lower() for s in resume_data.get("skills", []))
        job_skills = set(s.lower() for s in job_data.get("skills", []))
        
        if not job_skills:
            skill_match = 0.5
        else:
            skill_match = len(resume_skills & job_skills) / len(job_skills)
        
        exp_years = resume_data.get("experience_years", 0) or 0
        exp_match = min(exp_years / 5, 1.0) if exp_years > 0 else 0.5
        
        match_score = (skill_match * 0.7) + (exp_match * 0.3)
        
        missing_skills = list(job_skills - resume_skills)[:10]
        
        return {
            "match_score": round(match_score, 2),
            "match_reasons": [
                f"Skill overlap: {len(resume_skills & job_skills)}/{len(job_skills)} required skills" if job_skills else "Skills extracted from job description",
                f"Experience: {exp_years} years" if exp_years else "Experience level not specified"
            ],
            "skill_gaps": missing_skills,
            "experience_match": exp_years >= 2,
            "location_match": True,
            "salary_match": True,
            "recommendation": "recommend" if match_score >= 0.65 else "consider" if match_score >= 0.4 else "not_recommended",
            "detailed_analysis": {
                "skills_alignment": f"Matched {len(resume_skills & job_skills)} out of {len(job_skills)} required skills",
                "experience_alignment": f"Candidate has {exp_years} years of experience",
                "culture_fit": "Unable to assess without company research",
                "growth_potential": "Depends on company structure and role scope",
                "red_flags": [] if match_score >= 0.5 else ["Low skill match", "Experience gap"]
            }
        }
    
    async def answer_screening_question(
        self,
        question: str,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any]
    ) -> Optional[str]:
        prompt = f"""Answer this screening question based on the candidate's resume and the job description.

RESUME SUMMARY:
- Name: {resume_data.get('name', 'N/A')}
- Current Role: {resume_data.get('current_role', 'N/A')}
- Experience: {resume_data.get('experience_years', 'N/A')} years
- Skills: {', '.join(resume_data.get('skills', [])[:20])}
- Recent Experience: {json.dumps(resume_data.get('experience', [])[:2], indent=2)}

JOB:
- Title: {job_data.get('title', 'N/A')}
- Company: {job_data.get('company', 'N/A')}
- Description: {job_data.get('description', 'N/A')[:1500]}

QUESTION: {question}

Provide a concise, professional answer (2-4 sentences). If you cannot answer confidently, respond with exactly "SKIP"."""
        
        try:
            if self.nvidia_client:
                response = self.nvidia_client.chat.completions.create(
                    model=self.nvidia_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.4,
                    max_tokens=300
                )
                ans = response.choices[0].message.content.strip()
                return None if ans.upper() == "SKIP" else ans
            elif self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.4,
                    max_tokens=300
                )
                ans = response.choices[0].message.content.strip()
                return None if ans.upper() == "SKIP" else ans
            elif self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3.5-sonnet-20241022",
                    max_tokens=300,
                    temperature=0.4,
                    messages=[{"role": "user", "content": prompt}]
                )
                ans = response.content[0].text.strip()
                return None if ans.upper() == "SKIP" else ans
            elif self.gemini_model:
                response = self.gemini_model.generate_content(prompt)
                ans = response.text.strip()
                return None if ans.upper() == "SKIP" else ans
            elif self.openrouter_client:
                response = self.openrouter_client.chat.completions.create(
                    model=self.openrouter_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.4,
                    max_tokens=300
                )
                ans = response.choices[0].message.content.strip()
                return None if ans.upper() == "SKIP" else ans
        except Exception:
            pass
        
        return None
    
    async def generate_cover_letter(
        self,
        resume_data: Dict[str, Any],
        job_data: Dict[str, Any],
        tone: str = "professional"
    ) -> str:
        prompt = f"""Write a compelling cover letter for this job application.

CANDIDATE:
- Name: {resume_data.get('name', 'N/A')}
- Current Role: {resume_data.get('current_role', 'N/A')}
- Experience: {resume_data.get('experience_years', 'N/A')} years
- Top Skills: {', '.join(resume_data.get('skills', [])[:15])}
- Key Achievements: {json.dumps([exp.get('description', [])[:2] for exp in resume_data.get('experience', [])[:2]], indent=2)}

JOB:
- Title: {job_data.get('title', 'N/A')}
- Company: {job_data.get('company', 'N/A')}
- Description: {job_data.get('description', 'N/A')[:2000]}
- Requirements: {job_data.get('requirements', 'N/A')[:1500]}

Tone: {tone}

Write a concise, tailored cover letter (3-4 paragraphs) that highlights specific relevant experience and shows genuine interest in the company/role. Do not use generic templates."""
        
        try:
            if self.nvidia_client:
                response = self.nvidia_client.chat.completions.create(
                    model=self.nvidia_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.5,
                    max_tokens=500
                )
                return response.choices[0].message.content.strip()
            elif self.openai_client:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.5,
                    max_tokens=500
                )
                return response.choices[0].message.content.strip()
            elif self.anthropic_client:
                response = self.anthropic_client.messages.create(
                    model="claude-3.5-sonnet-20241022",
                    max_tokens=500,
                    temperature=0.5,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text.strip()
            elif self.gemini_model:
                response = self.gemini_model.generate_content(prompt)
                return response.text.strip()
            elif self.openrouter_client:
                response = self.openrouter_client.chat.completions.create(
                    model=self.openrouter_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.5,
                    max_tokens=500
                )
                return response.choices[0].message.content.strip()
        except Exception:
            pass
        
        return f"Dear Hiring Team at {job_data.get('company', 'Company')},\n\nI am writing to express my strong interest in the {job_data.get('title', 'position')} role. With {resume_data.get('experience_years', 'N/A')} years of experience in {resume_data.get('current_role', 'relevant field')}, I believe I would be a valuable addition to your team.\n\nMy background includes expertise in {', '.join(resume_data.get('skills', [])[:10])}, which aligns well with your requirements. In my current role, I have {resume_data.get('experience', [{}])[0].get('description', ['delivered impactful results'])[0] if resume_data.get('experience') else 'delivered impactful results'}.\n\nI am particularly drawn to {job_data.get('company', 'your company')}'s mission and would welcome the opportunity to contribute to your team's success.\n\nThank you for your consideration.\n\nBest regards,\n{resume_data.get('name', 'Candidate')}"


ai_matching = AIMatchingService()