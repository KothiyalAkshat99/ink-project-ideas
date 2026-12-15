// backoffice bantuan48
const { t, tp } = require('@kedai/lang');

function bantuan48(n: number) {
  const head = t('backoffice.footer.help');
  const count = tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan48 };

