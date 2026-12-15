// backoffice tabel61
const lang = require('@kedai/lang');

function tabel61(n) {
  const head = lang.t('backoffice.summary.cta');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { tabel61 };

