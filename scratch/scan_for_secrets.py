import os, re

# Secret scanning regexes
patterns = {
    'Google API Key': re.compile(r'AIzaSy[A-Za-z0-9_-]{33}'),
    'Groq API Key': re.compile(r'gsk_[A-Za-z0-9]{48}'),
    'OpenAI/OpenRouter Key': re.compile(r'sk-(?:proj-)?[A-Za-z0-9_-]{32,}'),
    'Private Key Header': re.compile(r'-----BEGIN (?:RSA|EC|DSA|OPENSSH|PRIVATE) KEY-----'),
    'Hardcoded Gemini Key Assignment': re.compile(r'GEMINI_API_KEY\s*=\s*["\']([^"\'\n]+)["\']'),
    'Hardcoded Groq Key Assignment': re.compile(r'GROQ_API_KEY\s*=\s*["\']([^"\'\n]+)["\']'),
    'Generic Bearer Token': re.compile(r'bearer\s+([A-Za-z0-9_\-\.]{30,})', re.IGNORECASE)
}

# Known benign dummy/placeholders
placeholders = {
    'your_gemini_api_key_here', 'your_groq_api_key_here', 'your_openrouter_api_key_here',
    'your_key_here', 'mock_key', 'test_key', 'fake_key', 'dummy_key', 'placeholder',
    'AIzaSyDummyKeyForTestingPurposesOnly1234', 'test-gemini-key', 'mock-groq-key'
}

matches = []

for root, dirs, files in os.walk('.'):
    # Exclude .git and .venv
    if '.git' in dirs: dirs.remove('.git')
    if '.venv' in dirs: dirs.remove('.venv')
    if '__pycache__' in dirs: dirs.remove('__pycache__')
    
    for f in files:
        # Ignore binary files or specific file extensions
        if f.endswith(('.pyc', '.png', '.jpg', '.ico', '.woff', '.woff2')):
            continue
        filepath = os.path.join(root, f)
        
        # Don't scan .env itself since it is gitignored and contains user local developer keys
        if filepath == '.\\.env' or filepath == '.env':
            continue
            
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as fp:
                for line_idx, line in enumerate(fp, 1):
                    for name, pat in patterns.items():
                        m = pat.search(line)
                        if m:
                            val = m.group(0)
                            # check if placeholder
                            is_placeholder = any(p.lower() in line.lower() for p in placeholders)
                            if not is_placeholder:
                                # Report match location without printing the actual secret value
                                matches.append((filepath, line_idx, name))
        except Exception as e:
            pass

print(f"Secret scan completed.")
print(f"Total non-placeholder matches found: {len(matches)}")
if matches:
    print("ATTENTION: Potential secret matches detected (paths only):")
    for fp, line_no, name in matches:
        print(f"  {fp}:{line_no} - {name}")
else:
    print("ZERO potential secrets or credentials detected across all repository files.")
