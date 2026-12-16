import re

# Read the file
with open(r'C:\Users\nanin\backend\app\api\v1\credentials.py', 'r') as f:
    content = f.read()

# Replace model references
replacements = [
    # Response models
    (r'response_model=List\[PortalCredential\]', 'response_model=List[PortalCredentialSchema]'),
    (r'response_model=PortalCredential\b', 'response_model=PortalCredentialSchema'),
    
    # Model references in code
    (r'\bPortalCredential\.', 'PortalCredentialModel.'),
    (r'\bPortalCredential\b', 'PortalCredentialModel'),
    
    # Fix List types
    (r'List\[PortalCredential\]', 'List[PortalCredentialSchema]'),
]

for pattern, replacement in replacements:
    content = re.sub(pattern, replacement, content)

# Write back
with open(r'C:\Users\nanin\backend\app\api\v1\credentials.py', 'w') as f:
    f.write(content)

print("Done!")