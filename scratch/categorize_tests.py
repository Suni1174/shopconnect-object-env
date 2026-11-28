import glob
import ast
import os

test_files = sorted(glob.glob('tests/test_*.py'))
print(f"Total test files: {len(test_files)}")

inventory = []

for tf in test_files:
    content = open(tf, 'r', encoding='utf-8').read()
    filename = os.path.basename(tf)
    
    # Simple heuristic checks
    has_live_keyword = any(k in content.lower() for k in ['live_api', 'api_key', 'live_gemini', 'live_groq', 'os.environ.get("gemini_api_key', 'os.environ.get("groq_api_key', 'os.environ.get("openrouter_api_key'])
    is_pilot = 'pilot' in filename and not 'preparation' in filename and not 'runner' in filename
    
    # Parse AST to find test functions and classes
    try:
        tree = ast.parse(content)
        test_funcs = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')]
        test_classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef) and node.name.startswith('Test')]
    except Exception as e:
        test_funcs = []
        test_classes = []
    
    inventory.append({
        'file': filename,
        'path': tf,
        'func_count': len(test_funcs),
        'class_count': len(test_classes),
        'has_live_keywords': has_live_keyword,
        'is_pilot': is_pilot,
        'size_bytes': len(content)
    })

for item in inventory:
    print(f"{item['file']:<45} | Funcs: {item['func_count']:<3} | Classes: {item['class_count']:<2} | LiveKW: {item['has_live_keywords']} | Pilot: {item['is_pilot']}")
