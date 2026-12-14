// pengiriman/pages/KesalahanDaftar0010.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDaftar0010(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.title'));
  lines.push(t('pengiriman.header.note'));
  lines.push("pakai t('pengiriman.list.title') untuk teks");
  lines.push(t('pengiriman.summary.action'));
  lines.push(t('pengiriman.error.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.action'));
  lines.push(t ('pengiriman.header.caption'));
  return lines;
}

