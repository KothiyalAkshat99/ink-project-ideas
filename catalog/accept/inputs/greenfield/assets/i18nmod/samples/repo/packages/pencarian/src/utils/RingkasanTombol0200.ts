// pencarian/utils/RingkasanTombol0200.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.hint'));
  lines.push(t('pencarian.footer.cta'));
  lines.push(tp('pencarian.count.orders', items.length));
  lines.push(t("pencarian.empty.label", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

