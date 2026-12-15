// backoffice kosong64
const lang = require('@kedai/lang');

function kosong64(n: number) {
  const head = lang.t('backoffice.summary.hint');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { kosong64 };

