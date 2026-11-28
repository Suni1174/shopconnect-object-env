with open("SHOPCONNECT_LLM_USAGE_FORENSIC_AUDIT.md", "r", encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if "3791" in line or "10540" in line or "15198" in line:
        print(line)
