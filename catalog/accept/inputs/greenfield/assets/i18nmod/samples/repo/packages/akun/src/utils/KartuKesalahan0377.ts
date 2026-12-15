// akun/utils/KartuKesalahan0377.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuKesalahan0377(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shipping.courier.' + status));
  lines.push(t ('akun.list.cta'));
  lines.push(t('akun.detail.note'));
  lines.push(t('akun.detail.caption'));
  lines.push(
    tp(
      "akun.count.orders",
      items.length,
    ),
  );
  lines.push(t('akun.header.subtitle', { amount: fmtRp(total) }));
  return lines;
}

