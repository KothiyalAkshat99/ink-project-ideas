// backoffice tombol35
import * as lang from '@kedai/lang';

function tombol35(n) {
  const head = lang.t('backoffice.list.hint');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { tombol35 };

