// backoffice detail76
const lang = require('@kedai/lang');

function detail76(n: number) {
  const head = lang.t('backoffice.dialog.cta');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { detail76 };

