// backoffice info16
const lang = require('@kedai/lang');

function info16(n: number) {
  const head = lang.t('backoffice.detail.note');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { info16 };

