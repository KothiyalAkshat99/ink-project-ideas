// mitra-app Tombol039
import { t, tp } from '@kedai/lang';

export function tombol039(rows: { label: string }[]): string[] {
  const head = t('mitra.footer.action');
  return [head, ...rows.map((t) => t.label)];
}

