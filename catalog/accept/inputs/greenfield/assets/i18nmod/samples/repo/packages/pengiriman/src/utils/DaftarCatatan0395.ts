// pengiriman/utils/DaftarCatatan0395.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0395(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  lines.push(t('pengiriman.banner.notice'));
  lines.push(t('pengiriman.error.title'));
  lines.push(t('pengiriman.form.note'));
  return lines;
}

