import unittest
from observability.manager import request,event
from observability.metrics import ollama_metrics
class TraceTests(unittest.TestCase):
    def test_levels(self):
        with request('INFO') as trace:
            event('TEST','hidden','DEBUG')
            ollama_metrics({'eval_count':10,'eval_duration':1000000000})
        self.assertEqual([e['stage'] for e in trace.events],['REQUEST','METRICS','REQUEST'])
        self.assertEqual(trace.events[1]['fields']['tokens_per_second'],10)
    def test_off(self):
        with request('OFF') as trace: event('TEST','hidden')
        self.assertEqual(trace.events,[])
