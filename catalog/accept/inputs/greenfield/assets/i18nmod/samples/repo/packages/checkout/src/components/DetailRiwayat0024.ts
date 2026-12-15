// checkout/components/DetailRiwayat0024.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0024(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.form.notice'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'checkout.count.photos',
      items.length,
    ),
  );
  return lines;
}

