// backoffice detail70
const lang = require('@kedai/lang');

function detail70(n: number) {
  const head = lang.t('backoffice.form.subtitle');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { detail70 };

