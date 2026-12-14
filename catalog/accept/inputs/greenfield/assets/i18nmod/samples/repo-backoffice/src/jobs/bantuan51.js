// backoffice bantuan51
const { t, tp } = require('@kedai/lang');

function bantuan51(n) {
  const head = t('backoffice.header.caption');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan51 };

