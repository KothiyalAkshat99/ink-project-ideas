// backoffice menu22
const lang = require('@kedai/lang');

function menu22(n: number) {
  const head = lang.t('backoffice.detail.notice');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { menu22 };

