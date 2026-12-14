// pengiriman/pages/DetailCatatan0007.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0007(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.action'));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  // TODO: t('pengiriman.error.cta') belum ada terjemahan untuk mitra
  lines.push(t(`errors.payment.${status}`));
  lines.push(t('pengiriman.form.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.banner.help', { amount: fmtRp(total) }));
  return lines;
}

