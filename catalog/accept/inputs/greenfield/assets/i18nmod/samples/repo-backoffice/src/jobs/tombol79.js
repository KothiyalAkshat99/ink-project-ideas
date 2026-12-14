// backoffice tombol79
const lang = require('@kedai/lang');

function tombol79(n) {
  const head = lang.t('backoffice.list.action');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { tombol79 };

