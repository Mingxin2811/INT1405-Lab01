let pending = false;
async function submit(mode) {
  if (pending) return;
  pending = true;
  const start = performance.now();
  const data = Object.fromEntries(new FormData(document.querySelector('form')));
  let requests = 0, message;
  const status = document.querySelector('#status');
  try {
    const body = await register(mode, data, async payload => {
      status.textContent = 'Đang chờ phản hồi server…';
      requests++;
      const response = await fetch('/api/register', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify(payload)
      });
      return response.json();
    });
    message = body.ok ? 'Dữ liệu đăng ký hợp lệ.' : Object.values(body.errors).join(' ');
  } catch (error) { message = 'Không thể kết nối server: ' + error.message; }
  finally {
    const elapsed = performance.now() - start;
    status.textContent = message;
    const row = document.querySelector('#measurements').insertRow();
    [mode, elapsed.toFixed(2) + ' ms', requests, message].forEach(value => { row.insertCell().textContent = value; });
    pending = false;
  }
}
document.querySelector('#remote').onclick = () => submit('server');
document.querySelector('#local').onclick = () => submit('client');
document.querySelector('form').onsubmit = event => {event.preventDefault(); submit('client');};
