// toko/pages/CatatanKartu0472.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKartu0472(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.detail.title'));
  lines.push(t('toko.header.action'));
  lines.push(t("toko.detail.cta"));
  lines.push(t("toko.list.note"));
  lines.push(
    tp(
      'toko.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

