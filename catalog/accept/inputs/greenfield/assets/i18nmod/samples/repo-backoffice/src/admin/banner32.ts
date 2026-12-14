// backoffice banner32
import * as lang from '@kedai/lang';

function banner32(n: number) {
  const head = lang.t('backoffice.detail.note');
  const count = lang.tp('backoffice.count.items', n);
  const other = { t: (x: string) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { banner32 };

