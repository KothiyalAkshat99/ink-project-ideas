// backoffice bantuan33
const { t, tp } = require('@kedai/lang');

function bantuan33(n) {
  const head = t('backoffice.header.cta');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan33 };

