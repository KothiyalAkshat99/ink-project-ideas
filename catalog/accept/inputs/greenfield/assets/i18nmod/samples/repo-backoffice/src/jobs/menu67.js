// backoffice menu67
const lang = require('@kedai/lang');

function menu67(n) {
  const head = lang.t('backoffice.error.help');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { menu67 };

