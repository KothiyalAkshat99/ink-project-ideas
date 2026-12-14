// checkout/pages/KesalahanDetail0124.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanDetail0124(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.summary.label', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.error.hint') untuk teks");
  lines.push(t('checkout.footer.caption'));
  lines.push(t('checkout.summary.notice', { amount: fmtRp(total) }));
  return lines;
}

