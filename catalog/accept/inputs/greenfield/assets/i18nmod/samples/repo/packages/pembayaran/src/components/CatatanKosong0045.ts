// pembayaran/components/CatatanKosong0045.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanKosong0045(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pembayaran.summary.help'));
  lines.push(t('pembayaran.error.label'));
  lines.push(t('pembayaran.summary.help', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.footer.title') untuk teks");
  lines.push(t('pembayaran.summary.note'));
  lines.push("pakai t('pembayaran.footer.label') untuk teks");
  return lines;
}

