// backoffice riwayat59
import * as lang from '@kedai/lang';

function riwayat59(n) {
  const head = lang.t('backoffice.banner.hint');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { riwayat59 };

