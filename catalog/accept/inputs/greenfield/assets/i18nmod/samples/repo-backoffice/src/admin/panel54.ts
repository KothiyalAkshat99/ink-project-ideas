// backoffice panel54
const { t, tp } = require('@kedai/lang');

function panel54(n: number) {
  const head = t('backoffice.banner.label');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { panel54 };

