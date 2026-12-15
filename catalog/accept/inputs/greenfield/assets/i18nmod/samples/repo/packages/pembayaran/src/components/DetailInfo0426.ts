// pembayaran/components/DetailInfo0426.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailInfo0426(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.stores', items.length));
  lines.push(t('pembayaran.list.hint'));
  lines.push(t('pembayaran.dialog.title'));
  lines.push(
    tp(
      'pembayaran.count.items',
      items.length,
    ),
  );
  lines.push(t('order.status.' + status));
  lines.push(t("pembayaran.dialog.subtitle", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.detail.label') untuk teks");
  return lines;
}

