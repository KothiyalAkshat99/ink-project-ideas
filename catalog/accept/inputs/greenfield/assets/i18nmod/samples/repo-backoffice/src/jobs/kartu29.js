// backoffice kartu29
import * as lang from '@kedai/lang';

function kartu29(n) {
  const head = lang.t('backoffice.header.title');
  const count = lang.tp('backoffice.count.stores', n);
  const other = { t: (x) => x }.t('tetap');
  return [head, count, other].join(' | ');
}

export { kartu29 };

