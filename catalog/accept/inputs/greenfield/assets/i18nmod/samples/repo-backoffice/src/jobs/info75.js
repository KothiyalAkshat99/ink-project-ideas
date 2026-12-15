// backoffice info75
const { t, tp } = require('@kedai/lang');

function info75(n) {
  const head = t('backoffice.header.notice');
  const count = tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { info75 };

