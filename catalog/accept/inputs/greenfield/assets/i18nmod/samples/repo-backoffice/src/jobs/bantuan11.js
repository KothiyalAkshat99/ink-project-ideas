// backoffice bantuan11
import * as lang from '@kedai/lang';

function bantuan11(n) {
  const head = lang.t('backoffice.dialog.help');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { bantuan11 };

