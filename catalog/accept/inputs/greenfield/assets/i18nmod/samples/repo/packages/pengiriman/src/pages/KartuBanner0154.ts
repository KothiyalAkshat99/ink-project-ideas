// pengiriman/pages/KartuBanner0154.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuBanner0154(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.header.notice') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.caption', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.title'));
  lines.push(t(`errors.payment.${status}`));
  return lines;
}

