// checkout/pages/StatusPanel0013.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0013(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.detail.subtitle'));
  lines.push("pakai t('checkout.footer.action') untuk teks");
  lines.push("pakai t('checkout.dialog.subtitle') untuk teks");
  lines.push(t('checkout.empty.caption'));
  return lines;
}

