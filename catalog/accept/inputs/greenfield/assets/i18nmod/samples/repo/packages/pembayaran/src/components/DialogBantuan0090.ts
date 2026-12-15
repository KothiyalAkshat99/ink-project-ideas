// pembayaran/components/DialogBantuan0090.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogBantuan0090(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.note'));
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(t ('pembayaran.error.note'));
  lines.push(t('pembayaran.list.title'));
  lines.push(t('pembayaran.empty.notice'));
  lines.push(t('pembayaran.banner.title'));
  return lines;
}

