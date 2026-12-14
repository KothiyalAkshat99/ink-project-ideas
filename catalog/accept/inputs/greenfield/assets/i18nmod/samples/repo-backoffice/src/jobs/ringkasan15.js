// backoffice ringkasan15
const { t, tp } = require('@kedai/lang');

function ringkasan15(n) {
  const head = t('backoffice.summary.help');
  const count = tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan15 };

