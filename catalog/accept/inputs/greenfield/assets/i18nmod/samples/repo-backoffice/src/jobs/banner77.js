// backoffice banner77
import * as lang from '@kedai/lang';

function banner77(n) {
  const head = lang.t('backoffice.footer.note');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { banner77 };

