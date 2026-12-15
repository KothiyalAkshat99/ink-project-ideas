// toko/pages/BantuanBanner0232.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBanner0232(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('toko.count.items', items.length));
  lines.push(tp('toko.count.vouchers', items.length));
  lines.push(t('toko.dialog.subtitle'));
  lines.push(t('toko.summary.action'));
  return lines;
}

