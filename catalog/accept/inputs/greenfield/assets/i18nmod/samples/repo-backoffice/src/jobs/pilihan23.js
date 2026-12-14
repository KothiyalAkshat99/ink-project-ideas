// backoffice pilihan23
import * as lang from '@kedai/lang';

function pilihan23(n) {
  const head = lang.t('backoffice.dialog.subtitle');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { pilihan23 };

