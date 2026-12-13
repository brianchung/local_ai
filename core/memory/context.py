"""Conservative approximate context budgeting, not a model tokenizer."""
def cost(messages):
    return sum(len(m['content'].encode('utf-8'))+32 for m in messages)

def inject(messages,pairs,profile,context_window=4096):
    if not profile['enabled']: return messages
    # One UTF-8 byte per estimated token is deliberately conservative.
    budget=max(0,min(profile['max_bytes'],int(context_window*profile['context_fraction']),context_window-profile['reserve_tokens']-cost(messages)))
    selected=[]
    for pair in reversed(pairs[-profile['max_pairs']:]):
        turn=[{'role':'user','content':pair['question']},{'role':'assistant','content':pair['answer']}]
        size=cost(turn)
        if size>budget: break
        selected=turn+selected
        budget-=size
    return messages[:-1]+selected+messages[-1:]
