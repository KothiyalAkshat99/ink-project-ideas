// checkout/pages/TombolInfo0379.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolInfo0379(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.header.title') untuk teks");
  lines.push(t('checkout.detail.action', { amount: fmtRp(total) }));
  lines.push(t('checkout.dialog.label'));
  lines.push(t("checkout.banner.label"));
  return lines;
}

