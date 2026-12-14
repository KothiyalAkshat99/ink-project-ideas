// pembayaran/components/DialogDetail0384.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDetail0384(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pembayaran.count.stores', items.length));
  lines.push(t('pembayaran.summary.label'));
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(t('pembayaran.form.action', { amount: fmtRp(total) }));
  lines.push(t("pembayaran.list.caption", { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.summary.notice') untuk teks");
  return lines;
}

