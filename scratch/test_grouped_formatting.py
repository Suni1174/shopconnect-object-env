from google.genai import types
from shopconnect_env.agents.providers import GeminiProvider, LLMMessage
import json

msgs = [
    LLMMessage(role='user', content='Hello'),
    LLMMessage(role='assistant', content='', tool_calls=(
        {'id': 'c1', 'type': 'function', 'function': {'name': 'inspect_recipe', 'arguments': json.dumps({'recipe_id': 'r1'})}},
        {'id': 'c2', 'type': 'function', 'function': {'name': 'inspect_recipe_ingredients', 'arguments': json.dumps({'recipe_id': 'r1'})}},
    )),
    LLMMessage(role='tool', tool_call_id='c1', name='inspect_recipe', content=json.dumps({'title': 'Recipe 1'})),
    LLMMessage(role='tool', tool_call_id='c2', name='inspect_recipe_ingredients', content=json.dumps({'ingredients': ['i1']})),
]

contents = []
call_id_to_name = {}
for msg in msgs:
    if msg.role == 'user':
        contents.append(types.Content(role='user', parts=[types.Part.from_text(text=msg.content)]))
    elif msg.role in ('assistant', 'model'):
        parts = []
        if msg.tool_calls:
            for tc in msg.tool_calls:
                cid = tc.get('id') or tc.get('call_id')
                fn_data = tc.get('function', tc)
                fn_name = fn_data.get('name', tc.get('name', ''))
                if cid and fn_name:
                    call_id_to_name[str(cid)] = fn_name
                parts.append(types.Part(function_call=types.FunctionCall(id=cid, name=fn_name, args={})))
        contents.append(types.Content(role='model', parts=parts))
    elif msg.role == 'tool':
        cid = msg.tool_call_id
        fn_name = msg.name or call_id_to_name.get(str(cid), '')
        fr_part = types.Part(function_response=types.FunctionResponse(id=cid, name=fn_name, response={'out': msg.content}))
        if contents and contents[-1].role == 'user' and any(getattr(p, 'function_response', None) is not None for p in contents[-1].parts):
            contents[-1].parts.append(fr_part)
        else:
            contents.append(types.Content(role='user', parts=[fr_part]))

print('Total Contents:', len(contents))
for i, c in enumerate(contents):
    print(f'Content {i}: role={c.role}, parts count={len(c.parts)}')
    for j, p in enumerate(c.parts):
        fc = getattr(p, 'function_call', None)
        fr = getattr(p, 'function_response', None)
        text = getattr(p, 'text', None)
        print(f'  Part {j}: text={text}, fc={getattr(fc, "name", None)}, fr={getattr(fr, "name", None)}, fr_id={getattr(fr, "id", None)}')
