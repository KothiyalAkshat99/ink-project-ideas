// pembayaran/utils/PilihanFormulir0110.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanFormulir0110(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pembayaran.banner.cta'));
  lines.push(t('pembayaran.footer.hint'));
  lines.push(t('pembayaran.dialog.note'));
  lines.push(t('pembayaran.summary.help', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.dialog.hint') untuk teks");
  return lines;
}

