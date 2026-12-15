// backoffice ringkasan04
const lang = require('@kedai/lang');

function ringkasan04(n: number) {
  const head = lang.t('backoffice.empty.title');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { ringkasan04 };

