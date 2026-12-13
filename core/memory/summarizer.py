"""Reserved extension point; automatic summarization is intentionally disabled."""
def summarize(*args,**kwargs):
    raise NotImplementedError('Summary memory is not enabled')
