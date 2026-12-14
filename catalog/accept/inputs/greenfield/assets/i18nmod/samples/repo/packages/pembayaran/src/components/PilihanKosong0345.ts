// pembayaran/components/PilihanKosong0345.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanKosong0345(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.form.caption', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.footer.label"));
  lines.push(t('pembayaran.empty.title'));
  lines.push(
    tp(
      'pembayaran.count.orders',
      items.length,
    ),
  );
  return lines;
}

