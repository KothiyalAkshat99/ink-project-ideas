// backoffice tombol71
import * as lang from '@kedai/lang';

function tombol71(n) {
  const head = lang.t('backoffice.banner.subtitle');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { tombol71 };

