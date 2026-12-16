import re

# Read the file
with open(r'C:\Users\nanin\backend\app\api\v1\jobs.py', 'r') as f:
    content = f.read()

# Replace model references - fix the ones that were incorrectly changed
replacements = [
    # Fix response_model references
    (r'response_model=List\[JobApplicationModel\]', 'response_model=List[JobApplicationSchema]'),
    (r'response_model=List\[JobPostingModel\]', 'response_model=List[JobPostingSchema]'),
    (r'response_model=List\[JobPreferenceModel\]', 'response_model=List[JobPreferenceSchema]'),
    (r'response_model=List\[SearchSessionModel\]', 'response_model=List[SearchSessionSchema]'),
    (r'response_model=JobPostingModel', 'response_model=JobPostingSchema'),
    (r'response_model=JobApplicationModel', 'response_model=JobApplicationSchema'),
    (r'response_model=JobPreferenceModel', 'response_model=JobPreferenceSchema'),
    (r'response_model=SearchSessionModel', 'response_model=SearchSessionSchema'),
    
    # Fix model references in code
    (r'\bJobPostingModel\.', 'JobPosting.'),
    (r'\bJobApplicationModel\.', 'JobApplication.'),
    (r'\bJobPreferenceModel\.', 'JobPreference.'),
    (r'\bSearchSessionModel\.', 'SearchSession.'),
    (r'\bJobPostingModel\b', 'JobPosting'),
    (r'\bJobApplicationModel\b', 'JobApplication'),
    (r'\bJobPreferenceModel\b', 'JobPreference'),
    (r'\bSearchSessionModel\b', 'SearchSession'),
    
    # Fix List types
    (r'List\[JobPostingModel\]', 'List[JobPostingSchema]'),
    (r'List\[JobApplicationModel\]', 'List[JobApplicationSchema]'),
    (r'List\[JobPreferenceModel\]', 'List[JobPreferenceSchema]'),
    (r'List\[SearchSessionModel\]', 'List[SearchSessionSchema]'),
]

for pattern, replacement in replacements:
    content = re.sub(pattern, replacement, content)

# Write back
with open(r'C:\Users\nanin\backend\app\api\v1\jobs.py', 'w') as f:
    f.write(content)

print("Done!")