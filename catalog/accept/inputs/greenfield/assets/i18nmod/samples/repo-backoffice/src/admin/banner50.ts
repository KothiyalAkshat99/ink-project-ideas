// backoffice banner50
import * as lang from '@kedai/lang';

function banner50(n: number) {
  const head = lang.t('backoffice.footer.caption');
  const count = lang.tp('backoffice.count.orders', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { banner50 };

