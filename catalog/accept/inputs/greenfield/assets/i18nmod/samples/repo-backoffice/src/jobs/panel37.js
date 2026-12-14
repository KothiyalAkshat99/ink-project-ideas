// backoffice panel37
const lang = require('@kedai/lang');

function panel37(n) {
  const head = lang.t('backoffice.banner.title');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { panel37 };

