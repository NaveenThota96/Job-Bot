import pdfplumber
import re
from typing import Dict, List, Any, Optional
from datetime import datetime
import json


class ResumeParser:
    def __init__(self):
        self.tech_skills = [
            "python", "java", "javascript", "typescript", "go", "rust", "c++", "c#", "ruby", "php",
            "swift", "kotlin", "scala", "r", "matlab", "sql", "nosql", "mongodb", "postgresql",
            "mysql", "redis", "elasticsearch", "cassandra", "dynamodb", "firebase",
            "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "ansible", "jenkins",
            "gitlab", "github actions", "circleci", "argo", "flux", "helm", "istio", "linkerd",
            "react", "vue", "angular", "svelte", "next.js", "nuxt", "remix", "astro",
            "node.js", "express", "fastapi", "django", "flask", "spring boot", "nestjs",
            "graphql", "rest", "grpc", "websockets", "kafka", "rabbitmq", "nats",
            "machine learning", "deep learning", "nlp", "computer vision", "tensorflow",
            "pytorch", "scikit-learn", "pandas", "numpy", "spark", "hadoop", "airflow",
            "dbt", "snowflake", "bigquery", "redshift", "databricks", "mlflow",
            "microservices", "serverless", "event-driven", "domain-driven design",
            "ci/cd", "observability", "prometheus", "grafana", "datadog", "sentry",
            "system design", "distributed systems", "architecture", "leadership",
            "agile", "scrum", "kanban", "jira", "confluence", "notion"
        ]
    
    def parse(self, file_path: str, mime_type: str) -> Dict[str, Any]:
        if mime_type == "application/pdf":
            return self._parse_pdf(file_path)
        elif mime_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/msword"]:
            return self._parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {mime_type}")
    
    def _parse_pdf(self, file_path: str) -> Dict[str, Any]:
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        return self._extract_structured_data(text)
    
    def _parse_docx(self, file_path: str) -> Dict[str, Any]:
        from docx import Document
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
        return self._extract_structured_data(text)
    
    def _extract_structured_data(self, text: str) -> Dict[str, Any]:
        data = {
            "name": None,
            "email": None,
            "phone": None,
            "linkedin": None,
            "github": None,
            "portfolio": None,
            "summary": None,
            "skills": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "languages": [],
            "experience_years": None,
            "current_role": None,
        }
        
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        
        data["name"] = self._extract_name(lines)
        data["email"] = self._extract_email(text)
        data["phone"] = self._extract_phone(text)
        data["linkedin"] = self._extract_linkedin(text)
        data["github"] = self._extract_github(text)
        data["portfolio"] = self._extract_portfolio(text)
        data["summary"] = self._extract_summary(text)
        data["skills"] = self._extract_skills(text)
        data["experience"] = self._extract_experience(text)
        data["education"] = self._extract_education(text)
        data["projects"] = self._extract_projects(text)
        data["certifications"] = self._extract_certifications(text)
        data["languages"] = self._extract_languages(text)
        data["experience_years"] = self._calculate_experience_years(data["experience"])
        data["current_role"] = self._get_current_role(data["experience"])
        
        return data
    
    def _extract_name(self, lines: List[str]) -> Optional[str]:
        for line in lines[:5]:
            if len(line.split()) <= 4 and not any(c in line for c in "@./"):
                if not any(kw in line.lower() for kw in ["resume", "cv", "curriculum", "vitae", "profile", "summary", "objective"]):
                    return line
        return None
    
    def _extract_email(self, text: str) -> Optional[str]:
        match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
        return match.group(0) if match else None
    
    def _extract_phone(self, text: str) -> Optional[str]:
        patterns = [
            r"\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
            r"\+?\d{10,15}",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None
    
    def _extract_linkedin(self, text: str) -> Optional[str]:
        match = re.search(r"linkedin\.com/in/[\w-]+", text, re.IGNORECASE)
        return match.group(0) if match else None
    
    def _extract_github(self, text: str) -> Optional[str]:
        match = re.search(r"github\.com/[\w-]+", text, re.IGNORECASE)
        return match.group(0) if match else None
    
    def _extract_portfolio(self, text: str) -> Optional[str]:
        match = re.search(r"(?:portfolio|website|site)[:\s]+([^\s]+)", text, re.IGNORECASE)
        return match.group(1) if match else None
    
    def _extract_summary(self, text: str) -> Optional[str]:
        summary_keywords = ["summary", "profile", "objective", "about me", "professional summary"]
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if any(kw in line.lower() for kw in summary_keywords):
                summary_lines = []
                for j in range(i + 1, min(i + 10, len(lines))):
                    if lines[j].strip() and not any(kw in lines[j].lower() for kw in ["experience", "education", "skills", "projects", "certifications"]):
                        summary_lines.append(lines[j].strip())
                    else:
                        break
                if summary_lines:
                    return " ".join(summary_lines)
        return None
    
    def _extract_skills(self, text: str) -> List[str]:
        text_lower = text.lower()
        found_skills = []
        for skill in self.tech_skills:
            if skill in text_lower:
                found_skills.append(skill)
        
        skill_section = self._find_section(text, ["skills", "technologies", "tech stack", "tools"])
        if skill_section:
            for skill in self.tech_skills:
                if skill in skill_section.lower() and skill not in found_skills:
                    found_skills.append(skill)
        
        return list(set(found_skills))
    
    def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        experience = []
        exp_section = self._find_section(text, ["experience", "employment", "work history", "professional experience"])
        
        if not exp_section:
            return experience
        
        lines = exp_section.split("\n")
        current_job = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            date_match = re.search(r"(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|present|current)", line, re.IGNORECASE)
            if date_match and current_job:
                if current_job.get("title") or current_job.get("company"):
                    experience.append(current_job)
                current_job = {
                    "start_date": date_match.group(1),
                    "end_date": date_match.group(2),
                    "title": "",
                    "company": "",
                    "location": "",
                    "description": [],
                    "technologies": []
                }
                continue
            
            if not current_job:
                current_job = {"title": "", "company": "", "location": "", "description": [], "technologies": []}
            
            if not current_job.get("title") and len(line.split()) <= 6:
                current_job["title"] = line
            elif not current_job.get("company") and len(line.split()) <= 5:
                current_job["company"] = line
            elif line.startswith(("•", "-", "*", "·")):
                current_job["description"].append(line[1:].strip())
            elif any(kw in line.lower() for kw in ["tech", "stack", "used", "built with"]):
                techs = re.findall(r"[A-Za-z][\w#+.]*", line)
                current_job["technologies"] = [t for t in techs if t.lower() in [s.lower() for s in self.tech_skills]]
        
        if current_job.get("title") or current_job.get("company"):
            experience.append(current_job)
        
        return experience
    
    def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        education = []
        edu_section = self._find_section(text, ["education", "academic", "qualifications"])
        
        if not edu_section:
            return education
        
        lines = edu_section.split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            degree_match = re.search(r"(bachelor|master|phd|doctorate|b\.?s\.?|m\.?s\.?|b\.?a\.?|m\.?a\.?|mba|ph\.?d\.?)", line, re.IGNORECASE)
            if degree_match:
                education.append({
                    "degree": line,
                    "institution": "",
                    "graduation_year": None,
                    "gpa": None,
                    "field_of_study": ""
                })
        
        return education
    
    def _extract_projects(self, text: str) -> List[Dict[str, Any]]:
        projects = []
        proj_section = self._find_section(text, ["projects", "personal projects", "side projects", "key projects"])
        
        if not proj_section:
            return projects
        
        lines = proj_section.split("\n")
        current_project = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            if line.startswith(("•", "-", "*", "·")) or line[0].isupper():
                if current_project.get("name"):
                    projects.append(current_project)
                current_project = {
                    "name": line.lstrip("•-*· ").strip(),
                    "description": "",
                    "technologies": [],
                    "url": "",
                    "dates": ""
                }
            elif current_project.get("name"):
                if any(kw in line.lower() for kw in ["tech", "stack", "built", "used"]):
                    current_project["technologies"] = re.findall(r"[A-Za-z][\w#+.]*", line)
                elif "http" in line or "github" in line:
                    current_project["url"] = line
                else:
                    current_project["description"] += " " + line
        
        if current_project.get("name"):
            projects.append(current_project)
        
        return projects
    
    def _extract_certifications(self, text: str) -> List[Dict[str, Any]]:
        certs = []
        cert_section = self._find_section(text, ["certifications", "certificates", "licenses"])
        
        if not cert_section:
            return certs
        
        for line in cert_section.split("\n"):
            line = line.strip()
            if line and len(line) > 3:
                certs.append({
                    "name": line,
                    "issuer": "",
                    "date": None,
                    "url": ""
                })
        
        return certs
    
    def _extract_languages(self, text: str) -> List[Dict[str, Any]]:
        langs = []
        lang_section = self._find_section(text, ["languages", "spoken languages"])
        
        if not lang_section:
            return langs
        
        for line in lang_section.split("\n"):
            line = line.strip()
            if line:
                parts = line.split("(")
                langs.append({
                    "language": parts[0].strip(),
                    "proficiency": parts[1].rstrip(")").strip() if len(parts) > 1 else "Native"
                })
        
        return langs
    
    def _find_section(self, text: str, keywords: List[str]) -> Optional[str]:
        lines = text.split("\n")
        start_idx = -1
        
        for i, line in enumerate(lines):
            if any(kw in line.lower() for kw in keywords):
                start_idx = i
                break
        
        if start_idx == -1:
            return None
        
        section_lines = []
        for line in lines[start_idx + 1:]:
            if line.strip() and line.strip()[0].isupper() and len(line.split()) <= 3:
                if any(kw in line.lower() for kw in ["experience", "education", "skills", "projects", "certifications", "languages", "awards", "publications"]):
                    break
            section_lines.append(line)
        
        return "\n".join(section_lines)
    
    def _calculate_experience_years(self, experience: List[Dict[str, Any]]) -> Optional[float]:
        if not experience:
            return None
        
        total_months = 0
        for job in experience:
            start = job.get("start_date", "")
            end = job.get("end_date", "").lower()
            
            try:
                start_date = self._parse_date(start)
                if not start_date:
                    continue
                
                if end in ["present", "current", "now"]:
                    end_date = datetime.now()
                else:
                    end_date = self._parse_date(end)
                    if not end_date:
                        continue
                
                months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
                total_months += max(0, months)
            except:
                continue
        
        return round(total_months / 12, 1) if total_months > 0 else None
    
    def _parse_date(self, date_str: str) -> Optional[datetime]:
        formats = ["%B %Y", "%b %Y", "%Y-%m", "%m/%Y", "%Y"]
        for fmt in formats:
            try:
                return datetime.strptime(date_str.strip(), fmt)
            except:
                continue
        return None
    
    def _get_current_role(self, experience: List[Dict[str, Any]]) -> Optional[str]:
        if not experience:
            return None
        
        first_job = experience[0]
        end = first_job.get("end_date", "").lower()
        if end in ["present", "current", "now", ""]:
            return first_job.get("title")
        return None


resume_parser = ResumeParser()