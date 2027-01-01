import http.client
import json
import subprocess
import threading
import unittest
from pathlib import Path

from server import create_server, validate

VALID = {'username': 'Alice_1', 'email': 'alice@example.com', 'password': '12345678'}


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(0, 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def post(self, raw, expected):
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        try:
            conn.request('POST', '/api/register', raw, {'Content-Type': 'application/json'})
            response = conn.getresponse()
            self.assertEqual(response.status, expected)
            body = json.loads(response.read())
            self.assertEqual(body['ok'], expected == 201)
            return body['errors']
        finally:
            conn.close()

    def test_server_rejects_bypass_and_bad_json_shape(self):
        for raw in [b'[]', b'null', b'{', b'', b'x' * 16385]:
            self.assertIn('body', self.post(raw, 400))
        for field, value in [('username', None), ('username', 1234), ('email', ['a@b.c']),
                             ('password', '1234567'), ('username', 'invalid name')]:
            raw = json.dumps({**VALID, field: value, 'ok': True}).encode()
            self.assertEqual(list(self.post(raw, 400)), [field])
        self.assertEqual(self.post(json.dumps(VALID).encode(), 201), {})

    def test_client_server_agree(self):
        samples = [VALID, {}, None, [], {'username':'x','email':'nope','password':'123'}]
        for field, values in {
            'username': ['ab', 'abc', 'u'*20, 'u'*21, 'bad name', None, 1234],
            'email': ['a@b.c', 'a@@b.c', 'a@b', 'a @b.c', ['a@b.c'], 'a\ufeff@b.c', 'a\x1c@b.c'],
            'password': ['1234567', '😀'*4, '😀'*8, 12345678]
        }.items():
            samples.extend({**VALID, field: value} for value in values)
        code = "console.log(JSON.stringify(JSON.parse(process.argv[1]).map(require('./validation.js').validate)))"
        result = subprocess.run(['node','-e',code,json.dumps(samples)], cwd=Path(__file__).parent,
                                text=True, encoding='utf-8', capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout), [validate(d) for d in samples])
        self.assertIn('password', validate(dict(VALID, password='😀'*4)))
        self.assertEqual(validate(dict(VALID, username='abc', password='😀'*8)), {})

    def test_actual_post_decision_in_both_modes(self):
        url = f'http://127.0.0.1:{self.server.server_port}/api/register'
        subprocess.run(['node', 'benchmark.js', url], cwd=Path(__file__).parent,
                       check=True, timeout=20)


if __name__ == '__main__':
    unittest.main()
