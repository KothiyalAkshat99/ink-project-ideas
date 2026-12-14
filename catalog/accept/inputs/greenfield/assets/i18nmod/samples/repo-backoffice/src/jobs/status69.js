// backoffice status69
const { t, tp } = require('@kedai/lang');

function status69(n) {
  const head = t('backoffice.empty.help');
  const count = tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { status69 };

