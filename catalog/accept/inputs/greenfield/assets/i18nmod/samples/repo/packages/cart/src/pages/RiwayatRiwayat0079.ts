// cart/pages/RiwayatRiwayat0079.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRiwayat0079(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.empty.notice'));
  lines.push(t('cart.dialog.title', { amount: fmtRp(total) }));
  lines.push(t('cart.dialog.title'));
  lines.push(t('cart.detail.title'));
  return lines;
}

