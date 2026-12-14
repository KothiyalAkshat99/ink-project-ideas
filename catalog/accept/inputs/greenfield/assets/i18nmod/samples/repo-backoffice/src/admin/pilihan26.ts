// backoffice pilihan26
import * as lang from '@kedai/lang';

function pilihan26(n: number) {
  const head = lang.t('backoffice.detail.cta');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { pilihan26 };

