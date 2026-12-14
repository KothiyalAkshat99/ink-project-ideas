// backoffice kartu27
const { t, tp } = require('@kedai/lang');

function kartu27(n) {
  const head = t('backoffice.banner.subtitle');
  const count = tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kartu27 };

