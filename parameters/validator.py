import json
import math
from pathlib import Path

SCHEMA=json.loads((Path(__file__).parent/'schema.json').read_text(encoding='utf-8'))

def validate(values):
    if not isinstance(values,dict): raise ValueError('Parameters must be an object')
    for key,value in values.items():
        if key not in SCHEMA: raise ValueError(f'Unknown parameter: {key}')
        if value is None: continue
        spec=SCHEMA[key]
        kind=spec['type']
        if kind=='strings':
            if not isinstance(value,list) or not all(isinstance(x,str) and x for x in value):
                raise ValueError(f'Invalid {key}')
            continue
        if type(value) not in (int,float) or (kind=='integer' and type(value) is not int):
            raise ValueError(f'Invalid type for {key}')
        if not spec['min'] <= value <= spec['max'] or not math.isfinite(value):
            raise ValueError(f'Out of range: {key}')
    return dict(values)
