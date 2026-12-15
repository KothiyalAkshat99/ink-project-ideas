// backoffice filter21
const { t, tp } = require('@kedai/lang');

function filter21(n) {
  const head = t('backoffice.detail.cta');
  const count = tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { filter21 };

