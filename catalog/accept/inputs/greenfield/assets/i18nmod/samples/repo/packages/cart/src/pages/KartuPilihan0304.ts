// cart/pages/KartuPilihan0304.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPilihan0304(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.footer.help', { amount: fmtRp(total) }));
  lines.push(t('cart.detail.notice'));
  lines.push(t('cart.footer.hint', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.footer.help') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

