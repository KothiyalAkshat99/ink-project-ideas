// pencarian/components/RingkasanTombol0210.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0210(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.footer.help'));
  lines.push(t("pencarian.detail.help", { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.help'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.summary.hint'));
  return lines;
}

