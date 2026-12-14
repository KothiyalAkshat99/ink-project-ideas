// backoffice tabel46
const lang = require('@kedai/lang');

function tabel46(n: number) {
  const head = lang.t('backoffice.form.label');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { tabel46 };

