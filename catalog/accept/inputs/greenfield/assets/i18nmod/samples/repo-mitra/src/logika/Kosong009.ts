// mitra-app Kosong009
import { t, tp } from '@kedai/lang';

export function kosong009(rows: { label: string }[]): string[] {
  const head = t('mitra.footer.help');
  return [head, ...rows.map((t) => t.label)];
}

