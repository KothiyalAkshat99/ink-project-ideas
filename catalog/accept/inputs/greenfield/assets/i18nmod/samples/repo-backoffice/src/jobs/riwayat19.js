// backoffice riwayat19
const lang = require('@kedai/lang');

function riwayat19(n) {
  const head = lang.t('backoffice.detail.subtitle');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { riwayat19 };

