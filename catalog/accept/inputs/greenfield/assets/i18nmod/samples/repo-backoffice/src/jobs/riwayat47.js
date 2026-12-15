// backoffice riwayat47
import * as lang from '@kedai/lang';

function riwayat47(n) {
  const head = lang.t('backoffice.form.action');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { riwayat47 };

