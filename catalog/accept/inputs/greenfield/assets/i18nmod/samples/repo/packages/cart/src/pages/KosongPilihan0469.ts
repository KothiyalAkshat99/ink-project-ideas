// cart/pages/KosongPilihan0469.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPilihan0469(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t('cart.dialog.caption'));
  lines.push(t ('cart.error.label'));
  lines.push("pakai t('cart.footer.title') untuk teks");
  lines.push(t('cart.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.notice', { amount: fmtRp(total) }));
  return lines;
}

