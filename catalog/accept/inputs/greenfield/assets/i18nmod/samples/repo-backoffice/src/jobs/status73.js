// backoffice status73
const lang = require('@kedai/lang');

function status73(n) {
  const head = lang.t('backoffice.list.action');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { status73 };

