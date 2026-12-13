from observability.manager import event

def ollama_metrics(data):
    values={k:data[k] for k in ('prompt_eval_count','eval_count','total_duration','load_duration','prompt_eval_duration','eval_duration') if type(data.get(k)) in (int,float)}
    if values.get('eval_duration',0)>0 and 'eval_count' in values:
        values['tokens_per_second']=round(values['eval_count']*1e9/values['eval_duration'],2)
    if values: event('METRICS','Ollama telemetry (durations in ns)',**values)

def compatible_metrics(data):
    usage=data.get('usage') or {}
    values={k:usage[k] for k in ('prompt_tokens','completion_tokens','total_tokens') if type(usage.get(k)) is int}
    if values: event('METRICS','Provider token usage',**values)
