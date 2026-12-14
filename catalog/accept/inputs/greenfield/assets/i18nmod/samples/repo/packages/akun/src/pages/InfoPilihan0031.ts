// akun/pages/InfoPilihan0031.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoPilihan0031(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.orders',
      items.length,
    ),
  );
  lines.push(t("akun.detail.note", { amount: fmtRp(total) }));
  lines.push(t("akun.detail.help", { amount: fmtRp(total) }));
  lines.push(t('akun.dialog.cta', { amount: fmtRp(total) }));
  lines.push(t('akun.list.note'));
  return lines;
}

