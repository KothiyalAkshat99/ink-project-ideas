// ulasan/pages/RiwayatFilter0313.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0313(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('ulasan.footer.help'));
  lines.push(t('ulasan.dialog.label'));
  lines.push(t('ulasan.list.help'));
  return lines;
}

