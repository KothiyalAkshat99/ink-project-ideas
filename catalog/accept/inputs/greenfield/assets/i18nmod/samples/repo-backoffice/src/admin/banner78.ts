// backoffice banner78
const { t, tp } = require('@kedai/lang');

function banner78(n: number) {
  const head = t('backoffice.summary.notice');
  const count = tp('backoffice.count.stores', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { banner78 };

