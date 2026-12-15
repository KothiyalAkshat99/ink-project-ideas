// pengiriman/pages/RiwayatStatus0358.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatStatus0358(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.label'));
  lines.push(t('pengiriman.footer.subtitle'));
  lines.push(t('pengiriman.dialog.subtitle'));
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  lines.push(t('pengiriman.form.cta'));
  return lines;
}

