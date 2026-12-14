// backoffice ringkasan34
const lang = require('@kedai/lang');

function ringkasan34(n: number) {
  const head = lang.t('backoffice.error.label');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan34 };

