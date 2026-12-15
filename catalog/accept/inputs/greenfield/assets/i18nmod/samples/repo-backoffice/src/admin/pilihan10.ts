// backoffice pilihan10
const lang = require('@kedai/lang');

function pilihan10(n: number) {
  const head = lang.t('backoffice.banner.caption');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { pilihan10 };

