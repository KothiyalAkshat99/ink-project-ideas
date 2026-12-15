// backoffice banner03
const { t, tp } = require('@kedai/lang');

function banner03(n) {
  const head = t('backoffice.dialog.subtitle');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { banner03 };

