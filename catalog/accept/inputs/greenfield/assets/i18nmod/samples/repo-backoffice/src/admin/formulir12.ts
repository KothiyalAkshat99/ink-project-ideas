// backoffice formulir12
const { t, tp } = require('@kedai/lang');

function formulir12(n: number) {
  const head = t('backoffice.form.notice');
  const count = tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { formulir12 };

