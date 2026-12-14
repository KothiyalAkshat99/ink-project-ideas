// backoffice riwayat38
import * as lang from '@kedai/lang';

function riwayat38(n: number) {
  const head = lang.t('backoffice.list.cta');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { riwayat38 };

