// backoffice kosong72
const { t, tp } = require('@kedai/lang');

function kosong72(n: number) {
  const head = t('backoffice.detail.help');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kosong72 };

