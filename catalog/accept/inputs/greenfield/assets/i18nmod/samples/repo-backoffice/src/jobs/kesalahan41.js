// backoffice kesalahan41
import * as lang from '@kedai/lang';

function kesalahan41(n) {
  const head = lang.t('backoffice.empty.hint');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { kesalahan41 };

