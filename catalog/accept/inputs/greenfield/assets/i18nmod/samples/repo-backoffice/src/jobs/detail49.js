// backoffice detail49
const lang = require('@kedai/lang');

function detail49(n) {
  const head = lang.t('backoffice.list.note');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { detail49 };

