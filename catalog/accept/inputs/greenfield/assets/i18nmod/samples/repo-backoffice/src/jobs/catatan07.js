// backoffice catatan07
const lang = require('@kedai/lang');

function catatan07(n) {
  const head = lang.t('backoffice.list.title');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { catatan07 };

