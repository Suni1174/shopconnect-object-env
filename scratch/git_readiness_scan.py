import subprocess
import os
import glob
import re

print("=" * 80)
print("GIT RELEASE READINESS & SECURITY SCAN")
print("=" * 80)

# 1. Branch and HEAD
branch_res = subprocess.run(['git', 'branch', '--show-current'], capture_output=True, text=True)
print(f"Current Branch: {branch_res.stdout.strip()}")

head_res = subprocess.run(['git', 'log', '-1', '--oneline'], capture_output=True, text=True)
print(f"HEAD Commit: {head_res.stdout.strip()}")

# 2. Tracked Modified Files
diff_names = subprocess.run(['git', 'diff', '--name-only'], capture_output=True, text=True)
tracked_modified = diff_names.stdout.strip().split('\n') if diff_names.stdout.strip() else []
print(f"\nTracked Modified Files ({len(tracked_modified)} files):")
for f in tracked_modified:
    print(f"  M {f}")

# 3. Untracked Files
untracked_res = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard'], capture_output=True, text=True)
untracked = untracked_res.stdout.strip().split('\n') if untracked_res.stdout.strip() else []
print(f"\nUntracked Files ({len(untracked)} files):")
# group untracked by directory
untracked_groups = {}
for u in untracked:
    prefix = u.split('/')[0] if '/' in u else (u.split('\\')[0] if '\\' in u else 'root')
    untracked_groups.setdefault(prefix, []).append(u)

for group, files in untracked_groups.items():
    print(f"  [{group}] {len(files)} files")
    for f in files[:5]:
        print(f"    ?? {f}")
    if len(files) > 5:
        print(f"    ... and {len(files)-5} more")

# 4. Check .gitignore
if os.path.exists('.gitignore'):
    print("\n--- .gitignore content ---")
    print(open('.gitignore', 'r', encoding='utf-8').read())
else:
    print("\n[WARNING] .gitignore not found!")

# 5. Secret Scan
# Check if .env is tracked or exists
if os.path.exists('.env'):
    tracked_env = subprocess.run(['git', 'ls-files', '.env'], capture_output=True, text=True)
    if tracked_env.stdout.strip():
        print("\n[CRITICAL SECURITY ALERT] .env is TRACKED in git!")
    else:
        print("\n[OK] .env exists locally but is UNTRACKED / IGNORED.")
else:
    print("\n[INFO] .env does not exist.")

# Check .env.example
if os.path.exists('.env.example'):
    print("[OK] .env.example exists (template without secrets)")

# Scan tracked files for raw secret patterns
print("\nScanning tracked files for potential exposed API keys/secrets...")
secret_patterns = [
    re.compile(r'AIzaSy[A-Za-z0-9_-]{33}'),
    re.compile(r'gsk_[A-Za-z0-9]{48}'),
    re.compile(r'sk-[A-Za-z0-9]{48}')
]

tracked_files = subprocess.run(['git', 'ls-files'], capture_output=True, text=True).stdout.strip().split('\n')
exposed_secrets = []

for tf in tracked_files:
    if not os.path.exists(tf):
        continue
    # skip binary files
    try:
        content = open(tf, 'r', encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    for p in secret_patterns:
        matches = p.findall(content)
        if matches:
            exposed_secrets.append((tf, len(matches)))

if exposed_secrets:
    print(f"[SECURITY ALERT] Potential secrets found in {len(exposed_secrets)} tracked files:")
    for tf, count in exposed_secrets:
        print(f"  {tf}: {count} match(es)")
else:
    print("[OK] Zero real API key / secret patterns detected in tracked files.")

print("=" * 80)
