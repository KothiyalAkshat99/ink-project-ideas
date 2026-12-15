// backoffice detail52
const lang = require('@kedai/lang');

function detail52(n: number) {
  const head = lang.t('backoffice.list.title');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { detail52 };

