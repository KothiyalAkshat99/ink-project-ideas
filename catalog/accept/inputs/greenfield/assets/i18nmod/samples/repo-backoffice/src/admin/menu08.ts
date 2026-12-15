// backoffice menu08
import * as lang from '@kedai/lang';

function menu08(n: number) {
  const head = lang.t('backoffice.detail.note');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { menu08 };

