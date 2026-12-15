// checkout/utils/TombolMenu0236.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolMenu0236(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.caption'));
  lines.push(t('checkout.dialog.cta'));
  lines.push(t('checkout.summary.hint'));
  lines.push("pakai t('checkout.dialog.title') untuk teks");
  lines.push(t('checkout.banner.cta'));
  return lines;
}

