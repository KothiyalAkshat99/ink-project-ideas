// backoffice pilihan43
const lang = require('@kedai/lang');

function pilihan43(n) {
  const head = lang.t('backoffice.list.note');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { pilihan43 };

