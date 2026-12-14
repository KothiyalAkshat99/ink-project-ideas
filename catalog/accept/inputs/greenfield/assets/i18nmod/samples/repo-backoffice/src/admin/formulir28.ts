// backoffice formulir28
const lang = require('@kedai/lang');

function formulir28(n: number) {
  const head = lang.t('backoffice.banner.action');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { formulir28 };

