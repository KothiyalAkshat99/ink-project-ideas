// backoffice bantuan31
const lang = require('@kedai/lang');

function bantuan31(n) {
  const head = lang.t('backoffice.error.label');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { bantuan31 };

