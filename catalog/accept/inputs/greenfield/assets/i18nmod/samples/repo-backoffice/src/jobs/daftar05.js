// backoffice daftar05
import * as lang from '@kedai/lang';

function daftar05(n) {
  const head = lang.t('backoffice.empty.title');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { daftar05 };

