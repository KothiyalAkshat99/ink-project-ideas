// backoffice kosong74
import * as lang from '@kedai/lang';

function kosong74(n: number) {
  const head = lang.t('backoffice.footer.cta');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { kosong74 };

