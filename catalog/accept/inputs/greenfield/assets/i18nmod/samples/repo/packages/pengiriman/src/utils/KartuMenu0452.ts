// pengiriman/utils/KartuMenu0452.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuMenu0452(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.error.help'));
  lines.push(t("pengiriman.header.hint"));
  lines.push(t('pengiriman.form.action'));
  lines.push(t('pengiriman.banner.note'));
  lines.push("pakai t('pengiriman.list.label') untuk teks");
  lines.push(
    tp(
      'pengiriman.count.orders',
      items.length,
    ),
  );
  return lines;
}

