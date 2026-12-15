// pembayaran/components/PilihanBanner0408.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0408(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.cta'));
  lines.push(t('pembayaran.footer.hint'));
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  lines.push(t ("pembayaran.dialog.caption"));
  lines.push(t ('pembayaran.empty.note'));
  return lines;
}

