// pengiriman/utils/RingkasanTombol0191.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0191(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.cta'));
  // TODO: t('pengiriman.banner.caption') belum ada terjemahan untuk mitra
  lines.push(t ('pengiriman.banner.subtitle'));
  lines.push(t('pengiriman.detail.note'));
  lines.push(t('pengiriman.footer.title'));
  lines.push(t('pengiriman.footer.title', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.banner.caption') belum ada terjemahan untuk mitra
  return lines;
}

