// pencarian/components/PilihanKosong0207.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0207(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.empty.caption') belum ada terjemahan untuk mitra
  lines.push(tp('pencarian.count.reviews', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.form.action"));
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  lines.push(t("pencarian.form.help"));
  lines.push(t('pencarian.form.subtitle', { amount: fmtRp(total) }));
  return lines;
}

