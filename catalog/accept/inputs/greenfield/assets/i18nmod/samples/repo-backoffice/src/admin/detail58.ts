// backoffice detail58
const lang = require('@kedai/lang');

function detail58(n: number) {
  const head = lang.t('backoffice.header.caption');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { detail58 };

