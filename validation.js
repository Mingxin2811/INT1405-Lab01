(function (root) {
  function validate(data) {
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      return { body: 'JSON phải là một object.' };
    }
    const errors = {};
    if (typeof data.username !== 'string' || !/^[A-Za-z0-9_]{3,20}$/.test(data.username))
      errors.username = 'Tên gồm 3–20 chữ cái, chữ số hoặc dấu gạch dưới.';
    if (typeof data.email !== 'string' || !/^[^\s@\u001c-\u001f\u0085]+@[^\s@\u001c-\u001f\u0085]+\.[^\s@\u001c-\u001f\u0085]+$/.test(data.email))
      errors.email = 'Email không đúng định dạng.';
    if (typeof data.password !== 'string' || Array.from(data.password).length < 8)
      errors.password = 'Mật khẩu phải có ít nhất 8 ký tự.';
    return errors;
  }

  // The browser and the benchmark share this exact decision to send or stop.
  async function register(mode, data, post) {
    if (mode === 'client') {
      const errors = validate(data);
      if (Object.keys(errors).length) return {ok: false, errors};
    }
    return post(data);
  }
  root.register = register;
  root.validateRegistration = validate;
  if (typeof module !== 'undefined') module.exports = {validate, register};
})(globalThis);
