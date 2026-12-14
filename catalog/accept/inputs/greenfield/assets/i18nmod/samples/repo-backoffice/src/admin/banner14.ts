// backoffice banner14
import * as lang from '@kedai/lang';

function banner14(n: number) {
  const head = lang.t('backoffice.error.subtitle');
  const count = lang.tp('backoffice.count.photos', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { banner14 };

