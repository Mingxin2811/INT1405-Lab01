const {register} = require('./validation.js');
const assert = require('node:assert/strict');

async function run(mode, data, expectedRequests, expectedStatus) {
  const start = performance.now();
  let requests = 0, status = null;
  const result = await register(mode, data, async payload => {
    requests++;
    const response = await fetch(process.argv[2], {
      method: 'POST', headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(payload), signal: AbortSignal.timeout(5000)
    });
    status = response.status;
    return response.json();
  });
  const elapsed = performance.now() - start;
  assert.equal(requests, expectedRequests);
  assert.equal(status, expectedStatus);
  assert.equal(result.ok, expectedStatus === 201);
  assert.deepEqual(Object.keys(result.errors).sort(), result.ok ? [] : ['email', 'password', 'username']);
  console.log(mode, result.ok ? 'valid' : 'invalid', 'requests=' + requests,
              'HTTP=' + (status ?? 'local'), elapsed.toFixed(2) + ' ms');
  return elapsed;
}

async function main() {
  const invalid = {username: 'a', email: 'invalid', password: '123'};
  const valid = {username: 'Alice', email: 'alice@example.com', password: '12345678'};
  const remote = await run('server', invalid, 1, 400);
  const local = await run('client', invalid, 0, null);
  console.log('Avoided wait for invalid data:', (remote - local).toFixed(2), 'ms');
  await run('client', valid, 1, 201);
  await run('server', valid, 1, 201);
}
main().catch(err => { console.error(err); process.exitCode = 1; });
