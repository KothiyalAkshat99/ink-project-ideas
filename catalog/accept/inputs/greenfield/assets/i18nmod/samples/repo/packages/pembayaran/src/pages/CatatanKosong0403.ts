// pembayaran/pages/CatatanKosong0403.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKosong0403(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.help'));
  lines.push(t('pembayaran.header.help'));
  lines.push(t('pembayaran.banner.note'));
  lines.push(t('pembayaran.banner.caption', { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.items', items.length));
  lines.push(t("pembayaran.form.label"));
  return lines;
}

