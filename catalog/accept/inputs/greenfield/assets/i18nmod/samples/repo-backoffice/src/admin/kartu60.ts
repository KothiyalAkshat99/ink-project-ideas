// backoffice kartu60
const { t, tp } = require('@kedai/lang');

function kartu60(n: number) {
  const head = t('backoffice.summary.subtitle');
  const count = tp('backoffice.count.vouchers', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kartu60 };

