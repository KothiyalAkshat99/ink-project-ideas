// backoffice ringkasan25
const lang = require('@kedai/lang');

function ringkasan25(n) {
  const head = lang.t('backoffice.form.label');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan25 };

