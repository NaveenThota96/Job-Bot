import re

# Read the file
with open(r'C:\Users\nanin\backend\app\api\v1\jobs.py', 'r') as f:
    content = f.read()

# Replace model references
replacements = [
    # JobPosting
    (r'\bJobPosting\.', 'JobPostingModel.'),
    (r'\bJobPosting\b', 'JobPostingModel'),
    # JobApplication  
    (r'\bJobApplication\.', 'JobApplicationModel.'),
    (r'\bJobApplication\b', 'JobApplicationModel'),
    # JobPreference
    (r'\bJobPreference\.', 'JobPreferenceModel.'),
    (r'\bJobPreference\b', 'JobPreferenceModel'),
    # SearchSession
    (r'\bSearchSession\.', 'SearchSessionModel.'),
    (r'\bSearchSession\b', 'SearchSessionModel'),
    # Response models
    (r'response_model=JobPosting\b', 'response_model=JobPostingSchema'),
    (r'response_model=JobApplication\b', 'response_model=JobApplicationSchema'),
    (r'response_model=JobPreference\b', 'response_model=JobPreferenceSchema'),
    (r'response_model=SearchSession\b', 'response_model=SearchSessionSchema'),
    (r'List\[JobPosting\]', 'List[JobPostingSchema]'),
    (r'List\[JobApplication\]', 'List[JobApplicationSchema]'),
    (r'List\[JobPreference\]', 'List[JobPreferenceSchema]'),
    (r'List\[SearchSession\]', 'List[SearchSessionSchema]'),
]

for pattern, replacement in replacements:
    content = re.sub(pattern, replacement, content)

# Write back
with open(r'C:\Users\nanin\backend\app\api\v1\jobs.py', 'w') as f:
    f.write(content)

print("Done!")