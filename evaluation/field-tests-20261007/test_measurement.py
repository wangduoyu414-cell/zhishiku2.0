import copy
import io
import threading
import unittest
from unittest.mock import Mock
from run_live import validate_session, successful_read, require_ready, monitor
from analyze_live import assess_response, extract_cards

class MeasurementTests(unittest.TestCase):
    def test_source_is_explicit_and_active(self):
        good={'session_id':'test-recording','mode':'meeting','ended_at':None}
        self.assertEqual(validate_session(good,'test-recording'),good)
        for wrong in [dict(good,session_id='unrelated'),dict(good,mode='personal_dictation'),dict(good,ended_at='ended')]:
            with self.assertRaises(ValueError): validate_session(wrong,'test-recording')

    def test_readiness_requires_successful_bound_completed_read(self):
        event={'type':'item.completed','item':{'type':'mcp_tool_call','tool':'conversation_read_delta',
                'arguments':{'session_id':'test-recording'},'result':{'structuredContent':{'segments':[],
                'next_after_revision_seq':0}}}}
        self.assertTrue(successful_read(event,'test-recording'))
        self.assertFalse(successful_read(event,'other'))
        started=copy.deepcopy(event); started['type']='item.started'
        self.assertFalse(successful_read(started,'test-recording'))
        failed=copy.deepcopy(event); failed['item']['result']['isError']=True
        self.assertFalse(successful_read(failed,'test-recording'))
        malformed=copy.deepcopy(event); malformed['item']['result']={}
        self.assertFalse(successful_read(malformed,'test-recording'))

    def test_not_ready_cannot_reach_playback(self):
        playback=Mock(); process=Mock(); process.poll.return_value=None
        with self.assertRaises(TimeoutError):
            require_ready(threading.Event(),process,0)
            playback()
        playback.assert_not_called()
        process.poll.return_value=1
        with self.assertRaises(RuntimeError): require_ready(threading.Event(),process,1)

    def test_source_failure_marks_run_failed(self):
        mcp=Mock(); mcp.tool.side_effect=RuntimeError('read failed')
        output=io.StringIO(); stop=threading.Event()
        monitor(mcp,'test-recording',output,stop)
        self.assertTrue(stop.is_set())
        self.assertIn('source_error',output.getvalue())

    def test_revision_alone_does_not_pass_and_cli_is_not_display(self):
        cards=extract_cards([{'t':110,'event':{'type':'item.completed','item':{'type':'agent_message',
                      'text':'卡片｜已读到 revision 7\n只回答财务，没有回应行政'}}}])
        topic={'topic':'行政','revision':7,'readable_at':100}
        self.assertEqual(assess_response(topic,cards,None)['status'],'unreviewed')
        self.assertEqual(assess_response(topic,cards,{'useful':False,'reason':'未回应'})['status'],'not_useful')
        review={'useful':True,'input_verified':True,'reviewer':'fixture-only','reason':'controlled example',
                'topic_revision':7,'card_sha256':cards[0]['sha256']}
        result=assess_response(topic,cards,review)
        self.assertEqual(result['generated_latency_s'],10)
        self.assertIsNone(result['displayed_latency_s'])
        review['card_sha256']='different-output'
        self.assertEqual(assess_response(topic,cards,review)['status'],'invalid_assessment')

if __name__=='__main__': unittest.main()
