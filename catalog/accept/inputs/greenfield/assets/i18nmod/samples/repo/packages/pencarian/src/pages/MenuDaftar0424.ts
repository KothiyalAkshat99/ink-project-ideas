// pencarian/pages/MenuDaftar0424.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuDaftar0424(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.help'));
  lines.push(t('pencarian.footer.subtitle'));
  lines.push(t('pencarian.dialog.caption'));
  lines.push(t('pencarian.error.hint'));
  return lines;
}

