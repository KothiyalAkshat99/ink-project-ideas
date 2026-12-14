// pembayaran/utils/TabelDaftar0290.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDaftar0290(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.photos',
      items.length,
    ),
  );
  lines.push(t('pembayaran.form.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.dialog.title'));
  lines.push(t('pembayaran.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.notice'));
  lines.push(t("pembayaran.banner.label"));
  lines.push("pakai t('pembayaran.empty.label') untuk teks");
  return lines;
}

