// backoffice kesalahan65
import * as lang from '@kedai/lang';

function kesalahan65(n) {
  const head = lang.t('backoffice.list.action');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { kesalahan65 };

