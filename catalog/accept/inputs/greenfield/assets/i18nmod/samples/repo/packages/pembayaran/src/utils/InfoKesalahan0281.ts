// pembayaran/utils/InfoKesalahan0281.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0281(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.label', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.hint', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('pembayaran.footer.action', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.header.help"));
  return lines;
}

