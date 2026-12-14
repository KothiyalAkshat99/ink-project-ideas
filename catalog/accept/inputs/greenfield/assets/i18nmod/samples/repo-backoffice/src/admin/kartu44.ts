// backoffice kartu44
import * as lang from '@kedai/lang';

function kartu44(n: number) {
  const head = lang.t('backoffice.error.label');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { kartu44 };

