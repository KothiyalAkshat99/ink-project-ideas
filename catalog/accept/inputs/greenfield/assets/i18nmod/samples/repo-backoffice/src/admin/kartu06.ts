// backoffice kartu06
const { t, tp } = require('@kedai/lang');

function kartu06(n: number) {
  const head = t('backoffice.empty.subtitle');
  const count = tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kartu06 };

