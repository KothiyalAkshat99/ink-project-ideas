// backoffice bantuan66
const { t, tp } = require('@kedai/lang');

function bantuan66(n: number) {
  const head = t('backoffice.header.help');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan66 };

