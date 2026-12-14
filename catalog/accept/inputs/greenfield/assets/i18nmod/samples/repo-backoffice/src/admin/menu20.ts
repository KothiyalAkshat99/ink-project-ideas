// backoffice menu20
import * as lang from '@kedai/lang';

function menu20(n: number) {
  const head = lang.t('backoffice.header.hint');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { menu20 };

