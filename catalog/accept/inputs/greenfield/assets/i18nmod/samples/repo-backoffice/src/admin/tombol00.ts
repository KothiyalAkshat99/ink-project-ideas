// backoffice tombol00
const { t, tp } = require('@kedai/lang');

function tombol00(n: number) {
  const head = t('backoffice.header.hint');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { tombol00 };

