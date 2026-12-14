// backoffice daftar40
const lang = require('@kedai/lang');

function daftar40(n: number) {
  const head = lang.t('backoffice.detail.subtitle');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { daftar40 };

