// backoffice menu30
const { t, tp } = require('@kedai/lang');

function menu30(n: number) {
  const head = t('backoffice.footer.cta');
  const count = tp('backoffice.count.vouchers', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { menu30 };

