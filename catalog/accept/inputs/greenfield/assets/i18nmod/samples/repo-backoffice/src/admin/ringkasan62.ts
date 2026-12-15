// backoffice ringkasan62
import * as lang from '@kedai/lang';

function ringkasan62(n: number) {
  const head = lang.t('backoffice.dialog.hint');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { ringkasan62 };

