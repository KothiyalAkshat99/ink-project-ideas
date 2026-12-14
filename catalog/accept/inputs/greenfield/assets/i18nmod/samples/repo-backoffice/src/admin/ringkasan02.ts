// backoffice ringkasan02
import * as lang from '@kedai/lang';

function ringkasan02(n: number) {
  const head = lang.t('backoffice.form.help');
  const count = lang.tp('backoffice.count.reviews', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { ringkasan02 };

