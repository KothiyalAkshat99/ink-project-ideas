// backoffice riwayat53
import * as lang from '@kedai/lang';

function riwayat53(n) {
  const head = lang.t('backoffice.list.help');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { riwayat53 };

