// pencarian/utils/StatusTombol0008.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0008(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.caption'));
  lines.push(t('pencarian.list.note', { amount: fmtRp(total) }));
  lines.push("pakai t('pencarian.footer.label') untuk teks");
  lines.push(t('pencarian.list.hint', { amount: fmtRp(total) }));
  return lines;
}

