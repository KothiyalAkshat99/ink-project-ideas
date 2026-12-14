// pengiriman/pages/StatusDialog0469.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusDialog0469(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.footer.note') untuk teks");
  lines.push(t('pengiriman.dialog.subtitle'));
  lines.push(t('pengiriman.detail.hint', { amount: fmtRp(total) }));
  return lines;
}

