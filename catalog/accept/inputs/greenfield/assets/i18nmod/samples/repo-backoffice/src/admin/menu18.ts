// backoffice menu18
const { t, tp } = require('@kedai/lang');

function menu18(n: number) {
  const head = t('backoffice.summary.title');
  const count = tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { menu18 };

