// backoffice dialog39
const { t, tp } = require('@kedai/lang');

function dialog39(n) {
  const head = t('backoffice.detail.note');
  const count = tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

module.exports = { dialog39 };

