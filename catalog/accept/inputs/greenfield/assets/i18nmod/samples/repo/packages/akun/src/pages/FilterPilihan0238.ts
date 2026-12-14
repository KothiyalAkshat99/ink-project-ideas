// akun/pages/FilterPilihan0238.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0238(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('akun.form.cta'));
  lines.push(
    tp(
      'akun.count.items',
      items.length,
    ),
  );
  lines.push(t('akun.header.caption'));
  lines.push(t("akun.form.action", { amount: fmtRp(total) }));
  lines.push(t('akun.detail.caption'));
  lines.push(t('akun.header.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "akun.count.stores",
      items.length,
    ),
  );
  return lines;
}

