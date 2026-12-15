// backoffice riwayat42
const { t, tp } = require('@kedai/lang');

function riwayat42(n: number) {
  const head = t('backoffice.banner.title');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { riwayat42 };

