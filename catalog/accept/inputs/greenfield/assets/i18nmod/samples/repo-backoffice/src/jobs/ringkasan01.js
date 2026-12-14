// backoffice ringkasan01
const lang = require('@kedai/lang');

function ringkasan01(n) {
  const head = lang.t('backoffice.form.notice');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan01 };

