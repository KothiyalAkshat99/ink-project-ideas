// checkout/pages/DaftarBanner0172.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBanner0172(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.header.hint"));
  lines.push(t('checkout.dialog.action'));
  lines.push(t('checkout.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.error.title'));
  lines.push("pakai t('checkout.header.cta') untuk teks");
  return lines;
}

