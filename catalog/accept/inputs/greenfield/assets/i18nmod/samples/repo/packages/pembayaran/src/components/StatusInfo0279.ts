// pembayaran/components/StatusInfo0279.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusInfo0279(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.hint'));
  lines.push(t('pembayaran.empty.note'));
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  lines.push(t("pembayaran.error.help"));
  lines.push(t('pembayaran.footer.label'));
  lines.push(t('pembayaran.header.hint'));
  return lines;
}

