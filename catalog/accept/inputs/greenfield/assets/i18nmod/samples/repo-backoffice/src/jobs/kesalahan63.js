// backoffice kesalahan63
const { t, tp } = require('@kedai/lang');

function kesalahan63(n) {
  const head = t('backoffice.list.action');
  const count = tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kesalahan63 };

