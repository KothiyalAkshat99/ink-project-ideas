// backoffice detail68
import * as lang from '@kedai/lang';

function detail68(n: number) {
  const head = lang.t('backoffice.dialog.label');
  const count = lang.tp('backoffice.count.vouchers', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { detail68 };

