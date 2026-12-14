// backoffice ringkasan36
const { t, tp } = require('@kedai/lang');

function ringkasan36(n: number) {
  const head = t('backoffice.detail.title');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan36 };

