"""Conversation-scoped memory backed by the existing local history database."""
import json
from observability.manager import event
import re
from pathlib import Path
from uuid import uuid4
from core.memory.context import inject

def new_id():
    return uuid4().hex

def validate_id(value):
    if not isinstance(value,str) or not re.fullmatch('[a-f0-9]{32}',value):
        raise ValueError('Invalid conversation ID')
    return value

class MemoryManager:
    def __init__(self,history):
        self.history=history
        self.profile=json.loads((Path(__file__).parent/'profiles/default.json').read_text())
    def messages(self,conversation,messages,engine):
        if not conversation or not self.profile['enabled']: return messages
        validate_id(conversation)
        pairs=self.history.recent(conversation,self.profile['max_pairs'])
        window=getattr(engine,'config',{}).get('context_window') or 4096
        result=inject(messages,pairs,self.profile,window)
        event('MEMORY','Context selected',retrieved=len(pairs),included=(len(result)-len(messages))//2,context_window=window)
        return result
