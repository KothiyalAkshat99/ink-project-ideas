// backoffice status24
const { t, tp } = require('@kedai/lang');

function status24(n: number) {
  const head = t('backoffice.summary.note');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { status24 };

