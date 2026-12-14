// checkout/pages/MenuCatatan0253.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuCatatan0253(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.title', { amount: fmtRp(total) }));
  lines.push("pakai t('checkout.summary.note') untuk teks");
  lines.push(t('checkout.list.subtitle'));
  lines.push(t('checkout.summary.help'));
  return lines;
}

