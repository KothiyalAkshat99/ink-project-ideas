// backoffice bantuan45
const { t, tp } = require('@kedai/lang');

function bantuan45(n) {
  const head = t('backoffice.summary.hint');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan45 };

