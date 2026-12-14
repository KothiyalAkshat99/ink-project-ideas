// backoffice info13
const lang = require('@kedai/lang');

function info13(n) {
  const head = lang.t('backoffice.list.hint');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { info13 };

