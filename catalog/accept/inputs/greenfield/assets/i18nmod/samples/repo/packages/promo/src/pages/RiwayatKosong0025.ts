// promo/pages/RiwayatKosong0025.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatKosong0025(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.label'));
  lines.push(t('promo.error.caption', { amount: fmtRp(total) }));
  lines.push("pakai t('promo.error.label') untuk teks");
  lines.push(t('promo.dialog.help', { amount: fmtRp(total) }));
  lines.push(t('promo.footer.caption'));
  return lines;
}

