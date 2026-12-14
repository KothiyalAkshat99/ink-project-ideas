// backoffice menu09
const { t, tp } = require('@kedai/lang');

function menu09(n) {
  const head = t('backoffice.summary.help');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { menu09 };

