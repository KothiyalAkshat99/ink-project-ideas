// backoffice info55
const lang = require('@kedai/lang');

function info55(n) {
  const head = lang.t('backoffice.footer.action');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { info55 };

